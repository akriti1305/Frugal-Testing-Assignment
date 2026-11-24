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
- **Cryptography & Timezones:** Python `hashlib` (SHA-256), `zoneinfo` / `datetime` (`Asia/Kolkata` UTC+05:30)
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
│   ├── app/                      # FrugalMart fashion marketplace application (Port 8000)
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
├── Q2-API-Automation/            # [100% COMPLETE & VERIFIED - 10/10 Tests Passed]
│   ├── q2_app/                   # Controlled Booking & Idempotency Gateway (Port 8001)
│   │   ├── main.py               # FastAPI server with auth, booking store, and idempotency guard
│   │   └── models.py             # Pydantic schemas (Auth, BookingCreate, BookingUpdate, Records)
│   ├── crypto_utils.py           # Timezone-aware timestamp & SHA-256 key generation utilities
│   ├── tests/
│   │   ├── conftest.py           # Pytest session fixtures & server lifecycle (port 8001)
│   │   ├── test_q2_chaining_and_replay.py # Core 10-step chaining and unauthorized replay suite (3 runs)
│   │   └── test_q2_idempotency_security.py# Deduplication, conflict, cross-user, and boundary tests (7 tests)
│   ├── run_q2_demo.py            # Standalone sequential video walkthrough script (9-step terminal run)
│   ├── evidence/                 # Execution log, security audit log & demonstration output
│   └── README.md                 # Complete Q2 architecture, security, and verification documentation
│
├── Q3-Shadow-DOM/                # [100% COMPLETE & VERIFIED - 3/3 Tests Passed]
│   ├── testbed/                  # Interactive closed/open Shadow DOM & iframe testbed (Port 8002)
│   │   └── index.html            # Web component payment ledger sandbox with dynamic UUIDs
│   ├── shadow_pierce.js          # Raw vanilla ECMAScript semantic traversal script
│   ├── cot_accessibility_prompt.md # Advanced CoT non-visual accessibility system prompt
│   ├── tests/                    # Automated Playwright test suite (3 passed)
│   │   ├── conftest.py           # Daemon testbed server on port 8002
│   │   └── test_q3_shadow_dom.py # Pathfinding, click action, and multi-refresh resilience
│   ├── evidence/                 # UI screenshots and structured execution logs
│   └── README.md                 # Complete Q3 architecture & semantic prompt documentation
│
└── evidence/                     # [Master Evidence Archive]
    ├── q1/                       # Mirrored FrugalMart screenshots (01-12), logs, and trace archives
    ├── q2/                       # Mirrored Q2 execution log, security audit log, and demo output
    └── q3/                       # Mirrored Q3 pathfinding screenshots and execution log
```

---

## Assignment Modules & Status

| Module | Focus Area | Technology | Status | Pass Rate | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Q1** | UI Race Conditions & Multi-Modal Visual Regressions | Python, Playwright, FastAPI, Vanilla JS | **100% Complete & Verified** | **12 / 12 (100%)** | 12 Screenshots, 2 JSONs, 2 Traces |
| **Q2** | Cryptographic API Chaining & Idempotency Testing | Python, FastAPI, Requests, Pytest, Cryptography | **100% Complete & Verified** | **10 / 10 (100%)** | Execution Log, Audit Log, Demo Log |
| **Q3** | Dynamic Shadow DOM Pathfinding & Semantic Prompting | Vanilla JavaScript, Non-Visual Accessibility Tree Prompts | **100% Complete & Verified** | **3 / 3 (100%)** | 2 Screenshots, Execution Log, CoT Prompt |
| **Total** | **Combined Section A Test Suite** | **Playwright + Requests + Pytest** | **25 / 25 Tests Passed** | **100% (25/25)** | All Evidence Mirrored |

---

## Q2 Summary: Cryptographic API Chaining & Idempotency Testing

### Key Architectural Implementations:
1. **Local Booking API Gateway (`q2_app/main.py`):** Runs on isolated port `8001` with support for bearer authentication, resource wrappers (`POST /booking`), and atomic mutations (`PUT /booking/{id}`).
2. **Dynamic Chaining (Zero Hardcoding):** Dynamically captures and propagates returned booking IDs (`bk-xxxxxxxx`) from the creation payload to the mutation payload.
3. **Cryptographic Idempotency Generation (`crypto_utils.py`):** Computes collision-resistant `X-Idempotency-Key` headers using SHA-256 over raw JSON payload bytes combined with localized Asia/Kolkata timestamps (`+05:30`).
4. **Authentication vs. Idempotency Security Gate:** Enforces bearer token authentication **before** consulting any idempotency cache, preventing unauthenticated callers from harvesting cached responses.
5. **Unauthorized Replay Attack Mitigation:** Replays identical PUT requests within sub-millisecond intervals (measured **0.04 ms – 0.10 ms**, strictly `< 500 ms`) with the authentication token stripped, asserting that the gateway strictly blocks the request with **HTTP 401 Unauthorized**.
6. **Authorized Deduplication Semantics:** Proves that an authorized replay with identical payload returns the cached HTTP 200 response without repeating the underlying mutation (`update_processing_count` remains 1).
7. **Cache Poisoning & Conflict Rejection:** Proves that reusing an existing key with a conflicting payload is rejected with **HTTP 409 Conflict**.
8. **Sequential Demonstration Script (`run_q2_demo.py`):** Provides a 9-step terminal demonstration formatted for the mandatory assignment walkthrough video.

---

## Quick Start: Running the Full Test Automation

### 1. Activate Virtual Environment
```powershell
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
```

### 2. Run All 22 Tests Concurrently (Q1 + Q2)
```powershell
pytest Q1-UI-Automation/tests Q2-API-Automation/tests -v
```

### 3. Run Q2 API Tests Independently (10 Tests)
```powershell
# Run the core 10-step chaining and unauthorized replay suite (3 runs):
pytest Q2-API-Automation/tests/test_q2_chaining_and_replay.py -v -s

# Run the idempotency semantics and security boundary suite:
pytest Q2-API-Automation/tests/test_q2_idempotency_security.py -v -s

# Run the complete Q2 suite:
pytest Q2-API-Automation/tests -v -s
```

### 4. Run the Standalone Q2 Sequential Demonstration (Video Walkthrough)
```powershell
python Q2-API-Automation/run_q2_demo.py
```

### 5. Run Q1 UI Tests Independently (12 Tests)
```powershell
pytest Q1-UI-Automation/tests -v -s
```

---

## Security & Submission Guidelines

- All tests and API workflows run against authorized local sandboxes (`127.0.0.1:8000` for Q1, `127.0.0.1:8001` for Q2).
- Secrets, tokens, credentials, virtual environment files (`.venv/`), and raw reference documents (`*.pdf`) are strictly excluded via `.gitignore`.
- Authentication tokens are masked in console output and evidence files (`ft_sec_...xxxx`).
