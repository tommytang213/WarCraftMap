import json
import unittest
from pathlib import Path

from port_catalog import compile_markets

HERE = Path(__file__).resolve().parents[1]


class MarketCatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "scenario/markets.json").read_text())
        self.src = (HERE / "src/market.j").read_bytes()

    def test_ports_have_price_spreads_and_at_least_one_profitable_outlet(self):
        result = compile_markets(self.data, self.src, 11)
        self.assertEqual(result.count(b"set WC3PocOfferPrice["), 66)
        for here in self.data["ports"]:
            other = [p for p in self.data["ports"] if p is not here]
            self.assertTrue(any(p["bid"][g - 1] > here["offer"][g - 1]
                                for p in other for g in here["surplus"]))
            for ask, bid in zip(here["offer"], here["bid"]):
                self.assertGreater(ask - 2, bid + 1)

    def test_same_port_profit_is_rejected(self):
        self.data["ports"][0]["bid"][0] = self.data["ports"][0]["offer"][0] - 3
        with self.assertRaisesRegex(ValueError, "arbitrage"):
            compile_markets(self.data, self.src, 11)


class ScenarioPriceStressTests(unittest.TestCase):
    def test_composed_bulletins_never_create_same_port_arbitrage(self):
        from itertools import product
        here = Path(__file__).resolve().parents[1] / "scenario"
        ports = json.loads((here / "markets.json").read_text())["ports"]
        ordinary = json.loads((here / "gazette.json").read_text())
        dated = json.loads((here / "chronicle.json").read_text())
        for port in ports:
            for good, (ask, bid) in enumerate(zip(port["offer"], port["bid"], strict=True), 1):
                variants = []
                for row in ordinary:
                    if (row["port"], row["good"]) == (port["port"], good):
                        variants.append([(0, 0), (row["askDelta"], row["bidDelta"])])
                for row in dated:
                    if (row["port"], row["good"]) == (port["port"], good):
                        effects = [(0, 0), (row["normalAsk"], row["normalBid"]),
                                   (row["divertedAsk"], row["divertedBid"])]
                        if row["id"] in {"poc_munster_manila", "poc_hirado_reopening", "poc_nagasaki_kaisho", "poc_manila_clove_arbitration", "poc_nagasaki_tally", "poc_ambon_news_haojing"}:
                            effects.append((row["legacy"]["ask"], row["legacy"]["bid"]))
                        variants.append(effects)
                for active in product(*variants):
                    offer = max(1, ask + sum(v[0] for v in active) - 2)
                    demand = max(1, bid + sum(v[1] for v in active) + 1)
                    self.assertGreater(offer, demand, (port["port"], good, active))
