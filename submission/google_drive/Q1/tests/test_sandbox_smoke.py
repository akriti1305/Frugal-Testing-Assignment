"""
FrugalMart Sandbox Smoke & Verification Test Suite
Executes end-to-end sanity verification for the local e-commerce sandbox,
covering API endpoints, DOM transitions, size selection, cart management,
controlled structural drift telemetry, and screenshot evidence capture.
"""

import os
import sys
import time
import threading
from pathlib import Path
import pytest
import requests
import uvicorn
from playwright.sync_api import sync_playwright

TESTS_DIR = Path(__file__).resolve().parent
Q1_DIR = TESTS_DIR.parent
EVIDENCE_DIR = Q1_DIR / "evidence"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

# Path to app module
sys.path.insert(0, str(Q1_DIR))
from app.main import app

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8000
BASE_URL = f"http://{SERVER_HOST}:{SERVER_PORT}"


class UvicornTestServer(threading.Thread):
    def __init__(self, host=SERVER_HOST, port=SERVER_PORT):
        super().__init__(daemon=True)
        config = uvicorn.Config(app=app, host=host, port=port, log_level="warning")
        self.server = uvicorn.Server(config=config)

    def run(self):
        self.server.run()

    def stop(self):
        self.server.should_exit = True


@pytest.fixture(scope="session", autouse=True)
def start_sandbox_server():
    """Starts local FastAPI sandbox server on a daemon thread for the test session if not already running."""
    try:
        res = requests.get(f"{BASE_URL}/api/health", timeout=0.5)
        if res.status_code == 200:
            yield
            return
    except Exception:
        pass

    server = UvicornTestServer()
    server.start()

    # Wait for server readiness
    max_wait = 10
    start_time = time.time()
    ready = False
    while time.time() - start_time < max_wait:
        try:
            res = requests.get(f"{BASE_URL}/api/health", timeout=1)
            if res.status_code == 200:
                ready = True
                break
        except Exception:
            time.sleep(0.2)

    if not ready:
        pytest.fail("FastAPI sandbox server failed to start within timeout")

    yield

    server.stop()


def test_api_health_and_products():
    """Verify backend health and product catalog integrity."""
    # Health check
    health_res = requests.get(f"{BASE_URL}/api/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "healthy"

    # Products catalog
    prod_res = requests.get(f"{BASE_URL}/api/products")
    assert prod_res.status_code == 200
    products = prod_res.json()
    assert len(products) >= 8, f"Expected at least 8 products, got {len(products)}"

    # Validate first product attributes
    first = products[0]
    assert first["id"] == "prod-101"
    assert "sizes" in first and len(first["sizes"]) == 4
    assert first["price"] > 0


def test_api_cart_operations_and_validation():
    """Verify backend cart CRUD, monetary calculation, and input rejection."""
    # 1. Reset cart
    reset_res = requests.post(f"{BASE_URL}/api/cart/reset")
    assert reset_res.status_code == 200
    assert reset_res.json()["item_count"] == 0

    # 2. Reject invalid product ID
    bad_prod = requests.post(
        f"{BASE_URL}/api/cart/items",
        json={"product_id": "nonexistent-item", "size": "M", "quantity": 1},
    )
    assert bad_prod.status_code == 404

    # 3. Reject invalid size
    bad_size = requests.post(
        f"{BASE_URL}/api/cart/items",
        json={"product_id": "prod-101", "size": "XXL", "quantity": 1},
    )
    assert bad_size.status_code == 400

    # 4. Reject invalid quantity (0, negative, or > 10)
    bad_qty_zero = requests.post(
        f"{BASE_URL}/api/cart/items",
        json={"product_id": "prod-101", "size": "M", "quantity": 0},
    )
    assert bad_qty_zero.status_code == 422

    bad_qty_high = requests.post(
        f"{BASE_URL}/api/cart/items",
        json={"product_id": "prod-101", "size": "M", "quantity": 15},
    )
    assert bad_qty_high.status_code == 422

    # 5. Add valid item
    add_res = requests.post(
        f"{BASE_URL}/api/cart/items",
        json={"product_id": "prod-101", "size": "M", "quantity": 2},
    )
    assert add_res.status_code == 201
    cart = add_res.json()
    assert cart["item_count"] == 2
    assert cart["subtotal"] == 2499 * 2
    assert cart["total"] == cart["subtotal"]  # >= 1500 qualifies for free shipping

    # 6. Update quantity
    item_id = "cart-prod-101-M"
    put_res = requests.put(
        f"{BASE_URL}/api/cart/items/{item_id}/quantity",
        json={"quantity": 3},
    )
    assert put_res.status_code == 200
    assert put_res.json()["items"][0]["quantity"] == 3
    assert put_res.json()["subtotal"] == 2499 * 3

    # 7. Delete item
    del_res = requests.delete(f"{BASE_URL}/api/cart/items/{item_id}")
    assert del_res.status_code == 200
    assert del_res.json()["item_count"] == 0


def test_frontend_browser_smoke_and_evidence():
    """
    Playwright headless verification of FrugalMart UI:
    - Page loading & aria-busy transition
    - Real product card rendering
    - Size selection reactivity
    - Add to Cart & Cart Drawer open
    - Stepper quantity update & subtotal calculation
    - Evidence screenshot captures
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 850})
        page = context.new_page()

        # Reset cart prior to UI test
        requests.post(f"{BASE_URL}/api/cart/reset")

        # 1. Navigate to home
        page.goto(BASE_URL)
        assert "FrugalMart" in page.title()

        # 2. Wait for loading transition: aria-busy must become false
        catalog = page.locator("#product-catalog-container")
        catalog.wait_for()
        page.wait_for_function(
            "() => document.getElementById('product-catalog-container').getAttribute('aria-busy') === 'false'"
        )

        # 3. Assert 8 real product cards are mounted
        product_cards = page.locator(".product-card:not(.skeleton-card)")
        assert product_cards.count() >= 8

        # Capture evidence 1: Catalog Loaded
        screenshot_catalog = EVIDENCE_DIR / "01_catalog_loaded.png"
        page.screenshot(path=str(screenshot_catalog), full_page=False)
        assert screenshot_catalog.exists()

        # 4. Size Selection on first product (prod-101)
        first_card = page.locator('[data-testid="product-card-prod-101"]')
        size_l_btn = first_card.locator('[data-testid="size-btn-prod-101-L"]')
        size_l_btn.click()

        # Assert selection reactivity
        assert "active" in (size_l_btn.get_attribute("class") or "")
        preview = first_card.locator("#preview-size-prod-101")
        assert "Size: L" in preview.text_content()

        # 5. Add to Cart
        add_btn = first_card.locator('[data-testid="add-to-cart-btn-prod-101"]')
        add_btn.click()

        # 6. Verify Cart Drawer opens automatically
        cart_drawer = page.locator("#cart-drawer-backdrop")
        page.wait_for_function("() => document.getElementById('cart-drawer-backdrop').classList.contains('open')")

        # Verify badge count
        badge = page.locator('[data-testid="cart-badge"]')
        assert badge.text_content() == "1"

        # Verify cart item inside drawer
        cart_item = page.locator('[data-testid="cart-item-cart-prod-101-L"]')
        assert cart_item.is_visible()
        qty_val = cart_item.locator('[data-testid="qty-value-cart-prod-101-L"]')
        assert qty_val.text_content().strip() == "1"

        # Verify subtotal matches unit price (2,499)
        subtotal = page.locator('[data-testid="cart-subtotal-val"]')
        assert "2,499" in subtotal.text_content()

        # 7. Quantity Increment
        increment_btn = cart_item.locator('[data-testid="qty-increment-cart-prod-101-L"]')
        increment_btn.click()

        # Wait for quantity to update to 2
        page.wait_for_function(
            "() => document.querySelector('[data-testid=\"qty-value-cart-prod-101-L\"]').textContent.trim() === '2'"
        )
        assert "4,998" in subtotal.text_content()

        # Capture evidence 2: Active Cart Drawer with Updated Quantity
        screenshot_cart = EVIDENCE_DIR / "02_cart_drawer_active.png"
        page.screenshot(path=str(screenshot_cart), full_page=False)
        assert screenshot_cart.exists()

        browser.close()


def test_controlled_structural_drift_mode():
    """
    Verifies that enabling ?drift=true successfully schedules and executes
    the controlled element replacement simulation and logs telemetry events.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 850})

        # Navigate with drift query parameter
        page.goto(f"{BASE_URL}/?drift=true")

        # Wait for catalog to finish loading and structural drift to complete
        page.wait_for_function(
            "() => window.__FRUGAL_DIAGNOSTICS__ && window.__FRUGAL_DIAGNOSTICS__.some(e => e.event === 'drift:re-render_completed')",
            timeout=5000,
        )

        # Retrieve diagnostics array
        diagnostics = page.evaluate("() => window.__FRUGAL_DIAGNOSTICS__")
        events = [d["event"] for d in diagnostics]

        assert "drift:scheduled" in events
        assert "drift:re-render_started" in events
        assert "drift:re-render_completed" in events

        # Verify UI toggle pill indicates active drift state
        pill = page.locator("#test-mode-drift-pill")
        assert "drift-active" in (pill.get_attribute("class") or "")
        assert "DRIFT: ON" in pill.text_content()

        # Capture evidence 3: Structural Drift Active Mode
        screenshot_drift = EVIDENCE_DIR / "03_drift_mode_active.png"
        page.screenshot(path=str(screenshot_drift), full_page=False)
        assert screenshot_drift.exists()

        browser.close()

