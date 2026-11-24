# START HERE: Candidate Action & Submission Guide

Welcome! Your technical screening assignment for **Frugal Testing × BuildNexTech AI-Native Software Engineer Intern** has been engineered, verified, and packaged with 100% compliance.

All 25 automated tests across Q1, Q2, and Q3 are passing. Section B answers, the Q21 technical article, and the master dossier have been compiled.

> **CRITICAL SUBMISSION NOTICE:**  
> The assignment cannot be submitted as-is. You must review and customize personal information, complete the four required screen/video recordings, upload the Google Drive folders, and verify sharing permissions. Follow the four action steps below.

---

## 1. Quick Summary of Technical Accomplishments

| Component | Status | Deliverables Generated |
| :--- | :---: | :--- |
| **Q1 (15 Pts)** | **100% Passing (12/12 Tests)** | FrugalMart sandbox, 3–6s latency injection, 6-stage DOM poller, <100ms click, 3-state Circuit Breaker (`CLOSED` ↔ `OPEN` ↔ `HALF_OPEN`), cart mutation fallback. |
| **Q2 (4 Pts)** | **100% Passing (10/10 Tests)** | FastAPI booking gateway, Asia/Kolkata ISO 8601 timestamping, SHA-256 cryptographic hash digest, sub-millisecond replay defense (HTTP 401 in 0.12–0.24ms). |
| **Q3 (1 Pt)** | **100% Passing (3/3 Tests)** | Closed Shadow DOM monkeypatch, cross-document iframe traverser, semantic heuristic scoring, 7-stage Chain-of-Thought prompt. |
| **Section B (70 Pts)** | **100% Passing (21/21 Audited)** | Q4 through Q20 + Situations A–D answered concisely, strictly $\le 150$ words each. |
| **Q21 (5 Pts)** | **100% Compliant (1,403 Words)** | Professional technical article on Playwright network interception and chaos engineering. |
| **Section 0** | **Updated & Verified** | 36-month service agreement (12-month internship @ ₹20k/mo + 24-month @ ₹6.0 LPA CTC) and Gachibowli relocation. |
| **DRAFT PDF** | **Compiled (546 KB)** | `submission/Name_of_Candidate_CollegeName_Roll_Number_DRAFT.pdf` generated via headless Playwright. |

---

## 2. Your 4 Mandatory Candidate Action Steps

### Action Step 1: Update Your Personal Details (5 Minutes)
Open `submission/Q22_Candidate_Information.md` and replace the bracketed placeholders with your real details:
- Full Legal Name
- College / University Name
- Degree & Branch
- Graduation Year (e.g., 2025 or 2026)
- Roll Number / Student ID
- Email Address & Phone Number
- Current City / State
- LinkedIn Profile URL & Resume Download Link

---

### Action Step 2: Record the Four Mandatory Videos (30 Minutes)
The official assignment requires four distinct recordings:
1. **Q1 Walkthrough Video:** Follow `submission/video_guides/Q1_Recording_Guide.md` showing Terminal, Source Code (`async_poller.py`), and GenAI prompt history.
2. **Q2 Walkthrough Video:** Follow `submission/video_guides/Q2_Recording_Guide.md` showing `run_q2_demo.py` terminal execution, source code, and GenAI prompt history.
3. **Q3 Walkthrough Video:** Follow `submission/video_guides/Q3_Recording_Guide.md` showing Shadow DOM testbed, Playwright tests, and GenAI prompt history.
4. **Q23 Video Presentation (Video CV, 2–3 mins):** Follow `submission/video_guides/Q23_Personal_Video_Script.md` addressing the 4 official prompts direct-to-camera.

Upload these videos to Google Drive, Loom, or YouTube (Unlisted), and paste the shareable links into `submission/Q22_Candidate_Information.md`.

---

### Action Step 3: Upload the Google Drive Package (5 Minutes)
1. Open [Google Drive](https://drive.google.com/).
2. Create a folder named: `[YourName]_[YourCollege]_Frugal_Testing_Assignment`.
3. Drag and drop the three pre-packaged standalone folders from your local machine:
   - `submission/google_drive/Q1`
   - `submission/google_drive/Q2`
   - `submission/google_drive/Q3`
4. Also upload your video presentation (`Q23_Video_CV.mp4`).
5. **CRITICAL:** Right-click the folder $\rightarrow$ Share $\rightarrow$ Change General Access to **"Anyone with the link can view"**.
6. Copy the link and paste it into `submission/Q22_Candidate_Information.md` under *Master Google Drive Package URL*.

---

### Action Step 4: Recompile Dossier & Rename PDF (5 Minutes)
1. After editing `Q22_Candidate_Information.md` and `Section_0.md`, recompile your master document:
   ```powershell
   .venv\Scripts\python.exe submission/compile_master.py
   .venv\Scripts\python.exe submission/generate_pdf.py
   ```
2. Rename the generated PDF to match the exact official naming convention:
   ```text
   <Name_of_Candidate>_<CollegeName>_<Roll_Number>.pdf
   ```
   *Example:* `Akriti_Kumari_NIT_Trichy_106121001.pdf`
3. Deliver the PDF to your placement cell officer or upload it to the official submission portal before tonight's deadline.

---

## 3. Reference Files in This Workspace
- `submission/FINAL_SUBMISSION_CHECKLIST.md`: Comprehensive step-by-step submission checklist.
- `submission/PROJECT_EXPLANATION.md`: Technical guide explaining all 3 questions for your interview.
- `submission/Section_B_Word_Count_Audit.md`: Verification that every answer is $\le 150$ words.
- `ASSIGNMENT_CHECKLIST.md`: Full master assignment tracking document.
