from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SOURCE = Path(__file__).resolve().parents[1] / "src" / "satchel_bags.j"


class BagProgressionTests(unittest.TestCase):
    def setUp(self):
        self.wallet = [100]
        self.open = [True]
        self.local = [1]
        self.owners = {"A": 0, "B": 0, "merchant": 15, "merchant2":15, "merchant4":15, "merchant7":15, "fake":15}
        self.ledger = {}
        self.registered = {"merchant":1, "merchant2":2, "merchant4":4, "merchant7":7}
        self.paid = []
        self.g = dict(
            WC3PocInvInputReady=True, WC3PocInvViewRoot="inventory",
            WC3PocBagTier=defaultdict(int), WC3PocBagBusy=defaultdict(bool),
            WC3PocWorldLive=True, WC3PocWorldCount=9, WC3PocWorldObject="registered", WC3PocPortCount=11,
            GetHandleId=lambda u:u, LoadInteger=lambda _,u,k:self.registered.get(u,0),
            WC3PocWorldPort=defaultdict(int, {1: 1, 2: 2, 4:4, 7:7,9: 8}),
            WC3PocWorldSite=defaultdict(lambda: None, {1: "merchant", 2: "merchant2", 4:"merchant4", 7:"merchant7", 9: "fake"}),
            WC3PocWorldRole=defaultdict(int, {1: 7, 2: 7, 4:7, 7:7, 9: 7}), WC3PocWorldOutfitter=7,
            WC3PocWorldBoundSite={0: 1}, WC3PocWorldBoundActor={0: "A"},
            WC3PocWorldBoundCompany={0:None}, WC3PocWorldBoundVessel={0:None},
            WC3PocCivicSelectionCount={0:1},WC3PocCivicWoodActor={0:"merchant"},
            WC3Poc_PortVisitorValid=lambda _:True,
            ModuloInteger=lambda a,b: a % b, GetPlayerId=int, Player=int,
            PLAYER_NEUTRAL_PASSIVE=15, UNIT_TYPE_HERO=1, PLAYER_STATE_RESOURCE_GOLD=1,
            GetOwningPlayer=self.owners.get, IsUnitType=lambda u,_:u in ("A","B"),
            WC3Poc_LocalPort=lambda _: self.local[0], WC3Poc_PoliticalTradeOpen=lambda *_: self.open[0],
            WC3Poc_SatchelIndexForHero=lambda p,u,allocate: self.ledger.setdefault(u,len(self.ledger)+1)
            if allocate else self.ledger.get(u,0),
            GetPlayerState=lambda *_:self.wallet[0], WC3Poc_StoryCost=self.pay)
        run_functions(self.g, [(SOURCE, "WC3Poc_Bag"+name) for name in
                               ("Tier","Capacity","SlotUnlocked","NextTier","Price","DealAllowed","Commit")])
        self.buy = self.g["WC3Poc_BagCommit"]
        self.slot = self.g["WC3Poc_BagSlotUnlocked"]

    def pay(self, player, gold, wood):
        self.paid.append((player,gold,wood))
        self.wallet[0] -= gold
        return True

    def test_paid_bags_and_upgrades_unlock_only_hero_exact_ranges(self):
        self.assertFalse(self.slot(0,0))
        self.assertTrue(self.buy(0,0,1,"A",1,0,18))
        index=self.ledger["A"]
        self.assertEqual([n for n in range(180) if self.slot(index,n)],list(range(6)))
        self.assertFalse(self.buy(0,0,1,"A",1,0,18))
        self.assertTrue(self.buy(0,0,1,"A",2,0,27))
        self.assertTrue(self.buy(0,0,1,"A",1,1,31))
        self.assertFalse(self.buy(0,0,1,"A",1,5,0))
        self.assertEqual([n for n in range(180) if self.slot(index,n)],list(range(12)) + list(range(30,36)))
        self.assertFalse(self.slot(index,180))
        self.assertEqual(self.paid,[(0,18,0),(0,27,0),(0,31,0)])
        self.assertNotIn("B",self.ledger)
        self.assertFalse(self.slot(0,0))

    def test_wrong_hero_port_owner_price_and_funds_reject_without_side_effect(self):
        self.assertFalse(self.buy(1,0,1,"A",1,0,18))
        self.assertFalse(self.buy(0,0,1,"B",1,0,18))
        self.assertFalse(self.buy(0,0,1,"A",1,0,17))
        self.local[0]=2
        self.assertFalse(self.buy(0,0,1,"A",1,0,18))
        self.local[0]=1
        self.open[0]=False
        self.assertFalse(self.buy(0,0,1,"A",1,0,18))
        self.open[0]=True
        self.owners["merchant"]=1
        self.assertFalse(self.buy(0,0,1,"A",1,0,18))
        self.owners["merchant"]=15
        for field in ("WC3PocWorldBoundCompany","WC3PocWorldBoundVessel"):
            self.g[field][0]="B"
            self.assertFalse(self.buy(0,0,1,"A",1,0,18))
            self.g[field][0]=None
        self.g["WC3Poc_PortVisitorValid"]=lambda _:False
        self.assertFalse(self.buy(0,0,1,"A",1,0,18))
        self.g["WC3Poc_PortVisitorValid"]=lambda _:True
        self.wallet[0]=17
        self.assertFalse(self.buy(0,0,1,"A",1,0,18))
        self.assertEqual(self.paid,[])
        self.assertEqual(self.ledger,{})

    def test_failed_inventory_setup_prevents_payment_or_hero_record_allocation(self):
        self.g["WC3PocInvInputReady"] = False
        self.assertFalse(self.buy(0,0,1,"A",1,0,18))
        self.g["WC3PocInvInputReady"] = True
        self.g["WC3PocInvViewRoot"] = None
        self.assertFalse(self.buy(0,0,1,"A",1,0,18))
        self.assertEqual(self.paid,[])
        self.assertEqual(self.ledger,{})

    def test_nested_payment_cannot_charge_same_bag_a_second_time(self):
        self.g["WC3Poc_StoryCost"] = lambda p,g,l: (
            self.assertFalse(self.buy(0,0,1,"A",1,0,18)), self.pay(p,g,l))[1]
        self.assertTrue(self.buy(0,0,1,"A",1,0,18))
        self.assertEqual(self.paid,[(0,18,0)])

    def _vendor_setup(self):
        labels=[]
        self.g.update(WC3PocBagButton=defaultdict(lambda:None),WC3PocBagMenu={0:"vendor"},
            WC3PocBagQuoteSite=defaultdict(int),WC3PocBagQuoteHero=defaultdict(lambda:None),
            WC3PocBagQuoteBag=defaultdict(int),WC3PocBagQuoteTier=defaultdict(int),
            WC3PocBagQuotePrice=defaultdict(int),WC3PocPortName={1:"Guangzhou",4:"Hangzhou",7:"Hue",9:"fake"}, I2S=str,
            GetUnitName=str, GetObjectName=str, WC3Poc_SupplyVendorRaw=lambda *_:0,
            WC3Poc_SupplyGold=lambda *_:0, WC3Poc_SupplyBuy=lambda *_:False, WC3Poc_UiDialogClear=lambda *_:None, WC3Poc_UiDialogTitle=lambda *_:None,
            WC3PocUiPage={0:None}, WC3Poc_UiDisplay=lambda p,d,v:self.g["WC3PocUiPage"].__setitem__(p,d if v else None), WC3Poc_Say=lambda *_:None,
            WC3Poc_UiDialogButton=lambda page,label,key: labels.append(label) or len(labels))
        run_functions(self.g, [(SOURCE.with_name("satchel_vendor.j"), "WC3Poc_BagVendor"+n)
                               for n in ("Add","Clear","Maintain","Show","Click")])
        show=self.g["WC3Poc_BagVendorShow"]
        click=self.g["WC3Poc_BagVendorClick"]
        button=self.g["WC3PocBagButton"].__getitem__
        return show,click,button,labels

    def test_opening_port_outfitters_quote_and_purchase_and_reject_unregistered_imposter(self):
        for site, port, merchant in ((4,4,"merchant4"),(7,7,"merchant7")):
            with self.subTest(port=port):
                self.setUp()
                show,click,button,labels = self._vendor_setup()
                self.local[0]=port
                self.g["WC3PocWorldBoundSite"][0]=site
                self.g["WC3PocCivicWoodActor"][0]=merchant
                show(0,0,site,"A",0)
                self.assertEqual(self.g["WC3PocUiPage"][0],"vendor")
                click(0,0,button(1))
                self.assertEqual(self.g["WC3PocBagQuotePrice"][0],18)
                quote=button(7)
                # Unregister after quoting: despite identical displayed role,
                # owner and port the stale site cannot accept the purchase.
                del self.registered[merchant]
                click(0,0,quote)
                self.assertEqual(self.paid,[])
                self.assertEqual(self.ledger,{})
                self.registered[merchant]=site
                show(0,0,site,"A",0)
                click(0,0,button(1))
                quote=button(7)
                click(0,0,quote)
                self.assertEqual(self.paid,[(0,18,0)])
                self.assertTrue(self.slot(self.ledger["A"],5))
        self.g["WC3PocWorldBoundSite"][0]=9
        self.g["WC3PocCivicWoodActor"][0]="fake"
        self.local[0]=8
        self.assertFalse(self.buy(0,0,9,"A",2,0,27))
        self.assertEqual(self.paid,[(0,18,0)])

    def test_outfitter_clicks_quote_and_cancel_or_buy_then_upgrade(self):
        show,click,button,labels = self._vendor_setup()
        show(0,0,1,"A",0)
        click(0,0,button(1))
        quoted=button(7)
        self.assertIn("6 個行囊格" if getattr(self,"packed_locale",False) else "6 bag slots",labels[-2])
        click(1,0,quoted)
        self.assertEqual(self.paid,[])
        click(0,0,button(0))
        click(0,0,quoted)
        self.assertEqual(self.paid,[])
        show(0,0,1,"A",0)
        click(0,0,button(1))
        quoted=button(7)
        self.open[0]=False
        click(0,0,quoted)
        self.assertEqual(self.paid,[])
        self.open[0]=True
        show(0,0,1,"A",0)
        click(0,0,button(1))
        quoted=button(7)
        click(0,0,quoted)
        click(0,0,quoted)
        self.assertEqual(self.paid,[(0,18,0)])
        self.assertIn("6 格現有空間" if getattr(self,"packed_locale",False) else "6 current slots",labels[-7])
        click(0,0,button(1))
        self.assertIn("12 個行囊格" if getattr(self,"packed_locale",False) else "12 bag slots",labels[-2])
        click(0,0,button(7))
        self.assertEqual(self.paid,[(0,18,0),(0,31,0)])
        self.assertTrue(self.slot(self.ledger["A"],11))
        # The selected visitor can change before the next refresh. Payment
        # rejects the old offer immediately; the maintenance tick closes it.
        click(0,0,button(1))
        stale=button(7)
        self.g["WC3PocCivicWoodActor"][0]="B"
        click(0,0,stale)
        self.assertEqual(self.paid,[(0,18,0),(0,31,0)])
        self.assertIsNone(self.g["WC3PocUiPage"][0])
        self.g["WC3PocCivicWoodActor"][0]="merchant"
        show(0,0,1,"A",0)
        click(0,0,button(1))
        stale=button(7)
        self.g["WC3PocCivicSelectionCount"][0]=2
        self.g["WC3Poc_BagVendorMaintain"](0,0)
        self.assertIsNone(self.g["WC3PocUiPage"][0])
        self.assertEqual(self.g["WC3PocBagQuotePrice"][0],0)
        self.assertIsNone(button(7))
        click(0,0,stale)
        self.assertEqual(len(self.paid),2)

    def test_medium_and_large_purchase_sizes_keep_disjoint_ranges(self):
        self.wallet[0]=250
        self.assertTrue(self.buy(0,0,1,"A",3,0,56))
        self.assertTrue(self.buy(0,0,1,"A",6,0,103))
        self.assertEqual([n for n in range(180) if self.slot(1,n)],
                         list(range(60,72)) + list(range(150,168)))
        self.assertEqual(self.paid,[(0,56,0),(0,103,0)])

    def test_all_six_slot_bands_reach_180_without_shifting_other_bags(self):
        ledger_value = 4000
        self.wallet[0] = ledger_value
        caps = [0] * 6
        price = self.g["WC3Poc_BagPrice"]
        expected_spend = 0
        for bag in range(1, 7):
            initial = 1 + (bag - 1) // 2
            for before, after in [(0, initial), *((n, n+1) for n in range(initial, 5))]:
                paid = price(bag, before)
                self.assertGreater(paid, 0)
                self.assertTrue(self.buy(0, 0, 1, "A", bag, before, paid))
                expected_spend += paid
                caps[bag - 1] = 6 * after
                self.assertEqual([n for n in range(180) if self.slot(1,n)],
                                 [30*b+k for b in range(6) for k in range(caps[b])])
                self.assertFalse(self.buy(0, 0, 1, "A", bag, before, paid))
            self.assertEqual(price(bag, 5), 0)
        self.assertEqual(caps, [30] * 6)
        self.assertEqual(expected_spend, 2054)
        self.assertEqual(self.wallet[0], ledger_value - expected_spend)
        self.assertEqual(len(self.paid), 24)
        self.assertFalse(self.slot(1, 180))
        self.assertNotIn("B", self.ledger)
