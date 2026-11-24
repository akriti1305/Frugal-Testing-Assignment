"""
Q3 Automated Test Suite: Dynamic Shadow DOM Pathfinding & Semantic Prompting.

Verifies:
  1. Traversal through nested closed-to-open Shadow DOM and iframe hierarchy.
  2. Semantic element identification of 'Authorize Ledger' button despite dynamic UUID regeneration.
  3. Action execution (click) triggering ledger authorization postMessage event.
  4. Multi-refresh resilience proving dynamic UUID changes do not break pathfinding.
  5. Genuine closed Shadow DOM encapsulation boundary verification (standard shadowRoot returns null).
"""

import json
import shutil
from pathlib import Path
import pytest
from playwright.async_api import async_playwright

TESTS_DIR = Path(__file__).resolve().parent
Q3_DIR = TESTS_DIR.parent
EVIDENCE_DIR = Q3_DIR / "evidence"
ROOT_EVIDENCE_DIR = Q3_DIR.parent / "evidence" / "q3"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
ROOT_EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

SCRIPT_FILE = Q3_DIR / "shadow_pierce.js"
BASE_URL = "http://127.0.0.1:8002"

Q3_EXECUTION_METRICS = []


def mirror_evidence_file(file_name: str):
    src = EVIDENCE_DIR / file_name
    if src.exists():
        dst = ROOT_EVIDENCE_DIR / file_name
        shutil.copy2(src, dst)


def get_piercing_script() -> str:
    with open(SCRIPT_FILE, "r", encoding="utf-8") as f:
        return f.read()


@pytest.mark.asyncio
async def test_nested_shadow_dom_pathfinding_and_ledger_authorization():
    """
    Verifies that the vanilla JS piercing script successfully navigates
    main-application (closed) -> payment-gateway (open) -> iframe -> Authorize Ledger button,
    extracts dynamic metadata, and triggers the ledger authorization event.
    """
    print("\n=======================================================")
    print("  Q3 TEST: NESTED SHADOW DOM & IFRAME PIERCING")
    print("=======================================================")

    pierce_code = get_piercing_script()

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        page = await context.new_page()

        await page.goto(f"{BASE_URL}/index.html", wait_until="networkidle")
        # Ensure custom elements and iframe are loaded
        await page.wait_for_selector("main-application#app-root")
        # Small wait for iframe contentDocument initialization
        await page.wait_for_timeout(300)

        # 1. Execute piercing script in 'find' mode
        find_script = f"window.__Q3_ACTION__ = 'find';\n{pierce_code}"
        result = await page.evaluate(find_script)

        print("[Q3 Result] Found Element:", json.dumps(result, indent=2))
        assert result["success"] is True
        assert result["semanticText"] == "Authorize Ledger"
        assert result["role"] == "button"
        assert result["dynamicUuidQa"].startswith("uuid-")

        # 2. Execute piercing script in 'click' mode
        click_script = f"window.__Q3_ACTION__ = 'click';\n{pierce_code}"
        click_result = await page.evaluate(click_script)
        assert click_result["actionExecuted"] == "click"

        # 3. Verify event announcement in audit console
        await page.wait_for_function(
            "() => window.__LAST_AUTH_EVENT__ && window.__LAST_AUTH_EVENT__.type === 'LEDGER_AUTHORIZED'",
            timeout=3000,
        )

        audit_text = await page.locator("#audit-console").text_content()
        assert "SUCCESS: LEDGER AUTHORIZED" in audit_text
        assert result["dynamicUuidQa"] in audit_text

        # Capture Screenshot 01: Ledger Authorized
        img_01 = EVIDENCE_DIR / "01_shadow_dom_ledger_authorized.png"
        await page.screenshot(path=str(img_01))
        mirror_evidence_file("01_shadow_dom_ledger_authorized.png")
        print(f"[Evidence] Saved: {img_01.name}")

        Q3_EXECUTION_METRICS.append({
            "test_case": "nested_shadow_dom_pathfinding_and_ledger_authorization",
            "semantic_text": result["semanticText"],
            "detected_uuid": result["dynamicUuidQa"],
            "role": result["role"],
            "status": "PASSED",
        })

        await browser.close()
    print("=== Q3 PATHFINDING AND AUTHORIZATION PASSED ===")


@pytest.mark.asyncio
async def test_dynamic_uuid_resilience_across_page_refreshes():
    """
    Verifies that when the page is repeatedly refreshed, generating different UUIDs,
    the semantic locator strategy continues to find the button deterministically without code changes.
    """
    print("\n=======================================================")
    print("  Q3 TEST: MULTI-REFRESH DYNAMIC UUID RESILIENCE")
    print("=======================================================")

    pierce_code = get_piercing_script()
    find_script = f"window.__Q3_ACTION__ = 'find';\n{pierce_code}"

    observed_uuids = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        for refresh_idx in range(1, 4):
            await page.goto(f"{BASE_URL}/index.html", wait_until="networkidle")
            await page.wait_for_timeout(300)

            res = await page.evaluate(find_script)
            assert res["success"] is True
            assert res["semanticText"] == "Authorize Ledger"

            uuid_val = res["dynamicUuidQa"]
            observed_uuids.append(uuid_val)
            print(f"  [Refresh #{refresh_idx}] Detected Dynamic UUID: {uuid_val}")

        # Assert all 3 UUIDs are unique (proves dynamic mutation on refresh)
        assert len(set(observed_uuids)) == 3, f"Expected 3 distinct UUIDs, got: {observed_uuids}"
        print(f"[Verified] Generated UUIDs were unique across all runs: {observed_uuids}")

        # Capture Screenshot 02: Dynamic UUID Mutation Proof
        img_02 = EVIDENCE_DIR / "02_dynamic_uuid_mutation_proof.png"
        await page.screenshot(path=str(img_02))
        mirror_evidence_file("02_dynamic_uuid_mutation_proof.png")
        print(f"[Evidence] Saved: {img_02.name}")

        Q3_EXECUTION_METRICS.append({
            "test_case": "dynamic_uuid_resilience_across_page_refreshes",
            "refreshes_executed": 3,
            "unique_uuids_captured": observed_uuids,
            "all_unique": True,
            "pathfinding_success_rate": "100%",
            "status": "PASSED",
        })

        await browser.close()
    print("=== Q3 DYNAMIC UUID RESILIENCE TEST PASSED ===")


@pytest.mark.asyncio
async def test_closed_shadow_boundary_security_enforcement():
    """
    Verifies browser standard behavior for closed shadow DOM:
    1. Standard document.querySelector('main-application').shadowRoot returns null.
    2. Elements inside closed shadow root cannot be selected from main document querySelector.
    """
    print("\n--- Verifying Standard Closed Shadow DOM Encapsulation ---")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(f"{BASE_URL}/index.html", wait_until="networkidle")

        # 1. Direct shadowRoot access without test hook
        native_shadow_root = await page.evaluate(
            "() => document.querySelector('main-application#app-root').shadowRoot"
        )
        assert native_shadow_root is None, (
            "Encapsulation Failure: standard element.shadowRoot should return null for mode='closed'!"
        )
        print("[Security Check] Native element.shadowRoot strictly returned null as expected.")

        # 2. Direct document query for internal element
        leaked_gateway = await page.evaluate(
            "() => document.querySelector('payment-gateway.secure-module')"
        )
        assert leaked_gateway is None, (
            "Encapsulation Failure: outer document should NOT see elements inside closed shadow root!"
        )
        print("[Security Check] Outer document querySelector('payment-gateway') returned null as expected.")

        Q3_EXECUTION_METRICS.append({
            "test_case": "closed_shadow_boundary_security_enforcement",
            "native_shadow_root_null": True,
            "internal_element_hidden_from_document": True,
            "status": "PASSED",
        })

        await browser.close()
    print("=== CLOSED SHADOW ROOT ENCAPSULATION VERIFIED ===")


@pytest.fixture(scope="session", autouse=True)
def save_q3_execution_log():
    yield
    if Q3_EXECUTION_METRICS:
        log_file = EVIDENCE_DIR / "q3_execution_log.json"
        with open(log_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "test_suite": "Q3 Dynamic Shadow DOM Pathfinding & Semantic Prompting",
                    "total_tests": len(Q3_EXECUTION_METRICS),
                    "results": Q3_EXECUTION_METRICS,
                },
                f,
                indent=2,
            )
        mirror_evidence_file("q3_execution_log.json")
        print(f"\n[Evidence] Saved structured Q3 execution log to: {log_file}")

