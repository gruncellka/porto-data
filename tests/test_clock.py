"""Provider-zone clock checks across a catalog cycle."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from tests.catalog import (
    ROOT,
    cycle,
    format_on,
    graph,
    load,
    midnight,
    on_instant,
    price_on,
    product,
    service_on,
)


def test_provider_midnight_selects_successor_price() -> None:
    prior, change = cycle()
    rows = (
        ("deutschepost", "standardbrief", "domestic", "W0020", 95, 115),
        ("deutschepost", "grossbrief", "domestic", "W0500", 180, 235),
        ("laposte", "lettre_verte", "domestic", "W0020", 152, 167),
        ("swisspost", "a_post_standardbrief", "domestic", "W0020", 120, 140),
        ("ukrposhta", "lyst_standartnyi", "domestic", "W0050", 2400, 2400),
    )
    for provider, product_id, zone, tier, before, after in rows:
        last = midnight(change, provider) - timedelta(microseconds=1)
        first = midnight(change, provider)
        assert on_instant(last, provider) == prior
        assert on_instant(first, provider) == change
        assert price_on(provider, product_id, zone, tier, on_instant(last, provider)) == before
        assert price_on(provider, product_id, zone, tier, on_instant(first, provider)) == after


def test_one_utc_instant_is_two_provider_dates() -> None:
    prior, change = cycle()
    instant = datetime(prior.year, prior.month, prior.day, 22, 30, tzinfo=UTC)
    assert on_instant(instant, "deutschepost") == prior
    assert on_instant(instant, "laposte") == prior
    assert on_instant(instant, "swisspost") == prior
    assert on_instant(instant, "ukrposhta") == change
    assert price_on("deutschepost", "standardbrief", "domestic", "W0020", prior) == 95
    assert price_on("ukrposhta", "lyst_standartnyi", "domestic", "W0050", change) == 2400


def test_format_follows_provider_midnight() -> None:
    prior, change = cycle()
    last = midnight(change, "deutschepost") - timedelta(microseconds=1)
    first = midnight(change, "deutschepost")
    before = format_on("deutschepost", "grossbrief", "domestic", on_instant(last, "deutschepost"))
    after = format_on("deutschepost", "grossbrief", "domestic", on_instant(first, "deutschepost"))
    assert before is not None and after is not None
    assert before["thickness"]["max"] == 20
    assert before["weight"]["max"] == 500
    assert after["thickness"]["max"] == 30
    assert after["weight"]["max"] == 1000
    swiss_last = midnight(change, "swisspost") - timedelta(microseconds=1)
    swiss_first = midnight(change, "swisspost")
    swiss_before = format_on(
        "swisspost", "a_post_standardbrief", "domestic", on_instant(swiss_last, "swisspost")
    )
    swiss_after = format_on(
        "swisspost", "a_post_standardbrief", "domestic", on_instant(swiss_first, "swisspost")
    )
    assert swiss_before is not None and swiss_after is not None
    assert swiss_before["weight"]["max"] == 100
    assert swiss_after["weight"]["max"] == 50
    assert format_on("deutschepost", "midibrief", "world", prior) is None
    opened = format_on("deutschepost", "midibrief", "world", change)
    assert opened is not None
    assert opened["weight"]["max"] == 500


def test_product_life_follows_provider_midnight() -> None:
    prior, change = cycle()
    last = midnight(change, "deutschepost") - timedelta(microseconds=1)
    first = midnight(change, "deutschepost")
    midi = product("deutschepost", "midibrief")
    ended = product("deutschepost", "maxibrief_ausland")
    stayed = product("deutschepost", "grossbrief")
    assert midi["effective_from"] == change.isoformat()
    assert ended["effective_to"] == change.isoformat()
    assert stayed["effective_to"] is None
    assert on_instant(last, "deutschepost") == prior
    assert on_instant(first, "deutschepost") == change
    assert price_on("deutschepost", "midibrief", "zone_1_eu", "W0500", prior) is None
    assert price_on("deutschepost", "midibrief", "zone_1_eu", "W0500", change) == 380
    assert price_on("deutschepost", "maxibrief_ausland", "zone_1_eu", "W2000", prior) == 1700
    assert price_on("deutschepost", "maxibrief_ausland", "zone_1_eu", "W2000", change) is None
    assert price_on("deutschepost", "grossbrief", "domestic", "W0500", prior) == 180
    assert price_on("deutschepost", "grossbrief", "domestic", "W0500", change) == 235


def test_service_price_follows_provider_midnight() -> None:
    prior, change = cycle()
    last = midnight(change, "swisspost") - timedelta(microseconds=1)
    first = midnight(change, "swisspost")
    assert service_on("swisspost", "zuschlag_dicke", on_instant(last, "swisspost")) == 200
    assert service_on("swisspost", "zuschlag_dicke", on_instant(first, "swisspost")) is None
    assert service_on("deutschepost", "einschreiben", prior, "zone_1_eu") == 370
    assert service_on("deutschepost", "einschreiben", change, "zone_1_eu") == 395


def test_grossbrief_keeps_b4_and_midibrief_wire_follows_the_clock() -> None:
    prior, change = cycle()
    gross = product("deutschepost", "grossbrief")
    midi = product("deutschepost", "midibrief")
    assert gross["envelope_ids"] == ["C5", "C4", "B4"]
    assert midi["envelope_ids"] == ["C5", "C4", "B4"]
    wire = graph("deutschepost")["edges"]["wire"]["internetmarke"]
    assert _wire_on(wire["grossbrief"]["world"]["base"], prior) == 10051
    assert _wire_on(wire["grossbrief"]["world"]["base"], change) == 10071
    assert _wire_on(wire["midibrief"]["world"]["base"], prior) is None
    assert _wire_on(wire["midibrief"]["world"]["base"], change) == 10051
    swiss = next(
        row
        for row in load(ROOT / "providers/swisspost/services.json")["services"]
        if row["id"] == "zuschlag_dicke"
    )
    assert swiss["effective_to"] == change.isoformat()


def _wire_on(raw: object, on: object) -> int | None:
    from datetime import date

    from scripts.validators.periods import contains

    if isinstance(raw, int):
        return raw
    if not isinstance(raw, list) or not isinstance(on, date):
        return None
    for period in raw:
        if isinstance(period, dict) and contains(
            on, period.get("effective_from"), period.get("effective_to")
        ):
            return int(period["code"])
    return None
