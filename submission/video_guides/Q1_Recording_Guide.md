# Q1 Video Demonstration Recording Guide

**Task:** Q1 — UI Race Conditions & Multi-Modal Visual Regressions  
**Target Duration:** 2 to 3 minutes  
**Format:** Screen recording with voiceover (Loom, OBS, or QuickTime)  
**Required Windows to Display:**
1. **Terminal / Output Window:** Running the automated pytest suite and observing live server logs.
2. **IDE / Source Code:** Highlighting key functions in `circuit_breaker.py`, `async_poller.py`, and `test_q1_race_conditions.py`.
3. **Browser / Web App:** Displaying FrugalMart UI at `http://127.0.0.1:8000/` showing skeleton loading and cart error boundary.

---

## 1. Setup Instructions Before Recording

1. Open VS Code / Antigravity with `Frugal-Testing-Assignment` workspace.
2. Open two split terminal panes:
   - **Terminal 1 (Backend Sandbox Server):**
     ```powershell
     cd "D:\Frugal Testing\Frugal-Testing-Assignment"
     .\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir Q1-UI-Automation --host 127.0.0.1 --port 8000
     ```
   - **Terminal 2 (Test Execution):**
     ```bash
     .venv\Scripts\activate
     pytest Q1-UI-Automation/tests -v
     ```
3. Open files in editor tabs:
   - `Q1-UI-Automation/app/static/js/cart.js`
   - `Q1-UI-Automation/circuit_breaker.py`
   - `Q1-UI-Automation/async_poller.py`
   - `Q1-UI-Automation/tests/test_q1_race_conditions.py`

---

## 2. Minute-by-Minute Speaking Script

### [0:00 - 0:45] Introduction & The Latency Fragility Challenge
> *"Hello! In this video, I will demonstrate our technical solution for Question 1: UI Race Conditions and Multi-Modal Visual Regressions in our local e-commerce sandbox, FrugalMart.*
> 
> *The challenge here is that under real-world network conditions, asynchronous API responses experience unpredictable latency (3000 to 6000 milliseconds). If an application lacks robust state management, rapid user interactions—such as selecting product sizes within 100 milliseconds of skeleton loading disappearance—cause microsecond race conditions and unhandled DOM detachment exceptions.*
> 
> *Here in `app/main.py`, we created a full-featured fashion e-commerce sandbox with skeleton loading animations, responsive grids, and an accessible shopping cart."*

### [0:45 - 1:30] Source Code Architecture & Key Innovations
> *(Switch screen to IDE tabs)*  
> *"To solve this, we engineered three core architectural mechanisms:*
> 
> *First, in `async_poller.py`, we built a 6-stage asynchronous DOM state poller that non-blockingly asserts `aria-busy="true"`, skeleton mounting, persistence during network delay, skeleton unmounting, product card population, and `aria-busy="false"`, completely eliminating brittle static sleeps.*
> 
> *Second, in `test_q1_race_conditions.py`, we enabled structural DOM drift using `?drift=true` and executed rapid double-clicks within 100 milliseconds. We successfully caught Playwright's genuine DOM detachment exception and proved that our poller recovers seamlessly.*
> 
> *Third, in `circuit_breaker.py` and `cart.js`, we implemented a stateful 3-state Circuit Breaker (`CLOSED`, `OPEN`, `HALF_OPEN`). When corrupted API payloads (such as floating-point quantities or price mismatches) or repeated 500 errors hit the frontend, the circuit trips to `OPEN`, immediately shielding the server and rendering an accessible `#cart-error-banner`."*

### [1:30 - 2:30] Live Execution & Verification
> *(Switch screen to Terminal pane)*  
> *"Now let's execute the complete Q1 test suite using pytest:*
> 
> `pytest Q1-UI-Automation/tests -v`
> 
> *(Watch all 12 tests execute and turn green)*  
> 
> *As you can see, all 12 automated tests pass deterministically! We observe the randomized network delay recorded at over 3,000ms, the rapid double-click executed in under 75 milliseconds, the deliberate DOM detachment caught and logged, the circuit breaker transitioning through `CLOSED`, `OPEN`, and `HALF_OPEN`, and the wire-level cart response mutation rejected cleanly.*
> 
> *All execution traces, video replays, and 12 high-resolution screenshots are stored in `Q1-UI-Automation/evidence/`. Thank you!"*

