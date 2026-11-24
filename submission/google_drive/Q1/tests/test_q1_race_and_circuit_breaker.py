"""
Q1 Test Suite: Network Latency Injection, Asynchronous DOM State Polling,
Race Conditions (Flakiness Trap), and Circuit Breaker Recovery.

Implements all Q1 technical constraints:
  - Randomized network latency (3000ms - 6000ms) on GET /api/products
  - Custom async DOM state polling (no static sleeps, no simple visibility waits)
  - Strict assertion of aria-busy="true" -> skeleton persistence -> aria-busy="false"
  - Rapid double-click within 100ms of skeleton disappearance
  - Genuine DOM detachment / stale element reference interception
  - Explicit Circuit Breaker with CLOSED -> OPEN -> HALF_OPEN -> CLOSED transitions
  - Complete cart transaction verification post-recovery
  - Persistent failure containment test
"""

import asyncio
import json
import random
import time
from pathlib import Path
import pytest
import requests
from playwright.async_api import async_playwright, Error as PlaywrightError

from circuit_breaker import CircuitBreaker, CircuitBreakerOpenException, CircuitState
from async_poller import AsyncDOMStatePoller

TESTS_DIR = Path(__file__).resolve().parent
Q1_DIR = TESTS_DIR.parent
EVIDENCE_DIR = Q1_DIR / "evidence"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "http://127.0.0.1:8000"

# Global collector for multi-run execution metrics
RUN_METRICS_LOG = []


@pytest.mark.asyncio
@pytest.mark.parametrize("run_id", [1, 2, 3])
async def test_q1_latency_state_polling_race_and_recovery(run_id: int):
    """
    Executes the full Q1 end-to-end race condition and circuit breaker workflow.
    Executed across 3 independent runs with fresh browser contexts and randomized delays.
    """
    print(f"\n=======================================================")
    print(f"  STARTING Q1 INDEPENDENT RUN #{run_id}")
    print(f"=======================================================")

    # Reset cart backend state
    requests.post(f"{BASE_URL}/api/cart/reset")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 850})

        # Record Playwright trace on Run 1
        trace_path = None
        if run_id == 1:
            await context.tracing.start(screenshots=True, snapshots=True, sources=True)
            trace_path = EVIDENCE_DIR / "trace_q1_race_recovery.zip"

        page = await context.new_page()

        # ---------------------------------------------------------------------
        # 1. Network Latency Injection (3,000 ms - 6,000 ms)
        # ---------------------------------------------------------------------
        selected_delay_sec = round(random.uniform(3.1, 5.4), 3)
        selected_delay_ms = int(selected_delay_sec * 1000)
        route_metrics = {"selected_delay_ms": selected_delay_ms, "actual_delay_ms": 0}

        async def intercept_products_api(route):
            t_route_start = time.perf_counter()
            print(f"[Run #{run_id}] Intercepted {route.request.url}. Injecting {selected_delay_ms}ms delay...")
            # Asynchronous delay permitted specifically for network latency injection
            await asyncio.sleep(selected_delay_sec)
            route_metrics["actual_delay_ms"] = int((time.perf_counter() - t_route_start) * 1000)
            print(f"[Run #{run_id}] Delay fulfilled in {route_metrics['actual_delay_ms']}ms. Fulfilling route.")
            await route.continue_()

        await page.route("**/api/products*", intercept_products_api)

        # ---------------------------------------------------------------------
        # 2. Page Navigation & Loading State Setup
        # ---------------------------------------------------------------------
        # driftDelay=100 ensures the simulated structural drift occurs ~100ms after skeletons disappear,
        # perfectly colliding with naive automated element interactions
        app_url = f"{BASE_URL}/?drift=true&driftDelay=100"
        t_nav_start = time.perf_counter()
        await page.goto(app_url, wait_until="domcontentloaded")

        poller = AsyncDOMStatePoller(container_selector="#product-catalog-container")

        # ---------------------------------------------------------------------
        # 3. Custom Asynchronous DOM State Polling: Verify Loading Persistence
        # ---------------------------------------------------------------------
        print(f"[Run #{run_id}] Verifying aria-busy='true' and skeleton persistence during delay...")
        # Sample for 1.5 seconds during the active network latency
        persistence_result = await poller.assert_loading_persistence(page, duration_seconds=1.5, interval_seconds=0.05)
        print(f"[Run #{run_id}] Verified {persistence_result['samples_taken']} samples under active loading state.")

        # Capture evidence: Loading Skeleton State (during Run 1)
        if run_id == 1:
            skeleton_screenshot = EVIDENCE_DIR / "04_latency_skeleton_loading.png"
            await page.screenshot(path=str(skeleton_screenshot), full_page=False)

        # ---------------------------------------------------------------------
        # 4. Custom Async State Polling: Await Skeleton Disappearance & Cards Mount
        # ---------------------------------------------------------------------
        print(f"[Run #{run_id}] Polling for aria-busy='false' transition and capturing initial element handle...")
        ready_result = await poller.poll_until_catalog_ready_with_handle(page, timeout_seconds=12.0)
        print(f"[Run #{run_id}] Catalog ready in {ready_result['poll_duration_ms']:.1f}ms.")

        # ---------------------------------------------------------------------
        # 5. Timing Assertion: < 100ms Reaction Window
        # ---------------------------------------------------------------------
        timing_data = ready_result["timing_data"]
        reaction_delta_ms = timing_data["deltaMs"]
        print(f"[Run #{run_id}] Browser-side timing: handle acquired {reaction_delta_ms:.2f}ms after skeleton disappearance.")
        assert reaction_delta_ms < 100.0, (
            f"Timing Violation: Action took {reaction_delta_ms:.2f}ms, expected strictly < 100ms"
        )

        stale_btn_handle = ready_result["element_handle"]
        assert stale_btn_handle is not None, "Failed to resolve initial size button handle"

        # ---------------------------------------------------------------------
        # 6. The Flakiness Trap: Double-Click & Circuit Breaker Recovery
        # ---------------------------------------------------------------------
        circuit_breaker = CircuitBreaker(
            name=f"FrugalMartSizeSelectorBreaker-Run{run_id}",
            failure_threshold=1,
            recovery_timeout=0.15,
            max_retries=3,
            overall_timeout=6.0,
        )

        async def select_size_action(btn_element):
            """Executes rapid double-click on size selector button without bypassing actionability checks."""
            # Playwright verifies element is attached, visible, and stable
            await btn_element.dblclick(timeout=1000)
            return True

        async def fresh_element_resolver():
            """Circuit Breaker Fresh Element Resolution: Re-queries clean DOM reference."""
            print(f"[Run #{run_id}] Circuit Breaker: Resolving fresh element handle from page...")
            # Wait for fresh element in updated DOM
            fresh = await page.wait_for_selector(
                '[data-testid="size-btn-prod-101-M"]',
                state="visible",
                timeout=3000,
            )
            return fresh

        print(f"[Run #{run_id}] Executing size selector double-click through Circuit Breaker...")
        action_succeeded = await circuit_breaker.execute_with_recovery(
            action=select_size_action,
            resolver=fresh_element_resolver,
            initial_target=stale_btn_handle,
            action_name="Double-Click Size Selector 'M'",
        )

        assert action_succeeded is True, "Circuit breaker failed to complete size selection"
        cb_summary = circuit_breaker.get_summary()

        print(f"[Run #{run_id}] Circuit Breaker completed with state: {cb_summary['current_state']}")
        print(f"[Run #{run_id}] State transitions: {[h['new_state'] for h in cb_summary['history']]}")

        # Assert circuit breaker caught a genuine failure and recovered
        states_visited = [h["new_state"] for h in cb_summary["history"]]
        assert CircuitState.OPEN.value in states_visited, "Circuit breaker was expected to trip to OPEN on stale element"
        assert CircuitState.HALF_OPEN.value in states_visited, "Circuit breaker was expected to enter HALF_OPEN trial state"
        assert cb_summary["current_state"] == CircuitState.CLOSED.value, "Circuit breaker should return to CLOSED after recovery"
        assert cb_summary["success_count"] == 1, "Expected exactly 1 successful action after recovery"

        # Verify size selection in UI
        preview_text = await page.locator("#preview-size-prod-101").text_content()
        assert "Size: M" in preview_text, f"Size preview was expected to show 'Size: M', got '{preview_text}'"

        # Capture evidence: Race condition exception caught & recovered (during Run 1)
        if run_id == 1:
            recovered_screenshot = EVIDENCE_DIR / "05_race_stale_exception_caught.png"
            await page.screenshot(path=str(recovered_screenshot), full_page=False)

        # ---------------------------------------------------------------------
        # 7. Post-Recovery Cart Addition & Transaction Verification
        # ---------------------------------------------------------------------
        print(f"[Run #{run_id}] Adding recovered item to cart...")
        add_btn = page.locator('[data-testid="add-to-cart-btn-prod-101"]')
        await add_btn.click()

        # Wait for cart drawer backdrop to open
        await page.wait_for_selector("#cart-drawer-backdrop.open", timeout=3000)

        # Verify badge count
        badge = page.locator('[data-testid="cart-badge"]')
        badge_count = await badge.text_content()
        assert badge_count.strip() == "1", f"Expected cart badge count 1, got {badge_count}"

        # Verify line-item details
        cart_item = page.locator('[data-testid="cart-item-cart-prod-101-M"]')
        assert await cart_item.is_visible(), "Cart item 'cart-prod-101-M' not visible in drawer"

        item_title = await cart_item.locator(".cart-item-title").text_content()
        assert "Classic Oversized Heavyweight Hoodie" in item_title

        item_size = await cart_item.locator(".item-size-tag").text_content()
        assert "M" in item_size

        item_qty = await cart_item.locator('[data-testid="qty-value-cart-prod-101-M"]').text_content()
        assert item_qty.strip() == "1"

        item_total = await cart_item.locator('[data-testid="cart-item-total-cart-prod-101-M"]').text_content()
        assert "2,499" in item_total

        # Verify cart subtotal
        subtotal = await page.locator('[data-testid="cart-subtotal-val"]').text_content()
        assert "2,499" in subtotal

        # Capture evidence: Verified Cart Drawer (during Run 1)
        if run_id == 1:
            cart_screenshot = EVIDENCE_DIR / "06_recovered_cart_verified.png"
            await page.screenshot(path=str(cart_screenshot), full_page=False)

        # Stop and save trace on Run 1
        if run_id == 1 and trace_path:
            await context.tracing.stop(path=str(trace_path))
            print(f"[Run #{run_id}] Playwright trace recorded: {trace_path}")

        # Record metrics for structured evidence report
        run_record = {
            "run_id": run_id,
            "selected_delay_ms": selected_delay_ms,
            "actual_delay_ms": route_metrics["actual_delay_ms"],
            "persistence_samples": persistence_result["samples_taken"],
            "poll_iterations": ready_result["iterations"],
            "poll_duration_ms": ready_result["poll_duration_ms"],
            "reaction_delta_ms": reaction_delta_ms,
            "circuit_breaker_states": states_visited,
            "cart_verified": True,
            "status": "PASSED",
        }
        RUN_METRICS_LOG.append(run_record)

        await browser.close()

    print(f"=== Q1 RUN #{run_id} COMPLETED SUCCESSFULLY ===")


@pytest.mark.asyncio
async def test_circuit_breaker_persistent_failure_safety():
    """
    Verifies that the Circuit Breaker stops safely and gracefully when an error
    is persistent / unrecoverable, preventing infinite loops or test suite hangs.
    """
    print("\n--- Testing Circuit Breaker Persistent Failure Safety ---")
    cb = CircuitBreaker(
        name="PersistentFailureBreaker",
        failure_threshold=2,
        recovery_timeout=0.05,
        max_retries=3,
        overall_timeout=2.0,
    )

    call_count = 0

    async def always_failing_action(target):
        nonlocal call_count
        call_count += 1
        raise PlaywrightError("Element is not attached to the DOM")

    async def mock_resolver():
        return "stale_object"

    with pytest.raises(CircuitBreakerOpenException) as exc_info:
        await cb.execute_with_recovery(
            action=always_failing_action,
            resolver=mock_resolver,
            initial_target="mock_target",
            action_name="Permanent Failure Simulation",
        )

    assert "permanently OPEN" in str(exc_info.value)
    summary = cb.get_summary()

    # Verify state transitions
    assert summary["current_state"] == CircuitState.OPEN.value
    assert summary["failure_count"] >= 2
    # Verify bounded retries prevented runaway loop
    assert call_count <= 4
    print(f"Persistent failure safely contained: {summary['current_state']} after {call_count} attempts.")


@pytest.fixture(scope="session", autouse=True)
def save_evidence_log_on_completion():
    """Saves structured execution metrics to JSON file after test suite concludes."""
    yield
    if RUN_METRICS_LOG:
        log_file = EVIDENCE_DIR / "q1_execution_log.json"
        with open(log_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "test_suite": "Q1 UI Race Conditions & Circuit Breaker Recovery",
                    "total_runs": len(RUN_METRICS_LOG),
                    "runs": RUN_METRICS_LOG,
                },
                f,
                indent=2,
            )
        print(f"\nSaved structured Q1 execution log to: {log_file}")
