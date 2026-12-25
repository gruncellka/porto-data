#!/usr/bin/env python3
"""Graph validator: services helpers and unit-validation early exits."""

from __future__ import annotations

from scripts.validators.base import ValidationResults
from scripts.validators.graph.services import (
    get_service_by_ref,
    run_validate_graph_services,
    run_validate_service_price_zones,
    run_validate_service_prices,
    service_refs_set,
)
from scripts.validators.graph.units import (
    run_validate_currency_units,
    run_validate_dimension_units,
    run_validate_price_units,
    run_validate_row_ccy,
    run_validate_weight_units,
)


def _empty_results() -> ValidationResults:
    return {"errors": [], "warnings": [], "fixes_needed": [], "correct": []}


class TestServicesHelpersCoverage:
    def test_get_service_by_ref_skips_non_dict_rows(self) -> None:
        services = {"services": ["bad", {"id": "ok"}]}
        assert get_service_by_ref(services, "ok") == {"id": "ok"}
        assert get_service_by_ref(services, "missing") is None

    def test_service_refs_set_empty_services(self) -> None:
        assert service_refs_set(None) == set()
        assert service_refs_set({}) == set()

    def test_get_service_by_ref_empty(self) -> None:
        assert get_service_by_ref({"services": [{"id": "x"}]}, "") is None

    def test_services_invalid_and_missing_price_warn(self) -> None:
        r = _empty_results()
        graph = {"services": ["ghost", "real"]}
        services = {"services": [{"id": "real", "kind": "r1"}]}
        prices = [{"service_id": "other"}]
        run_validate_graph_services(r, graph=graph, services=services, service_prices=prices)
        assert any("ghost" in e for e in r["errors"])
        assert any("real" in w and "no row" in w for w in r["warnings"])

    def test_zoned_service_prices_cover_supported_zones(self) -> None:
        r = _empty_results()
        graph = {"services": ["einschreiben"]}
        services = {
            "services": [
                {
                    "id": "einschreiben",
                    "supported_zones": ["domestic", "world"],
                }
            ]
        }
        prices = [
            {"service_id": "einschreiben", "zone": "domestic", "price": [{"amount": 265}]},
            {"service_id": "einschreiben", "price": [{"amount": 265}]},
        ]
        run_validate_graph_services(
            r,
            graph=graph,
            services=services,
            service_prices=prices,
            zone_ids={"domestic", "world"},
        )
        assert any("mixes unzoned and zoned" in e for e in r["errors"])

    def test_zoned_service_prices_missing_supported_zone(self) -> None:
        r = _empty_results()
        graph = {"services": ["einschreiben"]}
        services = {
            "services": [
                {
                    "id": "einschreiben",
                    "supported_zones": ["domestic", "world"],
                }
            ]
        }
        prices = [
            {"service_id": "einschreiben", "zone": "domestic", "price": [{"amount": 265}]},
        ]
        run_validate_graph_services(
            r,
            graph=graph,
            services=services,
            service_prices=prices,
            zone_ids={"domestic", "world"},
        )
        assert any("missing service_prices" in e and "world" in e for e in r["errors"])

    def test_service_price_zones_skips_non_dict_and_empty_id(self) -> None:
        r = _empty_results()
        run_validate_service_price_zones(
            r,
            services={"services": [{"id": "s1", "supported_zones": ["domestic"]}]},
            service_prices=["skip", {}, {"service_id": "s1"}],
            zone_ids={"domestic"},
        )
        assert r["errors"] == []

    def test_service_price_zones_duplicate_key(self) -> None:
        r = _empty_results()
        run_validate_service_price_zones(
            r,
            services={"services": [{"id": "s1", "supported_zones": ["domestic"]}]},
            service_prices=[
                {"service_id": "s1", "zone": "domestic"},
                {"service_id": "s1", "zone": "domestic"},
            ],
            zone_ids={"domestic"},
        )
        assert any("Duplicate service_prices key" in e for e in r["errors"])

    def test_service_price_zones_unknown_zone_id(self) -> None:
        r = _empty_results()
        run_validate_service_price_zones(
            r,
            services={"services": [{"id": "s1", "supported_zones": ["ghost"]}]},
            service_prices=[{"service_id": "s1", "zone": "ghost"}],
            zone_ids={"domestic"},
        )
        assert any("not in" in e and "ghost" in e for e in r["errors"])

    def test_service_price_zones_two_unzoned_rows(self) -> None:
        r = _empty_results()
        run_validate_service_price_zones(
            r,
            services={"services": [{"id": "s1"}]},
            service_prices=[
                {"service_id": "s1", "price": [{"amount": 1}]},
                {"service_id": "s1", "price": [{"amount": 2}]},
            ],
            zone_ids={"domestic"},
        )
        assert any("more than one unzoned" in e for e in r["errors"])

    def test_service_price_zones_extra_zone_not_supported(self) -> None:
        r = _empty_results()
        run_validate_service_price_zones(
            r,
            services={"services": [{"id": "s1", "supported_zones": ["domestic"]}]},
            service_prices=[
                {"service_id": "s1", "zone": "domestic"},
                {"service_id": "s1", "zone": "world"},
            ],
            zone_ids={"domestic", "world"},
        )
        assert any("not in services[].supported_zones" in e for e in r["errors"])

    def test_service_price_consistency_branches(self) -> None:
        r = _empty_results()
        run_validate_service_prices(
            r,
            services={
                "services": [
                    {"id": "s1", "effective_to": "2020-01-01"},
                    {"id": "s2"},
                ]
            },
            service_prices=[
                {},
                {
                    "service_id": "gone",
                    "price": [{"effective_to": "2021-01-01"}],
                },
                {
                    "service_id": "s2",
                    "price": [{"effective_to": "2021-01-01"}],
                },
                {
                    "service_id": "s1",
                    "price": [{"effective_to": "2022-01-01"}],
                },
                {
                    "service_id": "s1",
                    "price": [{"effective_to": "2020-01-01"}],
                },
            ],
        )
        assert any("not found" in e for e in r["errors"])
        assert not any("does not have effective_to" in e for e in r["errors"])
        assert not any("Dates must match" in e for e in r["errors"])


class TestUnitsEarlyReturns:
    def test_weight_units_skips_without_all_inputs(self) -> None:
        r = _empty_results()
        run_validate_weight_units(r, graph=None, products={}, weight_tiers={})

    def test_dimension_units_skips_without_envelopes(self) -> None:
        r = _empty_results()
        run_validate_dimension_units(
            r, graph={"unit": {"dimension": "mm"}}, envelopes=None, envelope_layouts=None
        )

    def test_price_units_skips_without_product_prices_doc(self) -> None:
        r = _empty_results()
        run_validate_price_units(
            r, graph={"unit": {"price": "cents"}}, product_prices_doc=None, service_prices_doc=None
        )

    def test_currency_units_skips_without_product_prices_doc(self) -> None:
        r = _empty_results()
        run_validate_currency_units(
            r, graph={"unit": {"currency": "EUR"}}, product_prices_doc=None, service_prices_doc=None
        )

    def test_currency_mismatch_with_market(self) -> None:
        r = _empty_results()
        run_validate_currency_units(
            r,
            graph={"unit": {"currency": "USD"}},
            product_prices_doc={"unit": {"currency": "USD"}},
            service_prices_doc=None,
            market={"currency": "EUR"},
        )
        assert any("policy/markets.json" in e for e in r["errors"])

    def test_row_currency_market_rules(self) -> None:
        r = _empty_results()
        market = {"currency": "UAH", "international_currency": ["USD"]}
        run_validate_row_ccy(
            r,
            graph={"unit": {"currency": "UAH"}},
            product_prices_doc={
                "unit": {"currency": "UAH"},
                "product_prices": [
                    {"product_id": "p1", "zone": "world", "weight_tier": "W0020"},
                    {
                        "product_id": "p2",
                        "zone": "world",
                        "weight_tier": "W0020",
                        "currency": "USD",
                    },
                    {"product_id": "p3", "zone": "domestic", "currency": "UAH"},
                    {"product_id": "p4", "zone": "world", "currency": "EUR"},
                ],
            },
            service_prices_doc=None,
            market=market,
        )
        assert any("must set currency in ['USD']" in e for e in r["errors"])
        assert any("omit the override" in e for e in r["errors"])
        assert any("must be in market international_currency" in e for e in r["errors"])

    def test_row_currency_service_prices_and_non_dict_rows(self) -> None:
        r = _empty_results()
        run_validate_row_ccy(
            r,
            graph={"unit": {"currency": "EUR"}},
            product_prices_doc=None,
            service_prices_doc={
                "unit": {"currency": "EUR"},
                "service_prices": [
                    "bad",
                    {"service_id": "s1", "currency": "EUR"},
                    {"service_id": "s2", "currency": "USD"},
                ],
            },
            market={"currency": "EUR", "international_currency": ["USD"]},
        )
        assert any("omit the override" in e for e in r["errors"])

    def test_row_currency_mixed_file_warning(self) -> None:
        r = _empty_results()
        run_validate_row_ccy(
            r,
            graph={"unit": {"currency": "UAH"}},
            product_prices_doc={
                "unit": {"currency": "CHF"},
                "product_prices": [
                    {"product_id": "p1", "zone": "world", "currency": "UAH"},
                ],
            },
            service_prices_doc=None,
            market={"currency": "UAH"},
        )
        assert any("intentional mixed-currency" in w for w in r["warnings"])

    def test_row_currency_skips_without_graph(self) -> None:
        r = _empty_results()
        run_validate_row_ccy(
            r,
            graph=None,
            product_prices_doc={"unit": {"currency": "EUR"}, "product_prices": []},
            service_prices_doc=None,
        )
        assert r["errors"] == []
