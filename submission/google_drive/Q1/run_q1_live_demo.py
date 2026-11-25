"""
Interactive Full-Screen Q1 Demonstration Runner for FrugalMart.

Provides a normal full-screen FrugalMart browser experience where genuine Playwright
automation workflows are initiated directly via intuitive website UI controls:
  - Normal Website: Opens http://127.0.0.1:8000/ full-screen with normal products.
  - Network Latency & Race Test: Triggered by clicking DRIFT toggle or "Run Q1 Race Test"
    in the website header. Executes genuine Playwright /api/products delay (3000-6000ms),
    AsyncDOMStatePoller (aria-busy persistence & skeleton transition), <100ms double-click
    on Size 'L', genuine DOM detachment capture, and Circuit Breaker recovery.
  - Natural Cart & Integrity Test: User adds product naturally, then clicks
    "Run Cart Integrity Test (2.5)" inside the Cart Drawer to inject real PUT /quantity
    wire corruption, verify #cart-error-banner & preserved state, and reconcile manually.
  - Collapsible Q1 Live Results Panel: Displays actual measured metrics, caught errors,
    and assertion outcomes directly inside the browser (collapsed by default).

Usage (from repository root):
  .\\.venv\\Scripts\\python.exe Q1-UI-Automation\\run_q1_live_demo.py
"""

import asyncio
import copy
import json
import random
import sys
import threading
import time
import traceback
from pathlib import Path
from typing import Any, Dict, Optional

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


def log(msg: str = ""):
    print(msg, flush=True)


def ensure_server_running() -> Optional[DemoServerThread]:
    """Reuses an active FrugalMart instance or starts one cleanly on port 8000."""
    try:
        resp = requests.get(f"{BASE_URL}/api/health", timeout=0.5)
        if resp.status_code == 200:
            log(f"[Server] Connected to FrugalMart at {BASE_URL}")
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


# Injected ONLY into the live Playwright demonstration browser session (never alters core app/tests)
DEMO_UI_INIT_SCRIPT = r"""
(() => {
  if (window.__Q1_DEMO_UI_INJECTED__) return;
  window.__Q1_DEMO_UI_INJECTED__ = true;

  window.__Q1_PANEL_STATE__ = window.__Q1_PANEL_STATE__ || {
    collapsed: true,
    status: 'Ready',
    race: null,
    cart: null,
    reconcile: null
  };

  function injectStyles() {
    if (document.getElementById('q1-demo-overlay-styles')) return;
    const style = document.createElement('style');
    style.id = 'q1-demo-overlay-styles';
    style.textContent = `
      .q1-header-run-btn {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.45rem 0.85rem;
        border-radius: 9999px;
        border: 1px solid #4f46e5;
        background: #4f46e5;
        color: #ffffff;
        font-size: 0.78rem;
        font-weight: 700;
        cursor: pointer;
        transition: background 0.15s ease, transform 0.1s ease;
        white-space: nowrap;
      }
      .q1-header-run-btn:hover { background: #4338ca; }
      .q1-header-run-btn:disabled { opacity: 0.65; cursor: wait; }

      .q1-cart-test-bar {
        padding: 0.7rem 1.5rem;
        background: #eef2ff;
        border-bottom: 1px solid #c7d2fe;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.75rem;
      }
      .q1-cart-test-btn {
        width: 100%;
        padding: 0.55rem 0.9rem;
        border-radius: 8px;
        border: 1px solid #4f46e5;
        background: #4f46e5;
        color: #ffffff;
        font-size: 0.82rem;
        font-weight: 700;
        cursor: pointer;
        transition: background 0.15s ease;
      }
      .q1-cart-test-btn:hover { background: #4338ca; }
      .q1-cart-test-btn:disabled { opacity: 0.6; cursor: wait; }

      #q1-demo-results-panel {
        position: fixed;
        bottom: 16px;
        right: 16px;
        left: auto;
        z-index: 260;
        width: 470px;
        max-width: calc(100vw - 32px);
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.18);
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        color: #0f172a;
        overflow: hidden;
      }
      #q1-demo-results-panel.q1-dock-left {
        left: 16px;
        right: auto;
      }
      #q1-demo-results-panel.q1-collapsed {
        width: auto;
      }
      .q1-panel-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.75rem;
        padding: 0.5rem 0.85rem;
        background: #0f172a;
        color: #f8fafc;
        font-size: 0.8rem;
        font-weight: 700;
        cursor: pointer;
        user-select: none;
      }
      .q1-panel-actions {
        display: flex;
        align-items: center;
        gap: 0.4rem;
      }
      .q1-panel-mini-btn {
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.22);
        color: #f8fafc;
        border-radius: 6px;
        padding: 0.15rem 0.5rem;
        font-size: 0.72rem;
        font-weight: 600;
        cursor: pointer;
      }
      .q1-panel-mini-btn:hover { background: rgba(255, 255, 255, 0.25); }
      .q1-panel-body {
        padding: 0.6rem 0.85rem;
        max-height: calc(100vh - 115px);
        overflow-y: auto;
        font-size: 0.74rem;
        line-height: 1.35;
      }
      #q1-demo-results-panel.q1-collapsed .q1-panel-body {
        display: none;
      }
      .q1-res-section {
        margin-bottom: 0.5rem;
        padding-bottom: 0.45rem;
        border-bottom: 1px solid #e2e8f0;
      }
      .q1-res-section:last-child {
        margin-bottom: 0;
        padding-bottom: 0;
        border-bottom: none;
      }
      .q1-res-title {
        font-weight: 700;
        font-size: 0.8rem;
        color: #1e293b;
        margin-bottom: 0.35rem;
        display: flex;
        justify-content: space-between;
      }
      .q1-badge-pass {
        background: #ecfdf5;
        color: #059669;
        border: 1px solid #a7f3d0;
        border-radius: 999px;
        padding: 0.05rem 0.45rem;
        font-size: 0.7rem;
        font-weight: 700;
      }
      .q1-kv-grid {
        display: grid;
        grid-template-columns: 145px 1fr;
        gap: 0.2rem 0.5rem;
      }
      .q1-k { color: #64748b; font-weight: 600; }
      .q1-v { color: #0f172a; font-family: ui-monospace, Consolas, monospace; word-break: break-word; }
      .q1-v-err { color: #dc2626; font-family: ui-monospace, Consolas, monospace; word-break: break-word; }
    `;
    document.head.appendChild(style);
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
  }

  window.__q1RenderPanel = function(newState) {
    if (newState) {
      window.__Q1_PANEL_STATE__ = Object.assign({}, window.__Q1_PANEL_STATE__, newState);
    }
    const panel = document.getElementById('q1-demo-results-panel');
    if (!panel) return;
    const st = window.__Q1_PANEL_STATE__;
    panel.classList.toggle('q1-collapsed', !!st.collapsed);

    const statusSpan = panel.querySelector('#q1-panel-status-text');
    const toggleBtn = panel.querySelector('#q1-panel-toggle-btn');
    const body = panel.querySelector('.q1-panel-body');
    if (statusSpan) statusSpan.textContent = st.status || 'Ready';
    if (toggleBtn) toggleBtn.textContent = st.collapsed ? 'Expand +' : 'Collapse −';

    if (!body) return;
    let html = '';

    if (st.error) {
      const e = st.error;
      const runBtn = document.getElementById('q1-btn-run-race');
      if (runBtn) {
        runBtn.disabled = false;
        runBtn.textContent = '⚡ Run Q1 Race Test';
      }
      const cartBtn = document.getElementById('q1-btn-run-cart-test');
      if (cartBtn) {
        cartBtn.disabled = false;
        cartBtn.textContent = '🧪 Run Cart Integrity Test (2.5)';
      }
      html += `
        <div class="q1-res-section" style="background:#fef2f2;border:1px solid #fecaca;border-radius:8px;padding:0.55rem 0.65rem;">
          <div class="q1-res-title" style="color:#991b1b;">
            <span>Execution Error (${escapeHtml(e.command || 'Q1')})</span>
            <span style="background:#fee2e2;color:#b91c1c;border:1px solid #fca5a5;border-radius:999px;padding:0.05rem 0.45rem;font-size:0.7rem;font-weight:700;">${escapeHtml(e.type || 'ERROR')}</span>
          </div>
          <div class="q1-kv-grid">
            <span class="q1-k">Message:</span><span class="q1-v-err">${escapeHtml(e.message || 'Unknown error')}</span>
            <span class="q1-k">Trace:</span><span class="q1-v" style="font-size:0.7rem;">${escapeHtml((e.traceback || []).join(' | '))}</span>
          </div>
        </div>
      `;
    } else if (!st.race && !st.cart && !st.reconcile) {
      html = `<div style="color:#64748b;">
        <strong>Ready for live rehearsal:</strong><br/>
        1. Click <strong>DRIFT: OFF</strong> or <strong>Run Q1 Race Test</strong> in the header to execute Playwright latency (3–6s), async polling, and Circuit Breaker recovery.<br/>
        2. Add a product to your bag, then click <strong>Run Cart Integrity Test (2.5)</strong> inside the Cart Drawer.
      </div>`;
    }

    if (st.race) {
      const r = st.race;
      html += `
        <div class="q1-res-section">
          <div class="q1-res-title">
            <span>1. Latency, Polling & Circuit Breaker</span>
            <span class="q1-badge-pass">${escapeHtml(r.verdict)}</span>
          </div>
          <div class="q1-kv-grid">
            <span class="q1-k">API Delay Injected:</span><span class="q1-v">${r.selected_delay_ms} ms (Actual: ${r.actual_delay_ms} ms)</span>
            <span class="q1-k">Skeleton Polling:</span><span class="q1-v">${r.persistence_samples} samples (aria-busy="true")</span>
            <span class="q1-k">Handle Delta:</span><span class="q1-v">${r.handle_delta_ms.toFixed(2)} ms (&lt; 100 ms)</span>
            <span class="q1-k">DblClick Init:</span><span class="q1-v">${r.click_init_ms.toFixed(2)} ms after handle</span>
            <span class="q1-k">Caught Exception:</span><span class="q1-v-err">${escapeHtml(r.error_message)}</span>
            <span class="q1-k">Circuit Transitions:</span><span class="q1-v">${escapeHtml(r.transitions)}</span>
            <span class="q1-k">UI Recovery:</span><span class="q1-v">${escapeHtml(r.ui_recovery)}</span>
          </div>
        </div>
      `;
    }

    if (st.cart) {
      const c = st.cart;
      html += `
        <div class="q1-res-section">
          <div class="q1-res-title">
            <span>2. Wire Cart Integrity Assertion</span>
            <span class="q1-badge-pass">${escapeHtml(c.verdict)}</span>
          </div>
          <div class="q1-kv-grid">
            <span class="q1-k">Wire Mutation:</span><span class="q1-v-err">${escapeHtml(c.mutation)}</span>
            <span class="q1-k">Error Banner:</span><span class="q1-v">${escapeHtml(c.banner_reason)}</span>
            <span class="q1-k">UI Preserved State:</span><span class="q1-v">${escapeHtml(c.ui_state)}</span>
            <span class="q1-k">Server Divergence:</span><span class="q1-v">${escapeHtml(c.server_state)}</span>
          </div>
        </div>
      `;
    }

    if (st.reconcile) {
      const rec = st.reconcile;
      html += `
        <div class="q1-res-section">
          <div class="q1-res-title">
            <span>3. Authoritative Cart Reconciliation</span>
            <span class="q1-badge-pass">${escapeHtml(rec.verdict)}</span>
          </div>
          <div class="q1-kv-grid">
            <span class="q1-k">Banner State:</span><span class="q1-v">${escapeHtml(rec.banner)}</span>
            <span class="q1-k">Synced UI Cart:</span><span class="q1-v">${escapeHtml(rec.synced_state)}</span>
          </div>
        </div>
      `;
    }

    body.innerHTML = html;
    body.scrollTop = body.scrollHeight;
  };

  function setupDemoControls() {
    injectStyles();

    // 1. Add header trigger button and wire existing DRIFT pill to trigger live Playwright test
    const navActions = document.querySelector('.nav-actions');
    const driftPill = document.getElementById('test-mode-drift-pill');
    if (navActions && !document.getElementById('q1-btn-run-race')) {
      const runBtn = document.createElement('button');
      runBtn.type = 'button';
      runBtn.id = 'q1-btn-run-race';
      runBtn.className = 'q1-header-run-btn';
      runBtn.textContent = '⚡ Run Q1 Race Test';
      runBtn.addEventListener('click', () => {
        if (window.q1SendCommand) {
          runBtn.disabled = true;
          runBtn.textContent = '⏳ Running...';
          window.q1SendCommand('RUN_RACE_TEST');
        }
      });
      if (driftPill) {
        navActions.insertBefore(runBtn, driftPill);
      } else {
        navActions.appendChild(runBtn);
      }
    }

    if (driftPill && !driftPill.dataset.q1Hooked) {
      driftPill.dataset.q1Hooked = 'true';
      // Intercept click in capture phase so enabling Drift triggers full Playwright latency + race reload
      driftPill.addEventListener('click', (e) => {
        if (!window.q1SendCommand) return;
        e.preventDefault();
        e.stopImmediatePropagation();
        const isAlreadyDrift = window.location.search.includes('drift=true');
        window.q1SendCommand(isAlreadyDrift ? 'RESET_DEMO' : 'RUN_RACE_TEST');
      }, true);
    }

    // 2. Add Cart Integrity trigger inside Cart Drawer cleanly above error banner
    const cartDrawer = document.getElementById('cart-drawer');
    const errorBanner = document.getElementById('cart-error-banner');
    if (cartDrawer && errorBanner && !document.getElementById('q1-cart-test-bar')) {
      const bar = document.createElement('div');
      bar.id = 'q1-cart-test-bar';
      bar.className = 'q1-cart-test-bar';
      bar.style.display = 'none';
      bar.innerHTML = `
        <button type="button" id="q1-btn-run-cart-test" class="q1-cart-test-btn">
          🧪 Run Cart Integrity Test (2.5)
        </button>
      `;
      cartDrawer.insertBefore(bar, errorBanner);

      const cartBtn = bar.querySelector('#q1-btn-run-cart-test');
      cartBtn.addEventListener('click', () => {
        if (window.q1SendCommand) {
          cartBtn.disabled = true;
          cartBtn.textContent = '⏳ Injecting 2.5 Wire Fault...';
          window.q1SendCommand('RUN_CART_TEST');
        }
      });

      // Automatically display Cart Test button whenever cart has items and error banner is hidden
      const updateCartBarVisibility = () => {
        const hasItems = document.querySelectorAll('#cart-items-container .cart-item-card').length > 0;
        const bannerVisible = errorBanner.style.display === 'block';
        bar.style.display = (hasItems && !bannerVisible) ? 'flex' : 'none';
        if (!hasItems || bannerVisible) {
          cartBtn.disabled = false;
          cartBtn.textContent = '🧪 Run Cart Integrity Test (2.5)';
        }
      };

      const observer = new MutationObserver(updateCartBarVisibility);
      const itemsContainer = document.getElementById('cart-items-container');
      if (itemsContainer) observer.observe(itemsContainer, { childList: true });
      observer.observe(errorBanner, { attributes: true, attributeFilter: ['style'] });
      updateCartBarVisibility();
    }

    // 3. Mount collapsible Results Panel (bottom-right on catalog, auto-docks left when Cart Drawer opens)
    if (!document.getElementById('q1-demo-results-panel')) {
      const panel = document.createElement('aside');
      panel.id = 'q1-demo-results-panel';
      const cartBackdrop = document.getElementById('cart-drawer-backdrop');
      const syncPanelDock = () => {
        const isCartOpen = !!(cartBackdrop && cartBackdrop.classList.contains('open'));
        panel.classList.toggle('q1-dock-left', isCartOpen);
      };
      panel.className = window.__Q1_PANEL_STATE__.collapsed ? 'q1-collapsed' : '';
      panel.innerHTML = `
        <div class="q1-panel-header" id="q1-panel-header-bar">
          <span>📊 Q1 Live Results: <span id="q1-panel-status-text">Ready</span></span>
          <div class="q1-panel-actions">
            <button type="button" class="q1-panel-mini-btn" id="q1-panel-reset-btn" title="Reset Demo State">↺ Reset</button>
            <button type="button" class="q1-panel-mini-btn" id="q1-panel-toggle-btn">Expand +</button>
          </div>
        </div>
        <div class="q1-panel-body"></div>
      `;
      document.body.appendChild(panel);
      syncPanelDock();
      if (cartBackdrop) {
        new MutationObserver(syncPanelDock).observe(cartBackdrop, {
          attributes: true,
          attributeFilter: ['class'],
        });
      }

      panel.querySelector('#q1-panel-toggle-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        window.__q1RenderPanel({ collapsed: !window.__Q1_PANEL_STATE__.collapsed });
      });
      panel.querySelector('#q1-panel-header-bar').addEventListener('click', () => {
        window.__q1RenderPanel({ collapsed: !window.__Q1_PANEL_STATE__.collapsed });
      });
      panel.querySelector('#q1-panel-reset-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        if (window.q1SendCommand) {
          window.q1SendCommand('RESET_DEMO');
        }
      });

      window.__q1RenderPanel();
    }

    // 4. Listen for manual click on Reconcile Cart to verify reconciliation live
    if (!window.__Q1_RECONCILE_HOOKED__) {
      window.__Q1_RECONCILE_HOOKED__ = true;
      document.addEventListener('click', (e) => {
        const btn = e.target && e.target.closest && e.target.closest('[data-testid="reconcile-cart-btn"]');
        if (btn && window.q1SendCommand) {
          setTimeout(() => window.q1SendCommand('VERIFY_RECONCILED'), 150);
        }
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', setupDemoControls);
  } else {
    setupDemoControls();
  }
})();
"""


async def push_panel_state(page, state_store: Dict[str, Any]):
    """Safely updates the browser's collapsible results panel with genuine Playwright results."""
    await page.evaluate(
        "(st) => { if (window.__q1RenderPanel) window.__q1RenderPanel(st); }",
        state_store,
    )


async def execute_race_test(page, state_store: Dict[str, Any]):
    """Executes genuine Q1 latency injection, async polling, <100ms race & Circuit Breaker."""
    log("\n[Live Demo] Initiating Q1 Latency + Structural Drift + Circuit Breaker Test...")
    poller = AsyncDOMStatePoller(container_selector="#product-catalog-container")

    selected_delay_sec = round(random.uniform(3.2, 5.2), 3)
    selected_delay_ms = int(selected_delay_sec * 1000)
    route_stats = {"selected_delay_ms": selected_delay_ms, "actual_delay_ms": 0}

    async def inject_catalog_latency(route):
        t_start = time.perf_counter()
        log(f"[Network Proxy] Intercepted {route.request.url} -> Injecting {selected_delay_ms} ms delay...")
        await asyncio.sleep(selected_delay_sec)
        route_stats["actual_delay_ms"] = int((time.perf_counter() - t_start) * 1000)
        log(f"[Network Proxy] Delay fulfilled in {route_stats['actual_delay_ms']} ms.")
        await route.continue_()

    await page.route("**/api/products*", inject_catalog_latency)

    try:
        # 35ms drift delay matches ~40ms hydration timing so fresh <100ms handle collides reliably mid-dblclick
        drift_url = f"{BASE_URL}/?drift=true&driftDelay=35"
        await page.goto(drift_url, wait_until="domcontentloaded")

        # Update collapsed badge while skeletons load cleanly
        await push_panel_state(page, {**state_store, "status": "Polling Skeletons...", "error": None})

        persistence = await poller.assert_loading_persistence(
            page, duration_seconds=1.5, interval_seconds=0.05
        )
        log(f"[Async Poller] Confirmed aria-busy='true' & 8 skeletons ({persistence['samples_taken']} samples).")

        ready_result = await poller.poll_until_catalog_ready_with_handle(
            page,
            timeout_seconds=12.0,
            button_selector=TARGET_SIZE_SELECTOR,
        )
        t_handle_acquired = time.perf_counter()

        handle_delta_ms = ready_result["timing_data"]["deltaMs"]
        stale_btn_handle = ready_result["element_handle"]
        assert stale_btn_handle is not None, f"Missing element handle for {TARGET_SIZE_SELECTOR}"
        assert handle_delta_ms < 100.0, f"Handle delta {handle_delta_ms:.2f}ms >= 100ms"

        cb = CircuitBreaker(
            name="FrugalMartBrowserTriggeredBreaker",
            failure_threshold=1,
            recovery_timeout=0.15,
            max_retries=3,
            overall_timeout=6.0,
        )

        click_init_ms = 0.0
        attempts = 0

        async def select_size_action(btn_el):
            nonlocal click_init_ms, attempts
            attempts += 1
            if attempts == 1:
                click_init_ms = (time.perf_counter() - t_handle_acquired) * 1000.0
                log(f"[Timing] Handle delta={handle_delta_ms:.2f}ms | dblclick init={click_init_ms:.2f}ms")
            await btn_el.dblclick(timeout=1000)
            return True

        async def fresh_resolver():
            log(f"[Circuit Breaker] HALF_OPEN -> Re-querying fresh {TARGET_SIZE_SELECTOR}...")
            return await page.wait_for_selector(TARGET_SIZE_SELECTOR, state="visible", timeout=3000)

        recovered = await cb.execute_with_recovery(
            action=select_size_action,
            resolver=fresh_resolver,
            initial_target=stale_btn_handle,
            action_name=f"Double-Click Size '{TARGET_SIZE}'",
        )
        assert recovered is True, "CircuitBreaker failed to complete recovered size selection"
    finally:
        await page.unroute("**/api/products*")

    cb_summary = cb.get_summary()
    states_visited = [entry["new_state"] for entry in cb_summary["history"]]
    assert CircuitState.OPEN.value in states_visited, (
        f"CircuitBreaker did not trip to OPEN (visited={states_visited}, "
        f"handle_delta_ms={handle_delta_ms:.2f}, click_init_ms={click_init_ms:.2f})"
    )
    assert CircuitState.HALF_OPEN.value in states_visited, (
        f"CircuitBreaker did not enter HALF_OPEN recovery (visited={states_visited})"
    )
    assert cb_summary["current_state"] == CircuitState.CLOSED.value, (
        f"Expected CircuitBreaker CLOSED after recovery, got {cb_summary['current_state']}"
    )

    caught_err = ""
    for entry in cb_summary["history"]:
        msg = entry.get("metadata", {}).get("exception_message")
        if msg:
            caught_err = msg
            break
    assert caught_err, f"Expected captured transient DOM exception message in CircuitBreaker history: {cb_summary['history']}"

    preview_text = (await page.locator(f"#preview-size-{TARGET_PRODUCT_ID}").text_content()).strip()
    assert f"Size: {TARGET_SIZE}" in preview_text, f"Expected UI size preview 'Size: {TARGET_SIZE}', got '{preview_text}'"

    log(f"[Verified] Circuit Breaker path: {' -> '.join(states_visited)} | UI -> {preview_text}")

    state_store["collapsed"] = False
    state_store["status"] = "Race Recovery PASSED"
    state_store["error"] = None
    state_store["race"] = {
        "verdict": "PASSED",
        "selected_delay_ms": route_stats["selected_delay_ms"],
        "actual_delay_ms": route_stats["actual_delay_ms"],
        "persistence_samples": persistence["samples_taken"],
        "handle_delta_ms": handle_delta_ms,
        "click_init_ms": click_init_ms,
        "error_message": caught_err,
        "transitions": " → ".join(states_visited),
        "ui_recovery": f"Size: M → {preview_text}",
    }
    await push_panel_state(page, state_store)


async def execute_cart_integrity_test(page, state_store: Dict[str, Any]):
    """Executes genuine Playwright PUT /quantity wire corruption (2.5) and assertions."""
    log("\n[Live Demo] Initiating Genuine Cart Integrity Test (Fractional 2.5 Injection)...")
    cart_before = requests.get(f"{BASE_URL}/api/cart", timeout=2.0).json()
    assert cart_before["items"], "Cart must contain at least one item before running integrity test."

    item = cart_before["items"][0]
    item_id = item["item_id"]
    pre_qty = item["quantity"]
    pre_subtotal = cart_before["subtotal"]
    corrupt_target_qty = pre_qty + 1

    async def inject_fractional_corruption(route):
        if route.request.method != "PUT":
            await route.continue_()
            return
        response = await route.fetch()
        orig_body = await response.json()
        corrupted_body = copy.deepcopy(orig_body)
        corrupted_body["items"][0]["quantity"] = 2.5
        log("[Network Proxy] Intercepted PUT /quantity -> Corrupted wire quantity to 2.5")
        await route.fulfill(
            status=response.status,
            headers=response.headers,
            body=json.dumps(corrupted_body),
        )

    await page.route("**/api/cart/items/*/quantity", inject_fractional_corruption)
    try:
        await page.click(f'[data-testid="qty-increment-{item_id}"]')

        error_banner = page.locator("#cart-error-banner")
        await error_banner.wait_for(state="visible", timeout=5000)
        banner_role = await error_banner.get_attribute("role")
        assert banner_role == "alert", f"Expected #cart-error-banner role='alert', got {banner_role!r}"

        qty_el = page.locator(f'[data-testid="qty-value-{item_id}"]')
        subtotal_el = page.locator("#cart-subtotal-val")
        retained_qty = (await qty_el.text_content()).strip()
        retained_sub = (await subtotal_el.text_content()).strip()

        assert retained_qty == str(pre_qty), f"Expected preserved qty {pre_qty}, got {retained_qty}"
        assert f"{pre_subtotal:,}" in retained_sub, (
            f"Expected preserved subtotal '{pre_subtotal:,}', got '{retained_sub}'"
        )

        backend_after = requests.get(f"{BASE_URL}/api/cart", timeout=2.0).json()
        server_qty = backend_after["items"][0]["quantity"]
        assert server_qty == corrupt_target_qty, (
            f"Expected backend qty {corrupt_target_qty} after server commit, got {server_qty}"
        )
    finally:
        await page.unroute("**/api/cart/items/*/quantity")

    banner_reason = (await page.locator("#cart-error-banner .error-meta").text_content()).strip()
    log(f"[Verified] Error banner active | UI Qty={retained_qty} preserved | Server Qty={server_qty}")

    state_store["collapsed"] = False
    state_store["status"] = "Cart Corruption Blocked"
    state_store["error"] = None
    state_store["cart"] = {
        "verdict": "PASSED",
        "mutation": f"PUT /quantity wire mutated {server_qty} → 2.5",
        "banner_reason": banner_reason,
        "ui_state": f"Qty={retained_qty}, Subtotal={retained_sub}",
        "server_state": f"Backend Qty={server_qty} (Divergence Protected)",
    }
    state_store["reconcile"] = None
    await push_panel_state(page, state_store)


async def verify_user_reconciliation(page, state_store: Dict[str, Any]):
    """Verifies state after the presenter manually clicks 'Reconcile Cart'."""
    try:
        await page.wait_for_function(
            "() => document.getElementById('cart-error-banner').style.display === 'none'",
            timeout=5000,
        )
        backend_cart = requests.get(f"{BASE_URL}/api/cart", timeout=2.0).json()
        if not backend_cart["items"]:
            return
        item = backend_cart["items"][0]
        item_id = item["item_id"]
        ui_qty = (await page.locator(f'[data-testid="qty-value-{item_id}"]').text_content()).strip()
        ui_sub = (await page.locator("#cart-subtotal-val").text_content()).strip()

        assert ui_qty == str(item["quantity"]), (
            f"Expected reconciled UI qty {item['quantity']}, got {ui_qty}"
        )
        log(f"[Verified] Manual Reconcile Cart synced UI -> Qty={ui_qty}, Subtotal={ui_sub}")

        state_store["collapsed"] = False
        state_store["status"] = "All Q1 Checks PASSED"
        state_store["error"] = None
        state_store["reconcile"] = {
            "verdict": "PASSED",
            "banner": "Dismissed cleanly",
            "synced_state": f"Qty={ui_qty} | Subtotal={ui_sub}",
        }
        await push_panel_state(page, state_store)
    except Exception as exc:
        log(f"[Warning] Reconciliation verification note: {exc}")


async def run_interactive_demo():
    server_thread = ensure_server_running()
    requests.post(f"{BASE_URL}/api/cart/reset", timeout=2.0)

    state_store: Dict[str, Any] = {
        "collapsed": True,
        "status": "Ready",
        "race": None,
        "cart": None,
        "reconcile": None,
        "error": None,
    }
    command_queue: asyncio.Queue[str] = asyncio.Queue()
    browser_closed = asyncio.Event()

    try:
        async with async_playwright() as p:
            log("[Browser] Launching full-screen Chromium on FrugalMart...")
            browser = await p.chromium.launch(
                headless=False,
                args=["--start-maximized"],
            )
            context = await browser.new_context(no_viewport=True)
            page = await context.new_page()

            page.on("close", lambda: browser_closed.set())
            context.on("close", lambda: browser_closed.set())
            browser.on("disconnected", lambda: browser_closed.set())

            await page.expose_function("q1SendCommand", lambda cmd: command_queue.put_nowait(str(cmd)))
            await page.add_init_script(DEMO_UI_INIT_SCRIPT)

            await page.goto(f"{BASE_URL}/", wait_until="domcontentloaded")
            poller = AsyncDOMStatePoller(container_selector="#product-catalog-container")
            await poller.poll_until_catalog_ready(page, timeout_seconds=10.0)
            log("[Ready] Full-screen FrugalMart loaded. Control everything directly in the browser!")
            log("        Close the browser window when finished.")

            while not browser_closed.is_set():
                get_cmd_task = asyncio.create_task(command_queue.get())
                closed_task = asyncio.create_task(browser_closed.wait())

                done, pending = await asyncio.wait(
                    {get_cmd_task, closed_task},
                    return_when=asyncio.FIRST_COMPLETED,
                )
                for t in pending:
                    t.cancel()

                if browser_closed.is_set():
                    break

                cmd = get_cmd_task.result()
                try:
                    if cmd == "RUN_RACE_TEST":
                        await execute_race_test(page, state_store)
                    elif cmd == "RUN_CART_TEST":
                        await execute_cart_integrity_test(page, state_store)
                    elif cmd == "VERIFY_RECONCILED":
                        await verify_user_reconciliation(page, state_store)
                    elif cmd == "RESET_DEMO":
                        log("\n[Reset] Resetting cart and returning to normal catalogue...")
                        requests.post(f"{BASE_URL}/api/cart/reset", timeout=2.0)
                        state_store.update({
                            "collapsed": True,
                            "status": "Ready",
                            "race": None,
                            "cart": None,
                            "reconcile": None,
                            "error": None,
                        })
                        await page.goto(f"{BASE_URL}/", wait_until="domcontentloaded")
                        await poller.poll_until_catalog_ready(page, timeout_seconds=10.0)
                        await push_panel_state(page, state_store)
                except Exception as exc:
                    err_type = type(exc).__name__
                    err_msg = str(exc).strip() or repr(exc)
                    tb_lines = traceback.format_exc().strip().splitlines()
                    log(f"[Error] Command '{cmd}' failed ({err_type}): {err_msg}")
                    log("\n".join(tb_lines))
                    state_store["collapsed"] = False
                    state_store["status"] = f"Error ({err_type})"
                    state_store["error"] = {
                        "command": cmd,
                        "type": err_type,
                        "message": err_msg,
                        "traceback": tb_lines[-3:],
                    }
                    await push_panel_state(page, state_store)

            if browser.is_connected():
                await browser.close()
    finally:
        if server_thread is not None:
            server_thread.stop()
        log("[Done] FrugalMart live demonstration closed cleanly.")


def main():
    try:
        asyncio.run(run_interactive_demo())
    except KeyboardInterrupt:
        log("\n[Interrupted] Exiting live demonstration cleanly.")


if __name__ == "__main__":
    main()
