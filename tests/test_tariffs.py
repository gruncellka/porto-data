"""Dated product, format, and graph checks across a catalog cycle."""

from __future__ import annotations

import json

from tests.catalog import cycle, format_on, graph, product


def test_deutschepost_format_follows_cycle() -> None:
    prior, change = cycle()
    midibrief = product("deutschepost", "midibrief")
    assert midibrief["effective_from"] == change.isoformat()
    opened = format_on("deutschepost", "midibrief", "world", change)
    assert opened is not None
    assert opened["thickness"]["max"] == 20
    assert opened["weight"]["max"] == 500
    assert format_on("deutschepost", "midibrief", "world", prior) is None

    assert product("deutschepost", "grossbrief")["effective_to"] is None
    before = format_on("deutschepost", "grossbrief", "domestic", prior)
    after = format_on("deutschepost", "grossbrief", "domestic", change)
    assert before is not None and after is not None
    assert before["thickness"]["max"] == 20
    assert before["weight"]["max"] == 500
    assert after["thickness"]["max"] == 30
    assert after["weight"]["max"] == 1000
    assert before["effective_to"] == change.isoformat()
    assert after["effective_from"] == change.isoformat()
    international = format_on("deutschepost", "grossbrief", "world", change)
    assert international is not None
    assert international["length"]["max"] == 381
    assert international["width"]["max"] == 305
    assert international["thickness"]["max"] == 30
    assert international["weight"]["max"] == 1000

    assert product("deutschepost", "maxibrief")["effective_to"] is None
    national = format_on("deutschepost", "maxibrief", "domestic", change)
    assert national is not None
    assert national["thickness"]["max"] == 30
    assert national["weight"]["max"] == 2000
    assert format_on("deutschepost", "maxibrief", "world", prior) is not None
    assert format_on("deutschepost", "maxibrief", "world", change) is None
    assert product("deutschepost", "maxibrief_ausland")["effective_to"] == change.isoformat()

    edges = graph("deutschepost")["edges"]["products"]
    assert "effective_from" not in json.dumps(edges)
    assert "effective_to" not in json.dumps(edges)
    assert edges["grossbrief"]["weight_tiers"] == ["W0500", "W1000"]
    assert edges["midibrief"]["weight_tiers"] == ["W0500"]


def test_swisspost_format_follows_cycle() -> None:
    prior, change = cycle()
    before = format_on("swisspost", "a_post_standardbrief", "domestic", prior)
    after = format_on("swisspost", "a_post_standardbrief", "domestic", change)
    assert before is not None and after is not None
    assert before["weight"]["max"] == 100
    assert after["weight"]["max"] == 50
    gross_before = format_on("swisspost", "international_grossbrief", "world", prior)
    gross_after = format_on("swisspost", "international_grossbrief", "world", change)
    assert gross_before is not None and gross_after is not None
    assert gross_before["thickness"]["max"] == 20
    assert gross_before["weight"]["max"] == 500
    assert gross_after["thickness"]["max"] == 30
    assert gross_after["weight"]["max"] == 1000
    assert product("swisspost", "a_post_midibrief")["effective_from"] == change.isoformat()
    assert product("swisspost", "international_maxibrief")["effective_to"] == change.isoformat()
    edges = graph("swisspost")["edges"]["products"]
    assert "effective_from" not in json.dumps(edges)
    assert edges["international_grossbrief"]["weight_tiers"] == [
        "W0020",
        "W0050",
        "W0100",
        "W0250",
        "W0500",
        "W1000",
    ]
