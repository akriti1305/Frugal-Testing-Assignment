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

## Planned Directory Structure

```text
Frugal-Testing-Assignment/
├── .gitignore                   # Environment, cache, credential, and artifact exclusions
├── .venv/                        # Isolated Python 3.14 virtual environment (gitignored)
├── requirements.txt              # Verified dependency manifest
├── README.md                     # Project architecture, environment, and setup guide
│
├── Q1-UI-Automation/             # [Latency, Async State Polling & Circuit Breaker Verified]
│   ├── app/                      # FrugalMart fashion marketplace application
│   │   ├── main.py               # FastAPI backend & state store
│   │   └── static/               # HTML5, CSS3, modular JS & SVG assets
│   ├── circuit_breaker.py        # Explicit Circuit Breaker (CLOSED, OPEN, HALF_OPEN)
│   ├── async_poller.py           # Custom non-blocking DOM state polling engine
│   ├── tests/
│   │   ├── conftest.py           # Pytest session setup & shared server fixtures
│   │   ├── test_sandbox_smoke.py # Preliminary sandbox verification (4 passed)
│   │   └── test_q1_race_and_circuit_breaker.py # Multi-run race condition & recovery suite (4 passed)
│   ├── evidence/                 # UI screenshots, execution logs & Playwright trace
│   └── README.md                 # Detailed Q1 architecture & testbed documentation
│
├── Q2-API-Automation/            # [Pending Implementation]
│   └── .gitkeep                  # Stateful API chaining, SHA-256 idempotency keying, auth pivot testing
│
├── Q3-Shadow-DOM/                # [Pending Implementation]
│   └── .gitkeep                  # Closed Shadow DOM piercing script & accessibility tree CoT system prompt
│
└── evidence/                     # [Evidence Archive]
    └── q1/                       # FrugalMart screenshots, metrics logs, and run records
```

---

## Assignment Modules & Status

| Module | Focus Area | Technology | Status |
| :--- | :--- | :--- | :--- |
| **Q1** | UI Race Conditions & Multi-Modal Visual Regressions | Python, Playwright, FastAPI, Vanilla JS | **Latency, Async Polling & Circuit Breaker Verified** *(Cart Mutation Pending)* |
| **Q2** | Cryptographic API Chaining & Idempotency Testing | Python, FastAPI, Requests, Pytest, Cryptography | **Pending Implementation** |
| **Q3** | Dynamic Shadow DOM Pathfinding & Semantic Prompting | Vanilla JavaScript, Non-Visual Accessibility Tree Prompts | **Pending Implementation** |
| **Evidence** | Run Logs, Execution Output, Walkthrough Proofs | Execution Logs, Screenshots, Artifact Records | **Q1 Trace & Logs Captured** |

---

## Quick Start: Running the Q1 Test Automation

### 1. Activate Virtual Environment
```powershell
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
```

### 2. Run the Complete Q1 Test Suite (8 Tests)
```powershell
pytest Q1-UI-Automation/tests -v -s
```

### 3. Run Specific Test Suites
```powershell
# Run the multi-run race condition and circuit breaker recovery suite:
pytest Q1-UI-Automation/tests/test_q1_race_and_circuit_breaker.py -v -s

# Run the preliminary sandbox smoke suite:
pytest Q1-UI-Automation/tests/test_sandbox_smoke.py -v -s
```

### 4. Inspect the Playwright Trace
```powershell
playwright show-trace Q1-UI-Automation/evidence/trace_q1_race_recovery.zip
```

---

## Security & Submission Guidelines

- All tests and API workflows are designed to run against authorized local sandboxes and localized mock gateways.
- Secrets, tokens, credentials, virtual environment files (`.venv/`), and raw reference documents (`*.pdf`) are strictly excluded via `.gitignore`.
- Practical implementations are developed in modular, reproducible engineering steps.
