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
