# Final Compliance Audit — AI-Native Software Engineer Intern Submission

This audit verifies [FINAL_SUBMISSION_EDITABLE.docx](file:///D:/Frugal%20Testing/Frugal-Testing-Assignment/submission/FINAL_SUBMISSION_EDITABLE.docx) and [FINAL_SUBMISSION_DRAFT.pdf](file:///D:/Frugal%20Testing/Frugal-Testing-Assignment/submission/FINAL_SUBMISSION_DRAFT.pdf) line by line against the official 16-page assignment PDF.

---

## 1. Document Structure & Mandatory Compliance Matrix

| Requirement | PDF Reference | Verification Finding | Status |
| :--- | :---: | :--- | :---: |
| **Document Section Sequence** | Pages 3–16 | Follows exact order: Candidate Identification header block → `Section 0` → `Section A` → `Section B` (`Q1` Cart Justification + `Q4–Q20`) → `Behavioral & Fit Evaluation` → `Q21` → `Q22` → `Q23` at the very end. Zero extra cover pages, abstracts, TOCs, or trailing appendices. | **COMPLETE** |
| **Unified Submission Format** | Page 3 | Generated both editable `FINAL_SUBMISSION_EDITABLE.docx` and Word-exported 14-page A4 `FINAL_SUBMISSION_DRAFT.pdf` matching content/layout. | **COMPLETE** |
| **Final PDF Naming Convention** | Page 3 | Must be renamed by candidate to `<Name_of_Candidate>_<CollegeName>_<Roll_Number>.pdf` after filling placeholders and screenshots. | **CANDIDATE INPUT REQUIRED** |
| **Candidate Identification** | Page 3 | Top block contains highlighted placeholders for Full Name, College, Degree & Branch, Roll Number, Email, Phone, and target PDF filename. | **CANDIDATE INPUT REQUIRED** |
| **Section 0 (All 6 Questions)** | Pages 4–5 | All 6 verbatim questions answered cleanly with 12-month internship, ₹20,000 stipend (₹15,000 fixed + ₹5,000 retention = ₹60,000), ₹6 LPA PPO (₹5 LPA fixed + ₹1 lakh retention), 36-month bond, ₹3 lakh bond break, 3-month notice period, and Hyderabad relocation. Candidate confirmation & exact ₹1 lakh PPO retention terms flagged in yellow. | **CANDIDATE INPUT REQUIRED** |
| **Section A Exact Layout (Q1, Q2, Q3)** | Page 3 | Reproduces exact PDF page 3 question titles, `Google Drive Folder Link:` labels, and verbatim `Folder Contents:` statements without code listings, long descriptions, or GitHub link substitutions. Three separate yellow-highlighted Google Drive placeholders ready for candidate URLs. | **CANDIDATE INPUT REQUIRED** |
| **Section B: Q1 Cart Mutation Justification** | Page 6 | Dedicated subsection `Q1 — Cart Mutation: Technical Justification` at the start of Section B (118 words `<= 150`), explaining `PUT /quantity` wire mutation to `2.5`, `validateCartPayload()`, `#cart-error-banner`, preserved UI state (`qty=1`, `₹2,499`), client-side fallback vs backend `qty=2`, and `Reconcile Cart` recovery. | **COMPLETE** |
| **Section B: Q4–Q20 (All 17 Questions)** | Pages 7–14 | All 17 numbered questions preserved without renumbering, covering all subquestions, diagrams/logs/schemas (Q4, Q5, Q6, Q7, Q8, Q13 JSON, Q15 OpenTelemetry span trace, Q16 CoT/Few-Shot prompt, Q17 6 layers, Q18 OpenAPI YAML schema), and rewritten code/schemas/prompts. Audited word range: 90–146 words (`<= 150` each). | **COMPLETE** |
| **Behavioral & Fit Evaluation (Situations A–D)** | Pages 14–15 | Exact heading; includes only single selected choice number + verbatim PDF statement for Situations A (`i`), B (`i`), C (`ii`), D (`i`), highlighted `[CANDIDATE TO CONFIRM SELECTION]`, without lengthy commentary. | **CANDIDATE INPUT REQUIRED** |
| **Q21 Technical Article** | Page 15 | Topic A (*Architectural Chaos...*) embedded in full inside the primary document; 1,374 tokens (1,085 prose words excluding fenced code blocks), cleanly within 750–1,500 words; benchmark/test references aligned strictly with verified `Q1-UI-Automation/tests/` behavior. Author name placeholder highlighted yellow. | **COMPLETE** (Author name: **CANDIDATE INPUT REQUIRED**) |
| **Q22.1 Profile & Portfolio Links** | Page 15 | Includes `https://github.com/akriti1305` and repo link `https://github.com/akriti1305/Frugal-Testing-Assignment` with yellow `[VERIFY REPOSITORY VISIBILITY — PRIVATE OR PUBLIC]`, plus yellow placeholders for Full Name, LinkedIn, Resume PDF, coding profiles, and project links. | **CANDIDATE INPUT REQUIRED** |
| **Q22.2 Social Engagement (10 Entries)** | Page 16 | All 10 required entries (LinkedIn: Frugal Testing, Rupesh Garg, Bharti Garg, BuildNexTech, Newsletter; Facebook; Instagram; YouTube; Official Websites: Frugal Testing & BuildNexTech) ordered identically with clickable URLs and yellow screenshot placeholders. Genuine screenshots missing locally in `submission/evidence/social_media/`. | **MISSING** (Candidate to capture & insert 10 screenshots) |
| **Q23 Video Evaluation Presentation (Video CV)** | Pages 4, 16 | Exact heading placed as the very last section of the document with yellow placeholder `[INSERT Q23 PERSONAL VIDEO CV GOOGLE DRIVE LINK]`. Zero internal recording scripts or post-Q23 appendices included. | **CANDIDATE INPUT REQUIRED** |

---

## 2. Verification of Standalone Google Drive Packages (`submission/google_drive/`)

| Package | Contents Verified | Cache / Credential Hygiene | Upload & Permission Status |
| :--- | :--- | :--- | :--- |
| `submission/google_drive/Q1/` | 58 files synced identically with `Q1-UI-Automation/`: `app/` (8 product images, JS/CSS/HTML), `async_poller.py`, `circuit_breaker.py`, `run_q1_live_demo.py`, 3 test files (`tests/`), 13 screenshots + 2 JSON logs + 2 trace zips (`evidence/`), `requirements.txt`, `README.md`, `VIDEO_LINK.txt`. | `__pycache__` / `.pytest_cache` removed; no `.venv`, `.env`, or secrets. | **VERIFICATION REQUIRED** (Candidate to add locally recorded Q1 workflow video, upload folder to Google Drive, and set *Anyone with the link can view*) |
| `submission/google_drive/Q2/` | 14 files synced identically with `Q2-API-Automation/`: `q2_app/` (`main.py`, `models.py`, `__init__.py`), `crypto_utils.py`, `run_q2_demo.py`, 2 test files (`tests/`), refreshed JSON/text evidence (`evidence/`), `requirements.txt`, `README.md`, `VIDEO_LINK.txt`. | `__pycache__` removed; tokens masked; no `.venv` or secrets. | **VERIFICATION REQUIRED** (Candidate to add locally recorded Q2 workflow video, upload folder to Google Drive, and set *Anyone with the link can view*) |
| `submission/google_drive/Q3/` | 11 files synced identically with `Q3-Shadow-DOM/`: `testbed/index.html`, `shadow_pierce.js`, `cot_accessibility_prompt.md`, `tests/test_q3_shadow_dom.py`, refreshed screenshots + JSON log (`evidence/`), `requirements.txt`, `README.md`, `VIDEO_LINK.txt`. | `__pycache__` removed; no `.venv` or secrets. | **VERIFICATION REQUIRED** (Candidate to add locally recorded Q3 workflow video, upload folder to Google Drive, and set *Anyone with the link can view*) |

---

## 3. Genuine Remaining Candidate Blockers Before Placement Submission

1. **Candidate Personal & Contractual Inputs:** Replace all yellow `[INSERT ...]` / `[CANDIDATE TO CONFIRM ...]` placeholders in `FINAL_SUBMISSION_EDITABLE.docx`, verify GitHub repository visibility (`Private` vs `Public`), and confirm retention terms + Situations A–D selections.
2. **Google Drive Uploads & Permissions:** Upload `Q1/`, `Q2/`, `Q3/` folders with their respective combined workflow videos, plus the Q23 Video CV and Resume PDF; set every shared link to **"Anyone with the link — Viewer"** and verify in an incognito browser.
3. **Social Engagement Screenshots (10 Entries):** Complete follows/subscriptions/engagement across all 10 URLs and embed the 10 genuine screenshots into `FINAL_SUBMISSION_EDITABLE.docx`.
4. **Final Export & Rename:** Remove all remaining placeholders and yellow highlights, re-export a single unified PDF from Word, and rename it `<Name_of_Candidate>_<CollegeName>_<Roll_Number>.pdf`.
