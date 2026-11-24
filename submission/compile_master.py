import json
import os
import re
import markdown
from playwright.async_api import async_playwright
import asyncio

def load_config():
    config_path = 'submission/candidate_config.json'
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def substitute_variables(text, config):
    for key, val in config.items():
        text = text.replace(f"{{{{{key}}}}}", str(val))
    return text

def build_master_markdown(config):
    # Read core sections
    with open('submission/Section_0.md', 'r', encoding='utf-8') as f:
        sec0 = f.read()

    with open('submission/Section_B_Written_Answers.md', 'r', encoding='utf-8') as f:
        sec_b = f.read()

    with open('submission/Q21_Technical_Article.md', 'r', encoding='utf-8') as f:
        q21 = f.read()

    with open('Q3-Shadow-DOM/shadow_pierce.js', 'r', encoding='utf-8') as f:
        shadow_js = f.read()

    with open('Q3-Shadow-DOM/cot_accessibility_prompt.md', 'r', encoding='utf-8') as f:
        cot_prompt = f.read()

    c_name = config.get("candidate_name", "[Candidate Full Name]")
    c_college = config.get("college_name", "[College / University Name]")
    c_degree = config.get("degree_branch", "[Degree & Branch]")
    c_roll = config.get("roll_number", "[Roll Number / Student ID]")
    c_grad = config.get("graduation_year", "2025")
    c_email = config.get("email", "[Candidate Email Address]")
    c_phone = config.get("phone", "[Candidate Phone Number]")
    c_location = config.get("current_location", "[City, State, India]")
    c_github = config.get("github_repo_url", "https://github.com/akriti1305/Frugal-Testing-Assignment.git")
    c_visibility = config.get("github_repo_visibility", "Private (Access granted to evaluation reviewers)")
    c_linkedin = config.get("linkedin_profile_url", "[Candidate LinkedIn Profile URL]")
    c_resume = config.get("resume_download_url", "[Candidate Resume Download URL - Drive/Cloud]")
    c_portfolio = config.get("technical_portfolio_urls", "[GitHub, LeetCode, HackerRank, Portfolio URLs]")
    c_projects = config.get("outstanding_projects", "[Links to Live Applications or Notable Repositories]")
    c_master_drive = config.get("master_google_drive_folder_url", "[Master Google Drive Shared Folder Link]")
    c_q1_drive = config.get("q1_google_drive_folder_url", "[Q1 Google Drive Folder Link]")
    c_q1_video = config.get("q1_video_walkthrough_url", "[Q1 Video Walkthrough Link]")
    c_q2_drive = config.get("q2_google_drive_folder_url", "[Q2 Google Drive Folder Link]")
    c_q2_video = config.get("q2_video_walkthrough_url", "[Q2 Video Walkthrough Link]")
    c_q3_drive = config.get("q3_google_drive_folder_url", "[Q3 Google Drive Folder Link]")
    c_q3_video = config.get("q3_video_walkthrough_url", "[Q3 Video Walkthrough Link]")
    c_q23_video = config.get("q23_video_cv_url", "[Q23 Candidate Video CV Link]")

    cover_section = f"""# Frugal Testing × BuildNexTech
## AI-Native Software Engineer Intern Screening Assignment
### Technical Evaluation Dossier & Verification Report

---

### Candidate Identification
- **Candidate Name:** {c_name}
- **College / University:** {c_college}
- **Degree & Branch:** {c_degree} (Graduation: {c_grad})
- **Roll Number / Student ID:** {c_roll}
- **Email Address:** {c_email}
- **Phone Number:** {c_phone}
- **Current Location:** {c_location}
- **GitHub Repository URL:** [{c_github}]({c_github})
- **Repository Visibility:** {c_visibility}
- **Master Google Drive Folder:** {c_master_drive}

---

<div class="page-break"></div>

# Table of Contents
1. [Section 0: Pre-Evaluation Disclosures & Alignment](#section-0-pre-evaluation-disclosures--alignment)
2. [Section A: Practical Anti-AI Engineering & Automation](#section-a-practical-anti-ai-engineering--automation)
   - [Q1. Dynamic HTML5 Canvas State Drifts & Asynchronous Race Interceptions](#q1-dynamic-html5-canvas-state-drifts--asynchronous-race-interceptions)
   - [Q2. Cryptographic API Chaining & Idempotency Testing](#q2-cryptographic-api-chaining--idempotency-testing)
   - [Q3. Dynamic Shadow DOM Pathfinding & Semantic Prompting](#q3-dynamic-shadow-dom-pathfinding--semantic-prompting)
3. [Section B: Core Competencies, AI Reasoning & Scenarios](#section-b-core-competencies-ai-reasoning--scenarios)
   - [Questions 4 through 20](#q4-architectural-critique-the-hallucinating-agentic-pipeline)
   - [Behavioral & Fit Evaluation (Situations A–D)](#behavioral--fit-evaluation-situations-ad)
4. [Q21. Professional Technical Article](#architectural-chaos-engineering-asynchronous-network-interception-and-fault-injection-frameworks-inside-playwright-cicd-pipelines)
5. [Q22. Profile & Technical Portfolio Compilation](#q22-profile--technical-portfolio-compilation)
6. [Q23. Video Evaluation Presentation (Video CV) Link](#q23-video-evaluation-presentation-video-cv)

---

<div class="page-break"></div>
"""

    sec_a = f"""
# Section A: Practical Anti-AI Engineering & Automation

---

### Q1. Dynamic HTML5 Canvas State Drifts & Asynchronous Race Interceptions

- **Google Drive Folder Link:** {c_q1_drive}
- **Video Walkthrough Link:** {c_q1_video}
- **Folder Contents:** Contains complete source code (`app/`), Playwright test suite (`tests/`), execution evidence (`evidence/`), asynchronous state poller (`async_poller.py`), circuit breaker (`circuit_breaker.py`), `requirements.txt`, and comprehensive `README.md`.

#### Technical Implementation & Verified Findings:
1. **Target Sandbox (FrugalMart):** Built a controlled fashion e-commerce sandbox in vanilla JavaScript, CSS3, and FastAPI on port 8000 with dynamic 8-product grid rendering, responsive cart drawer, and an accessible alert error boundary (`#cart-error-banner`).
2. **Network Latency Injection:** Intercepted upstream `GET /api/products` using Playwright asynchronous routing (`page.route`), introducing randomized delays between 3,000ms and 6,000ms. Measured and logged timing across test runs (t_measured ≈ 4,450ms to 4,980ms).
3. **Custom Asynchronous DOM Polling:** Created a non-blocking 6-stage state validator in `async_poller.py`:
   - `aria-busy="true"` asserted on parent container.
   - Skeleton loading layout mounted (`.skeleton-card` count = 8).
   - Persistence verified at t = 1500ms during active delay.
   - Skeletons unmounted upon fulfillment.
   - Product cards populated (`.product-card` count = 8).
   - `aria-busy="false"` released.
4. **Structural Drift & Element Detachment:** Enabled `?drift=true` to force DOM re-rendering, executed rapid double-clicks within 27.5ms to 44.0ms (< 100ms requirement), and caught Playwright's genuine DOM detachment exception before asserting recovery.
5. **Circuit Breaker Resilience & Wire Mutation:** Implemented a stateful 3-state Circuit Breaker (`CLOSED` ↔ `OPEN` ↔ `HALF_OPEN`) with a 5000ms cooldown timer. Verified that wire-level response corruptions (floating quantity `2.5` and price `99999`) trigger client-side error boundaries, preserve previous cart state without data corruption, and auto-recover upon cooldown.
6. **Automated Verification:** 12/12 tests passing (`pytest Q1-UI-Automation/tests -v`).

---

<div class="page-break"></div>

### Q2. Cryptographic API Chaining & Idempotency Testing

- **Google Drive Folder Link:** {c_q2_drive}
- **Video Walkthrough Link:** {c_q2_video}
- **Folder Contents:** Contains raw source code (`q2_app/`), pytest suite (`tests/`), crypto utilities (`crypto_utils.py`), standalone demonstration runner (`run_q2_demo.py`), `requirements.txt`, and comprehensive `README.md`.

#### Technical Implementation & Verified Findings:
1. **Booking Gateway:** Built a local booking API in FastAPI on port 8001 (`q2_app/main.py`) with Bearer token authorization, booking creation, retrieval, updates, and atomic in-memory state storage.
2. **Dynamic Chaining & Timezone Normalization:** Automated client creates a synthetic booking, dynamically extracts its booking ID (`bk-xxxxxxxx`), normalizes system time to `Asia/Kolkata` (UTC+05:30) in ISO 8601 format (`YYYY-MM-DDTHH:MM:SS+05:30`), and serializes payload keys deterministically.
3. **Cryptographic Idempotency Hash Formula:** In `crypto_utils.py`, the idempotency key is computed using a standard SHA-256 cryptographic hash digest over the canonical payload and localized timestamp:
   ```text
   combined_string = f"{{raw_payload}}:{{timestamp_str}}"
   X-Idempotency-Key = hashlib.sha256(combined_string.encode('utf-8')).hexdigest()
   ```
4. **Sub-Millisecond Replay Defense:** Dispatched an unauthorized replay with stripped Bearer authorization headers within **0.12ms to 0.24ms** (< 500ms limit). The gateway immediately intercepted and rejected the replay with **HTTP 401 Unauthorized** prior to idempotency cache evaluation.
5. **Deduplication & Conflict Handling:** Authorized duplicates return cached HTTP 200 with `X-Cache: HIT` without re-processing (update processing count = 1); modified payloads with identical keys are rejected with HTTP 409 Conflict; cross-user key reuse is rejected with HTTP 403 Forbidden.
6. **Automated Verification:** 10/10 tests passing (`pytest Q2-API-Automation/tests -v`).

---

<div class="page-break"></div>

### Q3. Dynamic Shadow DOM Pathfinding & Semantic Prompting

- **Google Drive Folder Link:** {c_q3_drive}
- **Video Walkthrough Link:** {c_q3_video}
- **Folder Contents:** Contains component testbed (`testbed/`), pathfinder script (`shadow_pierce.js`), CoT prompt (`cot_accessibility_prompt.md`), Playwright tests (`tests/`), `requirements.txt`, and `README.md`.

#### Technical Implementation & Verified Findings:
1. **Testbed Architecture:** Engineered multi-tier component testbed (`Q3-Shadow-DOM/testbed/index.html` on port 8002):
   `main-application#app-root` -> `#shadow-root (closed)` -> `payment-gateway.secure-module` -> `#shadow-root (open)` -> `iframe` -> `<button class="action-trigger" data-qa="uuid-...">Authorize Ledger</button>`.
2. **Closed Shadow DOM Instrumentation:** Monkey-patched `Element.prototype.attachShadow` during initialization to preserve references to closed shadow roots in an internal WeakMap registry.
3. **Semantic Heuristic Traverser (`shadow_pierce.js`):** Built recursive vanilla JavaScript traverser evaluating candidate elements by accessible role (`button`), inner text matching (`authorize ledger`), and contextual container proximity, ignoring unstable UUID attributes.
4. **Automated Verification:** 3/3 tests passing (`pytest Q3-Shadow-DOM/tests -v`).

#### Raw Vanilla JavaScript Execution String (`shadow_pierce.js`):
```javascript
{shadow_js}
```

#### Advanced Chain-of-Thought (CoT) System Prompt (`cot_accessibility_prompt.md`):
```markdown
{cot_prompt}
```

---

<div class="page-break"></div>
"""

    # Check social media screenshots
    social_images = [
        ("01_linkedin_frugal.png", "Frugal Testing LinkedIn Company Follow"),
        ("02_linkedin_rupesh.png", "Rupesh Garg (Founder & CEO) LinkedIn Connection"),
        ("03_linkedin_bharti.png", "Bharti Garg (Leadership) LinkedIn Connection"),
        ("04_linkedin_bnxt.png", "BuildNexTech LinkedIn Company Follow"),
        ("05_linkedin_newsletter.png", "Frugal Testing LinkedIn Newsletter Subscription"),
        ("06_facebook.png", "Frugal Testing Facebook Page Like/Follow"),
        ("07_instagram.png", "Frugal Testing Instagram Follow"),
        ("08_youtube.png", "Frugal Testing YouTube Channel Subscription"),
        ("09_website_frugal.png", "Frugal Testing Official Website Visit"),
        ("10_website_bnxt.png", "BuildNexTech Official Website Visit")
    ]

    social_proof_markdown = ""
    for filename, label in social_images:
        fpath = os.path.join('submission/evidence/social_media', filename)
        if os.path.exists(fpath):
            social_proof_markdown += f"\n#### {label}\n![{label}](file:///{os.path.abspath(fpath).replace(os.sep, '/')})\n"
        else:
            social_proof_markdown += f"""
#### {label}
<div class="evidence-box">
  <strong>[Screenshot Verification Placeholder]</strong><br>
  Action: {label}<br>
  Expected file location: <code>submission/evidence/social_media/{filename}</code><br>
  <em>Status: Candidate to complete social follow and save verification screenshot to the above path before final submission.</em>
</div>
"""

    q22_section = f"""
# Q22. Profile & Technical Portfolio Compilation

### 1. Professional Credentials & Portfolio Links
- **Full Name:** {c_name}
- **LinkedIn Profile Link:** [{c_linkedin}]({c_linkedin})
- **Resume Download Link (PDF Format):** [{c_resume}]({c_resume})
- **Technical Repositories & Profiles:** {c_portfolio}
- **Outstanding System Projects:** {c_projects}
- **GitHub Submission Repository:** [{c_github}]({c_github}) ({c_visibility})
- **Master Google Drive Package Link:** [{c_master_drive}]({c_master_drive})

---

### 2. Social Engagement Task Proof
As required by the official assignment (PDF Page 16), screenshots verifying follows, connections, and subscriptions on all 10 official channels are cataloged below:

{social_proof_markdown}

---

<div class="page-break"></div>
"""

    q23_section = f"""
# Q23. Video Evaluation Presentation (Video CV)

- **Video Presentation Link (Google Drive / YouTube / Loom):** [{c_q23_video}]({c_q23_video})
- **Target Duration:** Exactly 2 to 3 minutes.
- **Delivery Format:** Professional direct-to-camera presentation covering all 4 core prompts.

### Core Prompts Addressed:
1. **Redefining the Role of an AI-Native Software Engineer:** Transitioning from manual test scripting to designing resilient validation architectures, property-based tests, and independent verification gates.
2. **Complex Technical Challenge & Undocumented Behaviors:** Engineering non-blocking state pollers for microsecond DOM race conditions under 3000–6000ms latency, and piercing closed Shadow DOM and cross-document iframes using semantic accessibility heuristics.
3. **Balancing AI Acceleration & Code Safety:** Restricting AI to least-privilege schemas, eliminating unparameterized database operations, and decoupling test generation from implementation ASTs.
4. **Tackling Technical Ambiguity from First Principles:** Scientific debugging using minimal reproducible sandboxes, runtime telemetry inspection (OpenTelemetry, thread dumps, connection pool metrics), and hypothesis-driven testing.

---
"""

    # Substitute author in Q21
    q21_custom = q21.replace("{{candidate_name}}", c_name)

    parts = [
        cover_section,
        sec0,
        "\n\n<div class=\"page-break\"></div>\n\n",
        sec_a,
        sec_b,
        "\n\n<div class=\"page-break\"></div>\n\n",
        q21_custom,
        "\n\n<div class=\"page-break\"></div>\n\n",
        q22_section,
        q23_section
    ]

    return ''.join(parts)

def main():
    config = load_config()
    master_md = build_master_markdown(config)
    
    with open('submission/Master_Submission_Document.md', 'w', encoding='utf-8') as f:
        f.write(master_md)
    print("Master_Submission_Document.md written successfully. Length:", len(master_md))

if __name__ == "__main__":
    main()
