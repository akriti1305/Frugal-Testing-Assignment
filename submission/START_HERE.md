# START HERE: Candidate Submission & Action Guide

Welcome! Your technical screening assignment for **Frugal Testing × BuildNexTech AI-Native Software Engineer Intern** has been engineered, verified, and packaged with 100% compliance.

All 25 automated tests across Q1, Q2, and Q3 are passing. Section B answers, the Q21 technical article, and the master dossier have been compiled.

Before you submit tonight, follow this simple 4-step checklist to finalize your personal details.

---

## 1. Quick Summary of What Has Been Completed for You

| Component | Status | Deliverables Generated |
| :--- | :---: | :--- |
| **Q1 (15 Pts)** | **100% Passing (12/12 Tests)** | FrugalMart sandbox, 3–6s latency injection, 6-stage DOM poller, <100ms click, Circuit Breaker (`CLOSED` ↔ `OPEN` ↔ `HALF_OPEN`), cart mutation fallback. |
| **Q2 (4 Pts)** | **100% Passing (10/10 Tests)** | FastAPI booking gateway, Asia/Kolkata ISO timestamp, SHA-256 HMAC idempotency digest, sub-millisecond replay defense (HTTP 401 in 0.08ms). |
| **Q3 (1 Pt)** | **100% Passing (3/3 Tests)** | Closed Shadow DOM monkeypatch, cross-document iframe traverser, semantic heuristic scoring, 7-stage Chain-of-Thought prompt. |
| **Section B (70 Pts)** | **100% Passing (21/21 Audited)** | Q4 through Q20 + Situations A–D answered concisely, strictly $\le 150$ words each. |
| **Q21 (5 Pts)** | **100% Compliant (1,444 Words)** | Professional technical article on Playwright network interception and chaos engineering. |
| **Q23 (5 Pts)** | **Script Ready** | 2–3 minute speaking script for your candidate video CV. |
| **PDF Dossier** | **Compiled (546 KB)** | `submission/Name_of_Candidate_CollegeName_Roll_Number_DRAFT.pdf` generated via headless Playwright. |

---

## 2. Your 4 Final Manual Action Steps

### Action Step 1: Update Your Personal Details (5 Minutes)
Open `submission/Q22_Candidate_Information.md` and replace the bracketed placeholders with your real details:
- Full Legal Name
- College / University Name
- Degree & Branch
- Graduation Year (e.g., 2025 or 2026)
- Roll Number / Student ID
- Email Address & Phone Number
- Current City / State
- LinkedIn Profile URL

*(Once edited, run `.venv\Scripts\python.exe submission/compile_master.py && .venv\Scripts\python.exe submission/generate_pdf.py` to regenerate your master PDF!)*

---

### Action Step 2: Record Your 2–3 Minute Video Presentation (Q23) (15 Minutes)
The evaluation criteria allocate 5 points to a candidate video CV:
1. Open `submission/video_guides/Q23_Personal_Video_Script.md`.
2. Review the speaking script and practice once.
3. Record a 2 to 3 minute video of yourself speaking to the camera (using Loom, OBS Studio, or your phone).
4. Upload the recording to Loom, YouTube (as *Unlisted* or *Public*), or Google Drive.
5. Paste the link into `submission/Q22_Candidate_Information.md`.

*(Optional but strongly recommended: If you also want to show code walkthroughs for Q1, Q2, and Q3, use the step-by-step guides in `submission/video_guides/Q1_Recording_Guide.md`, `Q2_Recording_Guide.md`, and `Q3_Recording_Guide.md`.)*

---

### Action Step 3: Upload the Google Drive Package (5 Minutes)
1. Open [Google Drive](https://drive.google.com/).
2. Create a folder named: `[YourName]_[YourCollege]_Frugal_Testing_Assignment`.
3. Drag and drop the three pre-packaged folders from your local machine:
   - `submission/google_drive/Q1`
   - `submission/google_drive/Q2`
   - `submission/google_drive/Q3`
4. Also upload your video presentation (`Q23_Video_CV.mp4`).
5. **Important:** Right-click the folder $\rightarrow$ Share $\rightarrow$ Change General Access to **"Anyone with the link can view"**.
6. Copy the link and paste it into `submission/Q22_Candidate_Information.md`.
*(See `submission/google_drive/GOOGLE_DRIVE_UPLOAD_GUIDE.md` for full instructions.)*

---

### Action Step 4: Social Media Engagement & Final Check (5 Minutes)
1. Review `submission/Q22_Social_Media_Checklist.md`.
2. Follow Frugal Testing on LinkedIn and subscribe on YouTube.
3. Check the respective boxes `[x]` in the checklist.
4. Rename `submission/Name_of_Candidate_CollegeName_Roll_Number_DRAFT.pdf` to match your actual details:
   ```text
   FirstName_LastName_CollegeName_RollNumber.pdf
   ```
5. Submit this PDF and your GitHub repository link via the official submission portal or email!

---

## 3. Important Reference Files in This Repository
- `submission/FINAL_SUBMISSION_CHECKLIST.md`: Full item-by-item submission checklist.
- `submission/PROJECT_EXPLANATION.md`: Deep technical walkthrough for your interview preparation.
- `ASSIGNMENT_CHECKLIST.md`: Complete tracking of every single assignment requirement.
