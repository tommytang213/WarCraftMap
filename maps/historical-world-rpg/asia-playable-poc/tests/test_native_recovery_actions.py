from collections import defaultdict
from pathlib import Path
import unittest
from jass_subset import run_functions
import test_native_civic_actions
SRC=Path(__file__).resolve().parents[1]/"src"

class NativeRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.c=test_native_civic_actions.NativeCivicTests();self.c.setUp();self.c.damaged();g=self.g=self.c.g
        for name in ("OccupationOwner","PoliticalOwner","Allegiance","OccupationChoice","LocalReserve","PoliticalDefense","ReserveLastWave","MerchantScore","StoryResult"):
            g["WC3Poc"+name]=defaultdict(int)
        g["WC3PocMerchantScore"][0]=6
        self.bag=["timberA",None]
        self.removed=[]
        g.update(WC3PocNativeMarketMode={1:8,2:0},WC3PocWorldBoundCompany=defaultdict(lambda:None),WC3PocWorldBoundVessel=defaultdict(lambda:None),GetOwningPlayer=lambda _:0,GetUnitTypeId=lambda _:1,GetWidgetLife=lambda _:100,WC3Poc_FindPortMatching=lambda p,u,port:port,UnitInventorySize=lambda _:len(self.bag),UnitItemInSlot=lambda u,n:self.bag[n],GetItemTypeId=lambda _:"I00H",GetItemCharges=lambda _:1,RemoveItem=self.remove,IMinBJ=min,IMaxBJ=max)
        run_functions(g,[(SRC/"civic.j","WC3Poc_"+n) for n in ("CivicTimberActor","CivicSelectedTimber","CivicRebuildWoodExact","CivicRebuildStore","OccupationPolicy")]+[(SRC/"warehouse.j","WC3Poc_WarehouseAccess"),(SRC/"garrison.j","WC3Poc_ReserveCap"),(SRC/"world_native_contacts.j","WC3Poc_NativeRecoveryAction")])
    def remove(self,it):
        self.removed.append(it);self.bag[self.bag.index(it)]=None
    def click(self,n):
        return self.g["WC3Poc_NativeRecoveryAction"](0,0,1,"captain",n)
    def confirm(self,n):
        self.assertTrue(self.click(n));self.assertTrue(self.click(n))
    def test_exact_original_timber_change_requires_fresh_quote(self):
        self.assertTrue(self.click(17));self.bag[0]="timberB"
        self.assertTrue(self.click(17));self.assertEqual(self.c.cash,300)
        self.assertTrue(self.click(17));self.assertEqual((self.c.cash,self.c.wood,self.removed),(265,94,["timberB"]))
        self.assertFalse(self.click(17))
    def test_warehouse_recovery_uses_one_actual_lot_not_original_item(self):
        g=self.g;g["WC3PocWarehouseCount"][1]=1;g["WC3PocWarehouseGood"][8]=6
        self.confirm(18);self.assertEqual((self.c.cash,self.c.wood,g["WC3PocWarehouseCount"][1]),(265,94,0))
        self.assertEqual(self.removed,[])
    def captured(self):
        g=self.g;g["WC3PocOccupationOwner"][1]=1;g["WC3PocPoliticalOwner"][1]=1;g["WC3PocAllegiance"][0]=1
    def test_relief_uses_actual_private_rice_and_excludes_reserve_choice(self):
        self.captured();g=self.g;g["WC3PocWarehouseCount"][1]=1;g["WC3PocWarehouseGood"][8]=1
        g["WC3PocMarketOffer"][17]=2;g["WC3PocOfferCap"][17]=5
        self.confirm(19);self.assertEqual((self.c.cash,g["WC3PocWarehouseCount"][1],g["WC3PocMarketOffer"][17],g["WC3PocPortRepairUntil"][1]),(276,0,3,12))
        self.assertFalse(self.click(20));self.assertFalse(self.click(19))
    def test_reserve_choice_consumes_public_rice_once(self):
        self.captured();g=self.g;g["WC3PocMarketOffer"][17]=4
        self.assertTrue(self.click(20));g["WC3PocPortRepairEpisode"][1]=2
        self.assertTrue(self.click(20));self.assertEqual(self.c.cash,300)
        self.assertTrue(self.click(20));self.assertEqual((self.c.cash,g["WC3PocMarketOffer"][17],g["WC3PocLocalReserve"][1]),(282,2,1))
        self.assertFalse(self.click(20))
