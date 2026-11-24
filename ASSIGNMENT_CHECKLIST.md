# Frugal Testing × BuildNexTech: Master Assignment Checklist & Audit Tracker

This checklist tracks every question, technical constraint, deliverable, score allocation, verification metric, and submission requirement from the official assignment PDF: `Assignment_3_-_AI-Native_Software_Engineer_Intern_(Development,_Testing_&_GenAI)_(1).pdf`.

---

## 1. Score Allocation & Structural Overview

| Section | Focus Area | Questions | Marks | Primary Deliverables | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Section 0** | Pre-Evaluation Disclosures & Alignment | 6 Alignment Questions | Mandatory Prerequisite | Written confirmations (Bond, Stipend, Relocation, Motivation) | **Drafted** |
| **Section A: Q1** | UI Race Conditions & Multi-Modal Regressions | Q1.1 – Q1.4 | 15 Points | FrugalMart sandbox, Playwright suite (12 tests), Circuit Breaker, Cart Mutator, Traces & Logs | **100% Complete (12/12 Passed)** |
| **Section A: Q2** | Cryptographic API Chaining & Idempotency Testing | Q2.1 – Q2.4 | 4 Points | FastAPI booking gateway, SHA-256 keying, Replay attack test (<500ms), 10 automated tests, Demo script | **100% Complete (10/10 Passed)** |
| **Section A: Q3** | Dynamic Shadow DOM Pathfinding & Semantic Prompting | Q3.1 – Q3.2 | 1 Point | Nested closed/open Shadow DOM piercing script, accessibility tree CoT system prompt, local testbed & tests | **In Progress** |
| **Section B** | Core Competencies, AI Reasoning & Scenarios | Q4 – Q20 | 70 Points (14 × 5 pts) | 17 technical scenario answers + 4 behavioral decisions (max 150 words each) | **In Progress** |
| **Q21** | Professional Technical Article | Q21 | 5 Points | 750–1500 word engineering article with real architectural trade-offs | **In Progress** |
| **Q22** | Profile & Technical Portfolio Compilation | Q22.1 – Q22.2 | Prerequisite & Compliance | Structured candidate profile, repository links, social media engagement checklist | **In Progress** |
| **Q23** | Video Evaluation Presentation (Video CV) | Q23 | 5 Points | 2–3 minute video presentation script & Google Drive link placeholder | **In Progress** |
| **Master Doc** | Final Unified PDF Submission | All | Evaluation Prerequisite | Unified master document named `<Candidate>_<College>_<Roll>.pdf` | **In Progress** |

---

## 2. Section A: Practical Anti-AI Engineering & Automation (20 Points)

### Question 1: UI Race Conditions & Multi-Modal Visual Regressions (15 Points)
- **Target Application:** Controlled fashion marketplace sandbox (`FrugalMart` on `http://127.0.0.1:8000`).
- **Sub-Requirements:**
  1. [x] **Network Latency Injection:** Programmatic route interception on `**/api/products*` injecting 3,000 ms to 6,000 ms delay. Measured and logged.
  2. [x] **Anti-AI State Polling Constraint:** Zero static sleeps (`time.sleep`, `wait_for_timeout`). Custom async polling asserting `aria-busy="true"` persistence and skeleton cards layout transition to `aria-busy="false"`.
  3. [x] **The Flakiness Trap:** Rapid double-click within < 100 ms of skeleton removal. Genuine Playwright DOM detachment caught (`Element is not attached to the DOM`, Selenium `StaleElementReferenceException` equivalent).
  4. [x] **Explicit Circuit Breaker:** Implemented `CLOSED` ↔ `OPEN` ↔ `HALF_OPEN` state machine with fresh element resolution, bounded retries (3), and safe failure containment.
  5. [x] **Cart Mutator State:** Network proxy interception of `PUT /api/cart/items/{id}/quantity` injecting fractional quantity (`2.5`) and price mismatch (`99999`).
  6. [x] **Defensive Error Boundary:** Verified frontend rejection, accessible alert banner mount (`#cart-error-banner`, `role="alert"`), state rollback/preservation (`1`), and clean server reconciliation (`2`).
  7. [x] **Complete Sequential E2E Master Test:** Full workflow executed end-to-end.
- **Automated Tests:** 12 passed in ~64s (`Q1-UI-Automation/tests/`).
- **Evidence Files:** 12 PNG screenshots, `q1_execution_log.json`, `q1_cart_mutation_log.json`, `trace_q1_race_recovery.zip`, `trace_q1_cart_mutator.zip`.
- **Status:** **100% COMPLETE & VERIFIED** (Git commit `5a6556c`).

---

### Question 2: Cryptographic API Chaining & Idempotency Testing (4 Points)
- **Target Application:** Localized booking gateway (`127.0.0.1:8001`).
- **Sub-Requirements:**
  1. [x] **Local Booking API:** FastAPI server with bearer auth, `POST /booking`, `GET /booking/{id}`, `PUT /booking/{id}`, and `GET /health`.
  2. [x] **Chaining with Dynamic Mutation:** `POST /booking` creates resource; booking ID dynamically captured (zero hardcoding).
  3. [x] **Cryptographic Idempotency Generation:** SHA-256 over raw JSON payload bytes combined with localized Asia/Kolkata ISO timestamp (`+05:30`).
  4. [x] **The Security Pivot:** Re-submit identical PUT within 500 ms with authentication token stripped while keeping exact same payload and key.
  5. [x] **High-Resolution Timing:** Monotonic microsecond timing via `time.perf_counter()`. Measured: **0.04 ms – 0.10 ms** (strictly `< 500 ms`).
  6. [x] **Security Gate Assertion:** Gateway blocks unauthenticated replay with **HTTP 401 Unauthorized** (never leaking cached 200).
  7. [x] **Deduplication Semantics:** Authorized duplicate request returns cached 200 without repeating mutation (`processing_count` remains 1).
  8. [x] **Conflict Rejection:** Conflicting payload with existing key rejected with **HTTP 409 Conflict**.
  9. [x] **Sequential Demonstration Script:** Standalone 9-step runner for video walkthrough (`run_q2_demo.py`).
- **Automated Tests:** 10 passed in ~1.8s (`Q2-API-Automation/tests/`).
- **Evidence Files:** `q2_execution_log.json`, `q2_security_audit_log.json`, `q2_demo_output.txt`.
- **Status:** **100% COMPLETE & VERIFIED** (Git commit `e53fbf8`).

---

### Question 3: Dynamic Shadow DOM Pathfinding & Semantic Prompting (1 Point)
- **Target Application:** Local web component testbed reproducing nested closed-to-open Shadow DOM and iframe.
- **Architecture from PDF Page 7:**
  ```html
  <main-application id="app-root">
    #shadow-root (closed)
    <payment-gateway class="secure-module">
      #shadow-root (open)
      <iframe src="...">
        <button class="action-trigger" data-qa="dynamic-generated-uuid">Authorize Ledger</button>
      </iframe>
    </payment-gateway>
  </main-application>
  ```
- **Sub-Requirements:**
  1. [ ] **Shadow DOM Piercing Script:** Raw vanilla JavaScript string that traverses from host down to the target button where IDs/data-qa change dynamically on every refresh. Must document closed Shadow DOM browser encapsulation handling (e.g. prototype hooking / authorized test instrumentation).
  2. [ ] **Chain-of-Thought (CoT) System Prompt:** Advanced prompt instructing an LLM to build locator strategies exclusively on non-visual accessibility mappings (`role`, `aria-checked`, `aria-live`), explicitly forbidding CSS classes or absolute XPaths.
  3. [ ] **Local Verification Testbed:** Interactive HTML/JS page + Playwright test verifying dynamic UUID changes do not break pathfinding.
  4. [ ] **Documentation & Evidence:** `Q3-Shadow-DOM/README.md`, screenshots, and execution logs.
- **Status:** **IN PROGRESS**.

---

## 3. Section B: Core Competencies, AI Reasoning & Scenarios (70 Points)

Every question requires a technical, data-justified answer under the mandatory **150-word maximum depth**:

| Question | Focus Topic | Key Technical Artifact / Scenario | Target Word Limit | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Q4** | Architectural Critique: The "Hallucinating" Agentic Pipeline | Diagram on PDF Page 7: AI release pipeline creating false-positive approvals | $\le 150$ words | Pending |
| **Q5** | Log File Analysis: Memory Starvation | Crash log on PDF Page 8: V8 microtask backlog 27,450 inside `/v1/telemetry-processor` | $\le 150$ words | Pending |
| **Q6** | AI Code Safety Review & Prompt Refactoring | Code on PDF Page 8: Unparameterized SQL query `f"SELECT ... '{user_input_date}'"` | $\le 150$ words | Pending |
| **Q7** | Flaky Test Code Review & Synchronization | Snippet on PDF Page 9: `Thread.sleep(8000)`, brittle presence check & refresh | $\le 150$ words | Pending |
| **Q8** | Systems Concurrency & DB Pool Starvation | Error on PDF Page 9: `HikariPool-1 - Connection is not available (15000ms)` | $\le 150$ words | Pending |
| **Q9** | Operational Ambiguity: CSS Canvas Blank-Out | Scenario on PDF Page 9: Runtime CSS-in-JS crash causing blank page without HTTP error | $\le 150$ words | Pending |
| **Q10** | Next-Gen Agentic Loops: Autonomic Escapes | Scenario on PDF Page 10: Autonomous agent creating 40 hotfix branches in 12 min | $\le 150$ words | Pending |
| **Q11** | Test Selection Engines & Code Impact Metrics | Scenario on PDF Page 10: 80 PRs/day, 2500 tests/commit queue bottleneck | $\le 150$ words | Pending |
| **Q12** | Self-Healing Mechanics: Dangerous Mappings | Scenario on PDF Page 10: Fuzzy locator clicks `.btn-danger` deleting cluster | $\le 150$ words | Pending |
| **Q13** | Model Context Protocol (MCP) Secure Tool Architecture | Schema on PDF Page 11: Insecure `execute_terminal_command` schema refactoring | $\le 150$ words + JSON | Pending |
| **Q14** | Systems Scalability: Massive Triage Spikes | Scenario on PDF Page 11: Spike of 20,000 parallel test failure payloads in 30s | $\le 150$ words | Pending |
| **Q15** | Distributed Tracing & Span Analysis | Trace on PDF Page 12: InventoryDB UPDATE lock wait timeout (1315ms) | $\le 150$ words | Pending |
| **Q16** | Cognitive Prompt Critiques: Refinement Failure | Sequence on PDF Page 12: Developer regex conversational degradation | $\le 150$ words + Prompt | Pending |
| **Q17** | Quality Engineering Blueprint: Allocations | Scenario on PDF Page 13: Continuous QA for HIPAA-compliant wearable data platform | $\le 150$ words | Pending |
| **Q18** | OpenAPI Schema Validation & Boundary Exploitation | YAML on PDF Page 13: `/api/v1/user/account-provision: post` | $\le 150$ words | Pending |
| **Q19** | Automated Test Sign-Off Gates | Scenario on PDF Page 13: AI-Native Sign-Off Gate rules engine & metric weighting | $\le 150$ words | Pending |
| **Q20** | Observability Loops: Adaptive Feedback | Scenario on PDF Page 14: Funneling APM runtime telemetry into chaos/stress testing | $\le 150$ words | Pending |
| **Situation A** | Behavioral Profile: Undocumented Legacy Crash | PDF Page 14: Module crashes 4h before release | Choice + Reason | Pending |
| **Situation B** | Behavioral Profile: Agent Alignment Conflicts | PDF Page 14: Agent writes non-standard high-coverage code | Choice + Reason | Pending |
| **Situation C** | Behavioral Profile: Technical Ambiguity vs Speed | PDF Page 14: Ambiguous real-time analytics feature | Choice + Reason | Pending |
| **Situation D** | Behavioral Profile: Code-Coverage Divergence | PDF Page 15: 95% coverage quota leading to superficial tests | Choice + Reason | Pending |

---

## 4. Section B: Deliverables & Presentation Compliance (10 Points)

### Question 21: Professional Technical Article Task (5 Points)
- **Selected Topic:** Topic A: *Architectural Chaos: Engineering Asynchronous Network Interception and Fault-Injection Frameworks inside Playwright CI/CD Pipelines*.
- **Word Count Requirement:** Strictly between **750 and 1,500 words**.
- **Deliverable File:** `submission/Q21_Technical_Article.md`.
- **Status:** **Pending Implementation**.

### Question 22: Profile & Technical Portfolio Compilation (Prerequisite)
- **Requirements:**
  1. Professional credentials table (Name, College, Roll No, LinkedIn, Resume Link, Repositories).
  2. Social Engagement Checklist (LinkedIn, Facebook, Instagram, YouTube, Website follow & interaction proofs).
- **Deliverable Files:** `submission/Q22_Candidate_Information.md`, `submission/Q22_Social_Media_Checklist.md`.
- **Status:** **Pending Implementation**.

### Question 23: Video Evaluation Presentation (Video CV) (5 Points)
- **Requirements:**
  1. 2–3 minute professional video presentation script.
  2. Addresses 4 core prompts: Redefining AI-native engineer role, complex system failure experience, balancing GenAI without vulnerabilities, solving ambiguous problems from scratch.
  3. Google Drive shareable link placeholder.
- **Deliverable File:** `submission/video_guides/Q23_Personal_Video_Script.md`.
- **Status:** **Pending Implementation**.

---

## 5. Submission Guides & Folder Packaging

| Deliverable | Purpose | Path | Status |
| :--- | :--- | :--- | :--- |
| **Q1 Recording Guide** | Step-by-step video script & visual checkpoints for Q1 | `submission/video_guides/Q1_Recording_Guide.md` | Pending |
| **Q2 Recording Guide** | Step-by-step video script & visual checkpoints for Q2 | `submission/video_guides/Q2_Recording_Guide.md` | Pending |
| **Q3 Recording Guide** | Step-by-step video script & visual checkpoints for Q3 | `submission/video_guides/Q3_Recording_Guide.md` | Pending |
| **Google Drive Package** | Ready-to-upload structured folders (Q1, Q2, Q3) | `submission/google_drive/` | Pending |
| **Google Drive Upload Guide** | Instructions for setting permissions and obtaining links | `submission/google_drive/GOOGLE_DRIVE_UPLOAD_GUIDE.md` | Pending |
| **Master Submission Doc** | Consolidated document matching official PDF format | `submission/Master_Submission_Document.md` | Pending |
| **Draft PDF** | Rendered review PDF (`<Candidate>_<College>_<Roll>_DRAFT.pdf`) | `submission/` | Pending |
| **Student Guide** | Plain-language walkthrough of the assignment and interview prep | `submission/PROJECT_EXPLANATION.md` | Pending |
| **Final Manual Checklist** | Clear step-by-step remaining tasks for candidate | `submission/FINAL_SUBMISSION_CHECKLIST.md` | Pending |

