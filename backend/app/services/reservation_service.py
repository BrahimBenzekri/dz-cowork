from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.reservation import Reservation, ReservationStatus
from app.models.user import User, UserRole
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.room_repository import RoomRepository
from app.schemas.reservation import ReservationCreate
from app.services.holiday_service import HolidayService
from app.services.pricing_service import (
    MAX_ACTIVE_RESERVATIONS,
    calculate_price,
    can_transition_status,
)


class ReservationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.room_repo = RoomRepository(db)
        self.reservation_repo = ReservationRepository(db)

    def list_my_reservations(self, user: User) -> list[Reservation]:
        return self.reservation_repo.list_by_user(user.id)

    def list_all_reservations(self) -> list[Reservation]:
        return self.reservation_repo.list_all()

    def create_reservation(self, user: User, payload: ReservationCreate) -> Reservation:
        if payload.start_time.date() != payload.end_time.date():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reservations must start and end on the same calendar day.",
            )

        holiday = HolidayService.get_holiday(payload.start_time.date())
        if holiday is not None and holiday.is_closed:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Spaces are closed on {holiday.name} ({holiday.date.isoformat()}).",
            )

        try:
            # Lock the room row in Postgres so concurrent requests serialize cleanly
            room = self.room_repo.get_by_id_for_update(payload.room_id)
            if room is None or not room.is_active:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Room not found or inactive.",
                )

            now = datetime.now(UTC)
            active_count = self.reservation_repo.count_active_for_user(user.id, now=now)
            if active_count >= MAX_ACTIVE_RESERVATIONS:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=(
                        f"Quota exceeded: maximum {MAX_ACTIVE_RESERVATIONS} active "
                        "reservations allowed per user."
                    ),
                )

            if self.reservation_repo.has_overlap(
                room_id=room.id,
                start_time=payload.start_time,
                end_time=payload.end_time,
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Time slot conflict: this room is already booked for the selected time.",
                )

            pricing = calculate_price(
                hourly_rate_dzd=room.hourly_rate_dzd,
                start_time=payload.start_time,
                end_time=payload.end_time,
                is_university_user=user.is_university_email,
                holiday=holiday,
            )

            reservation = Reservation(
                user_id=user.id,
                room_id=room.id,
                start_time=payload.start_time,
                end_time=payload.end_time,
                status=ReservationStatus.CONFIRMED,
                base_price_dzd=pricing.base_price_dzd,
                total_price_dzd=pricing.total_price_dzd,
                pricing_note=pricing.pricing_note,
            )
            self.reservation_repo.add(reservation)
            self.db.commit()
            self.db.refresh(reservation)
            return self.reservation_repo.get_by_id(reservation.id) or reservation
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            raise

    def cancel_reservation(self, user: User, reservation_id: int) -> Reservation:
        reservation = self.reservation_repo.get_by_id(reservation_id)
        if reservation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reservation not found.",
            )

        if user.role != UserRole.MANAGER and reservation.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not allowed to cancel another user's reservation.",
            )

        if not can_transition_status(reservation.status, ReservationStatus.CANCELLED):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Cannot cancel a reservation in '{reservation.status.value}' state.",
            )

        reservation.status = ReservationStatus.CANCELLED
        self.db.commit()
        self.db.refresh(reservation)
        return reservation
