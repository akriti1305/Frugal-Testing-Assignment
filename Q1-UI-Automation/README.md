# Q1: UI Race Conditions & Multi-Modal Visual Regressions — FrugalMart Sandbox

## 1. Project Objective

The objective of **Q1** is to evaluate an engineer's capability to automate against a volatile **Micro-Frontend (MFE)**-like architecture suffering from asynchronous layout shifts, state-synchronization lag, and DOM flakiness.

To provide a 100% reproducible, high-integrity testbed without hitting unpredictable production anti-bot rate limits (such as Cloudflare/Akamai on live e-commerce sites like AJIO or Myntra), we engineered **FrugalMart** — an authentic, high-performance local fashion e-commerce marketplace sandbox.

---

## 2. Technical Stack

| Layer | Technology | Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Backend API** | FastAPI | `0.165.0` | Asynchronous REST backend serving product catalog & cart state |
| **ASGI Server** | Uvicorn | `0.54.0` | High-concurrency local web server (`127.0.0.1:8000`) |
| **Structure & Styling** | HTML5 / CSS3 | Modern CSS | Semantic markup, responsive layout, CSS shimmer skeleton animations |
| **Client Scripting** | Vanilla ECMAScript | ES2022 | Modular component simulation (`state.js`, `catalog.js`, `cart.js`, `app.js`) |
| **Resilience Pattern** | Circuit Breaker | Custom ES/Py | Explicit state machine (`CLOSED` ↔ `OPEN` ↔ `HALF_OPEN`) with fresh element resolution |
| **State Polling** | AsyncDOMStatePoller | Custom Python | Zero static sleep, V8 predicate-based accessibility state polling |
| **Verification Runner** | pytest / pytest-asyncio | `9.2.0` / `1.5.0` | Asynchronous test execution & assertion runner |
| **Browser Automation** | Playwright (Python) | `1.65.2` | Headless Chromium automation, network route interception & tracing |

---

## 3. Directory Structure

```text
Q1-UI-Automation/
├── app/
│   ├── main.py                             # FastAPI application & in-memory state engine
│   └── static/
│       ├── index.html                      # Semantic HTML5 page with accessible containers
│       ├── styles.css                      # Responsive styling, skeleton shimmers & drawer CSS
│       ├── js/
│       │   ├── state.js                    # Central telemetry bus & reactive state store
│       │   ├── catalog.js                  # Skeletons, dynamic rendering & structural drift simulation
│       │   ├── cart.js                     # Defensive cart validation, drawer UI & error boundary
│       │   └── app.js                      # Application bootstrapper, search & filter orchestrator
│       └── assets/                         # 8 lightweight, self-contained SVG product illustrations
│           ├── prod-101.svg ... prod-108.svg
├── circuit_breaker.py                      # Explicit Circuit Breaker (CLOSED, OPEN, HALF_OPEN)
├── async_poller.py                         # Custom Asynchronous DOM State Poller
├── tests/
│   ├── conftest.py                         # Shared pytest session fixtures & server lifecycle
│   ├── test_sandbox_smoke.py               # Preliminary API & UI smoke sanity tests (4 passed)
│   └── test_q1_race_and_circuit_breaker.py # Multi-run race condition & circuit breaker suite (4 passed)
├── evidence/
│   ├── 01_catalog_loaded.png               # Initial catalog rendered
│   ├── 02_cart_drawer_active.png           # Cart drawer active with item
│   ├── 03_drift_mode_active.png            # Structural drift UI status badge
│   ├── 04_latency_skeleton_loading.png     # Screenshot: Skeleton state during injected delay
│   ├── 05_race_stale_exception_caught.png  # Screenshot: Post-recovery size selection active
│   ├── 06_recovered_cart_verified.png      # Screenshot: Final cart drawer verified post-recovery
│   ├── q1_execution_log.json               # Structured multi-run execution metrics log
│   └── trace_q1_race_recovery.zip          # Playwright recording trace archive
└── README.md                               # Q1 Architecture, API, and verification documentation
```

---

## 4. Engineering Architecture & Scenarios

### A. Network Latency Injection (`**/api/products*`)
- In Playwright, `page.route("**/api/products*", ...)` intercepts the genuine catalog API call.
- A randomized network delay between **3,000 ms and 6,000 ms** is generated per test run.
- An asynchronous timer (`await asyncio.sleep(delay)`) is specifically utilized inside the route handler to simulate high-concurrency network lag.
- Both the selected delay and actual measured delay are recorded.

### B. Custom Asynchronous DOM State Polling (`async_poller.py`)
- **Strict Anti-AI Constraint:** Zero `time.sleep()`, zero `page.wait_for_timeout()`, and zero naive visibility waits.
- `AsyncDOMStatePoller` conducts two-stage non-blocking verification:
  1. **Persistence Phase:** Asserts `aria-busy="true"`, 8 `.skeleton-card` elements mounted, and 0 real cards across multiple samples during the active network latency.
  2. **Transition Phase:** Evaluates the transition to `aria-busy="false"`, 0 skeletons, and >= 8 real product cards directly inside the browser V8 frame.
  3. **High-Accuracy Reaction Window:** Captures the exact browser epoch of skeleton removal and the initial size selector `ElementHandle` within **< 100 ms** (measured at 21.0 ms – 40.4 ms).

### C. The Flakiness Trap & Stale Element Interception
- The application runs with `?drift=true&driftDelay=100`.
- The test immediately acquires the size button `ElementHandle` within `< 100 ms` of skeleton disappearance.
- At ~100 ms, the simulated structural drift replaces the first product card (`oldCard.replaceWith(freshCard)`), rendering the held element handle stale and detached.
- The double-click simulation (`await btn_handle.dblclick(timeout=1000)`) attempts interaction on the old handle without bypassing browser actionability checks.
- Playwright's actionability checks detect the detached node and raise:
  ```text
  playwright._impl._errors.Error: ElementHandle.dblclick: Element is not attached to the DOM
  Call log:
    - attempting dblclick action
      - waiting for element to be visible, enabled and stable
  ```
  *(The exact Playwright equivalent of Selenium's `StaleElementReferenceException`)*.

### D. Explicit Circuit Breaker State Machine (`circuit_breaker.py`)
To prevent cascading test suite crashes and provide self-healing test automation:
- **CLOSED State:** The initial state. Directs interactions to the target element.
- **OPEN State:** When `failure_count >= failure_threshold` (1 transient error), the circuit immediately trips to `OPEN`, logging the failure and transition reason.
- **HALF_OPEN Trial State:** After `recovery_timeout` (0.15s), the circuit enters trial recovery mode. It executes **Fresh Element Resolution** (`page.wait_for_selector`), fetching a fresh DOM reference from the updated document tree.
- **Recovery to CLOSED:** If the trial action on the fresh reference succeeds, the circuit transitions back to `CLOSED`, resets failure counters, and allows subsequent steps to proceed seamlessly.
- **Permanent Failure Containment:** If retries exceed `max_retries` (3) or the overall deadline (6.0s), the circuit breaker raises `CircuitBreakerOpenException` safely without hanging.

---

## 5. Multi-Run Verification & Empirical Metrics

The race condition workflow was executed across **3 independent runs** using fresh browser contexts:

| Metric | Independent Run #1 | Independent Run #2 | Independent Run #3 |
| :--- | :--- | :--- | :--- |
| **Selected Delay** | `4,806 ms` | `3,269 ms` | `4,378 ms` |
| **Actual Measured Delay** | `4,812 ms` | `3,271 ms` | `4,393 ms` |
| **Persistence Samples** | 18 samples (`aria-busy="true"`) | 24 samples (`aria-busy="true"`) | 21 samples (`aria-busy="true"`) |
| **Reaction Delta** | **40.40 ms** (`< 100 ms`: True) | **21.00 ms** (`< 100 ms`: True) | **28.60 ms** (`< 100 ms`: True) |
| **Initial Exception** | `Element is not attached to the DOM` | `Element is not attached to the DOM` | `Element is not attached to the DOM` |
| **Circuit Breaker States**| `CLOSED` → `OPEN` → `HALF_OPEN` → `CLOSED` | `CLOSED` → `OPEN` → `HALF_OPEN` → `CLOSED` | `CLOSED` → `OPEN` → `HALF_OPEN` → `CLOSED` |
| **Recovery Status** | **PASSED** (Size 'M' selected) | **PASSED** (Size 'M' selected) | **PASSED** (Size 'M' selected) |
| **Cart Verified** | Item: `prod-101`, Qty: 1, ₹2,499 | Item: `prod-101`, Qty: 1, ₹2,499 | Item: `prod-101`, Qty: 1, ₹2,499 |

*Full machine-readable log stored at:* `Q1-UI-Automation/evidence/q1_execution_log.json`.

---

## 6. How to Reproduce & Run Tests

```powershell
# From workspace root with activated .venv:
.\.venv\Scripts\Activate.ps1

# 1. Run the Multi-Run Race Condition & Circuit Breaker Suite:
pytest Q1-UI-Automation/tests/test_q1_race_and_circuit_breaker.py -v -s

# 2. Run the Preliminary Sandbox Smoke Suite (Regression):
pytest Q1-UI-Automation/tests/test_sandbox_smoke.py -v -s

# 3. Run all 8 Q1 tests concurrently:
pytest Q1-UI-Automation/tests -v -s

# 4. Inspect the Playwright Trace:
playwright show-trace Q1-UI-Automation/evidence/trace_q1_race_recovery.zip
```

---

## 7. Current Implementation Status & Next Steps

### Completed in this Phase:
- [x] Full FrugalMart marketplace application and FastAPI backend.
- [x] Programmatic route interception with randomized 3000ms–6000ms delay.
- [x] Custom non-blocking async state poller verifying `aria-busy` and skeleton transitions.
- [x] Verified double-click reaction timing strictly within < 100ms.
- [x] Genuine `ElementHandle.dblclick: Element is not attached to the DOM` exception reproduction.
- [x] Explicit Circuit Breaker (`CLOSED` → `OPEN` → `HALF_OPEN` → `CLOSED`) with fresh element resolution.
- [x] Post-recovery shopping cart addition and transaction ledger verification.
- [x] Separate test verifying safe containment on persistent failure.
- [x] 3 independent multi-run passes + 4 regression smoke tests passed (8/8 total).
- [x] Generated evidence screenshots and full Playwright trace archive.

### Pending Q1 Automation Implementation (Next Prompt):
- [ ] Cart Mutator State: Programmatic network proxy injection of corrupted payload (fractional quantity `2.5` / mismatched price string).
- [ ] Automated verification of client error boundary mount, diagnostic telemetry, and reconciliation.
- [ ] Final video walkthrough recording & submission preparation.
