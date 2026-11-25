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
| **Network Interception** | Playwright Route Proxy | `1.65.2` | Wire-level latency injection & response payload corruption |
| **Verification Runner** | pytest / pytest-asyncio | `9.2.0` / `1.5.0` | Asynchronous test execution & assertion runner |
| **Browser Automation** | Playwright (Python) | `1.65.2` | Headless Chromium automation, network route interception & tracing |

---

## 3. Directory Structure

```text
Q1-UI-Automation/
├── app/
│   ├── main.py                             # FastAPI application & in-memory state engine
│   └── static/
│       ├── index.html                      # Semantic HTML5 page with accessible error boundaries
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
│   ├── test_q1_race_and_circuit_breaker.py # Multi-run race condition & circuit breaker suite (4 passed)
│   └── test_q1_cart_mutator.py             # Cart mutation, fault injection & E2E master suite (4 passed)
├── evidence/
│   ├── 01_catalog_loaded.png               # Initial catalog rendered
│   ├── 02_cart_drawer_active.png           # Cart drawer active with item
│   ├── 03_drift_mode_active.png            # Structural drift UI status badge
│   ├── 04_latency_skeleton_loading.png     # Screenshot: Skeleton state during injected delay
│   ├── 05_race_stale_exception_caught.png  # Screenshot: Post-recovery size selection active
│   ├── 06_recovered_cart_verified.png      # Screenshot: Final cart drawer verified post-recovery
│   ├── 07_valid_cart_initial.png           # Initial valid cart state before quantity mutation
│   ├── 08_fractional_qty_error_boundary.png# Defensive error boundary alert for fractional quantity
│   ├── 09_cart_reconciled_after_corruption.png # Cart reconciled with authoritative server state
│   ├── 10_mismatched_price_error_boundary.png  # Defensive error boundary alert for price mismatch
│   ├── 11_control_valid_update_success.png # Control test: Clean quantity update without corruption
│   ├── 12_complete_q1_e2e_final.png        # Master sequential E2E test final verified state
│   ├── q1_execution_log.json               # Multi-run race condition & circuit breaker metrics
│   ├── q1_cart_mutation_log.json           # Cart mutation & fault injection execution metrics
│   ├── trace_q1_race_recovery.zip          # Playwright trace: Race condition & circuit breaker
│   └── trace_q1_cart_mutator.zip           # Playwright trace: Cart mutation & sequential E2E workflow
└── README.md                               # Q1 Architecture, API, and verification documentation
```

---

## 4. Engineering Architecture & Scenarios

### A. Network Latency Injection (`**/api/products*`)
- In Playwright, `page.route("**/api/products*", ...)` intercepts the genuine catalog API call.
- A randomized network delay between **3,000 ms and 6,000 ms** is injected per test run.
- An asynchronous timer (`await asyncio.sleep(delay)`) is specifically utilized inside the route handler to simulate realistic network lag.
- Both the selected delay and actual measured delay are recorded.

### B. Custom Asynchronous DOM State Polling (`async_poller.py`)
- **Strict Anti-AI Constraint:** Zero `time.sleep()`, zero `page.wait_for_timeout()`, and zero naive visibility waits.
- `AsyncDOMStatePoller` conducts two-stage non-blocking verification:
  1. **Persistence Phase:** Asserts `aria-busy="true"`, 8 `.skeleton-card` elements mounted, and 0 real cards across multiple samples during active network latency.
  2. **Transition Phase:** Evaluates the transition to `aria-busy="false"`, 0 skeletons, and >= 8 real product cards directly inside the browser V8 frame.
  3. **High-Accuracy Reaction Window:** Captures the exact browser epoch of skeleton removal and the initial size selector `ElementHandle` within **< 100 ms** (measured at 21.0 ms – 49.4 ms).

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

## 5. Cart Mutator State & Corrupted API Response Testing

### A. Concept & Purpose
In high-scale e-commerce applications, malicious actors, malfunctioning API gateways, or edge caches can alter network responses. A naive frontend silently accepts mutated data, rendering invalid quantities (e.g. `2.5`) or arbitrary subtotals (e.g. `₹99,999`), leading to checkout crashes, incorrect debiting, and severe visual regressions.

FrugalMart implements an **active defensive barrier** (`validateCartPayload` in `cart.js`), backed by an accessible Error Boundary (`#cart-error-banner`).

### B. Fault Injection Mechanism (Playwright Proxy Layer)
The test suite (`test_q1_cart_mutator.py`) programmatically intercepts genuine backend responses on `PUT /api/cart/items/{item_id}/quantity` via Playwright network routing (`page.route`).

The genuine backend processes the valid user intent (e.g., increment from 1 to 2) and produces a valid server response. The Playwright network proxy intercepts this response on the wire, parses the JSON payload, mutates the state, and fulfills the route with corrupted data:

```python
# Location: Q1-UI-Automation/tests/test_q1_cart_mutator.py
async def intercept_qty_fractional(route):
    # Fetch authoritative response from the real FastAPI backend
    response = await route.fetch()
    orig_body = await response.json()

    # Inject fault: Corrupt integer quantity to fractional 2.5
    corrupted_body = copy.deepcopy(orig_body)
    corrupted_body["items"][0]["quantity"] = 2.5

    await route.fulfill(
        status=response.status,
        headers=response.headers,
        body=json.dumps(corrupted_body),
    )

await page.route("**/api/cart/items/*/quantity", intercept_qty_fractional)
```

### C. Injected Payloads Comparison

#### Scenario 1: Fractional Quantity Corruption (`quantity: 2.5`)
| Field | Authoritative Backend Response | Corrupted Wire Payload (Injected) |
| :--- | :--- | :--- |
| `items[0].quantity` | `2` (valid integer) | `2.5` (illegal fractional float) |
| `items[0].total` | `4998` | `4998` |
| `subtotal` | `4998` | `4998` |
| `total` | `4998` | `4998` |

#### Scenario 2: Mismatched Pricing Corruption (`subtotal: 99999`)
| Field | Authoritative Backend Response | Corrupted Wire Payload (Injected) |
| :--- | :--- | :--- |
| `items[0].quantity` | `2` (valid integer) | `2` |
| `items[0].total` | `4998` | `99999` (violates `price * quantity`) |
| `subtotal` | `4998` | `99999` (violates item sum) |
| `total` | `4998` | `99999` |

### D. Frontend Reaction: Defensive Fallback vs. Silent Acceptance

```mermaid
flowchart TD
    A["User clicks '+' Stepper"] --> B["Client sends PUT /api/cart/items/.../quantity"]
    B --> C["FastAPI Server updates state (qty=2, total=4998)"]
    C --> D["Playwright Proxy intercepts & corrupts wire response (qty=2.5)"]
    D --> E["cart.js receives response"]
    E --> F{"validateCartPayload(data)"}
    F -- "Corrupted (!Number.isInteger or Math mismatch)" --> G["INTEGRITY ALERT RAISED"]
    G --> H["Mount #cart-error-banner (role='alert', aria-live='assertive')"]
    G --> I["Log 'cart:payload-corruption-rejected' to Diagnostics Telemetry"]
    G --> J["State Rollback: Retain lastValidCartState (qty=1, ₹2,499)"]
    J --> K["UI never renders 2.5 or ₹99,999!"]
    H --> L["User clicks 'Reconcile Cart'"]
    L --> M["Clean GET /api/cart fetches authoritative server truth"]
    M --> N["Cart UI safely updates to qty=2, subtotal=₹4,998"]
    N --> O["#cart-error-banner removed"]
```

1. **Defensive Validation Check:**
   `validateCartPayload` inspects the incoming JSON payload before updating UI state:
   - `!Number.isInteger(item.quantity)` immediately detects `2.5`.
   - `item.total !== item.price * item.quantity` detects price tampering.
   - `payload.subtotal !== derivedSubtotal` detects summary mismatches.
2. **Accessible Error Boundary Mounted:**
   An accessible alert banner mounts with `role="alert"` and `aria-live="assertive"`, announcing:
   `"Security / Integrity Boundary Alert: Corrupted cart data detected from network. Rollback engaged to protect transaction integrity."`
3. **State Preservation (Anti-Corruption Barrier):**
   The frontend rejects the corrupted payload and retains `lastValidCartState` (`quantity: 1`, `subtotal: ₹2,499`). The invalid `2.5` or `₹99,999` is **never rendered in the DOM**.
4. **Authoritative Server Divergence Documented:**
   A direct HTTP request (`requests.get("/api/cart")`) reveals that the server processed the client's intent and holds `quantity: 2`. The frontend safely diverged from the wire corruption, protecting the user.
5. **State Reconciliation:**
   The user clicks **"Reconcile Cart"** (`[data-testid="reconcile-cart-btn"]`). The frontend issues a clean `GET /api/cart` to the backend, validates the clean response, synchronizes the UI to `quantity: 2` and `₹4,998`, and closes the error banner.

---

## 6. Complete Verification & Empirical Metrics

### A. Multi-Run Race Condition Suite (`test_q1_race_and_circuit_breaker.py`)
Executed across **3 independent runs** using fresh browser contexts:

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

*Full log stored at:* `Q1-UI-Automation/evidence/q1_execution_log.json`.

### B. Cart Mutator & Fault Injection Suite (`test_q1_cart_mutator.py`)

| Test Scenario | Injected Fault | Frontend Reaction | State Preservation | Reconciliation | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Fractional Quantity** | `quantity: 2.5` | Error boundary mounted (`role="alert"`) | Retained `qty=1`, `₹2,499` | Clean sync to `qty=2`, `₹4,998` | **PASSED** |
| **Mismatched Price** | `total: 99999` | Error boundary mounted (`role="alert"`) | Retained `₹2,499` (99999 blocked) | State preserved | **PASSED** |
| **Normal Control** | None (`1 -> 2`) | Clean update, no error banner | Direct update to `qty=2`, `₹4,998` | N/A | **PASSED** |
| **Complete Sequential E2E** | Latency + Drift + Breaker + `2.5` Fault | Full pipeline executed | Retained `qty=1` -> Reconciled `qty=2` | Full trace captured | **PASSED** |

*Full log stored at:* `Q1-UI-Automation/evidence/q1_cart_mutation_log.json`.

---

## 7. Evidence Inventory

All evidence is preserved in both `Q1-UI-Automation/evidence/` and the root `evidence/q1/` directory:

1. **`01_catalog_loaded.png`** — Initial product catalog with 8 products rendered.
2. **`02_cart_drawer_active.png`** — Sliding cart drawer displaying selected product and subtotal.
3. **`03_drift_mode_active.png`** — UI status indicator confirming structural drift mode enabled.
4. **`04_latency_skeleton_loading.png`** — 8 animated shimmer skeleton cards persisting during 3–6s latency.
5. **`05_race_stale_exception_caught.png`** — Post-recovery size selector ('M') successfully chosen.
6. **`06_recovered_cart_verified.png`** — Verified cart ledger after circuit breaker recovery.
7. **`07_valid_cart_initial.png`** — Initial valid cart state (Item: `prod-101`, Size: `M`, Qty: `1`, ₹2,499).
8. **`08_fractional_qty_error_boundary.png`** — Accessible Error Boundary active after rejecting `quantity: 2.5`.
9. **`09_cart_reconciled_after_corruption.png`** — Cart successfully reconciled with server truth (`qty: 2`, `₹4,998`).
10. **`10_mismatched_price_error_boundary.png`** — Accessible Error Boundary active after rejecting price mismatch `99999`.
11. **`11_control_valid_update_success.png`** — Control test verifying clean quantity increment without corruption.
12. **`12_complete_q1_e2e_final.png`** — Final verified state of master sequential E2E pipeline.
13. **`q1_execution_log.json`** — Machine-readable execution metrics for multi-run race condition tests.
14. **`q1_cart_mutation_log.json`** — Machine-readable mutation records (original vs corrupted payloads, divergence).
15. **`trace_q1_race_recovery.zip`** — Complete Playwright trace for race condition and circuit breaker recovery.
16. **`trace_q1_cart_mutator.zip`** — Complete Playwright trace for cart mutator fault injection and master E2E workflow.

---

## 8. How to Reproduce & Run Tests

```powershell
# 1. Launch the local FrugalMart sandbox from repository root:
cd "D:\Frugal Testing\Frugal-Testing-Assignment"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir Q1-UI-Automation --host 127.0.0.1 --port 8000

# 2. Launch the visible headed live demonstration in interactive recording mode (side-by-side layout, ENTER checkpoints):
.\.venv\Scripts\python.exe Q1-UI-Automation\run_q1_live_demo.py --recording-mode

# 3. Run the entire Q1 test suite (all 12 automated tests, headless):
.\.venv\Scripts\pytest.exe Q1-UI-Automation/tests -v -s

# 2. Run the Cart Mutator and Fault Injection suite:
pytest Q1-UI-Automation/tests/test_q1_cart_mutator.py -v -s

# 3. Run the Multi-Run Race Condition & Circuit Breaker suite:
pytest Q1-UI-Automation/tests/test_q1_race_and_circuit_breaker.py -v -s

# 4. Run the Preliminary Sandbox Smoke suite:
pytest Q1-UI-Automation/tests/test_sandbox_smoke.py -v -s

# 5. Inspect the Playwright Traces:
playwright show-trace Q1-UI-Automation/evidence/trace_q1_cart_mutator.zip
playwright show-trace Q1-UI-Automation/evidence/trace_q1_race_recovery.zip
```

---

## 9. Implementation Status

- [x] **FrugalMart E-Commerce Sandbox:** Built with FastAPI, HTML5, CSS3, Vanilla JS, and 8 SVG assets.
- [x] **Network Latency Injection:** Programmatic route interception with randomized 3000ms–6000ms delay.
- [x] **Custom Asynchronous DOM State Polling:** Verified `aria-busy="true"` persistence and clean transition.
- [x] **Timing Precision:** Double-click reaction timing strictly within < 100ms (measured ~21–49ms).
- [x] **Stale Element Exception Reproduction:** Captured genuine Playwright DOM detachment failure.
- [x] **Explicit Circuit Breaker:** Implemented `CLOSED` ↔ `OPEN` ↔ `HALF_OPEN` state transitions with bounded retries and fresh element resolution.
- [x] **Cart Mutator & Fault Injection:** Playwright proxy interception of `PUT /api/cart/items/{item_id}/quantity`.
- [x] **Fractional Quantity Corruption:** Injected `quantity: 2.5`, verified rejection, error boundary mount, and state preservation.
- [x] **Mismatched Price Corruption:** Injected `total: 99999`, verified rejection and prevention of price leak into UI.
- [x] **Control Verification:** Clean quantity update from 1 to 2 verified without error.
- [x] **Authoritative State Reconciliation:** Verified one-click reconciliation with backend truth via `GET /api/cart`.
- [x] **Sequential Q1 Master E2E Workflow:** Full pipeline executed end-to-end.
- [x] **Complete Test Suite Pass:** 12 out of 12 tests passing cleanly in ~64s.
- [x] **Evidence & Tracing:** 12 screenshots, 2 JSON logs, and 2 Playwright trace archives saved.
