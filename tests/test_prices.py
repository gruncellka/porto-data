"""Catalog price checks against the verified grids on each side of the cycle."""

from __future__ import annotations

from tests.catalog import cycle, price_on, product_prices, service_on, service_prices

ProductKey = tuple[str, str, str]
ServiceKey = tuple[str, str | None]
AmountPair = tuple[int | None, int | None]

INTL_DP = ("zone_1_eu", "zone_2_europe", "world")
INTL_FR = ("zone_1_eu", "zone_2_europe", "world")

EXPECTED_PRODUCTS: dict[str, dict[ProductKey, AmountPair]] = {
    "deutschepost": {
        ("standardbrief", "domestic", "W0020"): (95, 115),
        ("kompaktbrief", "domestic", "W0050"): (110, 125),
        ("grossbrief", "domestic", "W0500"): (180, 235),
        ("grossbrief", "domestic", "W1000"): (None, 235),
        ("maxibrief", "domestic", "W1000"): (290, 500),
        ("maxibrief", "domestic", "W2000"): (None, 500),
        **{("standardbrief", zone, "W0020"): (125, 145) for zone in INTL_DP},
        **{("kompaktbrief", zone, "W0050"): (180, 210) for zone in INTL_DP},
        **{("midibrief", zone, "W0500"): (None, 380) for zone in INTL_DP},
        **{("grossbrief", zone, "W0500"): (330, 680) for zone in INTL_DP},
        **{("grossbrief", zone, "W1000"): (None, 680) for zone in INTL_DP},
        **{("maxibrief", zone, "W1000"): (650, None) for zone in INTL_DP},
        **{("maxibrief_ausland", zone, "W2000"): (1700, None) for zone in INTL_DP},
    },
    "swisspost": {
        ("a_post_standardbrief", "domestic", "W0020"): (120, 140),
        ("a_post_standardbrief", "domestic", "W0050"): (120, 140),
        ("a_post_standardbrief", "domestic", "W0100"): (120, None),
        ("b_post_standardbrief", "domestic", "W0020"): (100, 110),
        ("b_post_standardbrief", "domestic", "W0050"): (100, 110),
        ("b_post_standardbrief", "domestic", "W0100"): (100, None),
        ("a_post_midibrief", "domestic", "W0100"): (None, 170),
        ("a_post_midibrief", "domestic", "W0250"): (None, 170),
        ("a_post_midibrief", "domestic", "W0500"): (None, 170),
        ("b_post_midibrief", "domestic", "W0100"): (None, 135),
        ("b_post_midibrief", "domestic", "W0250"): (None, 135),
        ("b_post_midibrief", "domestic", "W0500"): (None, 135),
        ("a_post_grossbrief", "domestic", "W0250"): (250, 275),
        ("a_post_grossbrief", "domestic", "W0500"): (250, 275),
        ("a_post_grossbrief", "domestic", "W1000"): (250, 275),
        ("b_post_grossbrief", "domestic", "W0250"): (200, 225),
        ("b_post_grossbrief", "domestic", "W0500"): (200, 225),
        ("b_post_grossbrief", "domestic", "W1000"): (200, 225),
        ("international_standardbrief", "zone_1_eu", "W0020"): (190, 200),
        ("international_standardbrief", "zone_1_eu", "W0050"): (310, 320),
        ("international_standardbrief", "zone_1_eu", "W0100"): (430, 450),
        ("international_standardbrief", "world", "W0020"): (250, 260),
        ("international_standardbrief", "world", "W0050"): (420, 430),
        ("international_standardbrief", "world", "W0100"): (550, 570),
        ("international_grossbrief", "zone_1_eu", "W0020"): (430, 450),
        ("international_grossbrief", "zone_1_eu", "W0050"): (430, 450),
        ("international_grossbrief", "zone_1_eu", "W0100"): (430, 450),
        ("international_grossbrief", "zone_1_eu", "W0250"): (750, 800),
        ("international_grossbrief", "zone_1_eu", "W0500"): (1200, 1250),
        ("international_grossbrief", "zone_1_eu", "W1000"): (None, 1900),
        ("international_grossbrief", "world", "W0020"): (600, 620),
        ("international_grossbrief", "world", "W0050"): (600, 620),
        ("international_grossbrief", "world", "W0100"): (600, 620),
        ("international_grossbrief", "world", "W0250"): (950, 1000),
        ("international_grossbrief", "world", "W0500"): (1600, 1650),
        ("international_grossbrief", "world", "W1000"): (None, 2800),
        ("international_maxibrief", "zone_1_eu", "W0500"): (1300, None),
        ("international_maxibrief", "zone_1_eu", "W1000"): (1900, None),
        ("international_maxibrief", "zone_1_eu", "W2000"): (2600, None),
        ("international_maxibrief", "world", "W0500"): (1700, None),
        ("international_maxibrief", "world", "W1000"): (2800, None),
        ("international_maxibrief", "world", "W2000"): (3500, None),
    },
    "ukrposhta": {
        ("lyst_standartnyi", "domestic", "W0050"): (2400, 2400),
        ("lyst_standartnyi", "domestic", "W0250"): (7200, 7200),
        ("lyst_standartnyi", "domestic", "W1000"): (7200, 7200),
        ("lyst_standartnyi", "domestic", "W2000"): (7200, 7200),
        ("dokument", "domestic", "W0050"): (5500, 5500),
        ("dokument", "domestic", "W0250"): (5500, 5500),
        ("dokument", "domestic", "W1000"): (5500, 5500),
        ("lyst_standartnyi", "world", "W0050"): (250, 250),
        ("lyst_standartnyi", "world", "W0250"): (400, 400),
        ("lyst_standartnyi", "world", "W1000"): (1450, 1450),
        ("lyst_standartnyi", "world", "W2000"): (2850, 2850),
    },
}

_LP_VERTE = {
    "W0020": (152, 167),
    "W0100": (310, 334),
    "W0250": (524, 576),
    "W0500": (741, 798),
    "W1000": (929, 1013),
    "W2000": (1114, 1226),
}
_LP_SUIVIE_D = {
    "W0020": (202, 217),
    "W0100": (360, 384),
    "W0250": (574, 626),
    "W0500": (791, 848),
    "W1000": (979, 1063),
    "W2000": (1164, 1276),
}
_LP_SUIVIE_I = {
    "W0020": (505, 525),
    "W0100": (765, 805),
    "W0250": (1445, 1535),
    "W0500": (1940, 2080),
    "W1000": (3450, 3450),
    "W2000": (3450, 4680),
}
_LP_PLUS = {
    "W0020": (347, 367),
    "W0100": (457, 506),
    "W0250": (578, 659),
    "W0500": (810, 879),
    "W1000": (1035, 1059),
    "W2000": (1201, 1259),
}
_LP_R1 = {
    "W0020": (611, 647),
    "W0050": (698, 738),
    "W0100": (788, 834),
    "W0250": (963, 1019),
    "W0500": (1132, 1197),
    "W1000": (1302, 1377),
    "W2000": (1542, 1631),
}
_LP_R2 = {
    "W0020": (729, 772),
    "W0050": (807, 854),
    "W0100": (897, 942),
    "W0250": (1073, 1135),
    "W0500": (1235, 1307),
    "W1000": (1411, 1492),
    "W2000": (1648, 1744),
}
_LP_R3 = {
    "W0020": (897, 949),
    "W0050": (967, 1023),
    "W0100": (1054, 1115),
    "W0250": (1242, 1314),
    "W0500": (1390, 1471),
    "W1000": (1565, 1656),
    "W2000": (1818, 1924),
}
_LP_RI = {
    "W0020": (720, 750),
    "W0050": (980, 1030),
    "W0100": (980, 1030),
    "W0250": (1660, 1760),
    "W0500": (2155, 2305),
    "W1000": (3665, 3675),
    "W2000": (3665, 4905),
}

EXPECTED_PRODUCTS["laposte"] = {
    **{("lettre_verte", "domestic", tier): pair for tier, pair in _LP_VERTE.items()},
    **{("lettre_verte_suivie", "domestic", tier): pair for tier, pair in _LP_SUIVIE_D.items()},
    **{
        ("lettre_verte_suivie", zone, tier): pair
        for zone in INTL_FR
        for tier, pair in _LP_SUIVIE_I.items()
    },
    **{("lettre_services_plus", "domestic", tier): pair for tier, pair in _LP_PLUS.items()},
    **{("lettre_recommandee_r_un", "domestic", tier): pair for tier, pair in _LP_R1.items()},
    **{("lettre_recommandee_r_deux", "domestic", tier): pair for tier, pair in _LP_R2.items()},
    **{("lettre_recommandee_r_trois", "domestic", tier): pair for tier, pair in _LP_R3.items()},
    **{
        ("lettre_recommandee_internationale_r_un", zone, tier): pair
        for zone in INTL_FR
        for tier, pair in _LP_RI.items()
    },
}

EXPECTED_SERVICES: dict[str, dict[ServiceKey, AmountPair]] = {
    "deutschepost": {
        ("einschreiben", "domestic"): (265, 265),
        ("einschreiben", "zone_1_eu"): (370, 395),
        ("einschreiben", "zone_2_europe"): (370, 395),
        ("einschreiben", "world"): (370, 395),
        ("einschreiben_einwurf", None): (235, 235),
        ("einschreiben_rueckschein", None): (485, 485),
        ("zusatzversicherung", None): (250, 250),
    },
    "swisspost": {
        ("a_mail_plus", None): (390, 410),
        ("zuschlag_dicke", None): (200, None),
    },
    "laposte": {
        ("option_suivi", None): (50, 50),
        ("avis_de_reception_national", None): (145, 150),
        ("avis_de_reception_international", None): (150, 150),
    },
    "ukrposhta": {
        ("paperove_povidomlennia_vruchennia", None): (4800, 4800),
        ("elektronne_povidomlennia_vruchennia", None): (2400, 2400),
        ("mizhnarodne_zareiestrovane", None): (350, 350),
    },
}


def test_every_product_price_row_matches_official_grid() -> None:
    prior, change = cycle()
    for provider, expected in EXPECTED_PRODUCTS.items():
        rows = product_prices(provider)
        catalog = {(row["product_id"], row["zone"], row["weight_tier"]) for row in rows}
        assert catalog == set(expected), provider
        for (product_id, zone, tier), (before, after) in expected.items():
            assert price_on(provider, product_id, zone, tier, prior) == before
            assert price_on(provider, product_id, zone, tier, change) == after


def test_every_service_price_row_matches_official_grid() -> None:
    prior, change = cycle()
    for provider, expected in EXPECTED_SERVICES.items():
        rows = service_prices(provider)
        catalog = {(row["service_id"], row.get("zone")) for row in rows}
        assert catalog == set(expected), provider
        for (service_id, zone), (before, after) in expected.items():
            assert service_on(provider, service_id, prior, zone) == before
            assert service_on(provider, service_id, change, zone) == after


def test_price_on_close_date_selects_successor() -> None:
    prior, change = cycle()
    assert price_on("deutschepost", "standardbrief", "domestic", "W0020", change) == 115
    assert price_on("swisspost", "a_post_standardbrief", "domestic", "W0100", change) is None
    assert price_on("swisspost", "international_grossbrief", "zone_1_eu", "W0100", prior) == 430
    assert price_on("swisspost", "international_grossbrief", "world", "W0020", change) == 620
