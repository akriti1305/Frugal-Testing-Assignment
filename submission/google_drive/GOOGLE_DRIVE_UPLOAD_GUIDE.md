# Google Drive Submission & Sharing Instructions

The official assignment instructions request that practical technical deliverables (code, tests, evidence, screenshots, and walkthrough recordings) be accessible via Google Drive in addition to the GitHub repository.

This directory (`submission/google_drive/`) contains clean, standalone, organized packages for all three technical questions:
- `Q1/`: FrugalMart UI sandbox, Playwright latency & race condition tests, circuit breaker, screenshots, traces, and README.
- `Q2/`: FastAPI booking gateway, cryptographic chaining, replay tests, demo script, evidence, and README.
- `Q3/`: Web component testbed, vanilla JS shadow piercer, Playwright tests, CoT prompt, evidence, and README.

---

## 1. Step-by-Step Google Drive Upload Workflow

### Step 1: Create a Master Folder in Google Drive
1. Open [Google Drive](https://drive.google.com/) in your browser.
2. Click **+ New** $\rightarrow$ **New folder**.
3. Name the folder according to the official naming convention:
   ```text
   [Your_Full_Name]_[College_Name]_Frugal_Testing_Assignment
   ```
   *Example:* `Akriti_Kumari_NIT_Trichy_Frugal_Testing_Assignment`

### Step 2: Upload Subfolders
1. Open the newly created folder in Google Drive.
2. Drag and drop the three subfolders from your local machine:
   - `submission/google_drive/Q1`
   - `submission/google_drive/Q2`
   - `submission/google_drive/Q3`
3. If you recorded separate video walkthroughs for Q1, Q2, and Q3, upload the MP4 video files into their respective subfolders (or update `VIDEO_LINK.txt` inside each folder with the Loom/YouTube link).
4. Upload your personal candidate video CV (`Q23_Video_CV.mp4`) into the root of this master Google Drive folder.

### Step 3: Configure Sharing Permissions (**CRITICAL**)
Evaluators must be able to view and verify your files without requesting access:
1. Right-click the master folder in Google Drive and select **Share** $\rightarrow$ **Share**.
2. Under **General access**, change **Restricted** to **"Anyone with the link"**.
3. Ensure the permission role is set to **"Viewer"**.
4. Click **Copy link**.

### Step 4: Paste Link into Submission Documents
Paste your copied Google Drive shared link into:
1. `submission/Q22_Candidate_Information.md` (under *Google Drive Package URL*).
2. `submission/Master_Submission_Document.md`.
3. The official submission email / Google Form.

---

## 2. Directory Structure Verification

Your uploaded Google Drive structure will mirror the following:

```text
[Your_Name]_[College]_Frugal_Testing_Assignment/
│
├── Q1/
│   ├── app/                      # FrugalMart web sandbox (HTML, CSS, JS, FastAPI)
│   ├── tests/                    # Playwright test suite (12 passed)
│   ├── evidence/                 # 12 screenshots, Playwright trace files
│   ├── async_poller.py           # 6-stage asynchronous DOM state poller
│   ├── circuit_breaker.py        # 3-state Circuit Breaker implementation
│   ├── README.md                 # Complete Q1 documentation
│   └── VIDEO_LINK.txt            # Video demonstration link
│
├── Q2/
│   ├── q2_app/                   # FastAPI booking gateway
│   ├── tests/                    # Idempotency & replay test suite (10 passed)
│   ├── evidence/                 # Execution logs and verification outputs
│   ├── crypto_utils.py           # Asia/Kolkata ISO timestamp & SHA-256 HMAC
│   ├── run_q2_demo.py            # Standalone live demonstration runner
│   ├── README.md                 # Complete Q2 documentation
│   └── VIDEO_LINK.txt            # Video demonstration link
│
├── Q3/
│   ├── testbed/                  # Web component testbed (closed/open shadow roots, iframe)
│   ├── tests/                    # Playwright test suite (3 passed)
│   ├── evidence/                 # Screenshots and JSON execution logs
│   ├── shadow_pierce.js          # Recursive closed shadow DOM traverser
│   ├── cot_accessibility_prompt.md # 7-stage Chain-of-Thought prompting system
│   ├── README.md                 # Complete Q3 documentation
│   └── VIDEO_LINK.txt            # Video demonstration link
│
└── Candidate_Video_CV.mp4        # 2-3 minute personal video CV (Q23)
```

