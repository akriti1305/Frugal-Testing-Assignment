"""
Standalone Live Video Demonstration Runner for Q1:
UI Race Conditions, Structural DOM Drift, Circuit Breaker Recovery, and Wire-Level Cart Defense.

Designed for effortless single-take side-by-side recording on Windows laptops:
  - Positions a visible headed Chromium window on the right half of the screen
    (headless=False, NO global slow_mo) so the left-side Terminal stays visible.
  - Targets Size 'L' (changing visually from default 'M' -> 'L') on prod-101 so
    Circuit Breaker recovery produces an unmistakable visual UI state update.
  - Reuses FrugalMart FastAPI app, AsyncDOMStatePoller, and CircuitBreaker modules.
  - Preserves exact < 100ms race-condition timing with zero pauses between skeleton
    disappearance, double-click initiation, structural drift, and recovery.
  - Supports `--recording-mode` for presenter-paced ENTER checkpoints between scenarios.

Usage (from repository root):
  .\\.venv\\Scripts\\python.exe Q1-UI-Automation\\run_q1_live_demo.py --recording-mode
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

TARGET_PRODUCT_ID = "prod-101"
TARGET_SIZE = "L"
TARGET_SIZE_SELECTOR = f'[data-testid="size-btn-{TARGET_PRODUCT_ID}-{TARGET_SIZE}"]'
TARGET_CART_ITEM_ID = f"cart-{TARGET_PRODUCT_ID}-{TARGET_SIZE}"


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
            log(f"[Server] Reusing active FrugalMart instance at {BASE_URL}")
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
                log(f"[Server] Started FrugalMart sandbox server at {BASE_URL}")
                return server_thread
        except Exception:
            time.sleep(0.15)

    raise RuntimeError("Timed out waiting for FrugalMart sandbox server startup.")


def log(message: str = ""):
    print(message, flush=True)


def print_banner(step_title: str):
    log("\n" + "=" * 66)
    log(f"  {step_title}")
    log("=" * 66)


async def checkpoint_pause(
    checkpoint_label: str,
    next_action: str,
    recording_mode: bool,
    step_pause: float,
):
    """Pauses cleanly after a verified state for presenter narration."""
    if recording_mode:
        log(f"\n>>> [CHECKPOINT: {checkpoint_label}] Press ENTER to {next_action}...")
        await asyncio.to_thread(input)
    else:
        log(f"[Demo Pause] Observing {checkpoint_label} for {step_pause:.1f}s...")
        await asyncio.sleep(step_pause)


async def run_live_demonstration(
    recording_mode: bool,
    step_pause: float,
    hold_seconds: float,
    wait_for_enter: bool,
    browser_zoom: float,
):
    server_thread = ensure_server_running()
    requests.post(f"{BASE_URL}/api/cart/reset", timeout=2.0)

    try:
        async with async_playwright() as p:
            print_banner("SIDE-BY-SIDE CHROMIUM LAUNCH (RIGHT HALF, NO slow_mo)")
            # Sized for standard 1280x672 DPI-scaled Windows laptop working areas:
            # Left half (x=0..540): Terminal/IDE | Right half (x=540..1280): Chromium
            browser = await p.chromium.launch(
                headless=False,
                args=[
                    "--window-position=540,0",
                    "--window-size=740,672",
                ],
            )
            context = await browser.new_context(no_viewport=True)
            page = await context.new_page()

            # Apply gentle presentation scaling inside live demo only so header +
            # Row 1 Size Selector + Add to Cart + Cart Drawer fit cleanly on screen
            await page.add_init_script(
                f"document.addEventListener('DOMContentLoaded', () => {{ "
                f"document.documentElement.style.zoom = '{browser_zoom}'; }});"
            )

            poller = AsyncDOMStatePoller(container_selector="#product-catalog-container")

            # -----------------------------------------------------------------
            # SCENARIO 1: Normal Product Catalogue Baseline
            # -----------------------------------------------------------------
            print_banner("SCENARIO 1: NORMAL PRODUCT CATALOGUE (DRIFT: OFF)")
            await page.goto(f"{BASE_URL}/", wait_until="domcontentloaded")
            baseline_ready = await poller.poll_until_catalog_ready(page, timeout_seconds=10.0)
            cards_count = await page.locator(".product-card:not(.skeleton-card)").count()
            drift_pill_text = (await page.locator("#test-mode-drift-pill").text_content()).strip()
            initial_size_text = (await page.locator(f"#preview-size-{TARGET_PRODUCT_ID}").text_content()).strip()
            log(f"[Verified] Normal catalogue rendered in {baseline_ready['poll_duration_ms']:.1f} ms.")
            log(f"[Verified] Cards: {cards_count} | Header: '{drift_pill_text}' | Hoodie default: '{initial_size_text}'")

            await checkpoint_pause(
                "1/7 Normal Catalogue",
                "run Latency (3-6s) + Drift + Race Recovery",
                recording_mode,
                step_pause,
            )

            # -----------------------------------------------------------------
            # SCENARIO 2 & 3 (CONTINUOUS TIMING-CRITICAL BLOCK):
            # 3000-6000ms Delay -> Skeletons -> Drift -> <100ms DblClick -> Circuit Breaker
            # Zero manual pauses are inserted anywhere in this section!
            # -----------------------------------------------------------------
            print_banner("SCENARIO 2: 3000-6000ms LATENCY & SKELETON PERSISTENCE")
            selected_delay_sec = round(random.uniform(3.2, 5.2), 3)
            selected_delay_ms = int(selected_delay_sec * 1000)
            route_stats = {"selected_delay_ms": selected_delay_ms, "actual_delay_ms": 0}

            async def inject_catalog_latency(route):
                t_start = time.perf_counter()
                log(f"[Network Proxy] Intercepted {route.request.url}")
                log(f"[Network Proxy] Injecting randomized delay: {selected_delay_ms} ms...")
                await asyncio.sleep(selected_delay_sec)
                route_stats["actual_delay_ms"] = int((time.perf_counter() - t_start) * 1000)
                log(f"[Network Proxy] Delay elapsed ({route_stats['actual_delay_ms']} ms). Fulfilling route.")
                await route.continue_()

            await page.route("**/api/products*", inject_catalog_latency)

            drift_url = f"{BASE_URL}/?drift=true&driftDelay=100"
            log(f"[Navigation] Opening {drift_url} (driftDelay=100ms)")
            await page.goto(drift_url, wait_until="domcontentloaded")

            active_pill = (await page.locator("#test-mode-drift-pill").text_content()).strip()
            log(f"[UI State] Header badge now shows: '{active_pill}'")
            log("[Async Poller] Sampling DOM for aria-busy='true' & 8 pulsing skeletons...")

            persistence = await poller.assert_loading_persistence(
                page, duration_seconds=1.5, interval_seconds=0.05
            )
            log(
                f"[Verified] Skeleton layout persisted across {persistence['samples_taken']} samples "
                f"({persistence['duration_measured_ms']:.1f} ms elapsed)."
            )

            print_banner("SCENARIO 3: STRUCTURAL DRIFT, <100ms RACE & CIRCUIT BREAKER")
            ready_result = await poller.poll_until_catalog_ready_with_handle(
                page,
                timeout_seconds=12.0,
                button_selector=TARGET_SIZE_SELECTOR,
            )
            t_handle_acquired = time.perf_counter()

            timing_data = ready_result["timing_data"]
            handle_acquisition_delta_ms = timing_data["deltaMs"]
            stale_btn_handle = ready_result["element_handle"]
            assert stale_btn_handle is not None, f"Expected element handle for {TARGET_SIZE_SELECTOR}"
            assert handle_acquisition_delta_ms < 100.0, (
                f"Handle acquisition took {handle_acquisition_delta_ms:.2f}ms (expected < 100ms)"
            )

            log(
                f"[Timing] Size '{TARGET_SIZE}' handle acquired in {handle_acquisition_delta_ms:.2f} ms "
                f"after skeleton removal (< 100.00 ms)."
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
                    log(
                        f"[Timing] Rapid dblclick on Size '{TARGET_SIZE}' initiated "
                        f"{interaction_init_ms:.2f} ms after handle ready (Attempt #1)."
                    )
                else:
                    log(f"[Circuit Breaker] Recovery dblclick on fresh Size '{TARGET_SIZE}' (Attempt #{attempt_counter})...")
                await btn_element.dblclick(timeout=1000)
                return True

            async def fresh_element_resolver():
                log(f"[Circuit Breaker] HALF_OPEN: Re-querying fresh {TARGET_SIZE_SELECTOR}...")
                return await page.wait_for_selector(
                    TARGET_SIZE_SELECTOR,
                    state="visible",
                    timeout=3000,
                )

            recovered = await cb.execute_with_recovery(
                action=select_size_action,
                resolver=fresh_element_resolver,
                initial_target=stale_btn_handle,
                action_name=f"Double-Click Size Selector '{TARGET_SIZE}'",
            )
            assert recovered is True, "Circuit breaker recovery failed"

            await page.unroute("**/api/products*")

            cb_summary = cb.get_summary()
            states_visited = [entry["new_state"] for entry in cb_summary["history"]]
            log("\n[Circuit Breaker Telemetry Log]")
            for entry in cb_summary["history"]:
                meta = entry.get("metadata", {})
                err_msg = meta.get("exception_message")
                extra = f"\n     Error: {err_msg}" if err_msg else ""
                log(f"  -> {entry['new_state']:9s} | {entry['reason']}{extra}")

            assert CircuitState.OPEN.value in states_visited, "Expected CircuitBreaker to trip OPEN on DOM detachment"
            assert CircuitState.HALF_OPEN.value in states_visited, "Expected HALF_OPEN trial recovery"
            assert cb_summary["current_state"] == CircuitState.CLOSED.value

            preview_text = (await page.locator(f"#preview-size-{TARGET_PRODUCT_ID}").text_content()).strip()
            assert f"Size: {TARGET_SIZE}" in preview_text, f"Expected 'Size: {TARGET_SIZE}', got '{preview_text}'"
            log(f"[Verified] UI visibly updated from 'Size: M' -> '{preview_text}'")
            log(f"[Verified] Transition path: {' -> '.join(states_visited)}")

            await checkpoint_pause(
                "2/7 Latency + Race Recovery (Size: L)",
                "add Size 'L' hoodie to Cart",
                recording_mode,
                step_pause,
            )

            # -----------------------------------------------------------------
            # SCENARIO 4: Valid Cart Containing One Product (Size L)
            # -----------------------------------------------------------------
            print_banner("SCENARIO 4: ADDING RECOVERED SIZE 'L' PRODUCT TO CART")
            await page.click(f'[data-testid="add-to-cart-btn-{TARGET_PRODUCT_ID}"]')
            await page.wait_for_selector("#cart-drawer-backdrop.open", timeout=4000)
            cart_item = page.locator(f'[data-testid="cart-item-{TARGET_CART_ITEM_ID}"]')
            await cart_item.wait_for(state="visible", timeout=4000)

            qty_el = page.locator(f'[data-testid="qty-value-{TARGET_CART_ITEM_ID}"]')
            subtotal_el = page.locator("#cart-subtotal-val")
            total_el = page.locator("#cart-total-val")

            initial_qty = (await qty_el.text_content()).strip()
            initial_sub = (await subtotal_el.text_content()).strip()
            size_tag_text = (await cart_item.locator(".item-size-tag").text_content()).strip()
            assert initial_qty == "1" and "2,499" in initial_sub
            assert TARGET_SIZE in size_tag_text
            log(f"[Verified] Cart Drawer: Hoodie ({size_tag_text}) | Qty={initial_qty} | Subtotal={initial_sub}")

            await checkpoint_pause(
                "3/7 Valid Cart (1 Product, Size L)",
                "inject Fractional Quantity (2.5) corruption",
                recording_mode,
                step_pause,
            )

            # -----------------------------------------------------------------
            # SCENARIO 5: Fractional Quantity Corruption (2.5) & Error Banner
            # -----------------------------------------------------------------
            print_banner("SCENARIO 5: FRACTIONAL QUANTITY CORRUPTION (2.5)")

            async def inject_fractional_corruption(route):
                if route.request.method != "PUT":
                    await route.continue_()
                    return
                response = await route.fetch()
                orig_body = await response.json()
                corrupted_body = copy.deepcopy(orig_body)
                corrupted_body["items"][0]["quantity"] = 2.5
                log("[Network Proxy] Intercepted PUT /quantity -> Corrupted qty 2 -> 2.5 on wire.")
                await route.fulfill(
                    status=response.status,
                    headers=response.headers,
                    body=json.dumps(corrupted_body),
                )

            await page.route("**/api/cart/items/*/quantity", inject_fractional_corruption)
            await page.click(f'[data-testid="qty-increment-{TARGET_CART_ITEM_ID}"]')

            error_banner = page.locator("#cart-error-banner")
            await error_banner.wait_for(state="visible", timeout=5000)
            banner_text = " ".join((await error_banner.text_content()).split())
            retained_qty = (await qty_el.text_content()).strip()
            retained_sub = (await subtotal_el.text_content()).strip()
            backend_cart = requests.get(f"{BASE_URL}/api/cart", timeout=2.0).json()

            assert retained_qty == "1" and "2,499" in retained_sub
            assert backend_cart["items"][0]["quantity"] == 2
            log(f"[UI Alert Visible] {banner_text}")
            log(f"[State Preserved] Frontend retained valid state: Qty={retained_qty}, Subtotal={retained_sub}")
            log(f"[Divergence] Authoritative Server Qty={backend_cart['items'][0]['quantity']} vs Protected UI Qty={retained_qty}")

            await checkpoint_pause(
                "4/7 Fractional 2.5 Corruption & Error Banner",
                "click 'Reconcile Cart'",
                recording_mode,
                step_pause + 1.0,
            )

            # -----------------------------------------------------------------
            # SCENARIO 6: Successful Cart Reconciliation
            # -----------------------------------------------------------------
            print_banner("SCENARIO 6: ONE-CLICK CART RECONCILIATION")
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
            log(f"[Verified] Banner dismissed. Frontend synced: Qty={reconciled_qty} | Subtotal={reconciled_sub} | Total={reconciled_tot}")

            await checkpoint_pause(
                "5/7 Successful Cart Reconciliation",
                "inject Price Mismatch (99,999) corruption",
                recording_mode,
                step_pause,
            )

            # -----------------------------------------------------------------
            # SCENARIO 7: Mismatched Price Corruption (99,999) & Error Banner
            # -----------------------------------------------------------------
            print_banner("SCENARIO 7: PRICE MISMATCH CORRUPTION (99,999) & REJECTION")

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
                log("[Network Proxy] Intercepted PUT /quantity -> Corrupted totals to 99999 on wire.")
                await route.fulfill(
                    status=response.status,
                    headers=response.headers,
                    body=json.dumps(corrupted_body),
                )

            await page.route("**/api/cart/items/*/quantity", inject_price_corruption)
            await page.click(f'[data-testid="qty-increment-{TARGET_CART_ITEM_ID}"]')

            await error_banner.wait_for(state="visible", timeout=5000)
            price_banner_text = " ".join((await error_banner.text_content()).split())
            final_qty = (await qty_el.text_content()).strip()
            final_sub = (await subtotal_el.text_content()).strip()
            item_total_text = (await page.locator(f'[data-testid="cart-item-total-{TARGET_CART_ITEM_ID}"]').text_content()).strip()

            assert "99,999" not in item_total_text and "99999" not in item_total_text
            assert "99,999" not in final_sub and "99999" not in final_sub
            assert final_qty == "2" and "4,998" in final_sub

            log(f"[UI Alert Visible] {price_banner_text}")
            log(f"[Verified] Malicious 99,999 blocked! UI retained Qty={final_qty}, Subtotal={final_sub}")

            await checkpoint_pause(
                "6/7 Price 99,999 Corruption & Error Banner",
                "display Final Execution Summary",
                recording_mode,
                step_pause,
            )

            # -----------------------------------------------------------------
            # CHECKPOINT 7: Final Execution Summary
            # -----------------------------------------------------------------
            print_banner("Q1 LIVE DEMONSTRATION SUMMARY")
            log(f"  1. Product API Delay     : {route_stats['selected_delay_ms']} ms (Actual: {route_stats['actual_delay_ms']} ms)")
            log(f"  2. Skeleton Persistence  : {persistence['samples_taken']} samples (aria-busy='true')")
            log(f"  3. Size '{TARGET_SIZE}' Handle Delta : {handle_acquisition_delta_ms:.2f} ms (< 100 ms)")
            log(f"  4. Click Init Delta      : {interaction_init_ms:.2f} ms after handle ready")
            log(f"  5. Circuit Breaker Path  : {' -> '.join(states_visited)}")
            log(f"  6. UI Size Recovery      : Size: M -> Size: {TARGET_SIZE} (Visible)")
            log(f"  7. Fractional 2.5 Block  : Error banner shown (UI held at Qty=1)")
            log(f"  8. Cart Reconciliation   : Synced cleanly to Qty=2 (₹4,998)")
            log(f"  9. Price 99,999 Block    : Error banner shown (UI held at Qty=2)")

            if recording_mode or wait_for_enter:
                log("\n>>> [CHECKPOINT: 7/7 Final Execution Summary] Press ENTER to close browser and exit...")
                await asyncio.to_thread(input)
            else:
                log(f"\n[Final Observation] Keeping browser visible for {hold_seconds:.1f}s...")
                await asyncio.sleep(hold_seconds)

            await browser.close()
    finally:
        if server_thread is not None:
            server_thread.stop()
        log("\n[Done] FrugalMart Q1 live demonstration completed cleanly.")


def main():
    parser = argparse.ArgumentParser(description="Run FrugalMart Q1 visible live browser demonstration.")
    parser.add_argument(
        "--recording-mode",
        action="store_true",
        help="Pause at each verified observation checkpoint and wait for ENTER before continuing.",
    )
    parser.add_argument(
        "--step-pause",
        type=float,
        default=2.5,
        help="Seconds to pause per step when --recording-mode is disabled (default: 2.5).",
    )
    parser.add_argument(
        "--hold-seconds",
        type=float,
        default=6.0,
        help="Seconds to keep browser open on final result when not waiting for ENTER (default: 6.0).",
    )
    parser.add_argument(
        "--wait-for-enter",
        action="store_true",
        help="Hold browser open on final summary until ENTER is pressed.",
    )
    parser.add_argument(
        "--zoom",
        type=float,
        default=0.72,
        help="CSS zoom inside headed demo window so side-by-side layout shows full cards & cart (default: 0.72).",
    )
    args = parser.parse_args()
    asyncio.run(
        run_live_demonstration(
            recording_mode=args.recording_mode,
            step_pause=args.step_pause,
            hold_seconds=args.hold_seconds,
            wait_for_enter=args.wait_for_enter,
            browser_zoom=args.zoom,
        )
    )


if __name__ == "__main__":
    main()
