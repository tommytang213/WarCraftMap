from pathlib import Path
import unittest

from jass_subset import run_functions


ROOT = Path(__file__).resolve().parents[1] / "src"


class IntArray(dict):
    def __missing__(self, key):
        return 0


class MarketNotesTests(unittest.TestCase):
    def test_only_own_recorded_ports_and_age_without_touching_prices(self):
        calls = []
        quotes = IntArray({9: 11, 25: 16, 273: 98})
        when = {9: 0, 25: 7, 273: 9}
        s = dict(GetPlayerId=int, I2S=str, IMaxBJ=max, WC3PocMarketGoods=6,
                 WC3PocPortCount=3, WC3PocCouncilRounds=10,
                 WC3PocMerchantScore={0: 6, 1: 5}, WC3PocGoodName={1: "Rice"},
                 WC3PocPortName={1: "Guangzhou", 2: "Quanzhou", 3: "Wenzhou"},
                 WC3PocMerchantLastPrice=quotes, WC3PocMerchantLastRound=when,
                 WC3Poc_Say=lambda p,m: calls.append((p,m)))
        run_functions(s, [(ROOT / "merchant.j", "WC3Poc_QuoteKey"), (ROOT / "market.j", "WC3Poc_MarketNotes")])
        note = s["WC3Poc_MarketNotes"]
        note(0, 1)
        self.assertEqual(calls, [
            (0, "Recorded bids, not live quotes: Rice."),
            (0, "Guangzhou | recorded bid 11 | rounds ago: 10."),
            (0, "Wenzhou | recorded bid 16 | rounds ago: 3."),
        ])
        calls.clear()
        note(1, 1)
        note(0, 7)
        self.assertEqual(calls, [(1, "Price notes need 6 merchant standing.")])
        self.assertEqual(quotes, {9: 11, 25: 16, 273: 98})
        self.assertEqual(when, {9: 0, 25: 7, 273: 9})
