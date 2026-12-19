from datetime import datetime

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.models.reservation import Reservation, ReservationStatus
from app.models.room import Room


class RoomRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_all(self, active_only: bool = True, min_capacity: int | None = None) -> list[Room]:
        stmt = select(Room).order_by(Room.name.asc())
        if active_only:
            stmt = stmt.where(Room.is_active.is_(True))
        if min_capacity is not None:
            stmt = stmt.where(Room.capacity >= min_capacity)
        return list(self.db.scalars(stmt).all())

    def list_available(
        self,
        start_time: datetime,
        end_time: datetime,
        min_capacity: int | None = None,
    ) -> list[Room]:
        overlap_subquery = exists(
            select(Reservation.id).where(
                Reservation.room_id == Room.id,
                Reservation.status == ReservationStatus.CONFIRMED,
                Reservation.start_time < end_time,
                Reservation.end_time > start_time,
            )
        )
        stmt = (
            select(Room)
            .where(Room.is_active.is_(True), ~overlap_subquery)
            .order_by(Room.hourly_rate_dzd.asc(), Room.name.asc())
        )
        if min_capacity is not None:
            stmt = stmt.where(Room.capacity >= min_capacity)
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, room_id: int) -> Room | None:
        return self.db.get(Room, room_id)

    def get_by_id_for_update(self, room_id: int) -> Room | None:
        """Lock the room row inside the current transaction to prevent concurrent booking races."""
        stmt = select(Room).where(Room.id == room_id)
        if self.db.bind is not None and self.db.bind.dialect.name != "sqlite":
            stmt = stmt.with_for_update()
        return self.db.scalar(stmt)

    def get_by_name(self, name: str) -> Room | None:
        stmt = select(Room).where(Room.name == name)
        return self.db.scalar(stmt)

    def create(self, room: Room) -> Room:
        self.db.add(room)
        self.db.commit()
        self.db.refresh(room)
        return room

    def update(self, room: Room) -> Room:
        self.db.add(room)
        self.db.commit()
        self.db.refresh(room)
        return room

    def delete(self, room: Room) -> None:
        self.db.delete(room)
        self.db.commit()
