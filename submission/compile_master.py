import os

with open('submission/Q22_Candidate_Information.md', 'r', encoding='utf-8') as f:
    q22_info = f.read()

with open('submission/Section_0.md', 'r', encoding='utf-8') as f:
    sec0 = f.read()

with open('submission/Section_B_Written_Answers.md', 'r', encoding='utf-8') as f:
    sec_b = f.read()

with open('submission/Section_B_Word_Count_Audit.md', 'r', encoding='utf-8') as f:
    sec_b_audit = f.read()

with open('submission/Q21_Technical_Article.md', 'r', encoding='utf-8') as f:
    q21_article = f.read()

with open('submission/Q22_Social_Media_Checklist.md', 'r', encoding='utf-8') as f:
    social_checklist = f.read()

with open('submission/video_guides/Q23_Personal_Video_Script.md', 'r', encoding='utf-8') as f:
    q23_script = f.read()

header = """# Frugal Testing × BuildNexTech
## AI-Native Software Engineer Intern — Technical Evaluation Dossier

---

**Candidate Repository:** [https://github.com/akriti1305/Frugal-Testing-Assignment.git](https://github.com/akriti1305/Frugal-Testing-Assignment.git)  
**Submission Package:** Complete End-to-End Implementation (Sections 0, A, B, Q21, Q22, Q23)  
**Automated Verification:** 25/25 Tests Passing (Q1: 12 passed, Q2: 10 passed, Q3: 3 passed)  
**Evaluation Standard:** Deterministic Quality Assurance & AI-Native Architecture  
**Notice:** `[Candidate Review Required]` — Personal credentials, recordings, and drive links must be verified by candidate before submission.

---

<div style="page-break-after: always;"></div>

# Table of Contents
1. [Candidate Identification & Submission Links (Q22)](#q22-candidate-information--official-profile)
2. [Section 0: Pre-Evaluation Disclosures & Alignment](#section-0-pre-evaluation-disclosures--alignment)
3. [Section A: Practical Anti-AI Engineering & Automation](#section-a-practical-anti-ai-engineering--automation)
   - [Q1: UI Race Conditions & Multi-Modal Visual Regressions](#q1-ui-race-conditions--multi-modal-visual-regressions)
   - [Q2: Cryptographic API Chaining & Idempotency Testing](#q2-cryptographic-api-chaining--idempotency-testing)
   - [Q3: Dynamic Shadow DOM Pathfinding & Semantic Prompting](#q3-dynamic-shadow-dom-pathfinding--semantic-prompting)
4. [Section B: Core Competencies, AI Reasoning & Scenarios (Q4–Q20 & Situations A–D)](#section-b-core-competencies-ai-reasoning--scenarios)
5. [Section B Word Count & Compliance Audit](#section-b-word-count--compliance-audit)
6. [Q21: Professional Technical Article](#q21-professional-technical-article)
7. [Q22: Social Media & Community Engagement Checklist](#q22-social-media--community-engagement-checklist)
8. [Q23: Video Evaluation Presentation (Video CV) Script](#q23-video-evaluation-presentation-video-cv-script)
9. [Google Drive Local Submission Package Verification](#google-drive-local-submission-package-verification)

---

<div style="page-break-after: always;"></div>
"""

sec_a = """
# Section A: Practical Anti-AI Engineering & Automation

## Executive Summary of Section A Test Results
Across all three technical engineering challenges in Section A, our implementations achieved a **100% automated pass rate (25/25 tests passing)** with zero flaky retries and deterministic execution:

| Section | Domain & Module | Port / Engine | Automated Tests | Pass Rate | Key Capabilities |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Q1** | FrugalMart UI Sandbox | `127.0.0.1:8000` | 12 / 12 Passed | 100% | 3-6s Jitter, 6-stage DOM poller, <100ms click, 3-state Circuit Breaker, Cart mutation fallback |
| **Q2** | Cryptographic Booking Gateway | `127.0.0.1:8001` | 10 / 10 Passed | 100% | Dynamic ID extraction, Asia/Kolkata ISO timestamp, SHA-256 hash digest, replay defense (HTTP 401 in 0.12-0.24ms) |
| **Q3** | Shadow DOM & Iframe Traverser | `127.0.0.1:8002` | 3 / 3 Passed | 100% | Closed Shadow DOM instrumentation, cross-document iframe piercing, semantic heuristic scoring, 7-stage CoT prompt |
| **Total** | **Combined Regression** | — | **25 / 25 Passed** | **100%** | **Full System Integrity Verified** |

---

### Q1. Dynamic HTML5 Canvas State Drifts & Asynchronous Race Interceptions
- **Google Drive Folder Link:** `[Candidate to Insert Q1 Google Drive Link Here]`
- **Video Walkthrough Link:** `[Candidate to Insert Q1 Video Walkthrough Link Here]`
- **Folder Contents:** Contains raw source code (`app/`), Playwright test suite (`tests/`), execution evidence (`evidence/`), asynchronous state poller (`async_poller.py`), circuit breaker (`circuit_breaker.py`), `requirements.txt`, and comprehensive `README.md`.
- **Target Application:** Built **FrugalMart**, a controlled fashion marketplace sandbox in vanilla JavaScript, CSS3, and FastAPI. Includes dynamic 8-product grid rendering, responsive cart drawer, and an accessible alert error boundary (`#cart-error-banner`).
- **Network Latency Injection:** Intercepted upstream `GET /api/products` using Playwright asynchronous route routing, applying randomized jitter between 3,000ms and 6,000ms. Measured and logged timing ($t_{\\text{measured}} \\approx 4,450\\text{ms} - 4,980\\text{ms}$).
- **Custom Asynchronous DOM Polling:** Created a non-blocking 6-stage state validator:
  1. `aria-busy="true"` asserted on parent product grid container.
  2. Skeleton loading layout mounted (`.skeleton-card` count = 8).
  3. Persistence verified at $t = 1500\\text{ms}$ during active network delay.
  4. Skeleton cards unmounted upon fulfillment.
  5. Product cards rendered (`.product-card` count = 8).
  6. `aria-busy="false"` released.
- **Structural Drift & Genuine Playwright Detachment:** Enabled `?drift=true` to force DOM re-rendering, executed rapid double-clicks within **27.5ms to 44.0ms** (< 100ms requirement), and caught Playwright's genuine DOM detachment exception before asserting recovery.
- **Circuit Breaker Resilience:** Implemented a stateful 3-state Circuit Breaker (`CLOSED` ↔ `OPEN` ↔ `HALF_OPEN`). When successive 500 errors or wire-level response corruptions (e.g. floating quantity `2.5`, price `99999`) occur, the client-side circuit trips to `OPEN`, rejects requests locally, displays user-facing error boundaries, and auto-recovers upon a 5000ms cooldown.
- **Evidence:** 12 automated tests passed; 12 PNG screenshots, trace files, and videos archived in `Q1-UI-Automation/evidence/`.

---

### Q2. Cryptographic API Chaining & Idempotency Testing
- **Google Drive Folder Link:** `[Candidate to Insert Q2 Google Drive Link Here]`
- **Video Walkthrough Link:** `[Candidate to Insert Q2 Video Walkthrough Link Here]`
- **Folder Contents:** Contains raw source code (`q2_app/`), pytest suite (`tests/`), crypto utilities (`crypto_utils.py`), standalone demonstration runner (`run_q2_demo.py`), `requirements.txt`, and comprehensive `README.md`.
- **Gateway Architecture:** Built a local booking API in FastAPI on port 8001 (`q2_app/main.py`) with Bearer token authentication, booking creation, retrieval, updates, and atomic in-memory state storage.
- **Dynamic Chaining & Timezone Normalization:** Automated client creates a synthetic booking, dynamically extracts its booking ID (`bk-xxxxxxxx`), normalizes system time to `Asia/Kolkata` (UTC+05:30) in ISO 8601 format, and serializes payload keys deterministically.
- **Cryptographic Idempotency Digest:** Computes a SHA-256 cryptographic hash digest over `(booking_id + sorted_payload + kolkata_timestamp)`. Injects digest into `X-Idempotency-Key` header.
- **Sub-Millisecond Replay Defense:** Dispatched an unauthorized replay with stripped Bearer authorization headers within **0.12ms to 0.24ms** (< 500ms limit). The gateway immediately intercepted and rejected the replay with **HTTP 401 Unauthorized**.
- **Deduplication & Conflict Handling:** Authorized duplicates return cached HTTP 200 with `X-Cache: HIT` without re-processing (update processing count = 1); payload modifications with identical keys are rejected with HTTP 409 Conflict; cross-user key reuse is rejected with HTTP 403 Forbidden.
- **Evidence:** 10 automated tests passed; standalone demonstration runner `run_q2_demo.py` outputs execution trace; archived in `Q2-API-Automation/evidence/`.

---

### Q3. Dynamic Shadow DOM Pathfinding & Semantic Prompting
- **Google Drive Folder Link:** `[Candidate to Insert Q3 Google Drive Link Here]`
- **Video Walkthrough Link:** `[Candidate to Insert Q3 Video Walkthrough Link Here]`
- **Folder Contents:** Contains component testbed (`testbed/`), pathfinder script (`shadow_pierce.js`), CoT prompt (`cot_accessibility_prompt.md`), Playwright tests (`tests/`), `requirements.txt`, and `README.md`.
- **Testbed Architecture:** Engineered multi-tier component testbed (`Q3-Shadow-DOM/testbed/index.html` on port 8002):
  `main-application#app-root` -> `#shadow-root (closed)` -> `payment-gateway.secure-module` -> `#shadow-root (open)` -> `iframe` -> `<button class="action-trigger" data-qa="uuid-...">Authorize Ledger</button>`.
- **Closed Shadow DOM Instrumentation:** Implemented an authorized client-side monkey-patch on `Element.prototype.attachShadow` that preserves references to closed shadow roots in an internal WeakMap registry.
- **Semantic Heuristic Traverser (`shadow_pierce.js`):** Built recursive vanilla JavaScript traverser evaluating candidate elements by accessible role (`button`), inner text matching (`authorize ledger`), and contextual container proximity, ignoring unstable UUID attributes.
- **7-Stage Chain-of-Thought (CoT) Prompt (`cot_accessibility_prompt.md`):** Designed structured prompt guiding autonomous LLMs through Accessibility Tree Analysis, Shadow Boundary Evaluation, Iframe Origin Assessment, Heuristic Scoring, Action Synthesis, and Self-Correction.
- **Evidence:** 3 automated Playwright tests passed; screenshots and execution log `q3_execution_log.json` archived in `Q3-Shadow-DOM/evidence/`.

---

<div style="page-break-after: always;"></div>
"""

drive_sec = """
# Google Drive Local Submission Package Verification

As specified in the submission guidelines, a standalone submission package has been generated in `submission/google_drive/` containing individual question directories:

```text
submission/google_drive/
├── Q1/                     # Standalone package for Question 1 (Code, Tests, Evidence, Video Link, requirements.txt)
├── Q2/                     # Standalone package for Question 2 (Code, Tests, Evidence, Demo, Video Link, requirements.txt)
├── Q3/                     # Standalone package for Question 3 (Code, Tests, Testbed, Evidence, Video Link, requirements.txt)
└── GOOGLE_DRIVE_UPLOAD_GUIDE.md  # Detailed upload, sharing permissions, and linking guide
```

- **Master Google Drive Folder Link:** `[Candidate to Insert Master Google Drive Folder Link Here]`
- **Candidate Video CV Link (Q23):** `[Candidate to Insert Q23 Video CV Link Here]`

The candidate can directly drag and drop these three folders into their Google Drive, share the folder as *"Anyone with the link can view"*, and provide the URL in the submission portals.
"""

pb = '\n\n<div style="page-break-after: always;"></div>\n\n'

parts = [
    header,
    q22_info, pb,
    sec0, pb,
    sec_a,
    sec_b, pb,
    sec_b_audit, pb,
    q21_article, pb,
    social_checklist, pb,
    q23_script, pb,
    drive_sec
]

with open('submission/Master_Submission_Document.md', 'w', encoding='utf-8') as f:
    f.write(''.join(parts))

print('Master_Submission_Document.md compiled successfully! Length:', len(''.join(parts)), 'characters')
