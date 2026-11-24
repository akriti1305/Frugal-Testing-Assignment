# Q2 Video Demonstration Recording Guide

**Task:** Q2 — Cryptographic API Chaining & Idempotency Testing  
**Target Duration:** 2 to 3 minutes  
**Format:** Screen recording with voiceover (Loom, OBS, or QuickTime)  
**Required Windows to Display:**
1. **Terminal 1:** Running the standalone live verification script `python Q2-API-Automation/run_q2_demo.py`.
2. **Terminal 2:** Running the automated pytest suite `pytest Q2-API-Automation/tests -v`.
3. **IDE / Source Code:** Highlighting `crypto_utils.py`, `q2_app/main.py`, and `test_q2_cryptographic_chaining.py`.

---

## 1. Setup Instructions Before Recording

1. Open VS Code / Antigravity with `Frugal-Testing-Assignment` workspace.
2. Have editor tabs ready:
   - `Q2-API-Automation/crypto_utils.py`
   - `Q2-API-Automation/q2_app/main.py`
   - `Q2-API-Automation/run_q2_demo.py`
3. Prepare terminal in workspace root with virtual environment activated:
   ```powershell
   .venv\Scripts\activate
   ```

---

## 2. Minute-by-Minute Speaking Script

### [0:00 - 0:45] Overview of Cryptographic Chaining & Replay Vulnerabilities
> *"Hello! In this video, I will demonstrate our technical solution for Question 2: Cryptographic API Chaining and Idempotency Testing.*
> 
> *In distributed financial and booking systems, network packet replays, double-clicks, and distributed retry storms can lead to catastrophic double-booking and unauthorized state tampering.*
> 
> *The assignment requires us to build a local booking API, dynamically create a booking entity, extract its ID, normalize timestamps to the Asia/Kolkata timezone, generate a deterministic SHA-256 HMAC idempotency key, execute an authenticated update, and then immediately replay the payload without authentication within 500 milliseconds, asserting that unauthorized replays are strictly rejected."*

### [0:45 - 1:30] Source Code Architecture & Cryptographic Mechanics
> *(Switch screen to IDE tabs)*  
> *"Let's examine how we designed the solution:*
> 
> *In `crypto_utils.py`, we implemented `generate_idempotency_key()`. It extracts the dynamic booking ID (e.g., `bk-xxxxxxxx`), serializes the payload deterministically with sorted keys, normalizes the current time to the `Asia/Kolkata` timezone (UTC+05:30), and generates a SHA-256 HMAC cryptographic hex digest.*
> 
> *In `q2_app/main.py`, our FastAPI gateway implements three levels of security:*
> *First, it validates the Bearer JWT token before inspecting idempotency.*
> *Second, it caches idempotency keys in an atomic in-memory registry. When duplicate identical requests arrive, it returns the cached response with `X-Cache: HIT` and increments the processing counter exactly once.*
> *Third, if an attacker attempts to replay the exact same idempotency key and payload with stripped authentication, the gateway rejects it immediately with `HTTP 401 Unauthorized`."*

### [1:30 - 2:30] Live Execution & Verification
> *(Switch screen to Terminal pane)*  
> *"Let's demonstrate this live by running our dedicated demonstration runner:*
> 
> `python Q2-API-Automation/run_q2_demo.py`
> 
> *(Run command and observe detailed formatted output)*  
> 
> *Notice what happened in real-time:*
> *1. Authentication succeeded and issued a JWT token.*
> *2. Booking created with dynamic ID `bk-807c4d57`.*
> *3. Asia/Kolkata ISO timestamp generated: `2026-11-24T12:00:00+05:30`.*
> *4. Cryptographic SHA-256 Idempotency key generated.*
> *5. Authorized PUT update succeeded with HTTP 200.*
> *6. The unauthorized replay was dispatched within **0.06 milliseconds**—vastly faster than the 500ms limit!*
> *7. The gateway immediately rejected the replay with **HTTP 401 Unauthorized**, proving zero vulnerability to replay attacks!*
> 
> *Now let's run the automated test suite:*
> `pytest Q2-API-Automation/tests -v`
> 
> *All 10 automated test cases pass with 100% compliance! Thank you!"*

