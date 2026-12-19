from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from app.models.reservation import ReservationStatus
from app.services.holiday_service import HolidayInfo
from app.services.pricing_service import (
    calculate_price,
    can_transition_status,
    is_algerian_weekend,
    is_off_peak_slot,
    is_university_email,
    slots_overlap,
)


def test_standard_weekday_peak_pricing() -> None:
    # Monday 14:00-16:00, non-university user, no holiday -> standard rate
    start = datetime(2026, 4, 6, 14, 0, tzinfo=UTC)
    end = datetime(2026, 4, 6, 16, 0, tzinfo=UTC)
    result = calculate_price(Decimal("500.00"), start, end, is_university_user=False)
    assert result.base_price_dzd == Decimal("1000.00")
    assert result.total_price_dzd == Decimal("1000.00")
    assert result.discount_rate == Decimal("0.00")


def test_off_peak_discount_applied() -> None:
    # Monday 08:00-11:00 -> -30%
    start = datetime(2026, 4, 6, 8, 0, tzinfo=UTC)
    end = datetime(2026, 4, 6, 11, 0, tzinfo=UTC)
    assert is_off_peak_slot(start, end) is True
    result = calculate_price(Decimal("400.00"), start, end, is_university_user=False)
    assert result.base_price_dzd == Decimal("1200.00")
    assert result.total_price_dzd == Decimal("840.00")
    assert result.discount_rate == Decimal("0.30")


def test_university_email_discount_during_peak() -> None:
    assert is_university_email("student@esi.dz") is True
    assert is_university_email("karim@univ-alger.dz") is True
    assert is_university_email("freelancer@gmail.com") is False

    start = datetime(2026, 4, 6, 14, 0, tzinfo=UTC)
    end = datetime(2026, 4, 6, 16, 0, tzinfo=UTC)
    result = calculate_price(Decimal("500.00"), start, end, is_university_user=True)
    assert result.total_price_dzd == Decimal("700.00")
    assert result.discount_rate == Decimal("0.30")


def test_algerian_weekend_surcharge() -> None:
    # Friday 2026-04-10 is Algerian weekend -> +20%
    friday = date(2026, 4, 10)
    assert is_algerian_weekend(friday) is True
    start = datetime(2026, 4, 10, 14, 0, tzinfo=UTC)
    end = datetime(2026, 4, 10, 16, 0, tzinfo=UTC)
    result = calculate_price(Decimal("500.00"), start, end, is_university_user=False)
    assert result.total_price_dzd == Decimal("1200.00")
    assert result.surcharge_rate == Decimal("0.20")


def test_open_holiday_surcharge() -> None:
    yennayer = HolidayInfo(
        date=date(2026, 1, 12),
        name="Yennayer",
        is_closed=False,
        surcharge_rate=Decimal("0.20"),
    )
    start = datetime(2026, 1, 12, 14, 0, tzinfo=UTC)
    end = datetime(2026, 1, 12, 16, 0, tzinfo=UTC)
    result = calculate_price(
        Decimal("500.00"),
        start,
        end,
        is_university_user=False,
        holiday=yennayer,
    )
    assert result.total_price_dzd == Decimal("1200.00")
    assert "Yennayer" in result.pricing_note


def test_slots_overlap_detection() -> None:
    t10 = datetime(2026, 4, 6, 10, 0, tzinfo=UTC)
    t12 = datetime(2026, 4, 6, 12, 0, tzinfo=UTC)
    t11 = datetime(2026, 4, 6, 11, 0, tzinfo=UTC)
    t14 = datetime(2026, 4, 6, 14, 0, tzinfo=UTC)

    # Partial overlap -> True
    assert slots_overlap(t10, t12, t11, t14) is True
    # Adjacent boundary (10-12 and 12-14) -> False
    assert slots_overlap(t10, t12, t12, t14) is False


def test_reservation_status_transitions() -> None:
    assert can_transition_status(ReservationStatus.CONFIRMED, ReservationStatus.CANCELLED) is True
    assert can_transition_status(ReservationStatus.CONFIRMED, ReservationStatus.COMPLETED) is True
    assert can_transition_status(ReservationStatus.CANCELLED, ReservationStatus.CONFIRMED) is False
    assert can_transition_status(ReservationStatus.COMPLETED, ReservationStatus.CANCELLED) is False


def test_invalid_time_range_raises() -> None:
    t12 = datetime(2026, 4, 6, 12, 0, tzinfo=UTC)
    with pytest.raises(ValueError, match="end_time must be after start_time"):
        calculate_price(Decimal("500.00"), t12, t12, is_university_user=False)
