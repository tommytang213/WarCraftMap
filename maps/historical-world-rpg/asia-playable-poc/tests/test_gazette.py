import copy
import json
import unittest
from pathlib import Path

from port_catalog import compile_gazette


HERE = Path(__file__).resolve().parents[1]


class GazetteCatalogTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((HERE / "scenario/gazette.json").read_text())
        self.markets = json.loads((HERE / "scenario/markets.json").read_text())
        self.src = (HERE / "src/gazette.j").read_bytes()

    def test_event_markets_and_best_standing_spreads(self):
        built = compile_gazette(self.rows, self.src, 11, 6)
        self.assertEqual(built.count(b"    set WC3PocGazettePort["), 8)
        for event in self.rows:
            quote = self.markets["ports"][event["port"] - 1]
            k = event["good"] - 1
            ask = quote["offer"][k] + event["askDelta"] - 2
            bid = quote["bid"][k] + event["bidDelta"] + 1
            self.assertGreaterEqual(ask, bid, event["title"])

    def test_invalid_conditions_and_duplicate_market_rejected(self):
        for patch in ({"perWar": True}, {"perWar": "true"}, {"condition": "always"}, {"duration": 0}, {"port": 12}, {"good": 7}):
            with self.subTest(patch=patch):
                rows = copy.deepcopy(self.rows)
                rows[0].update(patch)
                with self.assertRaises(ValueError):
                    compile_gazette(rows, self.src, 11, 6)
        with self.assertRaises(ValueError):
            compile_gazette([*self.rows, self.rows[0]], self.src, 11, 6)
