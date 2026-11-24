"""
Circuit Breaker Pattern for Resilient UI Automation.
Engineered to mitigate flakiness, asynchronous layout shifts, and DOM replacement race conditions.

States:
  - CLOSED: Normal operation. Requests pass through to target element.
  - OPEN: Tripped after failure threshold. Blocks immediate execution, logs diagnostic alert,
          and waits for reset timeout before allowing a recovery trial.
  - HALF_OPEN: Trial state. Re-resolves fresh element from page context.
               If action succeeds, transitions back to CLOSED.
               If action fails, trips back to OPEN.
"""

import asyncio
import time
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
from playwright.async_api import Error as PlaywrightError, TimeoutError as PlaywrightTimeoutError


class CircuitState(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


class CircuitBreakerOpenException(Exception):
    """Raised when the circuit breaker is OPEN and maximum recovery attempts or deadlines are exceeded."""
    pass


class CircuitBreaker:
    def __init__(
        self,
        name: str = "UIElementCircuitBreaker",
        failure_threshold: int = 1,
        recovery_timeout: float = 0.15,
        max_retries: int = 3,
        overall_timeout: float = 10.0,
    ):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.max_retries = max_retries
        self.overall_timeout = overall_timeout

        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[float] = None
        self.state_history: List[Dict[str, Any]] = []

        self._record_state_change(CircuitState.CLOSED, "Initial circuit initialization")

    def _record_state_change(self, new_state: CircuitState, reason: str, metadata: Optional[Dict[str, Any]] = None):
        previous_state = getattr(self, "state", None)
        self.state = new_state
        record = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime()),
            "epoch_ms": time.perf_counter() * 1000,
            "previous_state": previous_state.value if previous_state else None,
            "new_state": new_state.value,
            "reason": reason,
            "failure_count": self.failure_count,
            "metadata": metadata or {},
        }
        self.state_history.append(record)

    @staticmethod
    def is_transient_dom_exception(error: Exception) -> bool:
        """
        Classifies whether an exception is a transient DOM race condition
        (stale element, detachment, layout shift, or click interception)
        eligible for state recovery and fresh element resolution.
        """
        err_msg = str(error).lower()
        transient_signatures = [
            "element is not attached to the dom",
            "element is not connected to the dom",
            "target closed",
            "staleelementreferenceexception",
            "elementclickinterceptedexception",
            "intercepts pointer events",
            "waiting for element to be visible, enabled and stable",
            "timeout",
        ]
        return any(sig in err_msg for sig in transient_signatures)

    async def execute_with_recovery(
        self,
        action: Callable[[Any], Any],
        resolver: Callable[[], Any],
        initial_target: Optional[Any] = None,
        action_name: str = "element_action",
    ) -> Any:
        """
        Executes an action against an element target. If a transient DOM detachment
        or stale reference occurs, the circuit breaker trips, records state telemetry,
        performs fresh element resolution, and recovers deterministically.
        """
        deadline = time.perf_counter() + self.overall_timeout
        current_target = initial_target
        attempt = 0

        while attempt <= self.max_retries:
            attempt += 1
            if time.perf_counter() > deadline:
                self._record_state_change(
                    CircuitState.OPEN,
                    f"Overall deadline of {self.overall_timeout}s exceeded during {action_name}",
                )
                raise CircuitBreakerOpenException(f"Deadline exceeded for {self.name} on {action_name}")

            # State evaluation
            if self.state == CircuitState.OPEN:
                elapsed_since_failure = time.perf_counter() - (self.last_failure_time or 0)
                if elapsed_since_failure >= self.recovery_timeout:
                    self._record_state_change(
                        CircuitState.HALF_OPEN,
                        f"Recovery timeout ({self.recovery_timeout}s) elapsed. Entering trial recovery mode.",
                        {"attempt": attempt},
                    )
                else:
                    wait_needed = self.recovery_timeout - elapsed_since_failure
                    await asyncio.sleep(max(0.01, wait_needed))
                    self._record_state_change(
                        CircuitState.HALF_OPEN,
                        f"Completed recovery wait. Entering trial mode for attempt {attempt}.",
                    )

            try:
                # If target is None or we are in trial recovery (HALF_OPEN), perform fresh element resolution
                if current_target is None or self.state == CircuitState.HALF_OPEN:
                    self._record_state_change(
                        self.state,
                        f"Resolving fresh element reference from DOM root (Attempt {attempt})",
                    )
                    current_target = await resolver()

                # Execute action
                result = await action(current_target)

                # Action succeeded!
                if self.state == CircuitState.HALF_OPEN:
                    self._record_state_change(
                        CircuitState.CLOSED,
                        f"Trial recovery action '{action_name}' succeeded on attempt {attempt}. Resetting circuit to CLOSED.",
                    )
                self.failure_count = 0
                self.success_count += 1
                return result

            except Exception as exc:
                self.failure_count += 1
                self.last_failure_time = time.perf_counter()
                is_transient = self.is_transient_dom_exception(exc)

                failure_details = {
                    "attempt": attempt,
                    "action": action_name,
                    "exception_type": type(exc).__name__,
                    "exception_message": str(exc).splitlines()[0],
                    "is_transient": is_transient,
                }

                if not is_transient:
                    # Non-transient errors (e.g. invalid arguments) are not recoverable by DOM refresh
                    self._record_state_change(
                        CircuitState.OPEN,
                        f"Non-transient fatal error in {action_name}: {exc}",
                        failure_details,
                    )
                    raise exc

                if self.failure_count >= self.failure_threshold:
                    self._record_state_change(
                        CircuitState.OPEN,
                        f"Transient DOM error '{type(exc).__name__}' triggered circuit trip (Attempt {attempt}/{self.max_retries})",
                        failure_details,
                    )
                else:
                    self._record_state_change(
                        self.state,
                        f"Transient DOM error caught, below threshold: {exc}",
                        failure_details,
                    )

                # Reset target to force fresh element resolution on next iteration
                current_target = None

                if attempt > self.max_retries:
                    break

                # Brief backoff before next attempt
                await asyncio.sleep(self.recovery_timeout)

        # Retries exhausted
        self._record_state_change(
            CircuitState.OPEN,
            f"Maximum retries ({self.max_retries}) exhausted without recovery for {action_name}.",
        )
        raise CircuitBreakerOpenException(
            f"CircuitBreaker '{self.name}' permanently OPEN: failed after {self.max_retries} retries."
        )

    def get_summary(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "current_state": self.state.value,
            "total_transitions": len(self.state_history),
            "failure_count": self.failure_count,
            "success_count": self.success_count,
            "history": self.state_history,
        }

