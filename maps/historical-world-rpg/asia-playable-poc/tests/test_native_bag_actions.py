from collections import defaultdict
from pathlib import Path
import test_satchel_bags
from jass_subset import run_functions
import unittest

ROOT = Path(__file__).resolve().parents[1]

class NativeBagTests(unittest.TestCase):
    def setUp(self):
        self.fixture = test_satchel_bags.BagProgressionTests()
        self.fixture.setUp()
        self.g = self.fixture.g
        self.messages = []
        self.g.update(WC3PocUiPage=defaultdict(lambda:None),
                      WC3Poc_Say=lambda p,s:self.messages.append(s), I2S=str)
        for name in ("Site","Number","Prior","Price"):
            self.g["WC3PocNativeBag"+name] = defaultdict(int)
        self.g["WC3PocNativeBagHero"] = defaultdict(lambda:None)
        self.source = ROOT / "src/world_native_contacts.j"
        run_functions(self.g, [(self.source, "WC3Poc_NativeBag"+name) for name in
                                ("Number","Clear","Maintain","Action")])
        self.click = self.g["WC3Poc_NativeBagAction"]
        self.tick = self.g["WC3Poc_NativeBagMaintain"]

    def test_quote_then_commit_only_once(self):
        self.assertTrue(self.click(0,0,1,"A",1))
        self.assertEqual(self.fixture.paid,[])
        self.assertEqual(self.g["WC3PocNativeBagPrice"][0],18)
        self.assertTrue(self.click(0,0,1,"A",1))
        self.assertEqual(self.fixture.paid,[(0,18,0)])
        self.assertTrue(self.fixture.slot(self.fixture.ledger["A"],5))
        self.assertFalse(self.fixture.slot(self.fixture.ledger["A"],6))
        self.assertTrue(self.click(0,0,1,"A",1))
        self.assertEqual(self.fixture.paid,[(0,18,0)])
        self.assertEqual(self.g["WC3PocNativeBagPrice"][0],31)
        self.assertTrue(self.click(0,0,1,"A",1))
        self.assertTrue(self.fixture.slot(self.fixture.ledger["A"],11))

    def test_all_six_distinct_bags_follow_existing_economy(self):
        self.fixture.wallet[0]=10000
        for bag in range(1,7):
            self.assertEqual(self.g["WC3Poc_NativeBagNumber"]("ZQB"+str(bag)),bag)
            self.assertTrue(self.click(0,0,1,"A",bag))
            self.assertEqual(len(self.fixture.paid),bag-1)
            price=self.g["WC3Poc_BagPrice"](bag,0)
            self.assertTrue(self.click(0,0,1,"A",bag))
            self.assertEqual(self.fixture.paid[-1],(0,price,0))
            self.assertTrue(self.fixture.slot(self.fixture.ledger["A"],30*(bag-1)))
        self.assertEqual(len(self.fixture.paid),6)
        self.assertNotIn("B",self.fixture.ledger)

    def test_abandoned_selection_and_closed_trade_cancel(self):
        for invalidate,restore in ((lambda:self.g["WC3PocCivicWoodActor"].update({0:"B"}),lambda:self.g["WC3PocCivicWoodActor"].update({0:"merchant"})),
                                   (lambda:self.fixture.open.__setitem__(0,False),lambda:self.fixture.open.__setitem__(0,True)),
                                   (lambda:self.g["WC3PocUiPage"].update({0:"other page"}),lambda:self.g["WC3PocUiPage"].update({0:None}))):
            self.click(0,0,1,"A",1)
            invalidate()
            self.tick(0,0)
            restore()
            self.assertEqual(self.g["WC3PocNativeBagSite"][0],0)
            self.assertTrue(self.click(0,0,1,"A",1))
            self.assertEqual(self.fixture.paid,[])
            self.g["WC3Poc_NativeBagClear"](0)

    def test_changed_site_hero_or_bag_never_confirms_old_quote(self):
        self.click(0,0,1,"A",1)
        self.g["WC3PocWorldBoundActor"][0]="B"
        self.assertTrue(self.click(0,0,1,"B",1))
        self.assertEqual(self.fixture.paid,[])
        self.assertTrue(self.click(0,0,1,"B",2))
        self.assertEqual(self.fixture.paid,[])
        self.g["WC3PocWorldBoundSite"][0]=2
        self.g["WC3PocCivicWoodActor"][0]="merchant2"
        self.fixture.local[0]=2
        self.assertTrue(self.click(0,0,2,"B",2))
        self.assertEqual(self.fixture.paid,[])
        self.assertTrue(self.click(0,0,2,"B",2))
        self.assertEqual(self.fixture.paid,[(0,27,0)])
        self.assertNotIn("A",self.fixture.ledger)

    def test_changed_tier_funds_and_max(self):
        self.fixture.wallet[0]=2000
        self.click(0,0,1,"A",1)
        self.assertTrue(self.fixture.buy(0,0,1,"A",1,0,18))
        self.assertTrue(self.click(0,0,1,"A",1))
        self.assertEqual(len(self.fixture.paid),1)
        self.assertEqual(self.g["WC3PocNativeBagPrior"][0],1)
        self.fixture.wallet[0]=0
        self.assertFalse(self.click(0,0,1,"A",1))
        self.assertEqual(len(self.fixture.paid),1)
        self.fixture.wallet[0]=2000
        self.g["WC3PocBagTier"][self.fixture.ledger["A"]*8+1]=5
        self.assertFalse(self.click(0,0,1,"A",1))
        self.assertEqual(len(self.fixture.paid),1)

    def test_foreign_player_wrong_site_or_forged_bag_denied(self):
        for args in ((1,0,1,"A",1),(0,0,9,"A",1),(0,0,1,"A",0),(0,0,1,"A",7),(0,0,1,"B",1)):
            self.assertFalse(self.click(*args))
        self.assertEqual(self.fixture.paid,[])
        self.assertEqual(self.fixture.ledger,{})
