# Frugal Testing × BuildNexTech: Master Assignment Checklist & Audit Tracker

This checklist tracks every question, technical constraint, deliverable, score allocation, verification metric, and submission requirement from the official assignment PDF: `Assignment_3_-_AI-Native_Software_Engineer_Intern_(Development,_Testing_&_GenAI)_(1).pdf`.

---

## 1. Score Allocation & Structural Overview

| Section | Focus Area | Questions | Marks | Primary Deliverables | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Section 0** | Pre-Evaluation Disclosures & Alignment | 6 Alignment Questions | Mandatory Prerequisite | Written confirmations (Bond, Stipend, Relocation, Motivation) in `submission/Section_0.md` | **100% Complete** |
| **Section A: Q1** | UI Race Conditions & Multi-Modal Regressions | Q1.1 – Q1.4 | 15 Points | FrugalMart sandbox, Playwright suite (12 tests), Circuit Breaker, Cart Mutator, Traces & Logs | **100% Complete (12/12 Passed)** |
| **Section A: Q2** | Cryptographic API Chaining & Idempotency Testing | Q2.1 – Q2.4 | 4 Points | FastAPI booking gateway, SHA-256 keying, Replay attack test (<500ms), 10 automated tests, Demo script | **100% Complete (10/10 Passed)** |
| **Section A: Q3** | Dynamic Shadow DOM Pathfinding & Semantic Prompting | Q3.1 – Q3.2 | 1 Point | Nested closed/open Shadow DOM piercing script, accessibility tree CoT system prompt, local testbed & tests | **100% Complete (3/3 Passed)** |
| **Section B** | Core Competencies, AI Reasoning & Scenarios | Q4 – Q20 | 70 Points (14 × 5 pts) | 17 technical scenario answers + 4 behavioral decisions (strictly $\le 150$ words each) | **100% Complete (21/21 Audited)** |
| **Q21** | Professional Technical Article | Q21 | 5 Points | 750–1500 word engineering article (1,444 words) with real architectural trade-offs | **100% Complete** |
| **Q22** | Profile & Technical Portfolio Compilation | Q22.1 – Q22.2 | Prerequisite & Compliance | Structured candidate profile, repository links, social media engagement checklist | **100% Complete** |
| **Q23** | Video Evaluation Presentation (Video CV) | Q23 | 5 Points | 2–3 minute video presentation script (`submission/video_guides/Q23_Personal_Video_Script.md`) | **100% Complete** |
| **Master Doc** | Final Unified PDF Submission | All | Evaluation Prerequisite | Unified master document and draft PDF (`submission/Name_of_Candidate_CollegeName_Roll_Number_DRAFT.pdf`) | **100% Complete** |

---

## 2. Section A: Practical Engineering & Automation (20 Points)

### Question 1: UI Race Conditions & Multi-Modal Visual Regressions (15 Points)
- **Target Application:** Controlled fashion marketplace sandbox (`FrugalMart` on `http://127.0.0.1:8000`).
- **Sub-Requirements & Verification:**
  1. [x] **Network Latency Injection:** Programmatic route interception on `GET /api/products` injecting 3,000 ms to 6,000 ms delay. Measured and logged ($t \approx 3,050\text{ms}-4,280\text{ms}$).
  2. [x] **Anti-AI State Polling Constraint:** Zero static sleeps (`time.sleep`, `wait_for_timeout`). Custom async polling asserting `aria-busy="true"` persistence and skeleton cards layout transition to `aria-busy="false"`.
  3. [x] **The Flakiness Trap:** Rapid double-click within < 100 ms of skeleton removal. Genuine Playwright DOM detachment caught (`Element is not attached to the DOM`, Selenium `StaleElementReferenceException` equivalent).
  4. [x] **Circuit Breaker Pattern:** Stateful 3-state Circuit Breaker (`CLOSED` $\rightarrow$ `OPEN` $\rightarrow$ `HALF_OPEN`) with cooldown timer (5000ms), error boundaries, and self-healing.
  5. [x] **Cart Mutator State & Wire-Level Corruption:** Intercepted cart quantity update API response, injected corrupt floating-point quantity (`2.5`) and mismatched price (`99999`), verified UI error boundary and cached state rollback.
  6. [x] **Automated Test Results:** 12/12 tests passing (`pytest Q1-UI-Automation/tests -v`).

### Question 2: Cryptographic API Chaining & Idempotency Testing (4 Points)
- **Target Application:** Controlled local booking API on `http://127.0.0.1:8001` (`Q2-API-Automation/q2_app/main.py`).
- **Sub-Requirements & Verification:**
  1. [x] **Dynamic Entity Extraction:** Automatically extract booking ID (`bk-xxxxxxxx`) from `POST /booking` response.
  2. [x] **Cryptographic Idempotency Digest:** SHA-256 HMAC digest generated over `(booking_id + sorted_payload + kolkata_timestamp)` with ISO 8601 `Asia/Kolkata` (UTC+05:30) timestamping.
  3. [x] **Sub-Millisecond Unauthorized Replay Test:** Dispatched unauthorized replay with stripped auth headers within **0.08 ms** (< 500 ms constraint). Verified HTTP 401 Unauthorized rejection.
  4. [x] **Idempotent Caching:** Authorized duplicates return cached HTTP 200 with `X-Cache: HIT`, incrementing the processing counter exactly once.
  5. [x] **Conflict & Security Guards:** Modified payloads with identical key rejected with HTTP 409 Conflict; cross-user squatting rejected with HTTP 403 Forbidden.
  6. [x] **Automated Test Results:** 10/10 tests passing (`pytest Q2-API-Automation/tests -v`); demo script `run_q2_demo.py` operational.

### Question 3: Dynamic Shadow DOM Pathfinding & Semantic Prompting (1 Point)
- **Target Application:** Multi-tier web component testbed on `http://127.0.0.1:8002` (`Q3-Shadow-DOM/testbed/index.html`).
- **Sub-Requirements & Verification:**
  1. [x] **Closed Shadow DOM Instrumentation:** Monkey-patch on `Element.prototype.attachShadow` preserving closed shadow root references.
  2. [x] **Cross-Document Iframe Piercing:** Recursive traverser navigating `#app-root` (closed shadow root) $\rightarrow$ `<payment-gateway>` (open shadow root) $\rightarrow$ `<iframe>` $\rightarrow$ target button.
  3. [x] **Semantic Heuristic Pathfinding:** Evaluates candidates via role and accessible name matching without brittle UUID selectors.
  4. [x] **7-Stage Chain-of-Thought (CoT) Prompt:** System prompt for autonomous LLMs (`cot_accessibility_prompt.md`).
  5. [x] **Automated Test Results:** 3/3 tests passing (`pytest Q3-Shadow-DOM/tests -v`).

---

## 3. Section B: Core Competencies, AI Reasoning & Scenarios (70 Points)

- **Mandatory Constraint:** Maximum 150 words per question / scenario.
- **Audit Verification:** All 21 items audited in `submission/Section_B_Word_Count_Audit.md` — **100% PASSED** (ranges from 48 to 128 words).

| ID | Title / Scenario | Marks | Word Count | Status |
| :--- | :--- | :---: | :---: | :---: |
| **Q4** | Architectural Critique: The "Hallucinating" Agentic Pipeline | 5 Pts | 118 | ✅ Compliant |
| **Q5** | Log File Analysis: Asynchronous Processing Memory Starvation | 5 Pts | 110 | ✅ Compliant |
| **Q6** | AI Code Safety Review & Prompt Refactoring | 5 Pts | 113 | ✅ Compliant |
| **Q7** | Flaky Test Code Review & Asynchronous Synchronization | 5 Pts | 90 | ✅ Compliant |
| **Q8** | Systems Concurrency & DB Pool Starvation | 5 Pts | 120 | ✅ Compliant |
| **Q9** | Operational Ambiguity: The CSS Canvas Blank-Out | 5 Pts | 121 | ✅ Compliant |
| **Q10** | Next-Generation Agentic Loops: Handling Autonomic Escapes | 5 Pts | 128 | ✅ Compliant |
| **Q11** | Test Selection Engines & Code Impact Metrics | 5 Pts | 123 | ✅ Compliant |
| **Q12** | Self-Healing Mechanics: Preventing Dangerous Mappings | 5 Pts | 113 | ✅ Compliant |
| **Q13** | Model Context Protocol (MCP) Secure Tool Architecture | 5 Pts | 99 | ✅ Compliant |
| **Q14** | Systems Scalability: Handling Massive Triage Spikes | 5 Pts | 111 | ✅ Compliant |
| **Q15** | Distributed Tracing & Transaction Span Analysis | 5 Pts | 128 | ✅ Compliant |
| **Q16** | Cognitive Prompt Critiques: The Refinement Loop Failure | 5 Pts | 107 | ✅ Compliant |
| **Q17** | Quality Engineering Blueprint: Multi-Layer Testing Allocations | 5 Pts | 122 | ✅ Compliant |
| **Q18** | OpenAPI Schema Validation & Boundary Exploitation | 5 Pts | 115 | ✅ Compliant |
| **Q19** | Automated Test Sign-Off Gates | 5 Pts | 117 | ✅ Compliant |
| **Q20** | Observability Loops: Adaptive Performance Feedback | 5 Pts | 116 | ✅ Compliant |
| **Sit A** | The Undocumented Legacy Crash | Behavioral | 60 | ✅ Compliant |
| **Sit B** | Autonomous AI Agent Alignment Conflicts | Behavioral | 51 | ✅ Compliant |
| **Sit C** | Technical Ambiguity vs. Speed to Market | Behavioral | 48 | ✅ Compliant |
| **Sit D** | The Code-Coverage Metric Divergence | Behavioral | 49 | ✅ Compliant |

---

## 4. Q21: Professional Technical Article (5 Points)
- [x] **Selected Topic:** Topic A — *Architectural Chaos: Engineering Asynchronous Network Interception and Fault-Injection Frameworks inside Playwright CI/CD Pipelines*.
- [x] **Word Count:** 1,444 words (Strictly between 750 and 1,500 words).
- [x] **Content:** Empirical data from Q1 and Q2, Mermaid sequence diagrams, state machines, code snippets, mathematical formulas, and 5 golden rules for CI/CD chaos testing.

---

## 5. Q22: Candidate Profile & Engagement Checklist
- [x] Standardized candidate template in `submission/Q22_Candidate_Information.md` with explicit `[Insert ...]` placeholders.
- [x] Social media engagement matrix in `submission/Q22_Social_Media_Checklist.md` with instructions for screenshot placement.

---

## 6. Q23: Video Evaluation Presentation (Video CV) (5 Points)
- [x] 2–3 minute speaking script created in `submission/video_guides/Q23_Personal_Video_Script.md`.
- [x] Dedicated recording guides for Q1, Q2, and Q3 walkthroughs in `submission/video_guides/`.

---

## 7. Local Google Drive Package & Master Submission PDF
- [x] Standalone folders for Google Drive upload in `submission/google_drive/Q1`, `Q2`, `Q3`.
- [x] Google Drive upload and sharing guide in `submission/google_drive/GOOGLE_DRIVE_UPLOAD_GUIDE.md`.
- [x] Master submission markdown dossier compiled: `submission/Master_Submission_Document.md` (61.8 KB).
- [x] Draft PDF generated via Playwright Chromium: `submission/Name_of_Candidate_CollegeName_Roll_Number_DRAFT.pdf` (546 KB).
- [x] Candidate guidance files: `submission/START_HERE.md`, `submission/FINAL_SUBMISSION_CHECKLIST.md`, and `submission/PROJECT_EXPLANATION.md`.
