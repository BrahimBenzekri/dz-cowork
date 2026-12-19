from dataclasses import dataclass
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from app.models.reservation import ReservationStatus
from app.services.holiday_service import HolidayInfo

OFF_PEAK_START_HOUR = 8
OFF_PEAK_END_HOUR = 11
DISCOUNT_RATE = Decimal("0.30")
WEEKEND_SURCHARGE_RATE = Decimal("0.20")
MAX_ACTIVE_RESERVATIONS = 2

UNIVERSITY_DOMAIN_SUFFIXES = (
    ".edu",
    ".edu.dz",
    ".esi.dz",
    ".usthb.dz",
    ".enp.dz",
    ".univ-alger.dz",
    ".univ-oran1.dz",
    ".univ-constantine2.dz",
    ".univ-bejaia.dz",
    ".univ-tlemcen.dz",
)

ALLOWED_STATUS_TRANSITIONS: dict[ReservationStatus, set[ReservationStatus]] = {
    ReservationStatus.CONFIRMED: {ReservationStatus.CANCELLED, ReservationStatus.COMPLETED},
    ReservationStatus.CANCELLED: set(),
    ReservationStatus.COMPLETED: set(),
}


@dataclass(frozen=True)
class PriceBreakdown:
    duration_hours: Decimal
    base_price_dzd: Decimal
    total_price_dzd: Decimal
    discount_rate: Decimal
    surcharge_rate: Decimal
    pricing_note: str


def is_university_email(email: str) -> bool:
    normalized = email.strip().lower()
    if "@" not in normalized:
        return False
    domain = normalized.split("@", 1)[1]
    if domain.startswith("univ-") and domain.endswith(".dz"):
        return True
    return any(
        domain == suffix.lstrip(".") or domain.endswith(suffix)
        for suffix in UNIVERSITY_DOMAIN_SUFFIXES
    )


def is_off_peak_slot(start_time: datetime, end_time: datetime) -> bool:
    """Off-peak window is strictly within 08:00 to 11:00 on the same day."""
    if start_time.date() != end_time.date():
        return False
    starts_at_or_after_8 = start_time.hour >= OFF_PEAK_START_HOUR
    ends_at_or_before_11 = end_time.hour < OFF_PEAK_END_HOUR or (
        end_time.hour == OFF_PEAK_END_HOUR and end_time.minute == 0 and end_time.second == 0
    )
    return starts_at_or_after_8 and ends_at_or_before_11


def is_algerian_weekend(target_date: date) -> bool:
    """Algeria's weekend is Friday (4) and Saturday (5)."""
    return target_date.weekday() in (4, 5)


def slots_overlap(
    start_a: datetime,
    end_a: datetime,
    start_b: datetime,
    end_b: datetime,
) -> bool:
    return start_a < end_b and end_a > start_b


def can_transition_status(current: ReservationStatus, target: ReservationStatus) -> bool:
    return target in ALLOWED_STATUS_TRANSITIONS.get(current, set())


def calculate_price(
    hourly_rate_dzd: Decimal,
    start_time: datetime,
    end_time: datetime,
    is_university_user: bool,
    holiday: HolidayInfo | None = None,
) -> PriceBreakdown:
    if end_time <= start_time:
        raise ValueError("end_time must be after start_time")

    duration_seconds = Decimal(str((end_time - start_time).total_seconds()))
    duration_hours = (duration_seconds / Decimal("3600")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    base_price = (hourly_rate_dzd * duration_hours).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    notes: list[str] = []
    discount_rate = Decimal("0.00")
    surcharge_rate = Decimal("0.00")

    if is_off_peak_slot(start_time, end_time):
        discount_rate = DISCOUNT_RATE
        notes.append("Heures creuses (-30%)")
    elif is_university_user:
        discount_rate = DISCOUNT_RATE
        notes.append("Tarif universitaire (-30%)")

    if holiday is not None and not holiday.is_closed and holiday.surcharge_rate > 0:
        surcharge_rate = holiday.surcharge_rate
        notes.append(f"Jour férié {holiday.name} (+{int(surcharge_rate * 100)}%)")
    elif is_algerian_weekend(start_time.date()):
        surcharge_rate = WEEKEND_SURCHARGE_RATE
        notes.append("Tarif week-end (+20%)")

    multiplier = Decimal("1.00") - discount_rate + surcharge_rate
    total_price = (base_price * multiplier).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    pricing_note = " | ".join(notes) if notes else "Tarif standard"

    return PriceBreakdown(
        duration_hours=duration_hours,
        base_price_dzd=base_price,
        total_price_dzd=total_price,
        discount_rate=discount_rate,
        surcharge_rate=surcharge_rate,
        pricing_note=pricing_note,
    )
