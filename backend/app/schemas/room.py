from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class RoomBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    location: str = Field(default="Campus Principal", min_length=2, max_length=160)
    capacity: int = Field(ge=1, le=200)
    hourly_rate_dzd: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    equipment: list[str] = Field(default_factory=list)
    image_url: str | None = Field(default=None, max_length=500)


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    location: str | None = Field(default=None, min_length=2, max_length=160)
    capacity: int | None = Field(default=None, ge=1, le=200)
    hourly_rate_dzd: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    equipment: list[str] | None = None
    image_url: str | None = Field(default=None, max_length=500)
    is_active: bool | None = None


class RoomResponse(RoomBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime
