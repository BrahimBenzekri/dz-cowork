from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.reservation import Reservation, ReservationStatus


class ReservationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, reservation_id: int) -> Reservation | None:
        stmt = (
            select(Reservation)
            .options(joinedload(Reservation.room))
            .where(Reservation.id == reservation_id)
        )
        return self.db.scalar(stmt)

    def list_by_user(self, user_id: int) -> list[Reservation]:
        stmt = (
            select(Reservation)
            .options(joinedload(Reservation.room))
            .where(Reservation.user_id == user_id)
            .order_by(Reservation.start_time.desc())
        )
        return list(self.db.scalars(stmt).all())

    def list_all(self) -> list[Reservation]:
        stmt = (
            select(Reservation)
            .options(joinedload(Reservation.room))
            .order_by(Reservation.start_time.desc())
        )
        return list(self.db.scalars(stmt).all())

    def has_overlap(self, room_id: int, start_time: datetime, end_time: datetime) -> bool:
        stmt = select(func.count(Reservation.id)).where(
            Reservation.room_id == room_id,
            Reservation.status == ReservationStatus.CONFIRMED,
            Reservation.start_time < end_time,
            Reservation.end_time > start_time,
        )
        return (self.db.scalar(stmt) or 0) > 0

    def count_active_for_user(self, user_id: int, now: datetime) -> int:
        stmt = select(func.count(Reservation.id)).where(
            Reservation.user_id == user_id,
            Reservation.status == ReservationStatus.CONFIRMED,
            Reservation.end_time > now,
        )
        return self.db.scalar(stmt) or 0

    def add(self, reservation: Reservation) -> Reservation:
        self.db.add(reservation)
        return reservation
