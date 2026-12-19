from collections import defaultdict
from pathlib import Path
import unittest
from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/country.j"

class CountryWritTests(unittest.TestCase):
    def setUp(self):
        self.ranks = defaultdict(int)
        self.spent = defaultdict(bool)
        self.allies = set()
        self.accounts = {0: 80, 2: 50, 4: 95}
        self.messages = []
        self.s = dict(GetPlayerId=int, Player=int, WC3PocOriginalRank=self.ranks,
                      WC3PocSponsorWritSpent=self.spent,
                      IsPlayerAlly=lambda a,b:(a,b) in self.allies,
                      WC3Poc_Say=lambda p,m:self.messages.append((p,m)), WC3Poc_StoryCost=self.cost)
        run_functions(self.s, [(SRC, "WC3Poc_"+n) for n in ("OriginalSponsor","SponsorWritKind","SponsorRefitCost")])

    def cost(self, p, gold, lumber):
        if gold > self.accounts[p] or lumber > 18:
            return False
        self.accounts[p] -= gold
        return True

    def test_distinct_fittings_and_no_second_award(self):
        for p,sponsor,kind,price in ((0,7,1,95),(2,10,2,65),(4,11,3,110)):
            self.allies.update({(p,sponsor),(sponsor,p)})
            self.ranks[p] = 2
            action = self.s["WC3Poc_SponsorRefitCost"]
            self.assertFalse(action(p, kind % 3+1, price, 0))
            self.assertFalse(action(p, kind, price, 19))
            self.assertFalse(self.spent[p])
            self.assertTrue(action(p, kind, price, 0))
            self.assertEqual(self.accounts[p], 0)
            self.assertTrue(self.spent[p])
            self.accounts[p] = price-15
            self.ranks[p] = 5
            self.assertFalse(action(p, kind, price, 0))

    def test_unearned_wrong_sponsor_or_defection_denies(self):
        kind = self.s["WC3Poc_SponsorWritKind"]
        self.allies.update({(0,7),(7,0),(2,7),(7,2)})
        self.assertEqual(kind(0), 0)
        self.ranks[0] = 1
        self.assertEqual(kind(0), 0)
        self.ranks[0] = self.ranks[2] = 2
        self.assertEqual(kind(2), 0)
        self.assertEqual(kind(0), 1)
        self.allies.remove((7,0))
        self.assertEqual(kind(0), 0)
        self.assertFalse(self.spent[0])
        self.ranks[6] = 5
        self.assertEqual(kind(6), 0)

    def test_freight_privilege_is_earned_and_committed_at_booking(self):
        from collections import defaultdict
        dispatch = SRC.with_name("dispatch.j")
        for field in ("DispatchFrom DispatchTo DispatchActive DispatchCarrier DispatchClosed DispatchGood "
                      "DispatchLots Carrier Cargo DispatchDeadline PortName").split():
            self.s["WC3Poc"+field] = defaultdict(int)
        self.s.update(WC3PocDispatchCount=3, WC3PocCouncilRounds=40,
                      WC3Poc_DispatchOffer=lambda _:True, WC3Poc_MarketPort=lambda _:1,
                      WC3Poc_PoliticalTradeOpen=lambda *_:True, WC3Poc_HasIllicitPrefix=lambda *_:False,
                      GetUnitName=str, I2S=str)
        run_functions(self.s, [(SRC,"WC3Poc_SponsorDispatchKind"),(SRC,"WC3Poc_DispatchWindow"),
                               (dispatch,"WC3Poc_DispatchStart")])
        window = self.s["WC3Poc_DispatchWindow"]
        start = self.s["WC3Poc_DispatchStart"]
        for n, (p,sponsor,g) in enumerate(((0,7,1),(2,10,3),(4,11,5)),1):
            self.s["WC3PocDispatchFrom"][n] = 1
            self.s["WC3PocDispatchTo"][n] = 2
            self.s["WC3PocDispatchGood"][n] = g
            self.s["WC3PocDispatchLots"][n] = 1
            self.s["WC3PocPortName"][2] = "destination"
            self.s["WC3PocCarrier"][p] = "ship"
            self.s["WC3PocCargo"][p*16+g] = 1
            self.ranks[p] = 2
            self.allies.update({(p,sponsor), (sponsor,p)})
            self.assertEqual(window(p,g),12)
            self.ranks[p] = 3
            self.assertEqual(window(p,g),15)
            self.assertEqual(window(p,6),12)
            before = self.accounts[p]
            start(p,p,n)
            self.assertEqual(self.accounts[p],before-10)
            self.assertEqual(self.s["WC3PocDispatchDeadline"][p],55)
            self.allies.remove((sponsor,p))
            self.assertEqual(window(p,g),12)
            self.assertEqual(self.s["WC3PocDispatchDeadline"][p],55)
            start(p,p,n)
            self.assertEqual(self.accounts[p],before-10)
