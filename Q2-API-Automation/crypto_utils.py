"""
Cryptographic and Timezone Utilities for Q2 API Automation.

Provides:
  - Robust timezone-aware localized timestamp generation (Asia/Kolkata UTC+05:30).
  - Cryptographic SHA-256 Idempotency Key calculation over raw payload + timestamp.
  - Secret masking helpers for security-compliant test logs.
"""

import datetime
import hashlib
from typing import Tuple

# Robust localized timezone resolution (handles Windows installations where tzdata is absent)
try:
    import zoneinfo
    try:
        IST_TIMEZONE = zoneinfo.ZoneInfo("Asia/Kolkata")
    except Exception:
        IST_TIMEZONE = datetime.timezone(datetime.timedelta(hours=5, minutes=30), name="Asia/Kolkata")
except ImportError:
    IST_TIMEZONE = datetime.timezone(datetime.timedelta(hours=5, minutes=30), name="Asia/Kolkata")


def get_localized_timestamp() -> Tuple[datetime.datetime, str]:
    """
    Generates a localized current timestamp using the Asia/Kolkata timezone (+05:30).
    Returns both the timezone-aware datetime object and its standard ISO-8601 string representation.
    """
    now = datetime.datetime.now(IST_TIMEZONE)
    iso_string = now.isoformat()
    return now, iso_string


def generate_idempotency_key(raw_payload: str, timestamp_str: str) -> Tuple[str, str]:
    """
    Generates an X-Idempotency-Key using SHA-256 cryptographic hashing.
    
    Formula:
        combined_string = f"{raw_payload}::{timestamp_str}"
        idempotency_key = SHA-256( combined_string.encode('utf-8') ).hexdigest()
        
    Critical Security Documentation:
        SHA-256 hashing provides a one-way mathematical digest for request deduplication
        and integrity verification. It does NOT constitute authentication, encryption,
        or authorization. An idempotency key without server-side authentication validation
        is vulnerable to unauthorized replay, cache poisoning, and key-squatting attacks.
    """
    combined_string = f"{raw_payload}::{timestamp_str}"
    combined_bytes = combined_string.encode("utf-8")
    hash_hex = hashlib.sha256(combined_bytes).hexdigest()
    return hash_hex, combined_string


def mask_token(token: str) -> str:
    """
    Masks sensitive authentication tokens for secure logging and console output.
    Example: 'ft_sec_token_982347ab' -> 'ft_sec_...ab'
    """
    if not token or len(token) <= 8:
        return "********"
    return f"{token[:7]}...{token[-4:]}"

