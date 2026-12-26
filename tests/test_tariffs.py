"""Dated product and graph checks across a catalog cycle."""

from __future__ import annotations

import json

from tests.catalog import cycle, graph, product


def test_deutschepost_life_follows_cycle() -> None:
    prior, change = cycle()
    midibrief = product("deutschepost", "midibrief")
    assert midibrief["effective_from"] == change.isoformat()
    assert product("deutschepost", "grossbrief")["effective_to"] is None
    assert product("deutschepost", "maxibrief")["effective_to"] is None
    assert product("deutschepost", "maxibrief_ausland")["effective_to"] == change.isoformat()

    edges = graph("deutschepost")["edges"]["products"]
    assert "effective_from" not in json.dumps(edges)
    assert "effective_to" not in json.dumps(edges)
    assert edges["grossbrief"]["weight_tiers"] == ["W0500", "W1000"]
    assert edges["midibrief"]["weight_tiers"] == ["W0500"]
    assert prior < change


def test_swisspost_life_follows_cycle() -> None:
    prior, change = cycle()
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
    assert prior < change
