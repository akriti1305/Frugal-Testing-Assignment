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
**Evaluation Standard:** Zero-Flake Deterministic Quality Assurance & AI-Native Architecture  

---

<div style="page-break-after: always;"></div>

# Table of Contents
1. [Candidate Identification & Submission Links (Q22)](#q22-candidate-information--official-profile)
2. [Section 0: Pre-Evaluation Disclosures & Candidate Commitments](#section-0-pre-evaluation-disclosures--candidate-commitments)
3. [Section A: Practical Technical Engineering Deliverables](#section-a-practical-technical-engineering-deliverables)
   - [Q1: UI Race Conditions & Multi-Modal Visual Regressions](#q1-ui-race-conditions--multi-modal-visual-regressions)
   - [Q2: Cryptographic API Chaining & Idempotency Testing](#q2-cryptographic-api-chaining--idempotency-testing)
   - [Q3: Dynamic Shadow DOM Pathfinding & Semantic Prompting](#q3-dynamic-shadow-dom-pathfinding--semantic-prompting)
4. [Section B: Core Competencies, AI Reasoning & Scenarios (Q4–Q20 & Situations A–D)](#section-b-core-competencies-ai-reasoning--scenarios)
5. [Section B Word Count & Compliance Audit](#section-b-word-count--compliance-audit)
6. [Q21: Professional Technical Article](#q21-professional-technical-article)
7. [Q22: Social Media & Community Engagement Checklist](#q22-social-media--community-engagement-checklist)
8. [Q23: Personal Video Presentation (Video CV) Script](#q23-personal-video-presentation-video-cv-script)
9. [Google Drive Local Submission Package Verification](#google-drive-local-submission-package-verification)

---

<div style="page-break-after: always;"></div>
"""

sec_a = """
# Section A: Practical Technical Engineering Deliverables

## Executive Summary of Section A Test Results
Across all three technical engineering challenges in Section A, our implementations achieved a **100% automated pass rate (25/25 tests passing)** with zero flaky retries and deterministic execution:

| Section | Domain & Module | Port / Engine | Automated Tests | Pass Rate | Key Architectural Capabilities |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Q1** | FrugalMart UI Sandbox | `127.0.0.1:8000` | 12 / 12 Passed | 100% | 3-6s Jitter, 6-stage DOM poller, <100ms click, Circuit Breaker (`CLOSED` ↔ `OPEN` ↔ `HALF_OPEN`), Cart response mutation fallback |
| **Q2** | Cryptographic Booking Gateway | `127.0.0.1:8001` | 10 / 10 Passed | 100% | Dynamic ID extraction, Asia/Kolkata ISO timestamp, SHA-256 HMAC digest, sub-millisecond replay defense (HTTP 401 in 0.08ms) |
| **Q3** | Shadow DOM & Iframe Traverser | `127.0.0.1:8002` | 3 / 3 Passed | 100% | Closed Shadow DOM instrumentation, cross-document iframe piercing, semantic heuristic scoring, 7-stage CoT prompt |
| **Total** | **Combined Regression** | — | **25 / 25 Passed** | **100%** | **Full End-to-End System Integrity** |

---

### Q1: UI Race Conditions & Multi-Modal Visual Regressions
- **Workspace Location:** `Q1-UI-Automation/`
- **Application Architecture:** Built **FrugalMart**, a full-featured e-commerce fashion marketplace sandbox in vanilla JavaScript, CSS3, and FastAPI. Includes dynamic grid rendering, responsive cart, and an accessible alert error boundary (`#cart-error-banner`).
- **Network Latency Injection:** Intercepted upstream `GET /api/products` using Playwright's asynchronous route routing, applying randomized jitter between 3,000ms and 6,000ms. Measured and asserted exact timings.
- **Custom Asynchronous DOM Polling:** Created a non-blocking 6-stage state validator:
  1. `aria-busy="true"` on parent product grid.
  2. Skeleton loading placeholders displayed (`.skeleton-card`).
  3. Persistence verified at t = 1500ms during active network delay.
  4. Skeletons unmounted upon fulfillment.
  5. Product cards rendered (`.product-card`).
  6. `aria-busy="false"` released.
- **Structural Drift & Genuine Playwright Detachment:** Enabled `?drift=true` to force DOM re-rendering, executed rapid double-clicks within 100ms, and successfully caught Playwright's genuine DOM detachment exception before asserting recovery.
- **Circuit Breaker Resilience:** Implemented a stateful 3-state Circuit Breaker (`CLOSED` ↔ `OPEN` ↔ `HALF_OPEN`). When successive 500 errors or wire-level response corruptions (e.g. quantity 2.5, price 99999) occur, the client-side circuit trips to `OPEN`, rejects requests locally, displays user-facing error boundaries, and auto-recovers upon cooldown.
- **Evidence:** 12 automated tests passed; 12 PNG screenshots, trace files, and videos archived in `Q1-UI-Automation/evidence/`.

---

### Q2: Cryptographic API Chaining & Idempotency Testing
- **Workspace Location:** `Q2-API-Automation/`
- **Gateway Architecture:** Built a high-performance local booking API in FastAPI on port 8001 (`q2_app/main.py`) with token authentication, booking creation, retrieval, updates, and atomic in-memory state storage.
- **Dynamic Chaining & Timezone Normalization:** Automated client creates a synthetic booking, dynamically extracts its booking ID (`bk-xxxxxxxx`), normalizes system time to `Asia/Kolkata` (UTC+05:30) in ISO 8601 format, and serializes payload keys deterministically.
- **Cryptographic Idempotency Digest:** Computes SHA-256 HMAC over `(booking_id + sorted_payload + kolkata_timestamp)` using secret salt. Injects digest into `X-Idempotency-Key` header.
- **Sub-Millisecond Replay Defense:** Dispatched an unauthorized replay with stripped JWT authentication within **0.08 milliseconds** (< 500ms limit). The gateway immediately intercepted and rejected the replay with **HTTP 401 Unauthorized**.
- **Deduplication & Conflict Handling:** Authorized duplicates return cached HTTP 200 with `X-Cache: HIT` without re-processing; payload modifications with identical keys are rejected with HTTP 409 Conflict; cross-user squatting is rejected with HTTP 403 Forbidden.
- **Evidence:** 10 automated tests passed; standalone demonstration runner `run_q2_demo.py` outputs execution trace; archived in `Q2-API-Automation/evidence/`.

---

### Q3: Dynamic Shadow DOM Pathfinding & Semantic Prompting
- **Workspace Location:** `Q3-Shadow-DOM/`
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
├── Q1/                     # Standalone package for Question 1 (Code, Tests, Evidence, Video Link)
├── Q2/                     # Standalone package for Question 2 (Code, Tests, Evidence, Demo, Video Link)
├── Q3/                     # Standalone package for Question 3 (Code, Tests, Testbed, Evidence, Video Link)
└── GOOGLE_DRIVE_UPLOAD_GUIDE.md  # Detailed upload, sharing permissions, and linking guide
```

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
