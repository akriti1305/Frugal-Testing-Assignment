"""
Standalone Live Video Demonstration Runner for Q1:
UI Race Conditions, Structural DOM Drift, Circuit Breaker Recovery, and Wire-Level Cart Defense.

Designed specifically for visible screen recording during evaluation walkthroughs:
  - Launches a visible headed Chromium browser (headless=False, NO global slow_mo).
  - Reuses FrugalMart FastAPI app, AsyncDOMStatePoller, and CircuitBreaker modules.
  - Preserves exact < 100ms race-condition timing without artificial slowdowns before interaction.
  - Separately measures element handle acquisition latency and interaction initiation latency.
  - Inserts brief observation pauses AFTER predicate verification so each state can be narrated live.

Usage (from repository root):
  .\\.venv\\Scripts\\python.exe Q1-UI-Automation\\run_q1_live_demo.py
"""

import argparse
import asyncio
import copy
import json
import random
import sys
import threading
import time
from pathlib import Path
from typing import Optional

import requests
import uvicorn
from playwright.async_api import async_playwright

Q1_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(Q1_DIR))

from app.main import app
from async_poller import AsyncDOMStatePoller
from circuit_breaker import CircuitBreaker, CircuitState

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8000
BASE_URL = f"http://{SERVER_HOST}:{SERVER_PORT}"


class DemoServerThread(threading.Thread):
    """Runs FrugalMart FastAPI app locally when no external server is already listening."""

    def __init__(self, host: str = SERVER_HOST, port: int = SERVER_PORT):
        super().__init__(daemon=True)
        config = uvicorn.Config(app=app, host=host, port=port, log_level="warning")
        self.server = uvicorn.Server(config=config)

    def run(self):
        self.server.run()

    def stop(self):
        self.server.should_exit = True


def ensure_server_running() -> Optional[DemoServerThread]:
    """Reuses an already-running FrugalMart instance or starts one cleanly."""
    try:
        resp = requests.get(f"{BASE_URL}/api/health", timeout=0.5)
        if resp.status_code == 200:
            print(f"[Server] Reusing active FrugalMart instance at {BASE_URL}")
            return None
    except Exception:
        pass

    server_thread = DemoServerThread()
    server_thread.start()

    deadline = time.perf_counter() + 10.0
    while time.perf_counter() < deadline:
        try:
            resp = requests.get(f"{BASE_URL}/api/health", timeout=0.5)
            if resp.status_code == 200:
                print(f"[Server] Started FrugalMart sandbox server at {BASE_URL}")
                return server_thread
        except Exception:
            time.sleep(0.15)

    raise RuntimeError("Timed out waiting for FrugalMart sandbox server startup.")


def print_banner(step_title: str):
    print("\n" + "=" * 74)
    print(f"  {step_title}")
    print("=" * 74)


async def run_live_demonstration(step_pause: float, hold_seconds: float, wait_for_enter: bool):
    server_thread = ensure_server_running()
    requests.post(f"{BASE_URL}/api/cart/reset", timeout=2.0)

    try:
        async with async_playwright() as p:
            print_banner("LAUNCHING VISIBLE HEADED CHROMIUM (NO GLOBAL slow_mo)")
            browser = await p.chromium.launch(
                headless=False,
                args=["--window-size=1320,900"],
            )
            context = await browser.new_context(viewport={"width": 1280, "height": 820})
            page = await context.new_page()

            poller = AsyncDOMStatePoller(container_selector="#product-catalog-container")

            # -----------------------------------------------------------------
            # SCENARIO 1: Normal Product Catalogue Baseline
            # -----------------------------------------------------------------
            print_banner("SCENARIO 1: NORMAL PRODUCT CATALOGUE (DRIFT: OFF)")
            await page.goto(f"{BASE_URL}/", wait_until="domcontentloaded")
            baseline_ready = await poller.poll_until_catalog_ready(page, timeout_seconds=10.0)
            cards_count = await page.locator(".product-card:not(.skeleton-card)").count()
            drift_pill_text = (await page.locator("#test-mode-drift-pill").text_content()).strip()
            print(f"[Verified] Normal catalogue rendered in {baseline_ready['poll_duration_ms']:.1f} ms.")
            print(f"[Verified] Visible product cards: {cards_count} | Header toggle: '{drift_pill_text}'")
            print(f"[Demo Pause] Observing normal product catalogue for {step_pause:.1f}s...")
            await asyncio.sleep(step_pause)

            # -----------------------------------------------------------------
            # SCENARIO 2: Randomized 3000-6000ms Delay + Visible Skeletons
            # -----------------------------------------------------------------
            print_banner("SCENARIO 2: 3000-6000ms API LATENCY & VISIBLE SKELETON LOADING")
            selected_delay_sec = round(random.uniform(3.2, 5.2), 3)
            selected_delay_ms = int(selected_delay_sec * 1000)
            route_stats = {"selected_delay_ms": selected_delay_ms, "actual_delay_ms": 0}

            async def inject_catalog_latency(route):
                t_start = time.perf_counter()
                print(f"[Network Proxy] Intercepted {route.request.url}")
                print(f"[Network Proxy] Injecting randomized delay: {selected_delay_ms} ms...")
                await asyncio.sleep(selected_delay_sec)
                route_stats["actual_delay_ms"] = int((time.perf_counter() - t_start) * 1000)
                print(f"[Network Proxy] Delay elapsed ({route_stats['actual_delay_ms']} ms). Fulfilling /api/products.")
                await route.continue_()

            await page.route("**/api/products*", inject_catalog_latency)

            drift_url = f"{BASE_URL}/?drift=true&driftDelay=100"
            print(f"[Navigation] Opening {drift_url} (Structural Drift ON, driftDelay=100ms)")
            await page.goto(drift_url, wait_until="domcontentloaded")

            active_pill = (await page.locator("#test-mode-drift-pill").text_content()).strip()
            print(f"[UI State] Header badge now shows: '{active_pill}'")
            print("[Async Poller] Sampling DOM to verify aria-busy='true' and 8 visible skeleton cards...")

            persistence = await poller.assert_loading_persistence(
                page, duration_seconds=1.5, interval_seconds=0.05
            )
            print(
                f"[Verified] Skeleton layout persisted across {persistence['samples_taken']} samples "
                f"({persistence['duration_measured_ms']:.1f} ms elapsed)."
            )

            # -----------------------------------------------------------------
            # SCENARIO 3: Structural Drift + <100ms Double-Click + Circuit Breaker
            # -----------------------------------------------------------------
            print_banner("SCENARIO 3: STRUCTURAL DRIFT, RAPID DOUBLE-CLICK & CIRCUIT BREAKER")
            ready_result = await poller.poll_until_catalog_ready_with_handle(page, timeout_seconds=12.0)
            t_handle_acquired = time.perf_counter()

            timing_data = ready_result["timing_data"]
            handle_acquisition_delta_ms = timing_data["deltaMs"]
            stale_btn_handle = ready_result["element_handle"]
            assert stale_btn_handle is not None, "Expected size button element handle"
            assert handle_acquisition_delta_ms < 100.0, (
                f"Handle acquisition took {handle_acquisition_delta_ms:.2f}ms (expected < 100ms)"
            )

            print(
                f"[Timing] Element handle acquired in {handle_acquisition_delta_ms:.2f} ms "
                f"after skeleton removal (requirement: < 100.00 ms)."
            )

            cb = CircuitBreaker(
                name="FrugalMartLiveDemoBreaker",
                failure_threshold=1,
                recovery_timeout=0.15,
                max_retries=3,
                overall_timeout=6.0,
            )

            interaction_init_ms = None
            attempt_counter = 0

            async def select_size_action(btn_element):
                nonlocal interaction_init_ms, attempt_counter
                attempt_counter += 1
                if attempt_counter == 1:
                    interaction_init_ms = (time.perf_counter() - t_handle_acquired) * 1000.0
                    print(
                        f"[Timing] Rapid double-click initiated {interaction_init_ms:.2f} ms "
                        f"after handle acquisition (Attempt #{attempt_counter})."
                    )
                else:
                    print(f"[Circuit Breaker] Executing recovery double-click on fresh element (Attempt #{attempt_counter})...")
                await btn_element.dblclick(timeout=1000)
                return True

            async def fresh_element_resolver():
                print("[Circuit Breaker] HALF_OPEN: Re-querying DOM for fresh [data-testid='size-btn-prod-101-M']...")
                return await page.wait_for_selector(
                    '[data-testid="size-btn-prod-101-M"]',
                    state="visible",
                    timeout=3000,
                )

            recovered = await cb.execute_with_recovery(
                action=select_size_action,
                resolver=fresh_element_resolver,
                initial_target=stale_btn_handle,
                action_name="Double-Click Size Selector 'M'",
            )
            assert recovered is True, "Circuit breaker recovery failed"

            await page.unroute("**/api/products*")

            cb_summary = cb.get_summary()
            states_visited = [entry["new_state"] for entry in cb_summary["history"]]
            print("\n[Circuit Breaker Telemetry Log]")
            for entry in cb_summary["history"]:
                meta = entry.get("metadata", {})
                err_msg = meta.get("exception_message")
                extra = f" | Error: {err_msg}" if err_msg else ""
                print(
                    f"  -> State: {entry['new_state']:9s} | Reason: {entry['reason']}{extra}"
                )

            assert CircuitState.OPEN.value in states_visited, "Expected CircuitBreaker to trip OPEN on DOM detachment"
            assert CircuitState.HALF_OPEN.value in states_visited, "Expected HALF_OPEN trial recovery"
            assert cb_summary["current_state"] == CircuitState.CLOSED.value

            preview_text = (await page.locator("#preview-size-prod-101").text_content()).strip()
            assert "Size: M" in preview_text
            print(f"[Verified] Genuine detachment caught -> Recovered -> UI shows '{preview_text}'")
            print(f"[Verified] Total transition path: {' -> '.join(states_visited)}")
            print(f"[Demo Pause] Observing recovered size selection for {step_pause:.1f}s...")
            await asyncio.sleep(step_pause)

            # -----------------------------------------------------------------
            # SCENARIO 4: Successful Product Addition to Cart
            # -----------------------------------------------------------------
            print_banner("SCENARIO 4: ADDING RECOVERED PRODUCT TO CART")
            await page.click('[data-testid="add-to-cart-btn-prod-101"]')
            await page.wait_for_selector("#cart-drawer-backdrop.open", timeout=4000)
            cart_item = page.locator('[data-testid="cart-item-cart-prod-101-M"]')
            await cart_item.wait_for(state="visible", timeout=4000)

            qty_el = page.locator('[data-testid="qty-value-cart-prod-101-M"]')
            subtotal_el = page.locator("#cart-subtotal-val")
            total_el = page.locator("#cart-total-val")

            initial_qty = (await qty_el.text_content()).strip()
            initial_sub = (await subtotal_el.text_content()).strip()
            assert initial_qty == "1" and "2,499" in initial_sub
            print(f"[Verified] Cart Drawer opened: Classic Oversized Heavyweight Hoodie (M) | Qty={initial_qty} | Subtotal={initial_sub}")
            print(f"[Demo Pause] Observing valid Cart Drawer before wire corruption for {step_pause:.1f}s...")
            await asyncio.sleep(step_pause)

            # -----------------------------------------------------------------
            # SCENARIO 5: Fractional Quantity Corruption (2.5) + Error Banner
            # -----------------------------------------------------------------
            print_banner("SCENARIO 5: FRACTIONAL QUANTITY CORRUPTION (2.5) & ERROR BANNER")

            async def inject_fractional_corruption(route):
                if route.request.method != "PUT":
                    await route.continue_()
                    return
                response = await route.fetch()
                orig_body = await response.json()
                corrupted_body = copy.deepcopy(orig_body)
                corrupted_body["items"][0]["quantity"] = 2.5
                print("[Network Proxy] Intercepted PUT /quantity -> Corrupted quantity from 2 to 2.5 on wire.")
                await route.fulfill(
                    status=response.status,
                    headers=response.headers,
                    body=json.dumps(corrupted_body),
                )

            await page.route("**/api/cart/items/*/quantity", inject_fractional_corruption)
            await page.click('[data-testid="qty-increment-cart-prod-101-M"]')

            error_banner = page.locator("#cart-error-banner")
            await error_banner.wait_for(state="visible", timeout=5000)
            banner_text = " ".join((await error_banner.text_content()).split())
            retained_qty = (await qty_el.text_content()).strip()
            retained_sub = (await subtotal_el.text_content()).strip()
            backend_cart = requests.get(f"{BASE_URL}/api/cart", timeout=2.0).json()

            assert retained_qty == "1" and "2,499" in retained_sub
            assert backend_cart["items"][0]["quantity"] == 2
            print(f"[UI Alert Visible] #cart-error-banner: {banner_text}")
            print(f"[State Preserved] Frontend retained last valid state: Qty={retained_qty}, Subtotal={retained_sub}")
            print(f"[Divergence] Authoritative Server Qty={backend_cart['items'][0]['quantity']} vs Protected UI Qty={retained_qty}")
            print(f"[Demo Pause] Observing visible Integrity Error Banner for {step_pause + 1.0:.1f}s...")
            await asyncio.sleep(step_pause + 1.0)

            # -----------------------------------------------------------------
            # SCENARIO 6: Successful Cart Reconciliation
            # -----------------------------------------------------------------
            print_banner("SCENARIO 6: ONE-CLICK CART RECONCILIATION WITH SERVER TRUTH")
            await page.unroute("**/api/cart/items/*/quantity")
            await page.click('[data-testid="reconcile-cart-btn"]')
            await page.wait_for_function(
                "() => document.getElementById('cart-error-banner').style.display === 'none'",
                timeout=5000,
            )

            reconciled_qty = (await qty_el.text_content()).strip()
            reconciled_sub = (await subtotal_el.text_content()).strip()
            reconciled_tot = (await total_el.text_content()).strip()
            assert reconciled_qty == "2" and "4,998" in reconciled_sub
            print(f"[Verified] Error banner dismissed. Frontend synced: Qty={reconciled_qty} | Subtotal={reconciled_sub} | Total={reconciled_tot}")
            print(f"[Demo Pause] Observing reconciled cart state for {step_pause:.1f}s...")
            await asyncio.sleep(step_pause)

            # -----------------------------------------------------------------
            # SCENARIO 7: Mismatched Price Corruption (99,999) & Rejection
            # -----------------------------------------------------------------
            print_banner("SCENARIO 7: MISMATCHED PRICE CORRUPTION (99,999) & VISIBLE REJECTION")

            async def inject_price_corruption(route):
                if route.request.method != "PUT":
                    await route.continue_()
                    return
                response = await route.fetch()
                orig_body = await response.json()
                corrupted_body = copy.deepcopy(orig_body)
                corrupted_body["items"][0]["total"] = 99999
                corrupted_body["subtotal"] = 99999
                corrupted_body["total"] = 99999
                print("[Network Proxy] Intercepted PUT /quantity -> Corrupted line total/subtotal/total to 99999.")
                await route.fulfill(
                    status=response.status,
                    headers=response.headers,
                    body=json.dumps(corrupted_body),
                )

            await page.route("**/api/cart/items/*/quantity", inject_price_corruption)
            await page.click('[data-testid="qty-increment-cart-prod-101-M"]')

            await error_banner.wait_for(state="visible", timeout=5000)
            price_banner_text = " ".join((await error_banner.text_content()).split())
            final_qty = (await qty_el.text_content()).strip()
            final_sub = (await subtotal_el.text_content()).strip()
            item_total_text = (await page.locator('[data-testid="cart-item-total-cart-prod-101-M"]').text_content()).strip()

            assert "99,999" not in item_total_text and "99999" not in item_total_text
            assert "99,999" not in final_sub and "99999" not in final_sub
            assert final_qty == "2" and "4,998" in final_sub

            print(f"[UI Alert Visible] #cart-error-banner: {price_banner_text}")
            print(f"[Verified] Malicious price 99,999 blocked! UI retained Qty={final_qty}, Subtotal={final_sub}")

            print_banner("Q1 LIVE DEMONSTRATION SUMMARY")
            print(f"  1. Product API Delay Injected  : {route_stats['selected_delay_ms']} ms (Actual: {route_stats['actual_delay_ms']} ms)")
            print(f"  2. Skeleton Persistence        : {persistence['samples_taken']} verified samples (aria-busy='true')")
            print(f"  3. Handle Acquisition Delta    : {handle_acquisition_delta_ms:.2f} ms (< 100 ms)")
            print(f"  4. Interaction Initiation      : {interaction_init_ms:.2f} ms after handle ready")
            print(f"  5. Circuit Breaker Transitions : {' -> '.join(states_visited)}")
            print(f"  6. Fractional 2.5 Corruption   : Blocked via #cart-error-banner (State held at Qty=1)")
            print(f"  7. Cart Reconciliation         : Synced cleanly to Qty=2 (₹4,998)")
            print(f"  8. Price 99,999 Corruption     : Blocked via #cart-error-banner (State held at Qty=2)")

            if wait_for_enter:
                print("\n[Live Hold] Browser kept open. Press ENTER in this terminal to close browser and exit...")
                await asyncio.to_thread(input)
            else:
                print(f"\n[Final Observation] Keeping browser visible for {hold_seconds:.1f}s...")
                await asyncio.sleep(hold_seconds)

            await browser.close()
    finally:
        if server_thread is not None:
            server_thread.stop()
        print("\n[Done] FrugalMart Q1 live demonstration completed cleanly.")


def main():
    parser = argparse.ArgumentParser(description="Run FrugalMart Q1 visible live browser demonstration.")
    parser.add_argument(
        "--step-pause",
        type=float,
        default=2.5,
        help="Seconds to pause for voiceover narration after verifying each state (default: 2.5).",
    )
    parser.add_argument(
        "--hold-seconds",
        type=float,
        default=6.0,
        help="Seconds to keep browser open on final result before closing (default: 6.0).",
    )
    parser.add_argument(
        "--wait-for-enter",
        action="store_true",
        help="Hold browser open indefinitely at the end until ENTER is pressed in terminal.",
    )
    args = parser.parse_args()
    asyncio.run(run_live_demonstration(args.step_pause, args.hold_seconds, args.wait_for_enter))


if __name__ == "__main__":
    main()

