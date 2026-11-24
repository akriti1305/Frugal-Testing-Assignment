"""
Q2 Controlled Local Booking API with Cryptographic Idempotency Guard.
Engineered for Q2 Security Testing, API Chaining & Unauthorized Replay Verification.
Binds to 127.0.0.1:8001 to prevent port collision with Q1 (8000).
"""

import hashlib
import logging
import secrets
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Dict, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

APP_DIR = Path(__file__).resolve().parent
Q2_DIR = APP_DIR.parent
sys.path.insert(0, str(Q2_DIR))

from crypto_utils import get_localized_timestamp, mask_token
from q2_app.models import (
    AuthRequest,
    BookingCreate,
    BookingRecord,
    BookingResponse,
    BookingUpdate,
    TokenResponse,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [Q2-API] %(message)s",
)
logger = logging.getLogger("Q2BookingAPI")

app = FastAPI(
    title="Q2 Controlled Booking & Idempotency Testing API",
    description="Local sandbox with strict cryptographic idempotency and authorization enforcement",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------------------------------------------------
# In-Memory Thread-Safe Data Stores
# -----------------------------------------------------------------------------

STORE_LOCK = threading.Lock()

# User accounts
AUTHORIZED_USERS: Dict[str, str] = {
    "frugal_tester": "secure_pass_2026",
    "admin": "password123",
}

# Active bearer tokens: token -> {"username": str, "created_at": float}
ACTIVE_TOKENS: Dict[str, dict] = {}

# Bookings: booking_id -> BookingRecord
BOOKING_STORE: Dict[str, BookingRecord] = {}

# Idempotency Records: idempotency_key -> dict
# {
#   "user_id": str,
#   "method": str,
#   "endpoint": str,
#   "payload_hash": str,
#   "response_status": int,
#   "response_body": dict,
#   "created_at": float,
#   "ttl_seconds": float
# }
IDEMPOTENCY_STORE: Dict[str, dict] = {}

# Global counter of actual mutation operations executed (not short-circuited by idempotency)
TOTAL_MUTATION_OPERATIONS: int = 0
IDEMPOTENCY_CACHE_HITS: int = 0


# -----------------------------------------------------------------------------
# Authentication Dependency
# -----------------------------------------------------------------------------

async def get_current_user(authorization: Optional[str] = Header(None)) -> str:
    """
    Enforces authentication check BEFORE any business logic or idempotency cache lookup.
    Fails fast with HTTP 401 Unauthorized if token is missing, malformed, or invalid.
    """
    if not authorization:
        logger.warning("Authentication failure: Missing Authorization header")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized: Missing Authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )

    parts = authorization.strip().split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        logger.warning("Authentication failure: Malformed Authorization header")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized: Malformed Authorization header format (expected 'Bearer <token>')",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = parts[1]
    with STORE_LOCK:
        token_info = ACTIVE_TOKENS.get(token)

    if not token_info:
        logger.warning(f"Authentication failure: Unknown or expired token '{mask_token(token)}'")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized: Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return token_info["username"]


# -----------------------------------------------------------------------------
# API Endpoints
# -----------------------------------------------------------------------------

@app.get("/health", summary="Health check endpoint")
async def health_check():
    with STORE_LOCK:
        return {
            "status": "healthy",
            "service": "Q2 Controlled Booking & Idempotency API",
            "active_bookings": len(BOOKING_STORE),
            "stored_idempotency_keys": len(IDEMPOTENCY_STORE),
            "total_mutation_operations": TOTAL_MUTATION_OPERATIONS,
            "idempotency_cache_hits": IDEMPOTENCY_CACHE_HITS,
        }


@app.post("/auth/token", response_model=TokenResponse, summary="Generate authentication token")
async def login(payload: AuthRequest):
    """Issues a high-entropy bearer token for valid credentials."""
    expected_password = AUTHORIZED_USERS.get(payload.username)
    if not expected_password or expected_password != payload.password:
        logger.warning(f"Failed login attempt for username: {payload.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = f"ft_sec_token_{secrets.token_hex(16)}"
    with STORE_LOCK:
        ACTIVE_TOKENS[token] = {
            "username": payload.username,
            "created_at": time.time(),
        }

    logger.info(f"Generated authentication token for user '{payload.username}' ({mask_token(token)})")
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=3600,
        issued_to=payload.username,
    )


@app.post("/booking", response_model=BookingResponse, status_code=status.HTTP_201_CREATED, summary="Create a new booking")
async def create_booking(payload: BookingCreate):
    """
    Creates a new booking instance. Returns wrapper with dynamically assigned booking ID.
    Used in Step 2 & Step 3 of the API Chaining workflow.
    """
    _, localized_iso = get_localized_timestamp()
    booking_id = f"bk-{uuid.uuid4().hex[:8]}"

    new_booking = BookingRecord(
        booking_id=booking_id,
        customer_name=payload.customer_name,
        check_in_date=payload.check_in_date,
        check_out_date=payload.check_out_date,
        room_type=payload.room_type,
        booking_amount=payload.booking_amount,
        additional_needs=payload.additional_needs,
        created_at=localized_iso,
        updated_at=localized_iso,
        version=1,
        update_processing_count=0,
    )

    with STORE_LOCK:
        BOOKING_STORE[booking_id] = new_booking

    logger.info(f"Created new booking ID '{booking_id}' for customer '{payload.customer_name}'")
    return BookingResponse(
        booking=new_booking,
        message="Booking created successfully",
        idempotent_cached=False,
        processing_count=0,
    )


@app.get("/booking/{booking_id}", response_model=BookingRecord, summary="Retrieve booking by ID")
async def get_booking(booking_id: str):
    with STORE_LOCK:
        booking = BOOKING_STORE.get(booking_id)

    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Booking '{booking_id}' not found",
        )
    return booking


@app.put("/booking/{booking_id}", summary="Update booking with strict authorization & idempotency")
async def update_booking(
    booking_id: str,
    request: Request,
    current_user: str = Depends(get_current_user),
    x_idempotency_key: Optional[str] = Header(None, alias="X-Idempotency-Key"),
):
    """
    Updates booking details with Cryptographic Idempotency enforcement.
    
    CRITICAL SECURITY ARCHITECTURE:
      1. Authentication is enforced FIRST via Depends(get_current_user).
         An unauthenticated caller receives HTTP 401 and CANNOT access cached idempotency results!
      2. Requires X-Idempotency-Key header. Missing key returns HTTP 400 Bad Request.
      3. Validates key ownership, method, endpoint, and payload SHA-256 hash.
      4. If identical authorized request is replayed:
         Returns cached 200 response WITHOUT re-processing (processing count remains unchanged).
      5. If identical key is sent with conflicting payload:
         Returns HTTP 409 Conflict.
    """
    global TOTAL_MUTATION_OPERATIONS, IDEMPOTENCY_CACHE_HITS

    # Step 1: Validate Idempotency Header presence
    if not x_idempotency_key or not x_idempotency_key.strip():
        logger.warning(f"Update rejected for '{booking_id}': Missing X-Idempotency-Key header")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required 'X-Idempotency-Key' header",
        )

    # Step 2: Read exact raw request bytes
    raw_body_bytes = await request.body()
    if not raw_body_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Request body cannot be empty",
        )

    payload_hash = hashlib.sha256(raw_body_bytes).hexdigest()
    endpoint_path = f"/booking/{booking_id}"
    now_epoch = time.time()

    with STORE_LOCK:
        # Check target booking existence
        if booking_id not in BOOKING_STORE:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Booking '{booking_id}' not found",
            )
        booking = BOOKING_STORE[booking_id]

        # Step 3: Inspect Idempotency Store
        cached_record = IDEMPOTENCY_STORE.get(x_idempotency_key)

        if cached_record:
            # Check TTL expiration
            is_expired = (now_epoch - cached_record["created_at"]) > cached_record["ttl_seconds"]
            if is_expired:
                logger.info(f"Idempotency key '{x_idempotency_key[:12]}...' expired. Evicting and re-processing.")
                del IDEMPOTENCY_STORE[x_idempotency_key]
                cached_record = None
            else:
                # Key Squatting & Cross-Tenant Check
                if cached_record["user_id"] != current_user:
                    logger.warning(
                        f"Security Alert: User '{current_user}' attempted to reuse key owned by '{cached_record['user_id']}'"
                    )
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Forbidden: Idempotency key is owned by another authenticated user",
                    )

                # Endpoint / Method mismatch check
                if cached_record["endpoint"] != endpoint_path or cached_record["method"] != "PUT":
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Idempotency key conflict: key was previously used for a different endpoint or method",
                    )

                # Payload Integrity / Conflict Check
                if cached_record["payload_hash"] != payload_hash:
                    logger.warning(
                        f"Idempotency conflict: key '{x_idempotency_key[:12]}...' reused with differing payload"
                    )
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Idempotency key conflict: identical key provided with conflicting request payload",
                    )

                # SUCCESSFUL IDEMPOTENT DEDUPLICATION:
                # Return cached response. DO NOT increment counters or re-run business logic!
                IDEMPOTENCY_CACHE_HITS += 1
                logger.info(
                    f"Idempotent hit: Returning cached response for key '{x_idempotency_key[:12]}...'. "
                    f"Underlying mutation bypassed (processing count: {booking.update_processing_count})."
                )
                cached_response = dict(cached_record["response_body"])
                cached_response["idempotent_cached"] = True
                return JSONResponse(
                    status_code=cached_record["response_status"],
                    content=cached_response,
                    headers={"X-Cache-Lookup": "HIT-IDEMPOTENT"},
                )

        # Step 4: First execution of mutation (Key is new)
        try:
            update_data = BookingUpdate.model_validate_json(raw_body_bytes)
        except Exception as val_err:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid booking update payload: {str(val_err)}",
            )

        # Apply updates to in-memory entity
        if update_data.customer_name is not None:
            booking.customer_name = update_data.customer_name
        if update_data.check_in_date is not None:
            booking.check_in_date = update_data.check_in_date
        if update_data.check_out_date is not None:
            booking.check_out_date = update_data.check_out_date
        if update_data.room_type is not None:
            booking.room_type = update_data.room_type
        if update_data.booking_amount is not None:
            booking.booking_amount = update_data.booking_amount
        if update_data.additional_needs is not None:
            booking.additional_needs = update_data.additional_needs

        # Update metadata & counters
        _, updated_iso = get_localized_timestamp()
        booking.updated_at = updated_iso
        booking.version += 1
        booking.update_processing_count += 1
        TOTAL_MUTATION_OPERATIONS += 1

        response_body = {
            "booking": booking.model_dump(),
            "message": "Booking updated successfully",
            "idempotent_cached": False,
            "processing_count": booking.update_processing_count,
        }

        # Store in Idempotency Store
        IDEMPOTENCY_STORE[x_idempotency_key] = {
            "user_id": current_user,
            "method": "PUT",
            "endpoint": endpoint_path,
            "payload_hash": payload_hash,
            "response_status": status.HTTP_200_OK,
            "response_body": response_body,
            "created_at": now_epoch,
            "ttl_seconds": 120.0,
        }

        logger.info(
            f"Executed mutation #{TOTAL_MUTATION_OPERATIONS} for booking '{booking_id}'. "
            f"Stored key '{x_idempotency_key[:12]}...' (update_processing_count={booking.update_processing_count})"
        )
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=response_body,
            headers={"X-Cache-Lookup": "MISS-MUTATED"},
        )


@app.post("/api/reset", summary="Reset in-memory state (Testing helper)")
async def reset_state():
    """Resets all booking data, idempotency records, and counters for test isolation."""
    global TOTAL_MUTATION_OPERATIONS, IDEMPOTENCY_CACHE_HITS
    with STORE_LOCK:
        BOOKING_STORE.clear()
        IDEMPOTENCY_STORE.clear()
        ACTIVE_TOKENS.clear()
        TOTAL_MUTATION_OPERATIONS = 0
        IDEMPOTENCY_CACHE_HITS = 0
    return {"message": "Q2 in-memory test state reset successfully"}

