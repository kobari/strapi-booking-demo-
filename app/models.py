from datetime import date, time
from enum import Enum
from typing import Optional
from pydantic import BaseModel, EmailStr


class ReservationStatus(str, Enum):
    """予約ステータス"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELED = "canceled"


class ReservationRequest(BaseModel):
    """予約リクエスト"""
    customer_name: str
    customer_email: EmailStr
    date: date
    start_time: time
    end_time: time
    staff_id: int
    menu_id: int


class ReservationResponse(BaseModel):
    """予約レスポンス"""
    id: int
    customer_name: str
    customer_email: str
    date: date
    start_time: time
    end_time: time
    staff_id: int
    menu_id: int
    status: ReservationStatus
    created_at: str
    updated_at: str


class TimeSlotResponse(BaseModel):
    """TimeSlot レスポンス"""
    id: int
    date: date
    start_time: time
    end_time: time
    staff_id: int
    is_available: bool

