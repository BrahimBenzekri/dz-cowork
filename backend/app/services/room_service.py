from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.room import Room
from app.repositories.room_repository import RoomRepository
from app.schemas.room import RoomCreate, RoomUpdate
from app.services.holiday_service import HolidayService


class RoomService:
    def __init__(self, db: Session) -> None:
        self.room_repo = RoomRepository(db)

    def list_rooms(self, active_only: bool = True, min_capacity: int | None = None) -> list[Room]:
        return self.room_repo.list_all(active_only=active_only, min_capacity=min_capacity)

    def search_available_rooms(
        self,
        start_time: datetime,
        end_time: datetime,
        min_capacity: int | None = None,
    ) -> list[Room]:
        if end_time <= start_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="end_time must be strictly after start_time.",
            )
        holiday = HolidayService.get_holiday(start_time.date())
        if holiday is not None and holiday.is_closed:
            return []
        return self.room_repo.list_available(
            start_time=start_time,
            end_time=end_time,
            min_capacity=min_capacity,
        )

    def get_room(self, room_id: int) -> Room:
        room = self.room_repo.get_by_id(room_id)
        if room is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found.")
        return room

    def create_room(self, payload: RoomCreate) -> Room:
        if self.room_repo.get_by_name(payload.name.strip()) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A room with this name already exists.",
            )
        room = Room(
            name=payload.name.strip(),
            description=payload.description,
            location=payload.location.strip(),
            capacity=payload.capacity,
            hourly_rate_dzd=payload.hourly_rate_dzd,
            equipment=payload.equipment,
            image_url=payload.image_url,
        )
        return self.room_repo.create(room)

    def update_room(self, room_id: int, payload: RoomUpdate) -> Room:
        room = self.get_room(room_id)
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(room, field, value)
        return self.room_repo.update(room)

    def delete_room(self, room_id: int) -> None:
        room = self.get_room(room_id)
        self.room_repo.delete(room)
