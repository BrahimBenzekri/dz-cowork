from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, model_validator

from app.models.reservation import ReservationStatus
from app.schemas.room import RoomResponse


class ReservationCreate(BaseModel):
    room_id: int
    start_time: datetime
    end_time: datetime

    @model_validator(mode="after")
    def validate_time_range(self) -> "ReservationCreate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be strictly after start_time")
        return self


class PriceBreakdownResponse(BaseModel):
    duration_hours: Decimal
    base_price_dzd: Decimal
    total_price_dzd: Decimal
    discount_rate: Decimal
    surcharge_rate: Decimal
    pricing_note: str


class ReservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    room_id: int
    start_time: datetime
    end_time: datetime
    status: ReservationStatus
    base_price_dzd: Decimal
    total_price_dzd: Decimal
    pricing_note: str | None
    created_at: datetime
    room: RoomResponse | None = None
