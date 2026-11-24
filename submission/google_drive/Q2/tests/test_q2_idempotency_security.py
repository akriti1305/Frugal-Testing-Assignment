"""
Q2 Secondary Test Suite: Idempotency Semantics, Cache Invalidation, and Security Boundaries.

Verifies:
  1. Successful authenticated creation and lifecycle update.
  2. Authorized duplicate replay: Returns cached HTTP 200 without duplicate processing.
  3. Key conflict detection: Reusing an existing idempotency key with conflicting payload returns HTTP 409 Conflict.
  4. Missing or invalid authentication token returns HTTP 401 Unauthorized.
  5. Missing or invalid X-Idempotency-Key header returns HTTP 400 Bad Request.
  6. Cross-tenant / cross-user key squatting returns HTTP 403 Forbidden.
  7. Final booking state integrity assertion.
"""

import json
import sys
from pathlib import Path
import pytest
import requests

TESTS_DIR = Path(__file__).resolve().parent
Q2_DIR = TESTS_DIR.parent
sys.path.insert(0, str(Q2_DIR))

from crypto_utils import generate_idempotency_key, get_localized_timestamp

BASE_URL = "http://127.0.0.1:8001"


def get_auth_token(username="frugal_tester", password="secure_pass_2026"):
    resp = requests.post(
        f"{BASE_URL}/auth/token",
        json={"username": username, "password": password},
        timeout=2.0,
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


def create_sample_booking(name="Rajesh Kumar"):
    resp = requests.post(
        f"{BASE_URL}/booking",
        json={
            "customer_name": name,
            "check_in_date": "2026-11-28",
            "check_out_date": "2026-12-02",
            "room_type": "Super Deluxe",
            "booking_amount": 14000,
            "additional_needs": "Extra bedding",
        },
        timeout=2.0,
    )
    assert resp.status_code == 201
    return resp.json()["booking"]["booking_id"]


def test_authenticated_booking_creation_and_update():
    """Verifies standard valid authenticated booking creation and update."""
    token = get_auth_token()
    booking_id = create_sample_booking("Sneha Roy")

    _, ts_str = get_localized_timestamp()
    update_payload = json.dumps({"room_type": "Heritage Villa", "booking_amount": 25000})
    key, _ = generate_idempotency_key(update_payload, ts_str)

    headers = {
        "Authorization": f"Bearer {token}",
        "X-Idempotency-Key": key,
        "Content-Type": "application/json",
    }
    resp = requests.put(f"{BASE_URL}/booking/{booking_id}", data=update_payload, headers=headers, timeout=2.0)
    assert resp.status_code == 200
    body = resp.json()
    assert body["booking"]["room_type"] == "Heritage Villa"
    assert body["booking"]["booking_amount"] == 25000
    assert body["idempotent_cached"] is False
    assert body["processing_count"] == 1


def test_authorized_replay_deduplication():
    """
    Verifies that when an authorized user replays an identical request with the same
    X-Idempotency-Key, the server returns the cached response (HTTP 200) and DOES NOT
    repeat the underlying mutation (processing counter remains unchanged).
    """
    token = get_auth_token()
    booking_id = create_sample_booking("Vikram Malhotra")

    _, ts_str = get_localized_timestamp()
    update_payload = json.dumps({"customer_name": "Vikram Malhotra (Upgraded)", "booking_amount": 19000})
    key, _ = generate_idempotency_key(update_payload, ts_str)

    headers = {
        "Authorization": f"Bearer {token}",
        "X-Idempotency-Key": key,
        "Content-Type": "application/json",
    }

    # Request 1: First execution
    resp1 = requests.put(f"{BASE_URL}/booking/{booking_id}", data=update_payload, headers=headers, timeout=2.0)
    assert resp1.status_code == 200
    body1 = resp1.json()
    assert body1["idempotent_cached"] is False
    assert body1["processing_count"] == 1
    assert resp1.headers.get("X-Cache-Lookup") == "MISS-MUTATED"

    # Request 2: Identical authorized replay with same key
    resp2 = requests.put(f"{BASE_URL}/booking/{booking_id}", data=update_payload, headers=headers, timeout=2.0)
    assert resp2.status_code == 200
    body2 = resp2.json()

    # DEDUPLICATION ASSERTIONS:
    # 1. Flag indicates cached idempotent response
    assert body2["idempotent_cached"] is True
    # 2. Server mutation processing counter was NOT incremented (remains 1)
    assert body2["processing_count"] == 1
    assert body2["booking"]["version"] == 2
    # 3. Header confirms cache hit
    assert resp2.headers.get("X-Cache-Lookup") == "HIT-IDEMPOTENT"

    # Check overall server stats: mutation operations must still be exactly 1
    stats = requests.get(f"{BASE_URL}/health").json()
    assert stats["total_mutation_operations"] == 1
    assert stats["idempotency_cache_hits"] >= 1


def test_conflicting_payload_reuse_rejected():
    """
    Verifies that reusing an active X-Idempotency-Key with a CONFLICTING request payload
    is strictly rejected with HTTP 409 Conflict to prevent cache poisoning.
    """
    token = get_auth_token()
    booking_id = create_sample_booking("Pooja Nair")

    _, ts_str = get_localized_timestamp()
    payload_a = json.dumps({"room_type": "Ocean View Deluxe", "booking_amount": 22000})
    key_shared, _ = generate_idempotency_key(payload_a, ts_str)

    headers = {
        "Authorization": f"Bearer {token}",
        "X-Idempotency-Key": key_shared,
        "Content-Type": "application/json",
    }

    # Request 1 with payload_a
    resp1 = requests.put(f"{BASE_URL}/booking/{booking_id}", data=payload_a, headers=headers, timeout=2.0)
    assert resp1.status_code == 200

    # Request 2 with DIFFERENT payload_b using the same key_shared
    payload_b = json.dumps({"room_type": "Presidential Suite", "booking_amount": 95000})
    resp2 = requests.put(f"{BASE_URL}/booking/{booking_id}", data=payload_b, headers=headers, timeout=2.0)

    # Must reject with 409 Conflict
    assert resp2.status_code == 409, f"Expected HTTP 409 Conflict, got {resp2.status_code}: {resp2.text}"
    err_detail = resp2.json().get("detail", "")
    assert "conflict" in err_detail.lower()


def test_missing_or_invalid_auth_token():
    """Verifies that missing or invalid authentication tokens receive HTTP 401."""
    booking_id = create_sample_booking("Test Customer")
    _, ts_str = get_localized_timestamp()
    payload = json.dumps({"room_type": "Suite"})
    key, _ = generate_idempotency_key(payload, ts_str)

    # 1. No Authorization header
    resp_no_auth = requests.put(
        f"{BASE_URL}/booking/{booking_id}",
        data=payload,
        headers={"X-Idempotency-Key": key, "Content-Type": "application/json"},
        timeout=2.0,
    )
    assert resp_no_auth.status_code == 401

    # 2. Invalid / fabricated token
    resp_bad_token = requests.put(
        f"{BASE_URL}/booking/{booking_id}",
        data=payload,
        headers={
            "Authorization": "Bearer ft_sec_token_fabricated_invalid_token",
            "X-Idempotency-Key": key,
            "Content-Type": "application/json",
        },
        timeout=2.0,
    )
    assert resp_bad_token.status_code == 401


def test_missing_or_empty_idempotency_key():
    """Verifies that requests without required X-Idempotency-Key receive HTTP 400."""
    token = get_auth_token()
    booking_id = create_sample_booking("Test Customer")
    payload = json.dumps({"room_type": "Standard Deluxe"})

    resp_no_key = requests.put(
        f"{BASE_URL}/booking/{booking_id}",
        data=payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        timeout=2.0,
    )
    assert resp_no_key.status_code == 400
    assert "X-Idempotency-Key" in resp_no_key.json().get("detail", "")


def test_cross_user_key_squatting_prevention():
    """
    Verifies that if User B attempts to replay or squat on User A's idempotency key,
    the server detects the identity divergence and returns HTTP 403 Forbidden.
    """
    token_user_a = get_auth_token(username="frugal_tester", password="secure_pass_2026")
    token_user_b = get_auth_token(username="admin", password="password123")

    booking_id = create_sample_booking("Target Booking")
    _, ts_str = get_localized_timestamp()
    payload = json.dumps({"booking_amount": 15000})
    shared_key, _ = generate_idempotency_key(payload, ts_str)

    # User A establishes key
    resp_a = requests.put(
        f"{BASE_URL}/booking/{booking_id}",
        data=payload,
        headers={
            "Authorization": f"Bearer {token_user_a}",
            "X-Idempotency-Key": shared_key,
            "Content-Type": "application/json",
        },
        timeout=2.0,
    )
    assert resp_a.status_code == 200

    # User B attempts to submit with the same key
    resp_b = requests.put(
        f"{BASE_URL}/booking/{booking_id}",
        data=payload,
        headers={
            "Authorization": f"Bearer {token_user_b}",
            "X-Idempotency-Key": shared_key,
            "Content-Type": "application/json",
        },
        timeout=2.0,
    )
    assert resp_b.status_code == 403
    assert "owned by another" in resp_b.json().get("detail", "").lower()


def test_booking_state_integrity_after_replays():
    """
    Verifies that after an authorized update and subsequent unauthorized replay attempts,
    the booking record reflects only authorized modifications and has not been corrupted.
    """
    token = get_auth_token()
    booking_id = create_sample_booking("Ananya Sen")

    _, ts_str = get_localized_timestamp()
    payload = json.dumps({
        "customer_name": "Ananya Sen (Authorized Final)",
        "room_type": "Signature Royal Villa",
        "booking_amount": 45000,
    })
    key, _ = generate_idempotency_key(payload, ts_str)

    # Authorized PUT
    resp_auth = requests.put(
        f"{BASE_URL}/booking/{booking_id}",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "X-Idempotency-Key": key,
            "Content-Type": "application/json",
        },
        timeout=2.0,
    )
    assert resp_auth.status_code == 200

    # Unauthorized Replay Attempt
    resp_unauth = requests.put(
        f"{BASE_URL}/booking/{booking_id}",
        data=payload,
        headers={"X-Idempotency-Key": key, "Content-Type": "application/json"},
        timeout=2.0,
    )
    assert resp_unauth.status_code == 401

    # Verify persistent state via GET
    get_resp = requests.get(f"{BASE_URL}/booking/{booking_id}", timeout=2.0)
    assert get_resp.status_code == 200
    booking_data = get_resp.json()

    assert booking_data["customer_name"] == "Ananya Sen (Authorized Final)"
    assert booking_data["room_type"] == "Signature Royal Villa"
    assert booking_data["booking_amount"] == 45000
    assert booking_data["update_processing_count"] == 1
    assert booking_data["version"] == 2

