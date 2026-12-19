from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_manager
from app.models.user import User
from app.schemas.reservation import ReservationCreate, ReservationResponse
from app.services.holiday_service import HolidayService
from app.services.reservation_service import ReservationService

router = APIRouter(prefix="/api", tags=["Reservations"])


@router.get("/reservations/me", response_model=list[ReservationResponse])
def list_my_reservations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ReservationResponse]:
    reservations = ReservationService(db).list_my_reservations(current_user)
    return [ReservationResponse.model_validate(r) for r in reservations]


@router.get("/reservations", response_model=list[ReservationResponse])
def list_all_reservations(
    _manager: User = Depends(require_manager),
    db: Session = Depends(get_db),
) -> list[ReservationResponse]:
    reservations = ReservationService(db).list_all_reservations()
    return [ReservationResponse.model_validate(r) for r in reservations]


@router.post(
    "/reservations",
    response_model=ReservationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_reservation(
    payload: ReservationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReservationResponse:
    reservation = ReservationService(db).create_reservation(current_user, payload)
    return ReservationResponse.model_validate(reservation)


@router.patch("/reservations/{reservation_id}/cancel", response_model=ReservationResponse)
def cancel_reservation(
    reservation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReservationResponse:
    reservation = ReservationService(db).cancel_reservation(current_user, reservation_id)
    return ReservationResponse.model_validate(reservation)


@router.get("/holidays")
def list_holidays(
    year: int = Query(default_factory=lambda: date.today().year, ge=2024, le=2030),
    include_remote: bool = Query(default=False),
) -> list[dict[str, object]]:
    holidays = HolidayService.get_holidays_for_year(year, allow_remote=include_remote)
    return [
        {
            "date": info.date.isoformat(),
            "name": info.name,
            "is_closed": info.is_closed,
            "surcharge_rate": float(info.surcharge_rate),
        }
        for info in sorted(holidays.values(), key=lambda item: item.date)
    ]
