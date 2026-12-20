from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src"


class OccupationPolicyTests(unittest.TestCase):
    def setUp(self):
        fields = {
            "OccupationOwner": {3: 1},
            "OccupationChoice": {},
            "PoliticalOwner": {3: 1},
            "Allegiance": {0: 1, 1: 2},
            "Steward": {3: 1},
            "PoliticalPressure": {},
            "PortRepairUntil": {3: 14},
            "CivicLevel": {3: 2},
            "MarketOffer": {49: 3},
            "OfferCap": {49: 5},
            "LocalReserve": {},
            "ReserveLastWave": {},
            "PoliticalDefense": {3: 3},
            "GranaryReady": {},
            "CivicSavings": {3: 200},
        }
        self.s = {"WC3Poc" + name: defaultdict(int, values) for name, values in fields.items()}
        self.cash, self.rice, self.open, self.store = 100, 2, True, True
        self.receipts = []
        self.s.update(
            GetPlayerId=int, WC3PocPortCount=3, WC3PocCouncilRounds=10,
            WC3Poc_WarehouseRow=lambda i, port: i*32+port,
            WC3Poc_WarehouseAccess=lambda *args: self.store,
            WC3Poc_WarehouseKindCount=lambda row, kind: self.rice,
            WC3Poc_WarehouseSpend=self.spend, WC3Poc_StoryCost=self.pay,
            WC3Poc_PoliticalTradeOpen=lambda *args: self.open,
            WC3Poc_Say=lambda *args: None, IMaxBJ=max, IMinBJ=min,
        )
        run_functions(self.s, [(SRC/"garrison.j", "WC3Poc_ReserveCap"),
                               (SRC/"civic.j", "WC3Poc_OccupationPolicy")])
        self.order = self.s["WC3Poc_OccupationPolicy"]

    def pay(self, p, gold, lumber):
        if self.cash < gold:
            return False
        self.cash -= gold
        self.receipts.append((p, gold, lumber))
        return True

    def spend(self, row, kind, lots):
        assert (row, kind, lots) == (3, 1, 1)
        self.rice -= lots

    def test_relief_moves_exact_rice_and_cannot_stack_or_touch_savings(self):
        s = self.s
        self.assertFalse(self.order(1, 3, 1))
        self.open = False
        self.assertFalse(self.order(0, 3, 1))
        self.open = True
        s["WC3PocPoliticalPressure"][3] = 5
        self.assertFalse(self.order(0, 3, 1))
        s["WC3PocPoliticalPressure"][3] = 0
        s["WC3PocMarketOffer"][49] = 5
        self.assertFalse(self.order(0, 3, 1))
        self.assertEqual(self.receipts, [])
        s["WC3PocMarketOffer"][49] = 3
        self.assertTrue(self.order(0, 3, 1))
        self.assertFalse(self.order(0, 3, 2))
        self.assertEqual(self.receipts, [(0, 24, 0)])
        self.assertEqual((self.rice, s["WC3PocMarketOffer"][49], s["WC3PocPortRepairUntil"][3]), (1,4,12))
        self.assertEqual((s["WC3PocLocalReserve"][3], s["WC3PocCivicSavings"][3]), (0,200))

    def test_reserve_leaves_civilian_stock_and_does_not_skip_reconstruction(self):
        s = self.s
        s["WC3PocMarketOffer"][49] = 2
        self.assertFalse(self.order(0, 3, 2))
        s["WC3PocMarketOffer"][49] = 3
        s["WC3PocLocalReserve"][3] = 2
        self.assertFalse(self.order(0, 3, 2))
        s["WC3PocLocalReserve"][3] = 0
        s["WC3PocPoliticalOwner"][3] = 2
        self.assertFalse(self.order(0, 3, 2))
        s["WC3PocPoliticalOwner"][3] = 1
        s["WC3PocCouncilRounds"] = 14
        self.assertFalse(self.order(0, 3, 2))
        s["WC3PocCouncilRounds"] = 10
        self.assertTrue(self.order(0, 3, 2))
        self.assertFalse(self.order(0, 3, 1))
        self.assertEqual(self.receipts, [(0, 18, 0)])
        self.assertEqual((self.rice, s["WC3PocMarketOffer"][49], s["WC3PocPortRepairUntil"][3]), (2,1,14))
        self.assertEqual((s["WC3PocLocalReserve"][3], s["WC3PocReserveLastWave"][3]), (1,10))
