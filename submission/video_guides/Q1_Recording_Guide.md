# Q1 Video Demonstration Recording Guide (Side-by-Side Recording Mode)

**Task:** Q1 — UI Race Conditions & Multi-Modal Visual Regressions  
**Target Duration:** ~2 minutes 30 seconds to 2 minutes 55 seconds  
**Exact Recording Command:**
```powershell
cd "D:\Frugal Testing\Frugal-Testing-Assignment"
.\.venv\Scripts\python.exe Q1-UI-Automation\run_q1_live_demo.py --recording-mode
```

---

## Pre-Recording Screen Setup (Zero Mid-Demo Window Switching)

1. Place **Antigravity IDE** on the **left half** of your screen (`x=0..540` area) with its integrated **PowerShell Terminal** open at the bottom, and keep the `Q1-UI-Automation/` Explorer folder expanded.
2. When you launch `--recording-mode`, **Chromium automatically opens on the right half** (`x=540..1280`, `672px` tall, `0.72` zoom) so both your Terminal logs and the live browser UI stay visible simultaneously without switching windows.
3. Have these files open in IDE tabs for the code walkthrough:
   - `Q1-UI-Automation/async_poller.py`
   - `Q1-UI-Automation/circuit_breaker.py`
   - `Q1-UI-Automation/app/static/js/catalog.js`
   - `Q1-UI-Automation/app/static/js/cart.js`
   - `Q1-UI-Automation/tests/test_q1_race_and_circuit_breaker.py`

---

## Verified 2–3 Minute Recording Script

### Scene 1 `[0:00 – 0:20]` — Introduction, Sandbox Justification & Launch
- **ACTION:** Start recording. With Antigravity + PowerShell on the left side, run:
  `.\.venv\Scripts\python.exe Q1-UI-Automation\run_q1_live_demo.py --recording-mode`
- **EXPECTED SCREEN:** Terminal prints `SCENARIO 1: NORMAL PRODUCT CATALOGUE (DRIFT: OFF)`. Chromium launches on the right half showing `http://127.0.0.1:8000/` with 8 fashion product cards, `DRIFT: OFF` header pill, Hoodie `prod-101` defaulted to `Size: M`, and Terminal pauses at `[CHECKPOINT: 1/7 Normal Catalogue]`.
- **SPEAK:** *"Hi! This is my Q1 solution for UI Race Conditions and Multi-Modal Visual Regressions. Instead of hitting a live e-commerce site with anti-bot blocking, I built FrugalMart, a controlled local FastAPI and Vanilla JS sandbox that accurately reproduces micro-frontend latency, aria-busy skeleton states, DOM structural drift, and cart payload validation. Here on the right is the normal 8-product catalogue with `DRIFT: OFF` and Size M selected by default."*
- **CONTINUE:** Press **ENTER** in the Terminal.

### Scene 2 `[0:20 – 0:45]` — Latency Injection, Skeletons, Structural Drift & Circuit Breaker Recovery
- **ACTION:** Keep your hands off the mouse/keyboard while Scenarios 2 & 3 execute automatically (zero manual pauses between skeleton removal and recovery). Watch the right browser and left terminal together.
- **EXPECTED SCREEN:** Browser navigates to `/?drift=true&driftDelay=100`, flips the pill to `DRIFT: ON (Q1 Mode)`, and shows 8 pulsing grey skeleton cards for a randomized 3000–6000 ms delay while Terminal logs `aria-busy='true'` persistence samples. Cards then mount, Terminal captures the Size `L` handle in `< 100 ms`, fires double-click, catches genuine `Element is not attached to the DOM` detachment, prints `CLOSED -> OPEN -> HALF_OPEN -> CLOSED`, and **visibly switches Hoodie `prod-101` on screen from `Size: M` to `Size: L`**, stopping at `[CHECKPOINT: 2/7]`.
- **SPEAK:** *"Playwright intercepted `/api/products` and injected a randomized 3 to 6 second delay while our non-blocking `AsyncDOMStatePoller` verified `aria-busy="true"` across the pulsing skeletons—zero `time.sleep` used. Once skeletons vanished, it grabbed Size L under 100 milliseconds and double-clicked, hitting genuine DOM detachment caused by `?drift=true`. Look at the terminal: our Circuit Breaker tripped `OPEN`, entered `HALF_OPEN`, resolved a fresh element reference, recovered cleanly, and visibly switched the card to Size L."*
- **CONTINUE:** Press **ENTER** in the Terminal.

### Scene 3 `[0:45 – 0:55]` — Valid Cart Addition (Size L)
- **ACTION:** Wait less than 1 second for the Cart Drawer to slide open.
- **EXPECTED SCREEN:** Right-side Cart Drawer opens showing `Classic Oversized Heavyweight Hoodie`, **`Size: L`**, `Qty: 1`, `Subtotal: ₹2,499`, `Estimated Total: ₹2,499`. Terminal pauses at `[CHECKPOINT: 3/7]`.
- **SPEAK:** *"Now our recovered Size L hoodie is added to the shopping bag at Quantity 1 and Subtotal ₹2,499."*
- **CONTINUE:** Press **ENTER** in the Terminal.

### Scene 4 `[0:55 – 1:10]` — Fractional Quantity Corruption (`2.5`) & Secure Error Boundary Fallback
- **ACTION:** Observe Cart Drawer and Terminal.
- **EXPECTED SCREEN:** Red `#cart-error-banner` (`Security / Integrity Boundary Alert`) visibly mounts at top of Cart Drawer citing `non-integer (2.5)`. Visible Qty stays **`1`** (`₹2,499`), while Terminal logs server divergence (`Authoritative Server Qty=2 vs Protected UI Qty=1`) and pauses at `[CHECKPOINT: 4/7]`.
- **SPEAK:** *"Incrementing the stepper triggers a Playwright route intercept that corrupts the `PUT /quantity` wire response to fractional `2.5`. Notice our `cart.js` validator catches it immediately, mounts the accessible `#cart-error-banner`, and preserves Qty 1—confirming a secure error boundary fallback rather than a silent client-side failure."*
- **CONTINUE:** Press **ENTER** in the Terminal.

### Scene 5 `[1:10 – 1:20]` — One-Click Cart Reconciliation
- **ACTION:** Observe Cart Drawer update cleanly.
- **EXPECTED SCREEN:** Red banner disappears, Qty visibly updates to **`2`**, and Subtotal & Total update to **`₹4,998`**. Terminal pauses at `[CHECKPOINT: 5/7]`.
- **SPEAK:** *"Clicking Reconcile Cart queries `/api/cart` from the trusted server, clears the alert, and synchronizes the UI cleanly to Quantity 2 and ₹4,998."*
- **CONTINUE:** Press **ENTER** in the Terminal.

### Scene 6 `[1:20 – 1:35]` — Mismatched Price (`99,999`) Corruption & Final Summary
- **ACTION:** Observe final corruption test, press **ENTER** once for summary, then review summary and press **ENTER** again to close Chromium.
- **EXPECTED SCREEN:** On `99,999` injection, red `#cart-error-banner` mounts citing `Line-item calculation mismatch` (`7497` vs `99999`); `99,999` is blocked and UI stays at `Qty=2`, `₹4,998` (`[CHECKPOINT: 6/7]`). Pressing Enter prints the 9-line `Q1 LIVE DEMONSTRATION SUMMARY` (`[CHECKPOINT: 7/7]`). Pressing Enter again closes Chromium cleanly.
- **SPEAK:** *"Even when integer quantity is valid, inflating the wire total to `99,999` fails our math integrity check and never renders in the UI. Here is our complete live summary—pressing Enter closes the browser cleanly."*
- **CONTINUE:** Press **ENTER** at `[CHECKPOINT: 6/7]`, pause 2 seconds on summary, then press **ENTER** at `[CHECKPOINT: 7/7]`.

### Scene 7 `[1:35 – 2:10]` — Full Source Directory, Scripts & Regression Suite
- **ACTION:** In Antigravity on screen, scroll through the `Q1-UI-Automation/` folder tree (`app/`, `tests/`, `evidence/`), click briefly into `async_poller.py`, `circuit_breaker.py`, `cart.js`, and `tests/test_q1_race_and_circuit_breaker.py`. Then run in Terminal:
  `.\.venv\Scripts\pytest.exe Q1-UI-Automation\tests -v`
  *(Note: If recording close to 3 minutes, you can either run pytest live or point to the full `12 passed` pytest terminal tab/scrollback—running it takes ~46s, so keep code clicks brief: ~25s code + ~45s pytest or show already-executed pytest output if short on time.)*
- **EXPECTED SCREEN:** Complete `Q1-UI-Automation` source structure, core Python/JS logic, and `12 passed` output across all 3 test files (`test_q1_cart_mutator.py`, `test_q1_race_and_circuit_breaker.py`, `test_sandbox_smoke.py`). Also expand `Q1-UI-Automation/evidence/` showing the 13 PNG screenshots, 2 JSON logs, and 2 `.zip` Playwright traces.
- **SPEAK:** *"Walking through our source tree, `async_poller.py` handles `aria-busy` polling, `circuit_breaker.py` manages fault recovery, `catalog.js` runs structural drift, and `cart.js` enforces payload validation. Running our full pytest suite passes all 12 automated tests, and `evidence/` captures all screenshots, JSON metrics, and Playwright traces."*
- **CONTINUE:** Wait for `12 passed` (or finish showing `evidence/`).

### Scene 8 `[2:10 – 2:40]` — GenAI Prompt & Iterative Debugging History + Conclusion
- **ACTION:** Open the Google Antigravity chat panel showing our real conversation prompts and run `git log --oneline -n 7` in Terminal.
- **EXPECTED SCREEN:** Actual Antigravity prompts and iterative git commits visible (`afa9c10` sandbox -> `f9a3b39` latency & circuit breaker -> `5a6556c` cart mutator -> `1a0d019` fashion photography -> `4b78c77` & latest side-by-side recording mode).
- **SPEAK:** *"Finally, here is my actual Google Antigravity GenAI prompt and debugging history—showing how I iteratively engineered the FrugalMart sandbox, switched headless tests to a side-by-side headed recording runner, caught the Size M vs. Size L visual selection gap, and verified zero regressions across all 12 tests. Thank you!"*
- **CONTINUE:** Stop recording cleanly.
