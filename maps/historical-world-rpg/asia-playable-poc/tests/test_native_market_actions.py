from collections import defaultdict
from pathlib import Path
import unittest
import test_merchant_runtime as merchant
from jass_subset import run_functions

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"src"

class NativeMarketTests(unittest.TestCase):
    def setUp(self):
        self.f=merchant.MerchantRuntimeTests();self.f.setUp();self.g=self.f.s
        self.source=SRC/"world_native_contacts.j"
        self.wallet={0:200,1:200};self.charges=[];self.regular={};self.physical=defaultdict(int)
        self.owners={"shipA":0,"shipB":0,"shipC":1}
        self.f.prices(1,ask=10,bid=8)
        g=self.g
        g.update(WC3PocWorldPort={1:1,2:1,3:1},WC3PocWorldRole={1:2,2:2,3:2},WC3PocWorldWharf=2,
                 WC3PocWorldSite={1:"seller",2:"buyer",3:"wharf"},WC3PocWorldBoundSite={0:1,1:1},
                 WC3PocWorldBoundActor={0:"shipA",1:"shipC"},WC3PocCivicSelectionCount={0:1,1:1},
                 WC3PocCivicWoodActor={0:"seller",1:"seller"},WC3PocNativeMarketMode=defaultdict(int,{1:1,2:-1}),
                 WC3PocNativeMarketHull=defaultdict(lambda:None),WC3PocUiPage=defaultdict(lambda:None),
                 WC3Poc_WorldActorAllowed=lambda p,s,u:self.owners.get(u)==p and s in (1,2),
                 WC3Poc_UsesBerth=lambda u:u in self.owners,GetOwningPlayer=self.owners.get,
                 WC3Poc_LocalPort=self.local,GetUnitName=str,WC3Poc_StoryCost=self.pay,
                 GetUnitTypeId=lambda _:1,GetWidgetLife=lambda _:100,Player=int,
                 WC3Poc_OriginalShipPhysicalLots=lambda u:self.physical[u],WC3PocShip=defaultdict(lambda:None),
                 WC3PocShipClass=defaultdict(int),WC3PocShipMerchantFit=defaultdict(int),WC3PocShipVariant=defaultdict(int))
        g["WC3PocPortVisitor"].update({0:"scratch0",1:"scratch1"})
        for field in ("Site","Choice","Price","Basis","Origin","Reserved"):
            g["WC3PocNativeMarket"+field]=defaultdict(int)
        run_functions(g,[(SRC/"market.j","WC3Poc_HoldCapacity")]+[(self.source,"WC3Poc_NativeMarket"+name) for name in ("Number","Token","Clear","Ready","Maintain","Action")])
        self.click=g["WC3Poc_NativeMarketAction"];self.tick=g["WC3Poc_NativeMarketMaintain"]

    def local(self,p):
        g=self.g
        if g["WC3PocCivicSelectionCount"][p]!=1 or g["WC3PocCivicWoodActor"][p] not in (g["WC3PocWorldBoundActor"][p],g["WC3PocWorldSite"][g["WC3PocWorldBoundSite"][p]]):
            return 0
        g["WC3PocPortVisitor"][p]=g["WC3PocWorldBoundActor"][p]
        return 1

    def pay(self,p,gold,wood):
        if self.wallet[p]<gold:return False
        self.wallet[p]-=gold;self.charges.append((p,gold,wood));return True

    def select(self,p,site,ship):
        self.g["WC3PocWorldBoundSite"][p]=site
        self.g["WC3PocWorldBoundActor"][p]=ship
        self.g["WC3PocCivicWoodActor"][p]=self.g["WC3PocWorldSite"][site]

    def test_two_same_owner_ships_and_interleaved_second_captain(self):
        self.assertTrue(self.click(0,0,1,"shipA",4));self.assertEqual(self.charges,[])
        self.select(0,1,"shipB")
        self.assertTrue(self.click(0,0,1,"shipB",4))
        self.assertTrue(self.click(1,1,1,"shipC",4))
        self.assertEqual(self.charges,[])
        self.assertTrue(self.click(1,1,1,"shipC",4))
        self.assertEqual(self.g["WC3PocCarrier"][1],"shipC")
        # Other captain's purchase can move price; new quote must be explicit.
        oldprice=self.g["WC3PocNativeMarketPrice"][0]
        newprice=self.g["WC3Poc_BuyPrice"](0,1,20)
        self.assertTrue(self.click(0,0,1,"shipB",4))
        if oldprice!=newprice:
            self.assertEqual(len(self.charges),1)
            self.assertTrue(self.click(0,0,1,"shipB",4))
        self.assertEqual(self.g["WC3PocCarrier"][0],"shipB")
        self.assertEqual(self.g["WC3PocCargoUsed"][0],1)
        self.assertEqual(self.g["WC3PocCargoUsed"][1],1)
        self.assertEqual(self.g["WC3PocPortVisitor"][0],"scratch0")
        self.assertEqual(self.g["WC3PocPortVisitor"][1],"scratch1")
        self.select(0,1,"shipA")
        self.assertFalse(self.click(0,0,1,"shipA",4))
        self.assertEqual(len(self.charges),2)
        self.assertEqual(self.g["WC3PocCarrier"][0],"shipB")

    def test_inventory_full_not_hold_full_and_inverse(self):
        self.select(0,1,"shipB")
        self.regular["shipB"]=6  # ordinary inventory event delivery not modeled
        self.assertTrue(self.click(0,0,1,"shipB",4))
        self.assertTrue(self.click(0,0,1,"shipB",4))
        self.assertEqual(self.g["WC3PocCargoUsed"][0],1)
        self.regular["shipB"]=0;self.physical["shipB"]=11
        self.assertFalse(self.click(0,0,1,"shipB",4))
        self.assertEqual(len(self.charges),1)

    def test_exact_sale_shared_fifo_and_wrong_market_mode(self):
        self.select(0,1,"shipB")
        self.click(0,0,1,"shipB",4);self.click(0,0,1,"shipB",4)
        self.assertFalse(self.click(0,0,1,"shipB",-4))
        self.select(0,2,"shipB")
        self.assertTrue(self.click(0,0,2,"shipB",-4))
        self.assertEqual(len(self.charges),1)
        self.assertTrue(self.click(0,0,2,"shipB",-4))
        self.assertEqual(self.g["WC3PocCargoUsed"][0],0)
        self.assertEqual(self.g["WC3PocMarketDemand"][20],19)
        self.assertIsNone(self.g["WC3PocCarrier"][0])
        self.assertFalse(self.click(0,0,2,"shipB",-4))
        self.assertEqual(len(self.charges),2)

    def test_reserved_and_illicit_cargo_cannot_be_sold(self):
        self.select(0,1,"shipB")
        self.click(0,0,1,"shipB",4);self.click(0,0,1,"shipB",4)
        self.select(0,2,"shipB")
        self.g["WC3PocDispatchActive"][0]=1;self.g["WC3PocDispatchGood"][1]=4;self.g["WC3PocDispatchLots"][1]=1
        self.assertFalse(self.click(0,0,2,"shipB",-4))
        self.g["WC3PocDispatchActive"][0]=0
        self.g["WC3PocLotIllicit"][self.g["WC3Poc_LotBase"](0,4)]=True
        self.assertFalse(self.click(0,0,2,"shipB",-4))
        self.assertEqual(len(self.charges),1)

    def test_changed_price_spares_money_and_closed_market_rejects(self):
        self.click(0,0,1,"shipA",4)
        self.g["WC3PocOfferPrice"][20]+=4
        self.assertTrue(self.click(0,0,1,"shipA",4))
        self.assertEqual(self.charges,[])
        self.f.open=False
        self.assertFalse(self.click(0,0,1,"shipA",4))
        self.f.open=True
        self.assertTrue(self.click(0,0,1,"shipA",4))
        self.wallet[0]=0
        self.assertFalse(self.click(0,0,1,"shipA",4))
        self.assertEqual(self.g["WC3PocCargoUsed"][0],0)

    def test_two_fixed_native_stock_lists_exact_six_goods(self):
        stock=[]; self.g["AddItemToStock"]=lambda u,t,a,b:stock.append(t)
        run_functions(self.g,[(self.source,"WC3Poc_NativeMarketStock")])
        self.g["WC3Poc_NativeMarketStock"]("seller",1)
        self.assertEqual(stock,["ZQG"+str(n) for n in range(1,7)])
        stock.clear();self.g["WC3Poc_NativeMarketStock"]("buyer",-1)
        self.assertEqual(stock,["ZQT"+str(n) for n in range(1,7)])
