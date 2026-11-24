# Frugal Testing × BuildNexTech: AI-Native Software Engineer Intern Assignment

Technical evaluation repository for the **Frugal Testing × BuildNexTech AI-Native Software Engineer Intern** assessment.

This repository hosts practical engineering implementations and test automation suites designed to address volatile micro-frontend race conditions, stateful cryptographic API chaining and idempotency verification, and closed-boundary Shadow DOM piercing with semantic accessibility prompting.

---

## Technical Stack & Compatibility

- **Python Runtime:** `3.14.4` (verified 64-bit AMD64)
- **Node.js Runtime:** `v24.15.0`
- **UI Automation & Browser Engine:** `playwright==1.65.2` (Chromium Headless Shell `159.0.8154.6`)
- **API Server & Gateway Mocking:** `fastapi==0.165.0`, `uvicorn==0.54.0`
- **HTTP Client:** `requests==2.34.2`
- **Test Automation Harness:** `pytest==9.2.0`, `pytest-asyncio==1.5.0`
- **DOM & Scripting:** Vanilla ECMAScript (JavaScript) for dynamic Shadow DOM navigation

---

## Repository Structure

```text
Frugal-Testing-Assignment/
├── .gitignore                   # Environment, cache, credential, and artifact exclusions
├── .venv/                        # Isolated Python 3.14 virtual environment (gitignored)
├── requirements.txt              # Verified dependency manifest
├── README.md                     # Project architecture, environment, and setup guide
│
├── Q1-UI-Automation/             # [100% COMPLETE & VERIFIED - 12/12 Tests Passed]
│   ├── app/                      # FrugalMart fashion marketplace application
│   │   ├── main.py               # FastAPI backend & state store
│   │   └── static/               # HTML5, CSS3, modular JS & SVG assets
│   ├── circuit_breaker.py        # Explicit Circuit Breaker (CLOSED, OPEN, HALF_OPEN)
│   ├── async_poller.py           # Custom non-blocking DOM state polling engine
│   ├── tests/
│   │   ├── conftest.py           # Pytest session setup & shared server fixtures
│   │   ├── test_sandbox_smoke.py # Preliminary sandbox verification (4 passed)
│   │   ├── test_q1_race_and_circuit_breaker.py # Multi-run race condition & recovery suite (4 passed)
│   │   └── test_q1_cart_mutator.py # Cart mutation, fault injection & E2E master suite (4 passed)
│   ├── evidence/                 # 12 UI screenshots, 2 JSON execution logs & 2 Playwright traces
│   └── README.md                 # Complete Q1 architecture, API, and verification documentation
│
├── Q2-API-Automation/            # [Pending Implementation]
│   └── .gitkeep                  # Stateful API chaining, SHA-256 idempotency keying, auth pivot testing
│
├── Q3-Shadow-DOM/                # [Pending Implementation]
│   └── .gitkeep                  # Closed Shadow DOM piercing script & accessibility tree CoT system prompt
│
└── evidence/                     # [Evidence Archive]
    └── q1/                       # Mirrored FrugalMart screenshots (01-12), logs, and trace archives
```

---

## Assignment Modules & Status

| Module | Focus Area | Technology | Status | Pass Rate |
| :--- | :--- | :--- | :--- | :--- |
| **Q1** | UI Race Conditions & Multi-Modal Visual Regressions | Python, Playwright, FastAPI, Vanilla JS | **100% Complete & Verified** | **12 / 12 (100%)** |
| **Q2** | Cryptographic API Chaining & Idempotency Testing | Python, FastAPI, Requests, Pytest, Cryptography | **Pending Implementation** | Scheduled |
| **Q3** | Dynamic Shadow DOM Pathfinding & Semantic Prompting | Vanilla JavaScript, Non-Visual Accessibility Tree Prompts | **Pending Implementation** | Scheduled |
| **Evidence** | Run Logs, Execution Output, Walkthrough Proofs | Execution Logs, Screenshots, Playwright Traces | **Q1 Archive Complete** | 12 PNGs, 2 JSONs, 2 Traces |

---

## Q1 Summary: UI Race Conditions & Multi-Modal Visual Regressions

### Key Architectural Implementations:
1. **FrugalMart Sandbox:** Local fashion e-commerce marketplace built from scratch with FastAPI, HTML5, modern responsive CSS, and Vanilla JavaScript.
2. **Network Latency Injection:** Programmatically intercepts `**/api/products*` with randomized 3000ms–6000ms delays to evaluate loading states under high network friction.
3. **Custom Asynchronous DOM State Poller:** Zero static sleeps (`time.sleep` or `wait_for_timeout`). Verifies `aria-busy="true"` persistence and skeleton card transitions via in-browser V8 state predicates.
4. **Reaction Timing < 100ms:** Sub-100ms interaction timing after skeleton removal (measured 21.0ms – 49.4ms).
5. **The Flakiness Trap & Genuine Exception Catching:** Structural DOM replacement triggers genuine Playwright detachment errors (`Element is not attached to the DOM`, Playwright's equivalent to Selenium's `StaleElementReferenceException`).
6. **Explicit Circuit Breaker:** Implements `CLOSED` ↔ `OPEN` ↔ `HALF_OPEN` state transitions with bounded retries, fresh element resolution, and fallback safety.
7. **Cart Mutator & Fault Injection:** Playwright proxy intercepts `PUT /api/cart/items/{item_id}/quantity` and injects:
   - **Fractional Quantity Corruption (`quantity: 2.5`)**
   - **Mismatched Price Corruption (`total: 99999`)**
   - **Normal Response Control (`1 -> 2`)**
8. **Defensive Error Boundary & State Preservation:** Frontend rejects corrupted wire payloads, displays an accessible alert banner (`#cart-error-banner` with `role="alert"` and `aria-live="assertive"`), preserves last-known-valid state (never displaying 2.5 or 99999), and supports one-click reconciliation with authoritative server truth.
9. **Sequential Master E2E Pipeline:** Unites latency, polling, race condition, circuit breaker, cart addition, mutation injection, and reconciliation in a single automated test.

---

## Quick Start: Running the Q1 Test Automation

### 1. Activate Virtual Environment
```powershell
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
```

### 2. Run the Complete Q1 Test Suite (All 12 Tests)
```powershell
pytest Q1-UI-Automation/tests -v -s
```

### 3. Run Specific Test Suites
```powershell
# Run Cart Mutator & Fault Injection Suite (4 tests):
pytest Q1-UI-Automation/tests/test_q1_cart_mutator.py -v -s

# Run Multi-Run Race Condition & Circuit Breaker Suite (4 tests):
pytest Q1-UI-Automation/tests/test_q1_race_and_circuit_breaker.py -v -s

# Run Preliminary Sandbox Smoke Suite (4 tests):
pytest Q1-UI-Automation/tests/test_sandbox_smoke.py -v -s
```

### 4. Inspect the Playwright Traces
```powershell
# View Cart Mutator & Sequential E2E trace:
playwright show-trace Q1-UI-Automation/evidence/trace_q1_cart_mutator.zip

# View Race Condition & Circuit Breaker trace:
playwright show-trace Q1-UI-Automation/evidence/trace_q1_race_recovery.zip
```

---

## Security & Submission Guidelines

- All tests and API workflows run against authorized local sandboxes (`127.0.0.1:8000`).
- Secrets, tokens, credentials, virtual environment files (`.venv/`), and raw reference documents (`*.pdf`) are strictly excluded via `.gitignore`.
- Practical implementations are developed in modular, reproducible engineering steps.
