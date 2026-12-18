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
