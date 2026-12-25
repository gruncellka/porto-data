"""Catalog lookups for dated price and format checks."""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.data_files import get_project_root, list_provider_ids
from scripts.validators.periods import _parse, period_on

ROOT = get_project_root()


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def product_prices(provider: str) -> list[dict]:
    return load(ROOT / f"providers/{provider}/prices/products.json")["product_prices"]


def service_prices(provider: str) -> list[dict]:
    return load(ROOT / f"providers/{provider}/prices/services.json")["service_prices"]


def product(provider: str, product_id: str) -> dict:
    rows = load(ROOT / f"providers/{provider}/products.json")["products"]
    return next(row for row in rows if row["id"] == product_id)


def graph(provider: str) -> dict:
    return load(ROOT / f"providers/{provider}/graph.json")


def timezone(provider: str) -> str:
    country = load(ROOT / "providers.json")["providers"][provider]["country"]
    return str(load(ROOT / "policy/jurisdictions.json")["jurisdictions"][country]["timezone"])


def on_instant(instant: datetime, provider: str) -> date:
    return instant.astimezone(ZoneInfo(timezone(provider))).date()


def midnight(day: date, provider: str) -> datetime:
    zone = ZoneInfo(timezone(provider))
    return datetime(day.year, day.month, day.day, tzinfo=zone)


def price_on(provider: str, product_id: str, zone: str, tier: str, on: date) -> int | None:
    for row in product_prices(provider):
        if row["product_id"] != product_id or row["zone"] != zone or row["weight_tier"] != tier:
            continue
        period = period_on(row.get("price") or [], on)
        if period is not None:
            return int(period["amount"])
    return None


def service_on(provider: str, service_id: str, on: date, zone: str | None = None) -> int | None:
    for row in service_prices(provider):
        if row["service_id"] != service_id:
            continue
        if zone is None:
            if "zone" in row:
                continue
        elif row.get("zone") != zone:
            continue
        period = period_on(row.get("price") or [], on)
        if period is not None:
            return int(period["amount"])
    return None


def format_on(provider: str, product_id: str, zone: str, on: date) -> dict | None:
    row = product(provider, product_id)
    periods = [
        period
        for period in row.get("format") or []
        if isinstance(period, dict) and zone in (period.get("zones") or [])
    ]
    return period_on(periods, on)


def close_dates() -> tuple[date, ...]:
    found: set[date] = set()
    for provider in list_provider_ids():
        for row in product_prices(provider) + service_prices(provider):
            for period in row.get("price") or []:
                end = _parse(period.get("effective_to"))
                if end is not None:
                    found.add(end)
        for row in load(ROOT / f"providers/{provider}/products.json")["products"]:
            end = _parse(row.get("effective_to"))
            if end is not None:
                found.add(end)
            for period in row.get("format") or []:
                if isinstance(period, dict):
                    end = _parse(period.get("effective_to"))
                    if end is not None:
                        found.add(end)
    return tuple(sorted(found))


def cycle() -> tuple[date, date]:
    dates = close_dates()
    if len(dates) != 1:
        raise AssertionError(f"expected one catalog close date, got {dates}")
    change = dates[0]
    return change - timedelta(days=1), change
