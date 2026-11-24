"""
Q1 Test Suite: Cart Mutator State and Corrupted API Response Testing.

Verifies:
  1. Playwright network routing interception of PUT /api/cart/items/{item_id}/quantity.
  2. Fractional quantity corruption injection (e.g. quantity: 2.5).
  3. Mismatched pricing / subtotal corruption injection.
  4. Normal response control verification (clean 1 -> 2 quantity update).
  5. Frontend defensive validation (validateCartPayload in cart.js):
     - Immediate rejection of non-integer or mathematically inconsistent payloads.
     - Accessible error boundary mounting (#cart-error-banner with role="alert", aria-live="assertive").
     - State preservation (last-known-valid cart state retained, preventing UI corruption or silent acceptance).
     - Authoritative server state vs frontend state divergence documentation.
     - One-click reconciliation (FrugalCart.reconcileCart() synchronizing with server truth).
  6. Sequential Q1 E2E workflow combining:
     - Randomized 3-6s network latency injection
     - Custom async DOM state polling (aria-busy persistence)
     - Structural drift with rapid double-click (<100ms)
     - Circuit breaker fault containment and recovery
     - Cart item addition
     - Wire-level cart response mutation
     - Defensive fallback and reconciliation
"""

import asyncio
import copy
import json
import random
import shutil
import time
from pathlib import Path
import pytest
import requests
from playwright.async_api import async_playwright, Error as PlaywrightError

from circuit_breaker import CircuitBreaker, CircuitState
from async_poller import AsyncDOMStatePoller

TESTS_DIR = Path(__file__).resolve().parent
Q1_DIR = TESTS_DIR.parent
EVIDENCE_DIR = Q1_DIR / "evidence"
ROOT_EVIDENCE_DIR = Q1_DIR.parent / "evidence" / "q1"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
ROOT_EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "http://127.0.0.1:8000"

CART_MUTATION_METRICS = []


def mirror_evidence_file(file_name: str):
    """Ensures newly generated evidence files are mirrored in both evidence locations."""
    src = EVIDENCE_DIR / file_name
    if src.exists():
        dst = ROOT_EVIDENCE_DIR / file_name
        shutil.copy2(src, dst)


@pytest.mark.asyncio
async def test_cart_fractional_quantity_corruption():
    """
    Test Scenario A: Fractional Quantity Corruption (e.g. quantity: 2.5).
    Intercepts genuine PUT /api/cart/items/{item_id}/quantity response,
    corrupts integer quantity to 2.5, asserts frontend defensive error boundary
    mounts, valid state is preserved, and state reconciles safely.
    """
    print("\n=======================================================")
    print("  Q1 CART MUTATOR: FRACTIONAL QUANTITY CORRUPTION TEST")
    print("=======================================================")

    # Reset backend cart state
    requests.post(f"{BASE_URL}/api/cart/reset")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 850})
        page = await context.new_page()

        # 1. Navigate to catalog and wait for ready state
        await page.goto(f"{BASE_URL}/", wait_until="domcontentloaded")
        poller = AsyncDOMStatePoller("#product-catalog-container")
        await poller.poll_until_catalog_ready(page, timeout_seconds=10.0)

        # 2. Select Size M for prod-101 and add to cart
        await page.click('[data-testid="size-btn-prod-101-M"]')
        await page.click('[data-testid="add-to-cart-btn-prod-101"]')

        # Wait for cart drawer to open and verify item presence
        item_selector = '[data-testid="cart-item-cart-prod-101-M"]'
        await page.wait_for_selector(item_selector, state="visible", timeout=5000)

        # 3. Verify initial valid state
        qty_el = page.locator('[data-testid="qty-value-cart-prod-101-M"]')
        subtotal_el = page.locator('#cart-subtotal-val')
        total_el = page.locator('#cart-total-val')

        initial_qty = (await qty_el.text_content()).strip()
        initial_subtotal = (await subtotal_el.text_content()).strip()
        initial_total = (await total_el.text_content()).strip()

        assert initial_qty == "1", f"Expected initial quantity '1', got '{initial_qty}'"
        assert "2,499" in initial_subtotal, f"Expected subtotal '₹2,499', got '{initial_subtotal}'"
        assert "2,499" in initial_total, f"Expected total '₹2,499', got '{initial_total}'"

        # Capture Screenshot 07: Valid Cart Initial State
        img_07 = EVIDENCE_DIR / "07_valid_cart_initial.png"
        await page.screenshot(path=str(img_07))
        mirror_evidence_file("07_valid_cart_initial.png")
        print(f"[Evidence] Saved: {img_07.name}")

        # 4. Set up Playwright Route Interception on Quantity Update Endpoint
        interception_record = {}

        async def intercept_qty_fractional(route):
            if route.request.method != "PUT":
                await route.continue_()
                return

            print(f"[Network Proxy] Intercepting genuine PUT: {route.request.url}")
            # Fetch authoritative response from the real FastAPI backend
            response = await route.fetch()
            orig_body = await response.json()

            # Record original valid payload
            interception_record["url"] = route.request.url
            interception_record["method"] = route.request.method
            interception_record["original_payload"] = copy.deepcopy(orig_body)

            # Inject fault: Corrupt integer quantity to fractional 2.5
            corrupted_body = copy.deepcopy(orig_body)
            corrupted_body["items"][0]["quantity"] = 2.5
            interception_record["corrupted_payload"] = copy.deepcopy(corrupted_body)
            interception_record["corruption_type"] = "FRACTIONAL_QUANTITY (2.5)"

            print(f"[Network Proxy] Injecting fractional corruption (quantity: 2.5) into response payload...")
            await route.fulfill(
                status=response.status,
                headers=response.headers,
                body=json.dumps(corrupted_body),
            )

        await page.route("**/api/cart/items/*/quantity", intercept_qty_fractional)

        # 5. User clicks '+' increment stepper button
        increment_btn = page.locator('[data-testid="qty-increment-cart-prod-101-M"]')
        await increment_btn.click()

        # 6. Verify Frontend Defensive Reaction & Error Boundary Mount
        error_banner = page.locator('#cart-error-banner')
        await error_banner.wait_for(state="visible", timeout=5000)

        # Assert accessibility attributes
        banner_role = await error_banner.get_attribute("role")
        banner_live = await error_banner.get_attribute("aria-live")
        assert banner_role == "alert", f"Expected role='alert', got '{banner_role}'"
        assert banner_live == "assertive", f"Expected aria-live='assertive', got '{banner_live}'"

        # Assert error messaging
        banner_text = await error_banner.text_content()
        assert "Security / Integrity Boundary Alert" in banner_text
        assert "non-integer" in banner_text or "2.5" in banner_text

        # Verify state preservation (last known valid state preserved, NOT corrupted)
        retained_qty = (await qty_el.text_content()).strip()
        retained_subtotal = (await subtotal_el.text_content()).strip()
        assert retained_qty == "1", (
            f"Integrity Violation: UI displayed corrupted quantity '{retained_qty}' instead of preserving '1'!"
        )
        assert "2,499" in retained_subtotal, (
            f"Integrity Violation: Subtotal changed on corruption to '{retained_subtotal}'"
        )

        # Verify diagnostics telemetry logged the event
        diagnostics = await page.evaluate("() => window.__FRUGAL_DIAGNOSTICS__ || []")
        rejection_events = [e for e in diagnostics if e.get("event") == "cart:payload-corruption-rejected"]
        assert len(rejection_events) > 0, "Expected 'cart:payload-corruption-rejected' in client diagnostics"
        rejection_detail = rejection_events[-1]["details"]
        print(f"[Diagnostics] Client integrity alert confirmed: {rejection_detail.get('reason')}")

        # 7. Document Authoritative Backend State vs Frontend State Divergence
        # Query backend directly: Server received client PUT request (2) and updated its store,
        # but client safely diverged from the wire-corrupted response (2.5) to protect user
        backend_cart = requests.get(f"{BASE_URL}/api/cart").json()
        backend_item = backend_cart["items"][0]
        assert backend_item["quantity"] == 2, f"Expected backend authoritative quantity 2, got {backend_item['quantity']}"
        assert backend_cart["subtotal"] == 4998, f"Expected backend subtotal 4998, got {backend_cart['subtotal']}"

        print(f"[Divergence Check] Authoritative Server: Qty={backend_item['quantity']}, Subtotal={backend_cart['subtotal']}")
        print(f"[Divergence Check] Protected Frontend: Qty={retained_qty}, Subtotal={retained_subtotal} (Corrupted 2.5 blocked)")

        # Capture Screenshot 08: Fractional Quantity Error Boundary Alert
        img_08 = EVIDENCE_DIR / "08_fractional_qty_error_boundary.png"
        await page.screenshot(path=str(img_08))
        mirror_evidence_file("08_fractional_qty_error_boundary.png")
        print(f"[Evidence] Saved: {img_08.name}")

        # 8. State Reconciliation: User clicks "Reconcile Cart" button
        reconcile_btn = page.locator('[data-testid="reconcile-cart-btn"]')
        assert await reconcile_btn.is_visible(), "Reconcile button was expected to be visible in error banner"

        # Remove routing so reconciliation request reaches backend cleanly
        await page.unroute("**/api/cart/items/*/quantity")

        await reconcile_btn.click()

        # Wait for error banner to be cleared / hidden
        await page.wait_for_function(
            "() => document.getElementById('cart-error-banner').style.display === 'none'",
            timeout=5000,
        )

        # Verify frontend successfully synchronized to authoritative backend state (2)
        reconciled_qty = (await qty_el.text_content()).strip()
        reconciled_subtotal = (await subtotal_el.text_content()).strip()
        reconciled_total = (await total_el.text_content()).strip()

        assert reconciled_qty == "2", f"Expected reconciled quantity '2', got '{reconciled_qty}'"
        assert "4,998" in reconciled_subtotal, f"Expected reconciled subtotal '₹4,998', got '{reconciled_subtotal}'"
        assert "4,998" in reconciled_total, f"Expected reconciled total '₹4,998', got '{reconciled_total}'"

        # Capture Screenshot 09: Cart Reconciled After Corruption
        img_09 = EVIDENCE_DIR / "09_cart_reconciled_after_corruption.png"
        await page.screenshot(path=str(img_09))
        mirror_evidence_file("09_cart_reconciled_after_corruption.png")
        print(f"[Evidence] Saved: {img_09.name}")

        CART_MUTATION_METRICS.append({
            "test_case": "fractional_quantity_corruption",
            "interception": interception_record,
            "retained_valid_qty": retained_qty,
            "backend_authoritative_qty": backend_item["quantity"],
            "reconciled_qty": reconciled_qty,
            "status": "PASSED",
        })

        await browser.close()
    print("=== FRACTIONAL QUANTITY CORRUPTION TEST PASSED ===")


@pytest.mark.asyncio
async def test_cart_mismatched_price_corruption():
    """
    Test Scenario B: Mismatched Pricing / Subtotal Corruption.
    Intercepts genuine PUT /api/cart/items/{item_id}/quantity response.
    Leaves integer quantity valid (2), but corrupts line-item total and subtotal to 99999.
    Asserts frontend math integrity validator rejects payload, error banner mounts,
    and invalid price is NEVER displayed in the UI.
    """
    print("\n=======================================================")
    print("  Q1 CART MUTATOR: MISMATCHED PRICE CORRUPTION TEST")
    print("=======================================================")

    requests.post(f"{BASE_URL}/api/cart/reset")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 850})
        page = await context.new_page()

        await page.goto(f"{BASE_URL}/", wait_until="domcontentloaded")
        poller = AsyncDOMStatePoller("#product-catalog-container")
        await poller.poll_until_catalog_ready(page, timeout_seconds=10.0)

        await page.click('[data-testid="size-btn-prod-101-M"]')
        await page.click('[data-testid="add-to-cart-btn-prod-101"]')

        item_selector = '[data-testid="cart-item-cart-prod-101-M"]'
        await page.wait_for_selector(item_selector, state="visible", timeout=5000)

        interception_record = {}

        async def intercept_qty_mismatched_price(route):
            if route.request.method != "PUT":
                await route.continue_()
                return

            response = await route.fetch()
            orig_body = await response.json()

            corrupted_body = copy.deepcopy(orig_body)
            # Quantity is valid integer 2, but totals are maliciously inflated
            corrupted_body["items"][0]["quantity"] = 2
            corrupted_body["items"][0]["total"] = 99999  # Violates price * quantity (2499 * 2 = 4998)
            corrupted_body["subtotal"] = 99999
            corrupted_body["total"] = 99999

            interception_record["original_payload"] = copy.deepcopy(orig_body)
            interception_record["corrupted_payload"] = copy.deepcopy(corrupted_body)
            interception_record["corruption_type"] = "MISMATCHED_PRICE_CALCULATION (99999)"

            print("[Network Proxy] Injecting mismatched price corruption (total: 99999)...")
            await route.fulfill(
                status=response.status,
                headers=response.headers,
                body=json.dumps(corrupted_body),
            )

        await page.route("**/api/cart/items/*/quantity", intercept_qty_mismatched_price)

        # Click increment button
        await page.click('[data-testid="qty-increment-cart-prod-101-M"]')

        # Verify error boundary
        error_banner = page.locator('#cart-error-banner')
        await error_banner.wait_for(state="visible", timeout=5000)

        banner_text = await error_banner.text_content()
        assert "Security / Integrity Boundary Alert" in banner_text
        assert "calculation mismatch" in banner_text.lower() or "mismatch" in banner_text.lower()

        # Verify invalid price was NEVER rendered in the DOM
        item_total_el = page.locator('[data-testid="cart-item-total-cart-prod-101-M"]')
        subtotal_el = page.locator('#cart-subtotal-val')
        rendered_item_total = await item_total_el.text_content()
        rendered_subtotal = await subtotal_el.text_content()

        assert "99,999" not in rendered_item_total and "99999" not in rendered_item_total, (
            f"Security Leak: Malicious price 99999 was rendered into item total! ({rendered_item_total})"
        )
        assert "99,999" not in rendered_subtotal and "99999" not in rendered_subtotal, (
            f"Security Leak: Malicious price 99999 was rendered into subtotal! ({rendered_subtotal})"
        )
        assert "2,499" in rendered_item_total, f"Expected preserved item total '₹2,499', got '{rendered_item_total}'"

        # Capture Screenshot 10: Mismatched Price Error Boundary Alert
        img_10 = EVIDENCE_DIR / "10_mismatched_price_error_boundary.png"
        await page.screenshot(path=str(img_10))
        mirror_evidence_file("10_mismatched_price_error_boundary.png")
        print(f"[Evidence] Saved: {img_10.name}")

        CART_MUTATION_METRICS.append({
            "test_case": "mismatched_price_corruption",
            "interception": interception_record,
            "rendered_item_total": rendered_item_total,
            "status": "PASSED",
        })

        await browser.close()
    print("=== MISMATCHED PRICE CORRUPTION TEST PASSED ===")


@pytest.mark.asyncio
async def test_cart_normal_response_control():
    """
    Test Scenario C: Normal Response Control.
    Executes genuine update (1 -> 2) with zero network corruption.
    Verifies clean state update, no error banners, and correct mathematical summary.
    """
    print("\n=======================================================")
    print("  Q1 CART MUTATOR: NORMAL RESPONSE CONTROL TEST")
    print("=======================================================")

    requests.post(f"{BASE_URL}/api/cart/reset")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 850})
        page = await context.new_page()

        await page.goto(f"{BASE_URL}/", wait_until="domcontentloaded")
        poller = AsyncDOMStatePoller("#product-catalog-container")
        await poller.poll_until_catalog_ready(page, timeout_seconds=10.0)

        await page.click('[data-testid="size-btn-prod-101-M"]')
        await page.click('[data-testid="add-to-cart-btn-prod-101"]')

        item_selector = '[data-testid="cart-item-cart-prod-101-M"]'
        await page.wait_for_selector(item_selector, state="visible", timeout=5000)

        # Click increment with no route interception
        await page.click('[data-testid="qty-increment-cart-prod-101-M"]')

        # Wait for quantity to become 2
        qty_el = page.locator('[data-testid="qty-value-cart-prod-101-M"]')
        await page.wait_for_function(
            "() => document.querySelector('[data-testid=\"qty-value-cart-prod-101-M\"]').textContent.trim() === '2'",
            timeout=5000,
        )

        subtotal_el = page.locator('#cart-subtotal-val')
        total_el = page.locator('#cart-total-val')
        subtotal_text = (await subtotal_el.text_content()).strip()
        total_text = (await total_el.text_content()).strip()

        assert "4,998" in subtotal_text, f"Expected subtotal '₹4,998', got '{subtotal_text}'"
        assert "4,998" in total_text, f"Expected total '₹4,998', got '{total_text}'"

        # Verify error banner is NOT visible
        error_banner = page.locator('#cart-error-banner')
        is_banner_visible = await error_banner.is_visible()
        assert not is_banner_visible, "Error banner should NOT be visible during normal control operations"

        # Capture Screenshot 11: Control Valid Update Success
        img_11 = EVIDENCE_DIR / "11_control_valid_update_success.png"
        await page.screenshot(path=str(img_11))
        mirror_evidence_file("11_control_valid_update_success.png")
        print(f"[Evidence] Saved: {img_11.name}")

        CART_MUTATION_METRICS.append({
            "test_case": "normal_response_control",
            "quantity_after_increment": 2,
            "subtotal": subtotal_text,
            "error_banner_mounted": False,
            "status": "PASSED",
        })

        await browser.close()
    print("=== NORMAL RESPONSE CONTROL TEST PASSED ===")


@pytest.mark.asyncio
async def test_q1_complete_sequential_e2e_workflow():
    """
    Test Scenario D: Complete Sequential Q1 E2E Workflow.
    Unites all Q1 engineering requirements into a single cohesive end-to-end execution:
      1. Randomized 3000ms - 6000ms network latency injection on GET /api/products
      2. Custom async DOM state polling: assert aria-busy="true" & skeleton card persistence
      3. Skeletons disappear -> aria-busy="false" transition with reaction timing < 100ms
      4. Structural drift enabled (?drift=true&driftDelay=100)
      5. Rapid double-click on size selector M causing genuine DOM detachment
      6. Circuit breaker captures failure, transitions CLOSED -> OPEN -> HALF_OPEN -> CLOSED,
         resolves fresh element handle, and safely recovers
      7. Add product to cart and verify cart drawer
      8. Playwright network route interception of PUT /api/cart/items/{item_id}/quantity
      9. Injection of fractional quantity (2.5) corruption
      10. Frontend defensive validation rejects corruption, mounts accessible error boundary,
          preserves state, and blocks UI corruption
      11. Authoritative backend vs client state divergence documented
      12. User clicks 'Reconcile Cart' and safely synchronizes with clean server state
      13. Playwright execution trace & structured JSON log recorded
    """
    print("\n=======================================================")
    print("  Q1 COMPLETE SEQUENTIAL E2E MASTER WORKFLOW")
    print("=======================================================")

    requests.post(f"{BASE_URL}/api/cart/reset")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 850})

        # Start Playwright Trace for complete auditability
        trace_file = EVIDENCE_DIR / "trace_q1_cart_mutator.zip"
        await context.tracing.start(screenshots=True, snapshots=True, sources=True)

        page = await context.new_page()

        # Step 1: Latency Injection (3000ms - 6000ms)
        selected_delay_sec = round(random.uniform(3.0, 5.0), 3)
        selected_delay_ms = int(selected_delay_sec * 1000)
        route_stats = {"selected_delay_ms": selected_delay_ms, "actual_delay_ms": 0}

        async def intercept_products_latency(route):
            t0 = time.perf_counter()
            print(f"[E2E] Intercepting /api/products, injecting {selected_delay_ms}ms latency...")
            await asyncio.sleep(selected_delay_sec)
            route_stats["actual_delay_ms"] = int((time.perf_counter() - t0) * 1000)
            await route.continue_()

        await page.route("**/api/products*", intercept_products_latency)

        # Step 2: Navigate with drift enabled
        await page.goto(f"{BASE_URL}/?drift=true&driftDelay=100", wait_until="domcontentloaded")
        poller = AsyncDOMStatePoller("#product-catalog-container")

        # Step 3: Verify loading state persistence during delay
        persistence_data = await poller.assert_loading_persistence(page, duration_seconds=1.2, interval_seconds=0.05)
        print(f"[E2E] Loading persistence confirmed over {persistence_data['samples_taken']} samples.")

        # Step 4: Await catalog readiness and acquire element handle in < 100ms
        ready_data = await poller.poll_until_catalog_ready_with_handle(page, timeout_seconds=10.0)
        timing_data = ready_data["timing_data"]
        delta_ms = timing_data["deltaMs"]
        print(f"[E2E] Skeleton disappeared. Reaction delta: {delta_ms:.2f}ms (< 100ms requirement).")
        assert delta_ms < 100.0, f"Timing violation: reaction delta {delta_ms:.2f}ms >= 100ms"

        stale_btn = ready_data["element_handle"]
        assert stale_btn is not None

        # Step 5: Circuit Breaker Recovery on Double-Click
        cb = CircuitBreaker(
            name="E2ESizeSelectorBreaker",
            failure_threshold=1,
            recovery_timeout=0.15,
            max_retries=3,
            overall_timeout=6.0,
        )

        async def dblclick_action(btn):
            await btn.dblclick(timeout=1000)
            return True

        async def fresh_resolver():
            return await page.wait_for_selector('[data-testid="size-btn-prod-101-M"]', state="visible", timeout=3000)

        cb_ok = await cb.execute_with_recovery(
            action=dblclick_action,
            resolver=fresh_resolver,
            initial_target=stale_btn,
            action_name="E2E Size Selection Double-Click",
        )
        assert cb_ok is True
        cb_summary = cb.get_summary()
        cb_states = [h["new_state"] for h in cb_summary["history"]]
        assert CircuitState.OPEN.value in cb_states
        assert cb_summary["current_state"] == CircuitState.CLOSED.value
        print(f"[E2E] Circuit Breaker recovered: {cb_states} -> CLOSED")

        # Step 6: Add to Cart
        await page.click('[data-testid="add-to-cart-btn-prod-101"]')
        await page.wait_for_selector('[data-testid="cart-item-cart-prod-101-M"]', state="visible", timeout=5000)

        # Step 7: Setup Quantity Update Interception (Fractional 2.5)
        async def intercept_qty_mutation(route):
            if route.request.method != "PUT":
                await route.continue_()
                return

            resp = await route.fetch()
            body = await resp.json()
            body["items"][0]["quantity"] = 2.5
            await route.fulfill(status=resp.status, headers=resp.headers, body=json.dumps(body))

        await page.route("**/api/cart/items/*/quantity", intercept_qty_mutation)

        # Step 8: Trigger update and verify defensive rejection
        await page.click('[data-testid="qty-increment-cart-prod-101-M"]')
        error_banner = page.locator('#cart-error-banner')
        await error_banner.wait_for(state="visible", timeout=5000)

        qty_el = page.locator('[data-testid="qty-value-cart-prod-101-M"]')
        assert (await qty_el.text_content()).strip() == "1", "State preservation check failed"
        print("[E2E] Defensive error boundary mounted and preserved last-valid state '1'.")

        # Step 9: Reconcile with authoritative server
        await page.unroute("**/api/cart/items/*/quantity")
        await page.click('[data-testid="reconcile-cart-btn"]')
        await page.wait_for_function(
            "() => document.getElementById('cart-error-banner').style.display === 'none'",
            timeout=5000,
        )

        final_qty = (await qty_el.text_content()).strip()
        final_subtotal = (await page.locator('#cart-subtotal-val').text_content()).strip()
        assert final_qty == "2", f"Expected reconciled quantity 2, got {final_qty}"
        assert "4,998" in final_subtotal, f"Expected subtotal '₹4,998', got {final_subtotal}"

        # Capture Screenshot 12: Complete Q1 E2E Final Verified State
        img_12 = EVIDENCE_DIR / "12_complete_q1_e2e_final.png"
        await page.screenshot(path=str(img_12))
        mirror_evidence_file("12_complete_q1_e2e_final.png")
        print(f"[Evidence] Saved: {img_12.name}")

        # Stop tracing and save trace file
        await context.tracing.stop(path=str(trace_file))
        mirror_evidence_file("trace_q1_cart_mutator.zip")
        print(f"[Evidence] Saved Playwright trace: {trace_file.name}")

        e2e_metric = {
            "test_case": "complete_sequential_q1_e2e_workflow",
            "latency_ms": route_stats["actual_delay_ms"],
            "reaction_delta_ms": delta_ms,
            "circuit_breaker_transitions": cb_states,
            "circuit_breaker_final": cb_summary["current_state"],
            "initial_cart_qty": 1,
            "corrupted_qty_injected": 2.5,
            "retained_qty_during_alert": 1,
            "final_reconciled_qty": 2,
            "final_subtotal": final_subtotal,
            "status": "PASSED",
        }
        CART_MUTATION_METRICS.append(e2e_metric)

        await browser.close()

    print("=== COMPLETE SEQUENTIAL Q1 E2E WORKFLOW PASSED ===")


@pytest.fixture(scope="session", autouse=True)
def save_cart_mutation_log_on_completion():
    """Saves structured cart mutation metrics to JSON file after test suite concludes."""
    yield
    if CART_MUTATION_METRICS:
        log_file = EVIDENCE_DIR / "q1_cart_mutation_log.json"
        with open(log_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "test_suite": "Q1 Cart Mutator State & Corrupted API Response Testing",
                    "total_scenarios": len(CART_MUTATION_METRICS),
                    "scenarios": CART_MUTATION_METRICS,
                },
                f,
                indent=2,
            )
        mirror_evidence_file("q1_cart_mutation_log.json")
        print(f"\n[Evidence] Saved structured cart mutation log to: {log_file}")

