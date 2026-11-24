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
├── Q1-UI-Automation/             # [Sandbox Built & Verified — Full Automation Pending]
│   ├── app/                      # FrugalMart fashion marketplace application
│   │   ├── main.py               # FastAPI backend & state store
│   │   └── static/               # HTML5, CSS3, modular JS & SVG assets
│   ├── tests/                    # Playwright smoke & sanity test suite
│   ├── evidence/                 # UI screenshots and verification captures
│   └── README.md                 # Detailed Q1 architecture & testbed documentation
│
├── Q2-API-Automation/            # [Pending Implementation]
│   └── .gitkeep                  # Stateful API chaining, SHA-256 idempotency keying, auth pivot testing
│
├── Q3-Shadow-DOM/                # [Pending Implementation]
│   └── .gitkeep                  # Closed Shadow DOM piercing script & accessibility tree CoT system prompt
│
└── evidence/                     # [Evidence Archive]
    └── q1/                       # FrugalMart catalog, cart, and structural drift captures
```

---

## Assignment Modules & Status

| Module | Focus Area | Technology | Status |
| :--- | :--- | :--- | :--- |
| **Q1** | UI Race Conditions & Multi-Modal Visual Regressions | Python, Playwright, FastAPI, Vanilla JS | **Sandbox Built & Verified** *(Automation Pending)* |
| **Q2** | Cryptographic API Chaining & Idempotency Testing | Python, FastAPI, Requests, Pytest, Cryptography | **Pending Implementation** |
| **Q3** | Dynamic Shadow DOM Pathfinding & Semantic Prompting | Vanilla JavaScript, Non-Visual Accessibility Tree Prompts | **Pending Implementation** |
| **Evidence** | Run Logs, Execution Output, Walkthrough Proofs | Execution Logs, Screenshots, Artifact Records | **Q1 Evidence Captured** |

---

## Quick Start: Running the FrugalMart Sandbox

### 1. Activate Virtual Environment
```powershell
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
```

### 2. Start the Local Server
```powershell
python -m uvicorn Q1-UI-Automation.app.main:app --host 127.0.0.1 --port 8000 --reload
```
Navigate to `http://127.0.0.1:8000` to interact with FrugalMart.  
To test controlled structural drift mode, visit `http://127.0.0.1:8000/?drift=true`.

### 3. Run Q1 Smoke Verification Suite
```powershell
pytest Q1-UI-Automation/tests/test_sandbox_smoke.py -v -s
```

---

## Security & Submission Guidelines

- All tests and API workflows are designed to run against authorized local sandboxes and localized mock gateways.
- Secrets, tokens, credentials, virtual environment files (`.venv/`), and raw reference documents (`*.pdf`) are strictly excluded via `.gitignore`.
- Practical implementations will be developed in subsequent phases following modular, reproducible engineering standards.
