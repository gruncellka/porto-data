"""Half-open price periods."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from scripts.data_files import get_project_root, list_provider_ids

_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _load(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return {}
    return data


def _parse(value: object) -> date | None:
    if value is None or value == "":
        return None
    text = str(value)
    if not _DATE.match(text):
        return None
    return date.fromisoformat(text)


def contains(on: date, start: object, end: object) -> bool:
    left = _parse(start) or date.min
    right = _parse(end) or date.max
    return left <= on < right


def period_on(periods: list[object], on: date) -> dict | None:
    for period in periods:
        if isinstance(period, dict) and contains(
            on, period.get("effective_from"), period.get("effective_to")
        ):
            return period
    return None


def _periods(rows: list[dict], *, label: str, errors: list[str]) -> None:
    groups: dict[tuple, list[tuple[date | None, date | None]]] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        key = (
            row.get("product_id") or row.get("service_id"),
            row.get("zone"),
            row.get("weight_tier"),
        )
        for item in row.get("price") or []:
            if not isinstance(item, dict):
                continue
            start = _parse(item.get("effective_from"))
            end = _parse(item.get("effective_to"))
            if item.get("effective_from") not in (None, "") and start is None:
                errors.append(f"{label} {key}: effective_from is not a date")
            if item.get("effective_to") not in (None, "") and end is None:
                errors.append(f"{label} {key}: effective_to is not a date")
            if start and end and end <= start:
                errors.append(f"{label} {key}: effective_to must be after effective_from")
            groups.setdefault(key, []).append((start, end))
    for key, spans in groups.items():
        ordered = sorted(spans, key=lambda span: span[0] or date.min)
        for index, (start, end) in enumerate(ordered):
            for other_start, other_end in ordered[index + 1 :]:
                if _overlap(start, end, other_start, other_end):
                    errors.append(f"{label} {key}: overlapping price periods")


def _overlap(
    start: date | None,
    end: date | None,
    other_start: date | None,
    other_end: date | None,
) -> bool:
    left = start or date.min
    right = end or date.max
    other_left = other_start or date.min
    other_right = other_end or date.max
    return left < other_right and other_left < right


def validate_periods() -> int:
    root = get_project_root()
    errors: list[str] = []
    providers = set(list_provider_ids())
    jurisdictions = _load(root / "policy/jurisdictions.json")
    registry = _load(root / "providers.json")["providers"]
    for pid, row in registry.items():
        country = str(row.get("country") or "")
        if not _timezone(jurisdictions, country):
            errors.append(f"{pid}: no IANA timezone for {country}")

    for pid in sorted(providers):
        products = root / f"providers/{pid}/prices/products.json"
        services = root / f"providers/{pid}/prices/services.json"
        if products.is_file():
            _periods(
                _load(products).get("product_prices") or [], label=f"{pid} product", errors=errors
            )
        if services.is_file():
            _periods(
                _load(services).get("service_prices") or [], label=f"{pid} service", errors=errors
            )
    if errors:
        for error in errors:
            print(f"error: {error}")
        return 1
    print("periods ok")
    return 0


def _timezone(doc: dict, country: str) -> str | None:
    countries = doc.get("countries")
    if isinstance(countries, dict):
        row = countries.get(country) or {}
        if isinstance(row, dict) and row.get("timezone"):
            return str(row["timezone"])
    jurisdictions = doc.get("jurisdictions")
    if isinstance(jurisdictions, dict):
        row = jurisdictions.get(country) or {}
        if isinstance(row, dict) and row.get("timezone"):
            return str(row["timezone"])
    if isinstance(jurisdictions, list):
        for row in jurisdictions:
            if isinstance(row, dict) and row.get("id") == country and row.get("timezone"):
                return str(row["timezone"])
    return None
