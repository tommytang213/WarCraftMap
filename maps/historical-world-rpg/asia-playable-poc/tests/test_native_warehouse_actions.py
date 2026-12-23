from collections import defaultdict
from pathlib import Path
import unittest
import test_warehouse_runtime as original
from jass_subset import run_functions

ROOT=Path(__file__).resolve().parents[1]
class NativeWarehouseTests(unittest.TestCase):
    def setUp(self):
        self.f=original.WarehouseRuntimeTests();self.f.setUp();self.g=self.f.s;self.source=ROOT/"src/world_native_contacts.j"
        g=self.g
        g.update(WC3PocWorldPort={1:1,2:1,3:1},WC3PocWorldRole={1:2,2:2,3:2},WC3PocWorldWharf=2,
                 WC3PocNativeMarketMode={1:2,2:-2,3:0},WC3PocWorldBoundSite={0:1,1:1},
                 WC3PocWorldBoundActor={0:"original",1:"other"},WC3Poc_UsesBerth=lambda u:u in self.f.locations,
                 WC3Poc_WorldActorAllowed=lambda p,s,u:self.f.locations.get(u)==(p,1),
                 GetOwningPlayer=lambda u:self.f.locations[u][0],WC3Poc_LocalPort=self.local,GetUnitName=str,
                 WC3PocGoodName={1:"Rice"},WC3Poc_Say=lambda *_:None)
        run_functions(g,[(self.source,"WC3Poc_NativeWarehouse"+n) for n in ("Number","Token","Stock","Action") if n!="Stock"])
        self.click=g["WC3Poc_NativeWarehouseAction"]
    def local(self,p):
        self.g["WC3PocPortVisitor"][p]=self.g["WC3PocWorldBoundActor"][p]
        return 1
    def select(self,p,site,hull):
        self.g["WC3PocWorldBoundSite"][p]=site;self.g["WC3PocWorldBoundActor"][p]=hull
    def test_real_deposit_and_retrieve_legal_unreserved_fifo_exact_vessel(self):
        g=self.g;self.assertTrue(self.click(0,0,1,"original",1))
        self.assertEqual(g["WC3PocCargoUsed"][0],1)
        self.assertEqual(g["WC3PocWarehouseCount"][1],1)
        self.assertEqual((g["WC3PocWarehouseBasis"][8],g["WC3PocWarehouseOrigin"][8]),(10,5))
        self.assertFalse(self.click(0,0,1,"original",1))
        self.select(0,2,"original")
        self.assertTrue(self.click(0,0,2,"original",-1))
        self.assertEqual((g["WC3PocLotBasis"][33],g["WC3PocLotOrigin"][33]),(10,5))
        self.assertEqual(g["WC3PocCargoUsed"][0],2)
        self.assertEqual(g["WC3PocPortVisitor"][0],"replacement")
    def test_exact_other_vessel_and_other_captain_cannot_take_reserved_cargo(self):
        g=self.g
        self.select(0,1,"replacement");self.assertFalse(self.click(0,0,1,"replacement",1))
        self.select(0,1,"original");self.assertTrue(self.click(0,0,1,"original",1))
        self.select(1,2,"other");self.assertFalse(self.click(1,1,2,"other",-1))
        self.select(0,2,"replacement");self.assertFalse(self.click(0,0,2,"replacement",-1))
        g["WC3PocCargoUsed"][0]=g["WC3PocCargo"][1]=0;g["WC3PocCarrier"][0]=None;g["WC3PocDispatchActive"][0]=0
        self.assertTrue(self.click(0,0,2,"replacement",-1))
        self.assertEqual(g["WC3PocCarrier"][0],"replacement")
        self.assertEqual(g["WC3PocWarehouseCount"][1],0)
    def test_blocked_port_illicit_hold_and_mode_failures_no_mutation(self):
        g=self.g;g["WC3PocLotIllicit"][33]=True
        self.assertFalse(self.click(0,0,1,"original",1));g["WC3PocLotIllicit"][33]=False
        self.assertFalse(self.click(0,0,1,"original",-1));self.assertFalse(self.click(0,0,3,"original",1))
        self.f.access=False;self.assertFalse(self.click(0,0,1,"original",1));self.f.access=True
        self.assertTrue(self.click(0,0,1,"original",1));self.select(0,2,"original")
        g["WC3Poc_HoldCapacity"]=lambda *_:1
        self.assertFalse(self.click(0,0,2,"original",-1))
        self.assertEqual(g["WC3PocWarehouseCount"][1],1)
        self.assertEqual(g["WC3PocCargoUsed"][0],1)
    def test_native_stock_fixed_six_deposit_and_six_release_tokens(self):
        stock=[];self.g["AddItemToStock"]=lambda u,r,a,b:stock.append(r)
        run_functions(self.g,[(self.source,"WC3Poc_NativeWarehouseStock")])
        self.g["WC3Poc_NativeWarehouseStock"]("store",2)
        self.assertEqual(stock,["ZQW"+str(n) for n in range(1,7)])
        stock.clear();self.g["WC3Poc_NativeWarehouseStock"]("release",-2)
        self.assertEqual(stock,["ZQX"+str(n) for n in range(1,7)])
