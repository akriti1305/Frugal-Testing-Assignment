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
| **Verification Runner** | pytest / pytest-asyncio | `9.2.0` / `1.5.0` | Backend API validation and test coordination |
| **Browser Automation** | Playwright (Python) | `1.65.2` | Headless Chromium smoke testing and evidence capture |

---

## 3. Directory Structure

```text
Q1-UI-Automation/
├── app/
│   ├── main.py                     # FastAPI application & in-memory state engine
│   └── static/
│       ├── index.html              # Semantic HTML5 page with accessible containers
│       ├── styles.css              # Responsive styling, skeleton shimmers & drawer CSS
│       ├── js/
│       │   ├── state.js            # Central telemetry bus & reactive state store
│       │   ├── catalog.js          # Skeletons, dynamic rendering & structural drift simulation
│       │   ├── cart.js             # Defensive cart validation, drawer UI & error boundary
│       │   └── app.js              # Application bootstrapper, search & filter orchestrator
│       └── assets/                 # 8 lightweight, self-contained SVG product illustrations
│           ├── prod-101.svg ... prod-108.svg
├── tests/
│   └── test_sandbox_smoke.py       # Playwright browser & API sanity verification suite
├── evidence/
│   ├── 01_catalog_loaded.png       # Screenshot: Full product grid loaded
│   ├── 02_cart_drawer_active.png   # Screenshot: Active cart drawer with size & qty update
│   └── 03_drift_mode_active.png    # Screenshot: Controlled structural drift active mode
└── README.md                       # Q1 Architecture, API, and verification documentation
```

---

## 4. Backend API Endpoint Documentation

The local backend runs at `http://127.0.0.1:8000`:

| Method | Endpoint | Request Body | Response Status | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` | None | `200 OK` | Serves FrugalMart single-page marketplace UI |
| `GET` | `/api/health` | None | `200 OK` | Health check endpoint returning service status |
| `GET` | `/api/products` | None (Optional `?category=`) | `200 OK` | Returns product catalog list (8 items) |
| `GET` | `/api/products/{id}`| None | `200 OK` / `404` | Fetches single product metadata |
| `GET` | `/api/cart` | None | `200 OK` | Retrieves current session cart items and summary |
| `POST` | `/api/cart/items` | `{"product_id": str, "size": str, "quantity": int}` | `201 Created` / `400` / `422` | Adds an item with specified size to cart |
| `PUT` | `/api/cart/items/{item_id}/quantity` | `{"quantity": int}` | `200 OK` / `404` / `422` | Updates cart item quantity (bounds: 1–10) |
| `DELETE`| `/api/cart/items/{item_id}` | None | `200 OK` / `404` | Removes an item from the cart |
| `POST` | `/api/cart/reset` | None | `200 OK` | Resets the cart to empty (testing helper) |

---

## 5. Instructions to Start the Application on Windows

### Option A: Using the Activated Virtual Environment
```powershell
# From the project root (D:\Frugal Testing\Frugal-Testing-Assignment)
.\.venv\Scripts\Activate.ps1

# Run Uvicorn pointing to the Q1 app
python -m uvicorn Q1-UI-Automation.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Option B: Running the Automated Verification Suite
```powershell
.\.venv\Scripts\python.exe -m pytest Q1-UI-Automation\tests\test_sandbox_smoke.py -v -s
```
*(The test suite automatically launches the server on a daemon thread, executes API and Playwright tests, captures screenshots, and shuts down cleanly.)*

---

## 6. Engineering Architecture & Scenarios

### A. Loading Skeletons & `aria-busy` State Transitions
- When the page loads, `catalog.js` invokes `renderSkeletons(8)`.
- The product grid container `#product-catalog-container` has `aria-busy="true"` set explicitly.
- Eight placeholder skeleton cards display CSS-animated gradient shimmer waves (`.skeleton-shimmer`).
- While `aria-busy="true"`, user interactions with unfinished product elements are prevented.
- Once `/api/products` resolves:
  1. Diagnostic event `product:response_received` is recorded.
  2. Skeletons are removed.
  3. Real cards are mounted with interactive size buttons and Add-to-Cart buttons.
  4. Container attribute is set to `aria-busy="false"`.
  5. Diagnostic event `skeleton:removed` is dispatched.
- **Why this satisfies Q1:** In the future automation, instead of naive `time.sleep()`, the script will utilize a custom asynchronous poll explicitly waiting for `aria-busy` to transition from `"true"` to `"false"`.

### B. Controlled Structural Drift Simulation (The Flakiness Trap)
- **What is it?** In modern micro-frontend setups (or React/Vue hydration), components often mount once and then asynchronously re-render or re-hydrate a few milliseconds later when client-side stores initialize. If an automated script attempts to click a button during this 10–80 ms re-hydration window, the DOM node it located gets detached, throwing `StaleElementReferenceException` or `ElementClickInterceptedException`.
- **How FrugalMart simulates this:**
  - Can be activated via URL parameter: `http://127.0.0.1:8000/?drift=true` or by clicking the **DRIFT: ON/OFF** pill in the top navigation.
  - ~45 ms after the skeleton disappears and cards are rendered, `simulateStructuralDrift()` replaces the first product's DOM card with a fresh node.
  - Telemetry logs `drift:scheduled`, `drift:re-render_started`, and `drift:re-render_completed`.
  - Any rapid double-click executed within 100 ms of skeleton removal will encounter a detached node, accurately triggering the flakiness trap.
  - The elements retain semantic attributes (`data-testid="size-selector-first"`, `data-testid="size-btn-prod-101-M"`), allowing a circuit-breaker retry mechanism to gracefully recover and succeed on the refreshed reference.

### C. Defensive Frontend Response Validation & Error Boundary (Cart Mutator)
- **The Threat:** API responses can be corrupted in transit due to network proxies, schema mismatch, or malicious injection (e.g. quantity returning a float `2.5` or price strings that break totals).
- **Client-Side Defense:** `cart.js` executes strict schema and integrity validation on every received payload:
  1. `Number.isInteger(item.quantity)` checks that quantity is strictly an integer.
  2. Range check `quantity >= 1 && quantity <= 10`.
  3. Price integrity: checks that `item.total === item.price * item.quantity`.
  4. Overall ledger check: `payload.total === derivedSubtotal + shipping - discount`.
- **Error Boundary Fallback:**
  - If a corrupted payload (such as `2.5`) is received:
    - The corrupt data is **rejected**.
    - The displayed cart preserves `lastValidCartState` (optimistic rollback).
    - An accessible error banner mounts in `#cart-error-banner` (`role="alert"`, `aria-live="assertive"`).
    - Telemetry records `cart:payload-corruption-rejected`.
    - A **Reconcile Cart** button is presented to fetch the authoritative server state via clean `GET /api/cart`.

### D. Cart State Storage & Monetary Calculations
- The backend stores cart state in an in-memory dictionary `CART_STORE` keyed by compound identifier `cart-{product_id}-{size}`.
- All monetary values are maintained in integer units (INR Rupees) to prevent IEEE 754 floating-point inaccuracies.
- Orders >= ₹1,500 automatically qualify for free shipping; otherwise, flat ₹99 shipping is added.
- The cart can be reset at any time via `POST /api/cart/reset`.

---

## 7. Justification for Controlled Sandbox vs. Production Sites

The official technical assignment notes:
> *"Because live production environments can update unexpectedly or invoke aggressive anti-bot rate limits, you are completely permitted to execute this assignment against any live application or a controlled mock demo site of your choice, provided your workflow video explicitly justifies how the chosen target fulfills the required micro-frontend (MFE) complexity, network latency, and structural drift specifications."*

### Why FrugalMart was chosen over live production sites:
1. **Zero Bot Blockades:** Production e-commerce sites (AJIO, Myntra) employ Cloudflare/Akamai bot protection that triggers CAPTCHAs and HTTP 403s on rapid automated clicks, invalidating automated evaluation.
2. **Deterministic Flakiness Modeling:** On a live production site, structural drift and race conditions are random and non-reproducible. FrugalMart provides a controlled, measurable ~45 ms hydration window with explicit diagnostic telemetry.
3. **Safe Payload Mutation:** In Q1 task 4, the candidate must corrupt network responses (e.g., returning a fractional number `2.5`). Attempting payload mutation on third-party production applications violates their Terms of Service and can produce uncontrolled frontend crashes.
4. **Offline & Self-Contained:** FrugalMart operates entirely locally with no external CDN or image dependencies, guaranteeing deterministic execution across any evaluation machine.

---

## 8. Current Implementation Status & Next Steps

### Completed in this Phase:
- [x] Full FrugalMart application (FastAPI backend + HTML5/CSS3/Vanilla JS frontend).
- [x] 8 fashion products with local SVG illustrations, INR pricing, and S/M/L/XL size selection.
- [x] Dynamic skeleton loading layout with `aria-busy` state toggles.
- [x] Controlled structural drift mode (`?drift=true`) with diagnostic event logging.
- [x] Shopping cart API with integer quantity validation and monetary calculations.
- [x] Defensive frontend validation protecting against corrupted payloads.
- [x] Playwright smoke test suite passing 4/4 tests.
- [x] Captured evidence screenshots in `Q1-UI-Automation/evidence/`.

### Pending Q1 Automation Implementation (Next Phase):
- [ ] Implement Playwright programmatic route interception with randomized 3000ms–6000ms latency.
- [ ] Implement custom asynchronous state poller replacing static sleeps.
- [ ] Implement rapid double-click simulation (<100ms) with circuit-breaker retry handling `StaleElementReferenceException`.
- [ ] Implement Playwright network proxy cart payload corruption (injecting fractional `2.5` quantity) and assert error boundary fallback.
- [ ] Record final workflow video and generate final evaluation artifacts.
