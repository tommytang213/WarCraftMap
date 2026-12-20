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

    def test_margin_reads_exact_next_lawful_lot_after_bonded_prefix(self):
        lines = []
        context = {"port": 2, "open": True}
        s = dict(GetPlayerId=int, I2S=str, WC3PocMarketGoods=6,
                 WC3PocDispatchActive={0: 1}, WC3PocDispatchGood={1: 1}, WC3PocDispatchLots={1: 1},
                 WC3PocCarrier={0: "packet"}, GetOwningPlayer=lambda _: 0,
                 GetUnitTypeId=lambda _: 1, GetWidgetLife=lambda _: 20.0,
                 WC3Poc_FindPort=lambda p,u: context["port"] if u == "packet" else 0,
                 WC3Poc_PoliticalTradeOpen=lambda *_: context["open"], WC3PocMarketDemand={33: 2},
                 WC3PocLotBasis={16: 3, 17: 13}, WC3PocLotOrigin={16: 1, 17: 1},
                 WC3PocCargo={1: 3}, WC3PocLotIllicit={16: False, 17: False, 18: False},
                 WC3Poc_Bid=lambda i,p,k: 11 if (i,p,k)==(0,2,33) else 0,
                 WC3Poc_Say=lambda p,m: lines.append(m))
        run_functions(s, [(ROOT / "merchant.j", "WC3Poc_" + n) for n in ("LotBase","LawfulCargoAt")] +
                      [(ROOT / "market.j", "WC3Poc_MarketMargin")])
        margin = s["WC3Poc_MarketMargin"]
        margin(0,1)
        self.assertIn("bid: 11 | original cost: 13 | net gold: -2", lines[-1])
        s["WC3PocLotIllicit"][17] = True
        margin(0,1)
        self.assertIn("No eligible next sale", lines[-1])
        s["WC3PocLotIllicit"][17] = False
        context["open"] = False
        margin(0,1)
        self.assertIn("No eligible next sale", lines[-1])
        context.update(open=True, port=0)
        margin(0,1)
        self.assertIn("No eligible next sale", lines[-1])
        self.assertEqual(s["WC3PocCargo"], {1:3})
        self.assertEqual(s["WC3PocMarketDemand"], {33:2})
        self.assertEqual(s["WC3PocLotBasis"], {16:3,17:13})
