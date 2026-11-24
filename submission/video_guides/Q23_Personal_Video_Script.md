# Q23. Video Evaluation Presentation (Video CV) Script

**Evaluation Component:** Question 23 — Candidate Video Presentation  
**Target Duration:** Exactly 2 to 3 minutes (120 to 180 seconds)  
**Speaking Pace:** Confident, natural, conversational (~130 words per minute)  
**Format:** Direct to camera recording (Loom, OBS Studio, or smartphone)  

> **[Candidate Review Required]** Review and practice this speaking script. Replace candidate placeholders marked with `[Insert ...]` with your own experiences.

---

## Structure & Timing Breakdown

| Section | Target Duration | Topic Addressed |
| :--- | :---: | :--- |
| **Introduction** | 0:00 – 0:20 (20s) | Name, college, degree, graduation year |
| **Prompt 1: Redefining the AI-Native Engineer** | 0:20 – 0:55 (35s) | Transition from manual test writing to autonomous system design |
| **Prompt 2: Complex Project & Undocumented Behaviors** | 0:55 – 1:35 (40s) | Q1/Q3 technical challenges (closed shadow DOM, race conditions) |
| **Prompt 3: Balancing AI Acceleration & Code Safety** | 1:35 – 2:10 (35s) | Schema constraints, independent validation gates, least privilege |
| **Prompt 4: Engineering Without AI & Ambiguity** | 2:10 – 2:40 (30s) | First-principles debugging, network tracing, reproducible sandboxes |
| **Confirmations & Closing** | 2:40 – 2:55 (15s) | 36-month commitment, Gachibowli relocation, stipend & CTC |

---

## Verbatim Speaking Script

### [0:00 - 0:20] Introduction
> *"Hello! My name is **[Insert Candidate Full Name]**, and I am pursuing my **[Insert Degree, e.g., B.Tech in Computer Science]** at **[Insert College Name]**, graduating in **[Insert Year, e.g., 2025/2026]**. I am excited to present my perspective and technical solutions for the Frugal Testing × BuildNexTech AI-Native Software Engineer Intern role."*

### [0:20 - 0:55] Prompt 1: Redefining the Role of an AI-Native Software Engineer
> *"When AI can instantly generate functional code and test scripts, the value of a software engineer shifts from syntax production to architectural governance. An AI-Native Software Engineer is not a passive prompt-writer; they are an engineering architect who designs independent validation gates, property-based tests, and system boundaries.*
> 
> *As demonstrated in Section B, relying blindly on AI to generate assertions from developer code creates an echo chamber where flawed implementations pass silently. The true role of the AI-native engineer is to establish semantic ground truth, detect emergent distributed failures, and ensure deterministic reliability."*

### [0:55 - 1:35] Prompt 2: Overcoming Undocumented System Behaviors & Flaky Networks
> *"In this assignment, I tackled two major undocumented and volatile engineering challenges:*
> 
> *First, in Question 1, real-world network latency (3000 to 6000 milliseconds) caused microsecond DOM detachment exceptions when users clicked size selectors within 100 milliseconds of skeleton removal. Instead of using brittle static sleeps, I engineered a 6-stage asynchronous DOM state poller and an automated Circuit Breaker that recovered from corrupted wire responses without data loss.*
> 
> *Second, in Question 3, W3C standards strictly encapsulate closed Shadow DOM boundaries, returning null to external automation. I engineered an authorized client-side instrumentation hook and a recursive heuristic traverser that penetrated closed shadow roots and cross-document iframes using accessible roles rather than brittle UUID selectors."*

### [1:35 - 2:10] Prompt 3: AI Acceleration Without Security Vulnerabilities
> *"I balance AI acceleration with code safety by enforcing three strict engineering practices:*
> 
> *First, least-privilege prompting: As designed in Question 6 and 13, I restrict AI outputs to parameterized operations and bounded schemas, eliminating SQL injection and arbitrary command execution.*
> *Second, independent verification: I never let AI evaluate its own implementation; test generation must derive from OpenAPI schemas and business specifications, not source code ASTs.*
> *Third, automated static analysis: Every AI-suggested change must pass strict type checkers, linters, and mutation test gates before reaching staging."*

### [2:10 - 2:40] Prompt 4: Tackling Technical Ambiguity from First Principles
> *"If modern generative AI were completely unavailable, my approach to ambiguous engineering problems rests on first-principles scientific debugging:*
> 
> *First, isolate the failure in a controlled local sandbox with deterministic mocks.*
> *Second, inspect runtime telemetry—tracing network sockets, thread dumps, and database connection pool metrics (like HikariCP wait queues in Question 8).*
> *Third, formulate testable hypotheses, construct minimal reproducible test fixtures, and iteratively verify edge cases before writing production code."*

### [2:40 - 2:55] Confirmations & Closing
> *"Finally, I confirm my full consent to the 36-month service agreement (including the 12-month internship), my acceptance of the ₹20,000 monthly stipend and ₹6.0 LPA full-time CTC, and my 100% readiness to relocate to Gachibowli, Hyderabad.*
> 
> *Thank you for your time, and I look forward to speaking with the engineering team!"*

---

## Candidate Recording Checklist
- [ ] Record in a well-lit, quiet environment.
- [ ] Confirm recording time is between **2:15 and 2:55 minutes**.
- [ ] Upload video to Google Drive / Loom / YouTube (Unlisted).
- [ ] Ensure permissions are set to **"Anyone with the link can view"**.
- [ ] Insert link into `submission/Q22_Candidate_Information.md` and `submission/Master_Submission_Document.md`.
