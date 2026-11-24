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
├── .gitignore               # Environment, cache, credential, and artifact exclusions
├── .venv/                    # Isolated Python 3.14 virtual environment (gitignored)
├── requirements.txt          # Verified dependency manifest
├── README.md                 # Project architecture, environment, and setup guide
│
├── Q1-UI-Automation/         # [Pending Implementation]
│   └── .gitkeep              # UI race conditions, state polling, circuit breaker, cart mutator
│
├── Q2-API-Automation/        # [Pending Implementation]
│   └── .gitkeep              # Stateful API chaining, SHA-256 idempotency keying, auth pivot testing
│
├── Q3-Shadow-DOM/            # [Pending Implementation]
│   └── .gitkeep              # Closed Shadow DOM piercing script & accessibility tree CoT system prompt
│
└── evidence/                 # [Pending Implementation]
    └── .gitkeep              # Terminal execution logs, verification snapshots, and walkthrough artifacts
```

---

## Assignment Modules & Status

| Module | Focus Area | Technology | Status |
| :--- | :--- | :--- | :--- |
| **Q1** | UI Race Conditions & Multi-Modal Visual Regressions | Python, Playwright, Async State Polling | **Pending Implementation** |
| **Q2** | Cryptographic API Chaining & Idempotency Testing | Python, FastAPI, Requests, Pytest, Cryptography | **Pending Implementation** |
| **Q3** | Dynamic Shadow DOM Pathfinding & Semantic Prompting | Vanilla JavaScript, Non-Visual Accessibility Tree Prompts | **Pending Implementation** |
| **Evidence** | Run Logs, Execution Output, Walkthrough Proofs | Execution Logs, Screenshots, Artifact Records | **Pending Implementation** |

---

## Environment Setup Instructions

### 1. Prerequisites
Ensure Python 3.14+ and Node.js v24+ are available on your system PATH:
```powershell
python --version
node --version
```

### 2. Virtual Environment Setup
Clone the repository and initialize the isolated virtual environment:
```powershell
git clone https://github.com/akriti1305/Frugal-Testing-Assignment.git
cd Frugal-Testing-Assignment

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# On Windows (Command Prompt):
.\.venv\Scripts\activate.bat
# On macOS / Linux:
source .venv/bin/activate
```

### 3. Install Verified Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Install Playwright Browsers
Download the required Playwright Chromium browser binary:
```powershell
playwright install chromium
```

### 5. Verification Test
Confirm that all core packages and the headless Chromium browser launch successfully:
```powershell
python -c "import playwright, fastapi, uvicorn, requests, pytest; from playwright.sync_api import sync_playwright; p = sync_playwright().start(); b = p.chromium.launch(headless=True); print('Setup Verified: Headless Chromium launched successfully'); b.close(); p.stop()"
```

---

## Security & Submission Guidelines

- All tests and API workflows are designed to run against authorized local sandboxes and localized mock gateways.
- Secrets, tokens, credentials, virtual environment files (`.venv/`), and raw reference documents (`*.pdf`) are strictly excluded via `.gitignore`.
- Practical implementations will be developed in subsequent phases following modular, reproducible engineering standards.
