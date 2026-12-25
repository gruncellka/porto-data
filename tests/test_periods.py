"""Coverage for half-open price period checks."""

from datetime import date

from scripts.validators.periods import (
    _format_periods,
    _load,
    _overlap,
    _parse,
    _periods,
    _timezone,
    contains,
    period_on,
    validate_periods,
)


def test_live_catalog_periods_pass() -> None:
    assert validate_periods() == 0


def test_load_rejects_non_object(tmp_path) -> None:
    path = tmp_path / "rows.json"
    path.write_text("[]", encoding="utf-8")
    assert _load(path) == {}


def test_period_helpers_reject_bad_rows() -> None:
    errors: list[str] = []
    _periods(
        [
            "nope",
            {
                "product_id": "p",
                "zone": "domestic",
                "weight_tier": "W0020",
                "price": [
                    "skip",
                    {"amount": 1, "effective_from": "bad", "effective_to": "also"},
                    {"amount": 1, "effective_from": "2027-01-02", "effective_to": "2027-01-01"},
                    {"amount": 1, "effective_from": "2026-01-01", "effective_to": "2027-01-01"},
                    {"amount": 2, "effective_from": "2026-06-01", "effective_to": None},
                ],
            },
        ],
        label="acme product",
        errors=errors,
    )
    assert any("effective_from is not a date" in error for error in errors)
    assert any("effective_to must be after effective_from" in error for error in errors)
    assert any("overlapping price periods" in error for error in errors)


def test_adjacent_periods_do_not_overlap() -> None:
    start = date(2026, 1, 1)
    change = date(2027, 1, 1)
    assert _overlap(start, change, change, None) is False
    assert contains(change, change, None) is True
    assert contains(change, start, change) is False
    assert (
        period_on([{"effective_from": "2026-01-01", "effective_to": "2027-01-01"}], change) is None
    )
    assert period_on(["skip", {"effective_from": "2027-01-01", "effective_to": None}], change) == {
        "effective_from": "2027-01-01",
        "effective_to": None,
    }
    assert _parse(None) is None
    assert _parse("2027-01-01") == change


def test_validate_periods_reports_missing_timezone_and_files(tmp_path, monkeypatch) -> None:
    root = tmp_path / "porto_data"
    root.mkdir()
    (root / "policy").mkdir()
    (root / "policy/jurisdictions.json").write_text("{}", encoding="utf-8")
    (root / "providers.json").write_text(
        '{"providers": {"acme": {"country": "ZZ"}}}',
        encoding="utf-8",
    )
    monkeypatch.setattr("scripts.validators.periods.get_project_root", lambda: root)
    monkeypatch.setattr("scripts.validators.periods.list_provider_ids", lambda: ["acme"])
    assert validate_periods() == 1


def test_format_period_helpers_reject_bad_rows() -> None:
    errors: list[str] = []
    _format_periods(
        [
            "nope",
            {
                "id": "p",
                "format": [
                    "skip",
                    {
                        "zones": ["domestic", 1],
                        "effective_from": "bad",
                        "effective_to": "also",
                    },
                    {
                        "zones": ["domestic"],
                        "effective_from": "2027-01-02",
                        "effective_to": "2027-01-01",
                    },
                    {
                        "zones": ["domestic"],
                        "effective_from": "2026-01-01",
                        "effective_to": "2027-01-01",
                    },
                    {
                        "zones": ["domestic"],
                        "effective_from": "2026-06-01",
                        "effective_to": None,
                    },
                ],
            },
        ],
        label="acme format",
        errors=errors,
        unit={"dimension": "mm"},
    )
    assert any("effective_from is not a date" in error for error in errors)
    assert any("effective_to is not a date" in error for error in errors)
    assert any("effective_to must be after effective_from" in error for error in errors)
    assert any("overlapping format periods" in error for error in errors)


def test_format_rejects_zone_life_gap_and_unit() -> None:
    errors: list[str] = []
    _format_periods(
        [
            {
                "id": "p",
                "zones": ["domestic"],
                "effective_from": "2026-01-01",
                "effective_to": "2028-01-01",
                "format": [
                    {
                        "zones": ["world"],
                        "effective_from": "2025-01-01",
                        "effective_to": "2026-06-01",
                    },
                    {
                        "zones": ["domestic"],
                        "effective_from": "2026-01-01",
                        "effective_to": "2026-06-01",
                    },
                    {
                        "zones": ["domestic"],
                        "effective_from": "2026-07-01",
                        "effective_to": None,
                    },
                ],
            }
        ],
        label="acme format",
        errors=errors,
        unit={},
    )
    assert any("not in product zones" in error for error in errors)
    assert any("outside product life" in error for error in errors)
    assert any("gap between format periods" in error for error in errors)
    assert any("unit.dimension is required" in error for error in errors)


def test_timezone_lookup_shapes() -> None:
    assert _timezone({"countries": {"DE": {"timezone": "Europe/Berlin"}}}, "DE") == "Europe/Berlin"
    assert (
        _timezone({"jurisdictions": {"FR": {"timezone": "Europe/Paris"}}}, "FR") == "Europe/Paris"
    )
    assert (
        _timezone({"jurisdictions": [{"id": "CH", "timezone": "Europe/Zurich"}]}, "CH")
        == "Europe/Zurich"
    )
    assert _timezone({}, "UA") is None
