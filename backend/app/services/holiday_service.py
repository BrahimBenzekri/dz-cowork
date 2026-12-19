import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

import httpx

from app.core.config import get_settings

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jours_feries_dz.json"


@dataclass(frozen=True)
class HolidayInfo:
    date: date
    name: str
    is_closed: bool
    surcharge_rate: Decimal


class HolidayService:
    """Loads Algerian public holidays from local JSON with optional cached Nager.Date sync."""

    _cache: dict[int, dict[date, HolidayInfo]] = {}

    @classmethod
    def clear_cache(cls) -> None:
        cls._cache.clear()

    @classmethod
    def _load_local_holidays(cls) -> dict[date, HolidayInfo]:
        if not DATA_PATH.exists():
            return {}
        raw_items = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        holidays: dict[date, HolidayInfo] = {}
        for item in raw_items:
            parsed_date = date.fromisoformat(item["date"])
            holidays[parsed_date] = HolidayInfo(
                date=parsed_date,
                name=str(item["name"]).strip(),
                is_closed=bool(item.get("is_closed", True)),
                surcharge_rate=Decimal(str(item.get("surcharge_rate", "0.0"))),
            )
        return holidays

    @classmethod
    def _fetch_nager_holidays(cls, year: int) -> dict[date, HolidayInfo]:
        settings = get_settings()
        url = f"{settings.nager_api_base_url}/PublicHolidays/{year}/DZ"
        try:
            response = httpx.get(url, timeout=settings.nager_api_timeout_seconds)
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, ValueError):
            return {}

        holidays: dict[date, HolidayInfo] = {}
        for item in payload:
            try:
                parsed_date = date.fromisoformat(item["date"])
                name = str(item.get("localName") or item.get("name") or "Jour férié").strip()
                holidays[parsed_date] = HolidayInfo(
                    date=parsed_date,
                    name=name,
                    is_closed=False,
                    surcharge_rate=Decimal("0.20"),
                )
            except (KeyError, ValueError):
                continue
        return holidays

    @classmethod
    def get_holidays_for_year(
        cls, year: int, allow_remote: bool = False
    ) -> dict[date, HolidayInfo]:
        if year in cls._cache:
            return cls._cache[year]

        local_all = cls._load_local_holidays()
        year_holidays = {d: info for d, info in local_all.items() if d.year == year}

        if allow_remote:
            remote_holidays = cls._fetch_nager_holidays(year)
            # Local JSON entries take precedence (they specify exact closure vs surcharge policy)
            for d, info in remote_holidays.items():
                year_holidays.setdefault(d, info)

        cls._cache[year] = year_holidays
        return year_holidays

    @classmethod
    def get_holiday(cls, target_date: date, allow_remote: bool = False) -> HolidayInfo | None:
        return cls.get_holidays_for_year(target_date.year, allow_remote=allow_remote).get(
            target_date
        )
