"""
Data Models and Schemas for Q2 Local Booking API.
"""

from typing import Optional
from pydantic import BaseModel, Field


class AuthRequest(BaseModel):
    username: str = Field(..., description="Authentication username")
    password: str = Field(..., description="Authentication password")


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600
    issued_to: str


class BookingCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=100)
    check_in_date: str = Field(..., description="YYYY-MM-DD")
    check_out_date: str = Field(..., description="YYYY-MM-DD")
    room_type: str = Field(..., description="Deluxe, Suite, Executive King, etc.")
    booking_amount: int = Field(..., gt=0, description="Amount in INR")
    additional_needs: Optional[str] = Field(default="None")


class BookingUpdate(BaseModel):
    customer_name: Optional[str] = None
    check_in_date: Optional[str] = None
    check_out_date: Optional[str] = None
    room_type: Optional[str] = None
    booking_amount: Optional[int] = None
    additional_needs: Optional[str] = None


class BookingRecord(BaseModel):
    booking_id: str
    customer_name: str
    check_in_date: str
    check_out_date: str
    room_type: str
    booking_amount: int
    additional_needs: Optional[str] = None
    created_at: str
    updated_at: str
    version: int = 1
    update_processing_count: int = 0


class BookingResponse(BaseModel):
    booking: BookingRecord
    message: str
    idempotent_cached: bool = False
    processing_count: int = 0

