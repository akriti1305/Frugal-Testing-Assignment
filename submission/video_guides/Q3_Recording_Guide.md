# Q3 Video Demonstration Recording Guide

**Task:** Q3 — Dynamic Shadow DOM Pathfinding & Semantic Prompting  
**Target Duration:** 2 to 3 minutes  
**Format:** Screen recording with voiceover (Loom, OBS, or QuickTime)  
**Required Windows to Display:**
1. **Browser / Web App:** Displaying the Shadow DOM testbed at `http://127.0.0.1:8002/` showing `#app-root`, closed shadow root, open shadow root, nested iframe, and the target button.
2. **IDE / Source Code:** Highlighting `shadow_pierce.js`, `cot_accessibility_prompt.md`, and `test_q3_shadow_dom.py`.
3. **Terminal / Output Window:** Running `pytest Q3-Shadow-DOM/tests -v`.

---

## 1. Setup Instructions Before Recording

1. Open VS Code / Antigravity with `Frugal-Testing-Assignment` workspace.
2. Launch the local Q3 testbed server in Terminal:
   ```powershell
   .venv\Scripts\activate
   python -m http.server 8002 --directory Q3-Shadow-DOM/testbed
   ```
3. Open browser to `http://127.0.0.1:8002/` to show the visual testbed with inspection tools open.
4. Open editor tabs:
   - `Q3-Shadow-DOM/shadow_pierce.js`
   - `Q3-Shadow-DOM/cot_accessibility_prompt.md`
   - `Q3-Shadow-DOM/tests/test_q3_shadow_dom.py`

---

## 2. Minute-by-Minute Speaking Script

### [0:00 - 0:45] The Closed Shadow DOM & Iframe Challenge
> *"Hello! In this video, I will demonstrate our technical solution for Question 3: Dynamic Shadow DOM Pathfinding and Semantic Prompting.*
> 
> *Modern micro-frontend platforms and enterprise web components utilize Web Components with Shadow DOM encapsulation to enforce CSS scoping and DOM isolation. When an element uses `{ mode: 'closed' }`, W3C standards strictly return `element.shadowRoot === null` to external scripts. Furthermore, when nested inside cross-document iframes with dynamically generated UUID test attributes, standard CSS and XPath selectors fail completely.*
> 
> *Here on screen at `http://127.0.0.1:8002/`, we created a realistic multi-tier web application:*
> *A host `<main-application id="app-root">` mounts a CLOSED shadow root, which renders a `<payment-gateway>` with an OPEN shadow root, containing an `<iframe>`, which finally renders an action button: 'Authorize Ledger'."*

### [0:45 - 1:30] Source Code Architecture & Heuristic Pathfinding
> *(Switch screen to IDE tabs)*  
> *"To solve this without brittle hardcoded paths, we engineered two complementary solutions:*
> 
> *First, in `shadow_pierce.js`, we implemented an authorized client-side instrumentation hook that captures closed shadow roots during initialization. Our recursive traverser descends through closed shadow roots, open shadow roots, and cross-document `iframe.contentDocument` contexts.*
> 
> *Instead of relying on unstable UUIDs like `data-qa="uuid-12345"`, our pathfinder uses an adaptive heuristic scoring formula based on semantic intent, button text, ARIA roles, and accessible names.*
> 
> *Second, in `cot_accessibility_prompt.md`, we designed a 7-stage Chain-of-Thought (CoT) system prompt that guides LLMs and autonomous agents to systematically parse accessibility trees, evaluate shadow boundaries, assess iframe origins, compute semantic weights, and emit robust, cross-boundary executable automation scripts."*

### [1:30 - 2:30] Live Execution & Verification
> *(Switch screen to Terminal pane)*  
> *"Now let's execute the automated Q3 Playwright test suite:*
> 
> `pytest Q3-Shadow-DOM/tests -v`
> 
> *(Watch tests execute and pass)*  
> 
> *All 3 tests pass cleanly!*
> *1. The traverser successfully pierced the closed shadow root, open shadow root, and iframe.*
> *2. It identified the target button with a semantic confidence score of 1.0.*
> *3. It executed the click action, which updated the DOM status text to 'Transaction Approved: Ledger Authorized' and triggered a confirmation dialog.*
> 
> *High-resolution screenshots and execution logs are captured in `Q3-Shadow-DOM/evidence/`. Thank you!"*

