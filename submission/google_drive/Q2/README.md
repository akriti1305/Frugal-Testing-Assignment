# Q2: Cryptographic API Chaining & Idempotency Replay Testing

## 1. Project Objective

The objective of **Q2** is to design and evaluate an automated security testing harness that validates:
1. **Stateful API Chaining:** Authenticating, creating a resource wrapper (`POST /booking`), and dynamically capturing the returned entity identifier for downstream mutations without hardcoded IDs.
2. **Cryptographic Idempotency Generation:** Computing a deterministic, collision-resistant `X-Idempotency-Key` using SHA-256 over raw JSON request bytes combined with a localized timestamp (`Asia/Kolkata` UTC+05:30).
3. **The Security Pivot & Unauthorized Replay Attack:** Re-submitting an identical `PUT` update request within **500 milliseconds** of the first request completing, with the authentication token deliberately stripped while keeping the exact same body payload and idempotency key.
4. **Authentication vs. Idempotency Boundary Enforcement:** Proving that the server enforces authentication **before** consulting any idempotency cache, strictly rejecting unauthenticated replays with **HTTP 401 Unauthorized** rather than leaking cached 200 OK responses.

---

## 2. Technical Stack

| Layer | Technology | Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Backend API Gateway** | FastAPI | `0.165.0` | Asynchronous REST server with strict auth & idempotency controls |
| **ASGI Server** | Uvicorn | `0.54.0` | High-concurrency local web server (`127.0.0.1:8001`) |
| **Cryptographic Engine** | Python `hashlib` | Built-in | SHA-256 digest computation over byte-level payload concatenations |
| **Timezone System** | Python `zoneinfo` / `datetime` | Built-in | Localized Asia/Kolkata (IST UTC+05:30) timestamping |
| **HTTP Client** | Requests | `2.34.2` | High-resolution HTTP execution & sub-millisecond replay dispatch |
| **Timing Telemetry** | `time.perf_counter` | Built-in | Monotonic microsecond-resolution interval measurements |
| **Test Runner** | pytest | `9.2.0` | Test automation & security assertion harness (10/10 passed) |

---

## 3. Directory Structure

```text
Q2-API-Automation/
├── q2_app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI server with auth, booking store, and idempotency guard
│   └── models.py                   # Pydantic schemas (Auth, BookingCreate, BookingUpdate, Records)
├── crypto_utils.py                 # Timezone-aware timestamp & SHA-256 key generation utilities
├── tests/
│   ├── __init__.py
│   ├── conftest.py                 # Pytest session fixtures & server lifecycle (port 8001)
│   ├── test_q2_chaining_and_replay.py # Core 10-step chaining and unauthorized replay suite (3 runs)
│   └── test_q2_idempotency_security.py# Deduplication, conflict, cross-user, and boundary tests (7 tests)
├── run_q2_demo.py                  # Standalone sequential video walkthrough script
├── evidence/
│   ├── q2_execution_log.json       # Structured test execution metrics & replay timings
│   ├── q2_security_audit_log.json  # Multi-run demonstration audit log
│   └── q2_demo_output.txt          # Human-readable terminal output log
└── README.md                       # Comprehensive Q2 architecture & evaluation documentation
```

---

## 4. API Endpoint Documentation

The local booking gateway runs on `http://127.0.0.1:8001` (isolated from Q1 on 8000).

| Method | Endpoint | Auth Required | Idempotency Key Required | Description | Status Codes |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `GET` | `/health` | No | No | Health check, store statistics & cache metrics | `200 OK` |
| `POST` | `/auth/token` | No | No | Issues high-entropy bearer token (`ft_sec_token_...`) | `200 OK`, `401 Unauthorized` |
| `POST` | `/booking` | No | No | Creates a booking wrapper; generates dynamic `booking_id` | `201 Created`, `422 Unprocessable` |
| `GET` | `/booking/{id}` | No | No | Retrieves active booking state by ID | `200 OK`, `404 Not Found` |
| `PUT` | `/booking/{id}` | **Yes (Bearer)** | **Yes (Header)** | Updates booking with strict idempotency deduplication | `200 OK`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `409 Conflict`, `404 Not Found` |
| `POST` | `/api/reset` | No | No | Resets in-memory state for test isolation | `200 OK` |

---

## 5. Architectural Deep Dive: Authentication vs. Idempotency

### A. The Core Security Vulnerability
A common, dangerous mistake in naive API gateways is treating `X-Idempotency-Key` as a global response cache key:
```python
# INSECURE ANTI-PATTERN (VULNERABLE TO REPLAY & CACHE POISONING):
cached_response = cache.get(idempotency_key)
if cached_response:
    return cached_response  # BUG: Returns 200 OK before authenticating caller!
```
If an unauthenticated attacker intercepts an idempotency key and replays the request, this vulnerable implementation blindly returns the cached `200 OK` with sensitive transaction data, effectively bypassing authentication entirely!

### B. The FrugalMart Security Gate Order of Operations
To prevent this vulnerability, our gateway enforces a strict multi-tier verification pipeline:

```mermaid
flowchart TD
    A["Incoming PUT /booking/{id}"] --> B{"1. Is Authorization Header Present & Valid?"}
    B -- No / Invalid --> C["REJECT: HTTP 401 Unauthorized"]
    C --> D["Cache lookup is NEVER executed!"]
    B -- Yes (Valid Bearer Token) --> E{"2. Is X-Idempotency-Key Header Present?"}
    E -- No --> F["REJECT: HTTP 400 Bad Request"]
    E -- Yes --> G{"3. Does Booking Exist in Store?"}
    G -- No --> H["REJECT: HTTP 404 Not Found"]
    G -- Yes --> I{"4. Has Key Been Seen Before?"}
    I -- No (New Key) --> J["Execute Mutation Logic (processing_count += 1)"]
    J --> K["Store Response in IDEMPOTENCY_STORE with User ID & Hash"]
    K --> L["Return HTTP 200 OK (MISS-MUTATED)"]
    I -- Yes (Existing Key) --> M{"5. Is Key Owned by Current User?"}
    M -- No (Cross-User Squatting) --> N["REJECT: HTTP 403 Forbidden"]
    M -- Yes --> O{"6. Is Payload Hash Identical?"}
    O -- No (Conflicting Payload) --> P["REJECT: HTTP 409 Conflict"]
    O -- Yes (Identical Authorized Replay) --> Q["Return Cached Response (HIT-IDEMPOTENT)"]
    Q --> R["Underlying Mutation Bypassed (processing_count unchanged)"]
```

### C. Why SHA-256 Is Not Authentication or Encryption
- **SHA-256** is a cryptographic one-way hashing function designed to ensure mathematical integrity and unique identification of data payloads.
- **What SHA-256 does:** Given input $X$, it produces a 256-bit hexadecimal digest $H(X)$. Even a single-bit alteration in $X$ completely scrambles the output digest (avalanche effect).
- **What SHA-256 does NOT do:**
  - It does **not encrypt** data (the raw payload remains visible).
  - It does **not authenticate identity** (anyone can compute the SHA-256 of a string).
  - It does **not prove authorization** (possessing the hash provides zero guarantee that the sender holds valid credentials).

---

## 6. Cryptographic Key Generation Formula

The `X-Idempotency-Key` is computed dynamically inside [`crypto_utils.py`](file:///D:/Frugal%20Testing/Frugal-Testing-Assignment/Q2-API-Automation/crypto_utils.py):

$$\text{IdempotencyKey} = \text{SHA-256}\Big(\text{UTF-8-Encode}\big(\text{RawJSONPayload} \parallel \text{"::"} \parallel \text{LocalizedTimestamp}\big)\Big)$$

### Concrete Preimage and Key Example from Test Run #1:
- **Raw JSON Payload (194 bytes):**
  ```json
  {"customer_name":"Aditya Sharma 1 (VIP Confirmed)","room_type":"Presidential Penthouse Suite","booking_amount":32000,"additional_needs":"Airport pickup, complimentary champagne, 24/7 concierge"}
  ```
- **Localized Timestamp (Asia/Kolkata):**
  `2026-11-24T15:54:35.015141+05:30`
- **Preimage String:**
  `{"customer_name":"Aditya Sharma 1 (VIP Confirmed)","room_type":"Presidential Penthouse Suite","booking_amount":32000,"additional_needs":"Airport pickup, complimentary champagne, 24/7 concierge"}::2026-11-24T15:54:35.015141+05:30`
- **Generated SHA-256 X-Idempotency-Key:**
  `a7733984ecdb84f786e9fcd1a3546b37599a74dde972332935ebf92fe7eae917`

---

## 7. The Replay Attack: Execution & Sub-500ms Timing

In Step 8 of the workflow, immediately after the first authenticated request completes, an unauthorized replay request is dispatched with:
- Identical endpoint (`/booking/{booking_id}`)
- Identical HTTP method (`PUT`)
- Identical raw payload bytes
- Identical `X-Idempotency-Key` (not regenerated)
- **Authorization header explicitly stripped**

The elapsed time between the completion of the first request (`t_put1_end`) and the initiation of the replay request (`t_replay_init`) is measured using `time.perf_counter()`:

### Empirical Multi-Run Timing & Security Measurements:

| Metric | Run #1 | Run #2 | Run #3 | Constraint Specification |
| :--- | :--- | :--- | :--- | :--- |
| **Booking ID** | `bk-c7cc3cc1` | `bk-68389f5d` | `bk-1d7bf635` | Dynamic extraction |
| **PUT 1 Duration** | `10.92 ms` | `4.47 ms` | `4.65 ms` | HTTP 200 OK |
| **Replay Initiation Interval** | **0.06 ms** | **0.04 ms** | **0.05 ms** | **< 500.0 ms (PASSED)** |
| **Total Replay Roundtrip** | `5.19 ms` | `3.81 ms` | `4.63 ms` | Network + Server |
| **Replay Response Status** | **401 Unauthorized** | **401 Unauthorized** | **401 Unauthorized** | Security Gate Enforced |
| **Replay Rejection Detail** | `Unauthorized: Missing Authorization header` | `Unauthorized: Missing Authorization header` | `Unauthorized: Missing Authorization header` | Auth-First Gate |
| **Final Processing Count** | `1` (Not repeated) | `1` (Not repeated) | `1` (Not repeated) | Anti-Duplication |
| **Security Verdict** | **PASSED** | **PASSED** | **PASSED** | Zero Vulnerabilities |

---

## 8. Complete Test Suite Coverage (10 / 10 Passed)

The Q2 test suite comprises 10 automated test cases verifying all security parameters:

```text
Q2-API-Automation/tests/test_q2_chaining_and_replay.py
  - test_q2_api_chaining_and_unauthorized_replay_attack[1]  --> PASSED (401 Unauthorized, interval: 0.06ms)
  - test_q2_api_chaining_and_unauthorized_replay_attack[2]  --> PASSED (401 Unauthorized, interval: 0.04ms)
  - test_q2_api_chaining_and_unauthorized_replay_attack[3]  --> PASSED (401 Unauthorized, interval: 0.05ms)

Q2-API-Automation/tests/test_q2_idempotency_security.py
  - test_authenticated_booking_creation_and_update          --> PASSED (Happy path lifecycle)
  - test_authorized_replay_deduplication                   --> PASSED (Cached 200 returned, processing_count=1)
  - test_conflicting_payload_reuse_rejected                 --> PASSED (HTTP 409 Conflict)
  - test_missing_or_invalid_auth_token                      --> PASSED (HTTP 401 Unauthorized)
  - test_missing_or_empty_idempotency_key                   --> PASSED (HTTP 400 Bad Request)
  - test_cross_user_key_squatting_prevention                --> PASSED (HTTP 403 Forbidden)
  - test_booking_state_integrity_after_replays              --> PASSED (Store preserved, no corrupt mutations)
```

---

## 9. Evidence Inventory

All evidence is captured and preserved in both `Q2-API-Automation/evidence/` and the root `evidence/q2/` directory:

1. **[`q2_execution_log.json`](file:///D:/Frugal%20Testing/Frugal-Testing-Assignment/Q2-API-Automation/evidence/q2_execution_log.json)**:
   Structured JSON metrics for the multi-run pytest execution, including dynamic booking IDs, SHA-256 keys, masked bearer tokens, sub-millisecond replay timing intervals, and HTTP 401 assertion proofs.
2. **[`q2_security_audit_log.json`](file:///D:/Frugal%20Testing/Frugal-Testing-Assignment/Q2-API-Automation/evidence/q2_security_audit_log.json)**:
   Audit records generated by the standalone demonstration script detailing preimages, cache lookup statuses, and mutation counts.
3. **[`q2_demo_output.txt`](file:///D:/Frugal%20Testing/Frugal-Testing-Assignment/Q2-API-Automation/evidence/q2_demo_output.txt)**:
   Complete, unedited terminal output from the 9-step sequential demonstration across 3 iterations, designed for video walkthrough verification.

---

## 10. How to Reproduce & Run Q2

### 1. Activate Environment
```powershell
# In PowerShell:
.\.venv\Scripts\Activate.ps1
```

### 2. Run the Full Q2 Test Suite (10 Tests)
```powershell
pytest Q2-API-Automation/tests -v -s
```

### 3. Run the Sequential Demonstration Script (Video Walkthrough)
```powershell
python Q2-API-Automation/run_q2_demo.py
```

### 4. Run Both Q1 & Q2 Full Test Suites Concurrently (22 Tests Total)
```powershell
pytest Q1-UI-Automation/tests Q2-API-Automation/tests -v
```

---

## 11. Known Limitations & Architectural Scope
- **Storage Scope:** The current implementation uses an in-memory dictionary store (`BOOKING_STORE` and `IDEMPOTENCY_STORE`) protected by threading locks. In an enterprise distributed microservice setup, the idempotency store would be backed by a distributed Redis cluster using atomic `SETNX` commands with strict TTL keys.
- **TTL Window:** Stored idempotency keys expire after 120 seconds (configurable) to prevent memory exhaustion in high-volume environments.

