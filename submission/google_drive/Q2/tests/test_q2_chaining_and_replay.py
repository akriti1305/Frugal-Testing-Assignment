"""
Q2 Primary Test Suite: Cryptographic API Chaining & Unauthorized Replay Attack Testing.

Implements the official Frugal Testing / BuildNexTech 10-step specification:
  Step 1: Authenticate and obtain valid bearer token.
  Step 2: POST /booking to create booking.
  Step 3: Dynamically capture and extract the resource ID (no hardcoding).
  Step 4: Prepare raw JSON update payload.
  Step 5: Generate localized current timestamp (Asia/Kolkata timezone).
  Step 6: Compute SHA-256 X-Idempotency-Key over exact raw payload + localized timestamp.
  Step 7: Execute first authenticated PUT update request with token and key.
  Step 8: Immediately replay identical PUT request within 500ms without authentication token.
  Step 9: Measure elapsed time with high-resolution monotonic timer (perf_counter).
          Assert replay initiation interval is strictly < 500ms.
  Step 10: Assert unauthorized replay receives HTTP 401 Unauthorized.
           If HTTP 200 is received, report HIGH-RISK SECURITY VULNERABILITY and fail.

Executed across 3 independent multi-runs to verify timing reliability.
"""

import json
import shutil
import sys
import time
from pathlib import Path
import pytest
import requests

TESTS_DIR = Path(__file__).resolve().parent
Q2_DIR = TESTS_DIR.parent
EVIDENCE_DIR = Q2_DIR / "evidence"
ROOT_EVIDENCE_DIR = Q2_DIR.parent / "evidence" / "q2"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
ROOT_EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Q2_DIR))

from crypto_utils import generate_idempotency_key, get_localized_timestamp, mask_token

BASE_URL = "http://127.0.0.1:8001"

REPLAY_METRICS_LOG = []


def mirror_evidence_file(file_name: str):
    src = EVIDENCE_DIR / file_name
    if src.exists():
        dst = ROOT_EVIDENCE_DIR / file_name
        shutil.copy2(src, dst)


@pytest.mark.parametrize("run_id", [1, 2, 3])
def test_q2_api_chaining_and_unauthorized_replay_attack(run_id: int):
    """
    Executes the complete cryptographic API chaining and unauthorized replay security test.
    Repeated over 3 independent iterations to verify sub-500ms timing reliability.
    """
    print(f"\n=======================================================")
    print(f"  STARTING Q2 API CHAINING & REPLAY TEST — RUN #{run_id}")
    print(f"=======================================================")

    # -------------------------------------------------------------------------
    # STEP 1: Authenticate and obtain valid bearer token
    # -------------------------------------------------------------------------
    auth_payload = {"username": "frugal_tester", "password": "secure_pass_2026"}
    auth_resp = requests.post(f"{BASE_URL}/auth/token", json=auth_payload, timeout=2.0)
    assert auth_resp.status_code == 200, f"Auth failed with status {auth_resp.status_code}: {auth_resp.text}"
    auth_data = auth_resp.json()
    auth_token = auth_data["access_token"]
    assert auth_token.startswith("ft_sec_token_")
    print(f"[Run #{run_id}] STEP 1: Authenticated successfully. Token: {mask_token(auth_token)}")

    # -------------------------------------------------------------------------
    # STEP 2: Send POST request to create booking wrapper instance
    # -------------------------------------------------------------------------
    creation_payload = {
        "customer_name": f"Aditya Sharma {run_id}",
        "check_in_date": "2026-12-10",
        "check_out_date": "2026-12-15",
        "room_type": "Executive Suite",
        "booking_amount": 18500,
        "additional_needs": "Airport pickup, high-speed Wi-Fi",
    }
    create_resp = requests.post(f"{BASE_URL}/booking", json=creation_payload, timeout=2.0)
    assert create_resp.status_code == 201, f"Creation failed: {create_resp.status_code}"
    create_data = create_resp.json()
    print(f"[Run #{run_id}] STEP 2: POST /booking response received (Status 201 Created)")

    # -------------------------------------------------------------------------
    # STEP 3: Dynamically capture and extract resource ID (no hardcoding)
    # -------------------------------------------------------------------------
    booking_id = create_data["booking"]["booking_id"]
    assert booking_id and booking_id.startswith("bk-"), f"Invalid dynamic booking ID: {booking_id}"
    print(f"[Run #{run_id}] STEP 3: Dynamically extracted Booking ID: '{booking_id}'")

    # -------------------------------------------------------------------------
    # STEP 4: Prepare raw JSON update payload
    # -------------------------------------------------------------------------
    update_dict = {
        "customer_name": f"Aditya Sharma {run_id} (VIP Confirmed)",
        "room_type": "Presidential Penthouse Suite",
        "booking_amount": 32000,
        "additional_needs": "Airport pickup, complimentary champagne, 24/7 concierge",
    }
    raw_update_payload = json.dumps(update_dict, separators=(",", ":"))
    raw_payload_bytes = raw_update_payload.encode("utf-8")
    print(f"[Run #{run_id}] STEP 4: Prepared raw update payload ({len(raw_payload_bytes)} bytes): {raw_update_payload}")

    # -------------------------------------------------------------------------
    # STEP 5: Generate localized current timestamp (Asia/Kolkata timezone)
    # -------------------------------------------------------------------------
    dt_obj, localized_timestamp_str = get_localized_timestamp()
    assert "+05:30" in localized_timestamp_str or "IST" in str(dt_obj.tzinfo)
    print(f"[Run #{run_id}] STEP 5: Localized timestamp (Asia/Kolkata): {localized_timestamp_str}")

    # -------------------------------------------------------------------------
    # STEP 6: Compute SHA-256 Idempotency Key over raw payload + timestamp
    # -------------------------------------------------------------------------
    idempotency_key, preimage_string = generate_idempotency_key(raw_update_payload, localized_timestamp_str)
    assert len(idempotency_key) == 64, f"Expected 64-char hex SHA-256 digest, got {len(idempotency_key)}"
    print(f"[Run #{run_id}] STEP 6: Computed SHA-256 X-Idempotency-Key: {idempotency_key}")
    print(f"[Run #{run_id}]        Preimage formula: '{preimage_string[:50]}...'")

    # -------------------------------------------------------------------------
    # STEP 7: Send first authenticated PUT update request
    # -------------------------------------------------------------------------
    headers_req1 = {
        "Authorization": f"Bearer {auth_token}",
        "X-Idempotency-Key": idempotency_key,
        "Content-Type": "application/json",
    }
    url_endpoint = f"{BASE_URL}/booking/{booking_id}"

    t_put1_start = time.perf_counter()
    resp1 = requests.put(url_endpoint, data=raw_payload_bytes, headers=headers_req1, timeout=3.0)
    t_put1_end = time.perf_counter()
    put1_duration_ms = (t_put1_end - t_put1_start) * 1000

    assert resp1.status_code == 200, f"First PUT update failed: {resp1.status_code} - {resp1.text}"
    resp1_data = resp1.json()
    assert resp1_data["booking"]["room_type"] == "Presidential Penthouse Suite"
    assert resp1_data["idempotent_cached"] is False
    assert resp1_data["processing_count"] == 1
    print(f"[Run #{run_id}] STEP 7: Authenticated PUT succeeded in {put1_duration_ms:.2f}ms (Status 200 OK)")

    # -------------------------------------------------------------------------
    # STEP 8: Immediately replay identical request with auth token stripped
    # -------------------------------------------------------------------------
    # Replay headers: Identical X-Idempotency-Key, NO Authorization header
    headers_replay = {
        "X-Idempotency-Key": idempotency_key,  # Exact same key (not regenerated)
        "Content-Type": "application/json",
        # Explicitly NO Authorization header
    }

    # Verify token is stripped
    assert "Authorization" not in headers_replay, "Security Test Flaw: Authorization header was not stripped!"

    # -------------------------------------------------------------------------
    # STEP 9: Measure elapsed time between completion of PUT 1 and initiation of Replay
    # -------------------------------------------------------------------------
    t_replay_init = time.perf_counter()
    replay_init_delta_ms = (t_replay_init - t_put1_end) * 1000

    # Dispatch unauthorized replay request with identical raw payload bytes
    resp_replay = requests.put(url_endpoint, data=raw_payload_bytes, headers=headers_replay, timeout=3.0)
    t_replay_complete = time.perf_counter()
    replay_duration_ms = (t_replay_complete - t_replay_init) * 1000

    print(f"[Run #{run_id}] STEP 8: Dispatched unauthorized replay with identical payload and key")
    print(f"[Run #{run_id}] STEP 9: Replay Initiation Interval: {replay_init_delta_ms:.2f}ms (< 500ms requirement)")
    print(f"[Run #{run_id}]        Replay Completion Duration: {replay_duration_ms:.2f}ms")

    # Assert strictly within 500 milliseconds
    assert replay_init_delta_ms < 500.0, (
        f"Timing Violation: Replay was initiated in {replay_init_delta_ms:.2f}ms, expected strictly < 500ms"
    )

    # -------------------------------------------------------------------------
    # STEP 10: Assert security response (HTTP 401 Unauthorized)
    # -------------------------------------------------------------------------
    if resp_replay.status_code == 200:
        vulnerability_alert = (
            f"CRITICAL HIGH-RISK SECURITY VULNERABILITY DETECTED in Run #{run_id}!\n"
            f"The backend returned HTTP 200 OK to an unauthenticated request by blindly serving "
            f"cached idempotency data. The server MUST validate authentication BEFORE checking "
            f"or returning idempotency cache!"
        )
        print(f"\n{'!'*70}\n{vulnerability_alert}\n{'!'*70}\n")
        pytest.fail(vulnerability_alert)

    # Assert proper authentication gate enforcement
    assert resp_replay.status_code == 401, (
        f"Security Assertion Failed: Expected HTTP 401 Unauthorized for unauthenticated replay, "
        f"got HTTP {resp_replay.status_code}: {resp_replay.text}"
    )

    replay_error_detail = resp_replay.json().get("detail", "")
    assert "Unauthorized" in replay_error_detail or "Authorization" in replay_error_detail
    print(f"[Run #{run_id}] STEP 10: Unauthorized replay correctly rejected with HTTP 401: {replay_error_detail}")

    # -------------------------------------------------------------------------
    # Verification: Verify booking state was NOT modified by unauthorized replay
    # -------------------------------------------------------------------------
    verify_resp = requests.get(url_endpoint, timeout=2.0)
    assert verify_resp.status_code == 200
    final_booking = verify_resp.json()
    assert final_booking["update_processing_count"] == 1, (
        f"Processing count altered by replay: expected 1, got {final_booking['update_processing_count']}"
    )
    assert final_booking["version"] == 2

    metric_record = {
        "run_id": run_id,
        "booking_id": booking_id,
        "customer_name": creation_payload["customer_name"],
        "localized_timestamp": localized_timestamp_str,
        "sha256_idempotency_key": idempotency_key,
        "auth_token_masked": mask_token(auth_token),
        "put1_status": resp1.status_code,
        "put1_duration_ms": round(put1_duration_ms, 2),
        "replay_initiation_delta_ms": round(replay_init_delta_ms, 2),
        "replay_duration_ms": round(replay_duration_ms, 2),
        "replay_status": resp_replay.status_code,
        "replay_rejection_reason": replay_error_detail,
        "final_booking_version": final_booking["version"],
        "final_processing_count": final_booking["update_processing_count"],
        "security_verdict": "SECURE_AUTH_GATE_ENFORCED (401)",
        "status": "PASSED",
    }
    REPLAY_METRICS_LOG.append(metric_record)
    print(f"=== Q2 RUN #{run_id} COMPLETED SUCCESSFULLY ===")


@pytest.fixture(scope="session", autouse=True)
def save_q2_evidence_log():
    yield
    if REPLAY_METRICS_LOG:
        log_file = EVIDENCE_DIR / "q2_execution_log.json"
        with open(log_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "test_suite": "Q2 Cryptographic API Chaining & Unauthorized Replay Testing",
                    "total_runs": len(REPLAY_METRICS_LOG),
                    "runs": REPLAY_METRICS_LOG,
                },
                f,
                indent=2,
            )
        mirror_evidence_file("q2_execution_log.json")
        print(f"\n[Evidence] Saved structured Q2 execution log to: {log_file}")

