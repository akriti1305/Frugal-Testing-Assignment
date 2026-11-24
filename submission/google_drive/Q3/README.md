# Q3: Dynamic Shadow DOM Pathfinding & Semantic Prompting

## 1. Project Objective

The objective of **Q3** is to evaluate an engineer's capability to traverse complex, encapsulated DOM boundaries that defeat traditional locator tools:
1. **Multi-Layered Encapsulation:** Traversing from a host custom element through a **closed Shadow DOM boundary**, an **open Shadow DOM boundary**, and an embedded **`<iframe>`** to locate a critical transaction button.
2. **Dynamic Identifier Resilience:** Resolving the target `<button>` when its `id` and `data-qa` attributes are dynamically generated UUIDs (`uuid-xxxxxxxx-...`) that change on every page render.
3. **Semantic Prompt Engineering:** Formulating an advanced **Chain-of-Thought (CoT) System Prompt** that instructs an LLM to build locator strategies exclusively on non-visual accessibility mappings (`role`, accessible name, `aria-live`, `aria-checked`), while strictly forbidding fragile CSS classes or absolute XPaths.

---

## 2. DOM Architecture & Traversal Pathway

The target component hierarchy mirrors Page 7 of the official Frugal Testing × BuildNexTech assignment:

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

```mermaid
flowchart TD
    A["Top-Level Document: document.querySelector('main-application#app-root')"] --> B{"Level 1: Closed Shadow Root"}
    B -- "Standard element.shadowRoot == null" --> C["Authorized Test Instrumentation Hook (Element.prototype.attachShadow interception)"]
    C --> D["Level 2 Element: payment-gateway.secure-module"]
    D --> E["Level 2: Open Shadow Root (paymentGateway.shadowRoot)"]
    E --> F["Level 3: Embedded iframe#payment-frame"]
    F --> G["Iframe Document (iframe.contentDocument)"]
    G --> H{"Semantic Pathfinding Filter"}
    H -- "Discard dynamic data-qa='uuid-...' and #btn-uuid-..." --> I["Match: role='button' & Accessible Name='Authorize Ledger'"]
    I --> J["Target Action: .click() -> Fires postMessage('LEDGER_AUTHORIZED')"]
```

---

## 3. The Closed Shadow DOM Challenge & Authorized Instrumentation

### A. W3C Encapsulation Boundary
Under the W3C DOM specification:
- When a web component attaches a shadow root in **open** mode (`attachShadow({ mode: 'open' })`), external scripts can access it via `element.shadowRoot`.
- When attached in **closed** mode (`attachShadow({ mode: 'closed' })`), the browser strictly returns `element.shadowRoot === null`.

### B. Enterprise Test Automation Strategy
In production environments, black-box test runners cannot pierce closed shadow roots without test instrumentation. In our controlled testbed, we demonstrate standard browser automation practice: hooking `Element.prototype.attachShadow` before component initialization:

```javascript
// Testbed Instrumentation Hook (testbed/index.html)
window.__CLOSED_SHADOW_ROOTS__ = new WeakMap();
const origAttach = Element.prototype.attachShadow;
Element.prototype.attachShadow = function(init) {
  const root = origAttach.call(this, init);
  window.__CLOSED_SHADOW_ROOTS__.set(this, root);
  if (init && init.mode === 'closed') {
    this.__test_closed_shadow_root__ = root;
  }
  return root;
};
```

---

## 4. Vanilla JavaScript Piercing Script (`shadow_pierce.js`)

Located at [`shadow_pierce.js`](file:///D:/Frugal%20Testing/Frugal-Testing-Assignment/Q3-Shadow-DOM/shadow_pierce.js):

```javascript
(function pierceNestedShadowDomAndIframe(action) {
  'use strict';
  action = action || (typeof window !== 'undefined' && window.__Q3_ACTION__ ? window.__Q3_ACTION__ : 'find');

  // 1. Locate host custom element
  const appHost = document.querySelector('main-application#app-root');
  if (!appHost) throw new Error('Host element <main-application id="app-root"> not found.');

  // 2. Pierce Level 1 Closed Shadow Root via authorized hook
  const closedRoot =
    appHost.__test_closed_shadow_root__ ||
    (window.__CLOSED_SHADOW_ROOTS__ && window.__CLOSED_SHADOW_ROOTS__.get(appHost)) ||
    appHost.shadowRoot;

  if (!closedRoot) throw new Error('Closed shadow root cannot be accessed without test hook.');

  // 3. Locate Level 2 element inside closed shadow root
  const paymentGateway = closedRoot.querySelector('payment-gateway.secure-module, payment-gateway');
  if (!paymentGateway) throw new Error('<payment-gateway> not found in closed shadow root.');

  // 4. Pierce Level 2 Open Shadow Root
  const openRoot = paymentGateway.shadowRoot;
  if (!openRoot) throw new Error('Open shadow root on <payment-gateway> is null.');

  // 5. Access embedded iframe
  const iframe = openRoot.querySelector('iframe');
  if (!iframe) throw new Error('Embedded <iframe> not found in open shadow root.');

  // 6. Access Iframe Content Document (Same-Origin)
  const iframeDoc = iframe.contentDocument || (iframe.contentWindow && iframe.contentWindow.document);
  if (!iframeDoc) throw new Error('Unable to access iframe contentDocument.');

  // 7. Semantic Pathfinding: Match by Accessible Name / Text Content (Ignore mutating UUID)
  const candidateButtons = Array.from(iframeDoc.querySelectorAll('button, [role="button"], .action-trigger'));
  const targetButton = candidateButtons.find(btn => {
    const textMatch = (btn.textContent || '').trim().includes('Authorize Ledger');
    const ariaMatch = btn.getAttribute('aria-label') === 'Authorize Ledger';
    return textMatch || ariaMatch;
  });

  if (!targetButton) throw new Error('Target "Authorize Ledger" button not found semantically.');

  // Extract dynamic runtime attributes
  const result = {
    success: true,
    tagName: targetButton.tagName.toLowerCase(),
    semanticText: targetButton.textContent.trim(),
    dynamicUuidQa: targetButton.getAttribute('data-qa'),
    dynamicId: targetButton.id,
    role: targetButton.getAttribute('role') || 'button',
    ariaLabel: targetButton.getAttribute('aria-label'),
  };

  if (action === 'click') {
    targetButton.click();
    result.actionExecuted = 'click';
  }

  return result;
})();
```

---

## 5. Chain-of-Thought (CoT) Accessibility System Prompt

Documented in [`cot_accessibility_prompt.md`](file:///D:/Frugal%20Testing/Frugal-Testing-Assignment/Q3-Shadow-DOM/cot_accessibility_prompt.md).

### Core Features of the Prompt:
- **Zero-Tolerance Negative Constraints:** Explicitly forbids CSS classes (`.action-trigger`), structural index XPaths (`//div[2]/button`), and dynamic UUID attributes.
- **Mandatory Accessibility Primitives:** Enforces locators based on W3C ARIA roles (`role="button"`, `role="alert"`), accessible names (`aria-label`, text content), and state attributes (`aria-checked`, `aria-live`, `aria-busy`).
- **5-Stage Reasoning Engine:**
  1. Role Extraction
  2. Accessible Name Resolution
  3. State & Boundary Context
  4. Hierarchical Encapsulation
  5. Resilience Audit

---

## 6. Automated Test Results (3 / 3 Passed)

| Test Case | Description | Result | Evidence |
| :--- | :--- | :--- | :--- |
| `test_nested_shadow_dom_pathfinding_and_ledger_authorization` | Pierces closed + open Shadow DOM and iframe, extracts UUID, clicks button, and verifies postMessage event | **PASSED** | [`01_shadow_dom_ledger_authorized.png`](file:///D:/Frugal%20Testing/Frugal-Testing-Assignment/Q3-Shadow-DOM/evidence/01_shadow_dom_ledger_authorized.png) |
| `test_dynamic_uuid_resilience_across_page_refreshes` | Executes 3 consecutive page refreshes, capturing 3 distinct UUIDs while maintaining 100% pathfinding success | **PASSED** | [`02_dynamic_uuid_mutation_proof.png`](file:///D:/Frugal%20Testing/Frugal-Testing-Assignment/Q3-Shadow-DOM/evidence/02_dynamic_uuid_mutation_proof.png) |
| `test_closed_shadow_boundary_security_enforcement` | Asserts standard browser encapsulation: `element.shadowRoot === null` and internal elements hidden from outer document | **PASSED** | Documented in `q3_execution_log.json` |

---

## 7. How to Run & Reproduce Q3

```powershell
# From repository root with activated .venv:
.\.venv\Scripts\Activate.ps1

# Run the automated Q3 test suite:
pytest Q3-Shadow-DOM/tests -v -s
```

