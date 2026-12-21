import json
from pathlib import Path
import unittest

from port_catalog import compile_dispatches

HERE = Path(__file__).resolve().parents[1]


class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "scenario/dispatches.json").read_text())
        self.markets = json.loads((HERE / "scenario/markets.json").read_text())
        self.src = (HERE / "src/dispatch.j").read_bytes()

    def test_11_paired_offers_with_unique_terms_compiled(self):
        built = compile_dispatches(self.data, self.src, self.markets)
        self.assertIn(b"set WC3PocDispatchCount = 28", built)
        self.assertEqual(built.count(b"set WC3PocDispatchPay["), 28)
        self.assertIn(b"set WC3PocDispatchStudy[23] = 4", built)
        self.assertIn(b"set WC3PocDispatchStudy[24] = 5", built)
        self.assertIn(b"set WC3PocDispatchStudy[25] = 9", built)
        self.assertIn(b"set WC3PocDispatchStudy[26] = 10", built)
        self.assertEqual(built.count(b"set WC3PocDispatchOpening["), 2)
        self.assertIn(b"set WC3PocDispatchOpening[28] = true", built)
        self.assertEqual({row["origin"] for row in self.data["dispatches"]}, set(range(1, 12)))

    def test_reject_local_route_and_stock_unavailable(self):
        self.data["dispatches"][0]["destination"] = 1
        with self.assertRaises(ValueError):
            compile_dispatches(self.data, self.src, self.markets)
        self.data["dispatches"][0].update(destination=6, good=2)
        with self.assertRaises(ValueError):
            compile_dispatches(self.data, self.src, self.markets)


    def test_opening_freight_cannot_charge_large_orders_or_move_to_non_opening_port(self):
        bad = self.data["opening"][0]
        for edits in ({"lots":2},{"gold":150},{"origin":2},{"destination":8}):
            with self.subTest(edits=edits):
                before=bad.copy()
                bad.update(edits)
                with self.assertRaises(ValueError):
                    compile_dispatches(self.data,self.src,self.markets)
                bad.clear()
                bad.update(before)
