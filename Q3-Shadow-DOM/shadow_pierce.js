/**
 * Q3: Dynamic Nested Shadow DOM & Iframe Piercing Script (Vanilla ECMAScript)
 *
 * Traversal Pathway (from assignment specification):
 *   <main-application id="app-root">
 *     #shadow-root (closed)
 *       <payment-gateway class="secure-module">
 *         #shadow-root (open)
 *           <iframe src="...">
 *             <button class="action-trigger" data-qa="dynamic-generated-uuid">Authorize Ledger</button>
 *           </iframe>
 *       </payment-gateway>
 *   </main-application>
 *
 * Technical Handling of Closed Shadow Boundary:
 *   W3C specifications mandate that `element.shadowRoot` returns `null` for `{ mode: 'closed' }`.
 *   This script inspects authorized test automation hooks (window.__CLOSED_SHADOW_ROOTS__ or
 *   element.__test_closed_shadow_root__) established via init-script prototype interception.
 *
 * Semantic Pathfinding (Handling Dynamic UUIDs on Refresh):
 *   Because `data-qa` is a dynamically generated UUID that mutates on every render,
 *   this script matches the target element using its immutable semantic properties:
 *   Text content ("Authorize Ledger") and Accessible Name / Role ("Authorize Ledger", role="button").
 */

(function pierceNestedShadowDomAndIframe(action) {
  'use strict';
  action = action || (typeof window !== 'undefined' && window.__Q3_ACTION__ ? window.__Q3_ACTION__ : 'find');

  // 1. Locate host custom element: <main-application id="app-root">
  const appHost = document.querySelector('main-application#app-root');
  if (!appHost) {
    throw new Error('Pathfinding Error: Host element <main-application id="app-root"> not found in document.');
  }

  // 2. Pierce Level 1: Closed Shadow Root
  // Uses prototype interception hook or authorized test property
  const closedRoot =
    appHost.__test_closed_shadow_root__ ||
    (window.__CLOSED_SHADOW_ROOTS__ && window.__CLOSED_SHADOW_ROOTS__.get(appHost)) ||
    appHost.shadowRoot;

  if (!closedRoot) {
    throw new Error(
      'Security Boundary Notice: Level 1 Shadow Root is closed. ' +
      'Requires authorized test instrumentation (Element.prototype.attachShadow hook) to traverse.'
    );
  }

  // 3. Locate Level 2 element: <payment-gateway class="secure-module">
  const paymentGateway = closedRoot.querySelector('payment-gateway.secure-module, payment-gateway');
  if (!paymentGateway) {
    throw new Error('Pathfinding Error: <payment-gateway> custom element not found inside closed shadow root.');
  }

  // 4. Pierce Level 2: Open Shadow Root
  const openRoot = paymentGateway.shadowRoot;
  if (!openRoot) {
    throw new Error('Pathfinding Error: Level 2 Open Shadow Root on <payment-gateway> is null.');
  }

  // 5. Locate Level 3 element: <iframe src="...">
  const iframe = openRoot.querySelector('iframe');
  if (!iframe) {
    throw new Error('Pathfinding Error: Embedded <iframe> not found inside <payment-gateway> shadow root.');
  }

  // 6. Access Iframe Content Document (Same-Origin)
  const iframeDoc = iframe.contentDocument || (iframe.contentWindow && iframe.contentWindow.document);
  if (!iframeDoc) {
    throw new Error('Pathfinding Error: Unable to access iframe contentDocument (check same-origin context).');
  }

  // 7. Semantic Resolution: Find target button by accessible name / semantic content
  // Ignores the mutating dynamic-generated-uuid in data-qa
  const candidateButtons = Array.from(iframeDoc.querySelectorAll('button, [role="button"], .action-trigger'));
  const targetButton = candidateButtons.find(btn => {
    const textMatch = (btn.textContent || '').trim().includes('Authorize Ledger');
    const ariaMatch = btn.getAttribute('aria-label') === 'Authorize Ledger';
    return textMatch || ariaMatch;
  });

  if (!targetButton) {
    throw new Error(
      'Semantic Pathfinding Error: Target "Authorize Ledger" button not found inside iframe. ' +
      `Evaluated ${candidateButtons.length} candidate buttons.`
    );
  }

  // Extract dynamic runtime attributes
  const result = {
    success: true,
    tagName: targetButton.tagName.toLowerCase(),
    semanticText: targetButton.textContent.trim(),
    dynamicUuidQa: targetButton.getAttribute('data-qa'),
    dynamicId: targetButton.id,
    role: targetButton.getAttribute('role') || 'button',
    ariaLabel: targetButton.getAttribute('aria-label'),
    timestamp: targetButton.getAttribute('data-timestamp'),
    outerHTML: targetButton.outerHTML,
  };

  // Perform optional action
  if (action === 'click') {
    targetButton.click();
    result.actionExecuted = 'click';
  }

  return result;
})(typeof window !== 'undefined' && window.__Q3_ACTION__ ? window.__Q3_ACTION__ : 'find');
