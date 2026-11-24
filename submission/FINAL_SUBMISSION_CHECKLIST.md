# Final Submission Checklist

Before submitting your assignment to **Frugal Testing × BuildNexTech**, go through this checklist item by item to guarantee that no points are lost on administrative, formatting, or technical oversights.

> **CRITICAL REMINDER:** Do not submit the assignment without candidate review of all personal and contractual declarations, completing the four mandatory video recordings, and testing that all Google Drive links are accessible.

---

## 1. Automated Test Suites & Code Integrity
- [x] **Q1 Test Suite:** All 12 tests passing (`pytest Q1-UI-Automation/tests -v`).
- [x] **Q2 Test Suite:** All 10 tests passing (`pytest Q2-API-Automation/tests -v`).
- [x] **Q3 Test Suite:** All 3 tests passing (`pytest Q3-Shadow-DOM/tests -v`).
- [x] **Combined Regression:** All 25 tests passing in a single unified run (`pytest Q1-UI-Automation/tests Q2-API-Automation/tests Q3-Shadow-DOM/tests -v`).
- [x] **Git Repository Clean:** Virtual environment `.venv` excluded via `.gitignore`, clean git working tree.
- [x] **GitHub Remote Synced:** All local commits pushed to `https://github.com/akriti1305/Frugal-Testing-Assignment.git` on branch `main`.

---

## 2. Four Mandatory Video Recordings
The assignment instructions (PDF Pages 3, 4, 16) explicitly require four video recordings showing Output Window, Source Code, and GenAI Prompt History:
- [ ] **Recording 1: Q1 Walkthrough Video**
  - Displays: FrugalMart terminal execution, source code (`async_poller.py`, `circuit_breaker.py`), and GenAI prompt/debug history.
  - Guide: `submission/video_guides/Q1_Recording_Guide.md`
  - Link Placeholder: `[Candidate to Insert Q1 Video Walkthrough Link]`
- [ ] **Recording 2: Q2 Walkthrough Video**
  - Displays: `run_q2_demo.py` terminal execution, source code (`crypto_utils.py`, `q2_app/main.py`), and GenAI prompt/debug history.
  - Guide: `submission/video_guides/Q2_Recording_Guide.md`
  - Link Placeholder: `[Candidate to Insert Q2 Video Walkthrough Link]`
- [ ] **Recording 3: Q3 Walkthrough Video**
  - Displays: Multi-tier Shadow DOM testbed, terminal pytest execution, source code (`shadow_pierce.js`), and GenAI prompt history.
  - Guide: `submission/video_guides/Q3_Recording_Guide.md`
  - Link Placeholder: `[Candidate to Insert Q3 Video Walkthrough Link]`
- [ ] **Recording 4: Q23 Video Presentation (Video CV)**
  - Direct to camera, exactly 2 to 3 minutes, addressing all 4 official prompts.
  - Guide & Script: `submission/video_guides/Q23_Personal_Video_Script.md`
  - Link Placeholder: `[Candidate to Insert Q23 Video CV Link]`

---

## 3. Written Answers & Word Count Compliance
- [x] **Section B (Q4 to Q20):** All 17 technical scenario questions answered with high-caliber engineering precision.
- [x] **Behavioral Situations A to D:** All 4 organizational and engineering dilemma questions answered with clear choices and reasoning.
- [x] **Word Count Enforcement:** All 21 written items audited and verified strictly $\le 150$ words each (`submission/Section_B_Word_Count_Audit.md`).
- [x] **Q21 Technical Article:** High-depth article on Playwright network interception and chaos testing written and audited at 1,403 words (strictly within the 750–1,500 word limit).

---

## 4. Contractual Disclosures & Candidate Review
- [ ] **[Candidate Review Required] Section 0 Disclosures:** Confirm acceptance of 36-month service commitment (distinguishing the 12-month internship at ₹20,000/mo stipend from the 24-month post-conversion phase at ₹6.0 LPA CTC) and in-office relocation to Gachibowli, Hyderabad.
- [ ] **[Candidate Review Required] Personal Placeholders Filled:** Replace `[Candidate to Insert ...]` placeholders in `submission/Q22_Candidate_Information.md`:
  - Full Legal Name
  - College / University Name
  - Degree & Branch
  - Graduation Year
  - Roll Number / Student ID
  - Email Address & Phone Number
  - LinkedIn Profile URL & Resume Download Link
- [ ] **[Candidate Review Required] Social Media Checklist:** Complete social media follows/subscriptions on all 10 official channels (`submission/Q22_Social_Media_Checklist.md`) and place screenshots in `submission/evidence/social_media/`.

---

## 5. Google Drive Packages & File Naming
- [x] **Google Drive Packages Prepared:** Standalone folders `Q1/`, `Q2/`, `Q3/` generated in `submission/google_drive/` with code, tests, evidence, documentation, and `requirements.txt`.
- [ ] **Google Drive Folder Uploaded:** Upload `Q1`, `Q2`, `Q3` and your video files to a master Google Drive folder.
- [ ] **Sharing Permissions Verified:** General access set to **"Anyone with the link can view"**.
- [ ] **Link Inserted:** Pasted Google Drive shared link into `submission/Q22_Candidate_Information.md`.
- [ ] **Recompile Master PDF:** After updating placeholders, recompile the final documents:
  ```powershell
  .venv\Scripts\python.exe submission/compile_master.py
  .venv\Scripts\python.exe submission/generate_pdf.py
  ```
- [ ] **Rename Final PDF:** Rename `submission/Name_of_Candidate_CollegeName_Roll_Number_DRAFT.pdf` to the exact required naming convention:
  ```text
  <Name_of_Candidate>_<CollegeName>_<Roll_Number>.pdf
  ```
  *Example:* `Akriti_Kumari_NIT_Trichy_106121001.pdf`

---

## 6. Submission Finalization
- [ ] Verify GitHub repository is active: [https://github.com/akriti1305/Frugal-Testing-Assignment.git](https://github.com/akriti1305/Frugal-Testing-Assignment.git)
- [ ] Deliver the renamed PDF and repository links directly to your placement cell officer or official submission portal before the deadline.
