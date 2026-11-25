# Q1 Video Demonstration Recording Guide

**Task:** Q1 — UI Race Conditions & Multi-Modal Visual Regressions  
**Target Duration:** 2 to 3 minutes  
**Format:** Screen recording with voiceover (Loom, OBS, or Windows Snipping Tool / Game Bar)  
**Required Windows to Display:**
1. **Live Headed Browser Window:** Automatically launched by `run_q1_live_demo.py` displaying FrugalMart (`http://127.0.0.1:8000`) in real time.
2. **Terminal / Output Window:** Running `run_q1_live_demo.py` and the full `pytest` regression suite, showing latency metrics, `< 100ms` timing, and Circuit Breaker state transitions.
3. **IDE / Source Code:** Briefly highlighting `async_poller.py`, `circuit_breaker.py`, `catalog.js`, and `cart.js`.

---

## 1. Setup Instructions Before Recording

1. Open Antigravity / VS Code with the `Frugal-Testing-Assignment` workspace.
2. Open a PowerShell terminal at the repository root:
   - **Live Visual Demo Command (Recommended for Video Walkthrough):**
     ```powershell
     cd "D:\Frugal Testing\Frugal-Testing-Assignment"
     .\.venv\Scripts\python.exe Q1-UI-Automation\run_q1_live_demo.py
     ```
     *(Tip: Pass `--wait-for-enter` if you want the browser to stay open indefinitely on the final result until you press Enter, or `--step-pause 3.5` for extra narration time between scenarios.)*
   - **Full Automated Regression Suite Command (Headless Pytest Verification):**
     ```powershell
     cd "D:\Frugal Testing\Frugal-Testing-Assignment"
     .\.venv\Scripts\pytest.exe Q1-UI-Automation\tests -v
     ```
3. Arrange your screen so the terminal sits on one side (or bottom) and the headed Chromium window opens cleanly next to it.
4. Keep these source files open in IDE tabs for a quick architectural overview:
   - `Q1-UI-Automation/async_poller.py`
   - `Q1-UI-Automation/circuit_breaker.py`
   - `Q1-UI-Automation/app/static/js/catalog.js`
   - `Q1-UI-Automation/app/static/js/cart.js`
   - `Q1-UI-Automation/tests/test_q1_race_and_circuit_breaker.py`

---

## 2. Live Demonstration Sequence (Show & Speak Script)

Run `.\.venv\Scripts\python.exe Q1-UI-Automation\run_q1_live_demo.py` and narrate along as each scenario executes visibly in Chromium:

### [0:00 - 0:25] Intro & Scenario 1 — Normal Product Catalogue
- **What is visible on screen:** Headed Chromium opens `http://127.0.0.1:8000/`, displaying all 8 fashion product cards (`DRIFT: OFF`).
- **What to say:**
  > *"Hi! This is our Q1 demonstration for FrugalMart, our controlled fashion marketplace sandbox. Here you see the normal catalogue with 8 products and `DRIFT: OFF`. Note that our `pytest` suite runs headless (`headless=True`), so I am running `run_q1_live_demo.py` to demonstrate every fault-injection and recovery flow live in a visible Chromium window."*

### [0:25 - 0:50] Scenario 2 — 3000–6000 ms Latency Injection & Visible Skeleton Loading
- **What is visible on screen:** Navigation to `/?drift=true&driftDelay=100`, header pill flips to `DRIFT: ON (Q1 Mode)`, and 8 shimmer skeleton cards pulse while `AsyncDOMStatePoller` samples `aria-busy="true"`.
- **What to say:**
  > *"Now Playwright intercepts `/api/products` and injects a randomized 3 to 6 second delay. Notice the visible animated skeleton cards—our custom `AsyncDOMStatePoller` continuously polls `aria-busy="true"` without using `time.sleep` or static waits."*

### [0:50 - 1:25] Scenario 3 — Structural DOM Drift, `< 100ms` Double-Click & Circuit Breaker Recovery
- **What is visible on screen:** Skeletons vanish, `prod-101` mounts and is silently re-rendered at 100 ms (`oldCard.replaceWith(freshCard)`), terminal logs genuine `Element is not attached to the DOM` failure and Circuit Breaker transitions (`CLOSED -> OPEN -> HALF_OPEN -> CLOSED`), and UI recovers to `Size: M`.
- **What to say:**
  > *"The moment skeletons disappear, our poller acquires the size button handle within a few milliseconds—strictly under 100 ms—and fires a rapid double-click with zero `slow_mo`. Because `?drift=true` replaced the DOM card at 100 ms, Playwright throws a genuine `Element is not attached to the DOM` error. Look at the terminal: our `CircuitBreaker` trips from `CLOSED` to `OPEN`, transitions to `HALF_OPEN`, resolves a fresh handle, retries cleanly, and recovers `Size: M`."*

### [1:25 - 1:50] Scenarios 4 & 5 — Cart Addition & Fractional Quantity (`2.5`) Corruption
- **What is visible on screen:** Cart drawer opens with `Qty: 1` (`₹2,499`). Incrementing triggers wire-level interception corrupting quantity to `2.5`. Red `#cart-error-banner` alert visibly mounts while Cart Qty stays `1`.
- **What to say:**
  > *"After adding the hoodie (`Qty: 1`, `₹2,499`), we click increment and intercept the `PUT /quantity` response, mutating `quantity` from `2` to a corrupt fractional `2.5`. Immediately, `cart.js` rejects the non-integer payload, mounts the accessible `#cart-error-banner`, and preserves the last valid UI state at `Qty: 1` while the server holds `2`."*

### [1:50 - 2:15] Scenario 6 — One-Click Cart Reconciliation
- **What is visible on screen:** Script clicks `Reconcile Cart`, red error banner disappears, and cart updates cleanly to `Qty: 2` (`₹4,998`).
- **What to say:**
  > *"Clicking `Reconcile Cart` queries authoritative server truth from `/api/cart`, dismisses the error banner, and synchronizes the UI cleanly to `Qty: 2` and `₹4,998`."*

### [2:15 - 2:45] Scenario 7 — Mismatched Price (`99,999`) Corruption & Full Regression Check
- **What is visible on screen:** Next increment corrupts line total and subtotal to `99999`; `#cart-error-banner` rejects `"Line-item calculation mismatch"`, `99,999` never enters the DOM, and Qty remains `2`.
- **What to say:**
  > *"Finally, we inject a malicious pricing mismatch of `99,999` while keeping integer quantity valid. The client-side math validator catches the mismatch, shows the alert banner, and prevents `99,999` from ever rendering."*
  > *(Optionally run `pytest Q1-UI-Automation\tests -v` in terminal or summarize)*
  > *"All 12 automated tests in `Q1-UI-Automation/tests` pass, and every trace and screenshot is saved in `Q1-UI-Automation/evidence/`. Thank you!"*
