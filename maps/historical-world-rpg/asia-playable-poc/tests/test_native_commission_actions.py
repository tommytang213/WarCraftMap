from collections import defaultdict
from pathlib import Path
import unittest
import test_junk_runtime as junk
from jass_subset import run_functions
from native_commission_sites import PORTS

ROOT=Path(__file__).resolve().parents[1]

class NativeCommissionTests(unittest.TestCase):
    def setUp(self):
        self.f=junk.MerchantJunkTests();self.f.setUp()
        self.g=self.f.s
        self.f.gold=2000;self.f.lumber=300
        self.f.near=2
        self.f.s["WC3PocResearchStage"][0]=2
        self.g["WC3PocPortRespect"][2]=10
        self.key=1;self.allowed=True;self.native_access=True;self.spawn=True
        self.launched=[]
        self.g.update(WC3PocWorldRole={1:3,2:3},WC3PocWorldYard=3,WC3PocNativeMarketMode={1:3,2:0},
            WC3PocWorldPort={1:2,2:2},WC3PocWorldSite={1:"smith",2:"yard"},
            WC3PocCivicSelectionCount={0:1},WC3PocCivicWoodActor={0:"smith"},
            WC3Poc_WorldActorAllowed=lambda p,s,a:self.allowed and p==0 and s==1 and a=="captain",
            WC3PocOriginalYard=defaultdict(lambda:None),WC3Poc_OriginalYardAccess=lambda *_:self.native_access,
            WC3PocWorldBoundSite={0:1},WC3PocWorldBoundActor={0:"captain"},
            WC3Poc_FindFreeShip=lambda _:self.key,WC3PocUiPage=defaultdict(lambda:None),
            WC3PocNativeCommissionActor=defaultdict(lambda:None),
            AddItemToStock=lambda *_:None,CreateUnit=self.launch,WC3Poc_SkinSpawn=lambda kind,v,*args:self.launch(*args))
        self.g["WC3PocShip"]=defaultdict(lambda:None)
        for name in ("Site","Kind","Key"):self.g["WC3PocNativeCommission"+name]=defaultdict(int)
        run_functions(self.g,[(ROOT/"src/world_native_contacts.j","WC3Poc_NativeCommission"+n) for n in
                              ("Number","Token","Offered","Clear","Ready","Maintain","Action","Stock")])
        self.click=lambda n,a="captain",s=1:self.g["WC3Poc_NativeCommissionAction"](0,0,s,a,n)

    def launch(self,*args):
        if not self.spawn:return None
        u="ship"+str(len(self.launched));self.launched.append((u,args));return u

    def test_exact_new_hull_real_charge_registration_and_no_first_click_spawn(self):
        self.assertTrue(self.click(3))
        self.assertEqual((self.f.gold,self.f.lumber,self.launched),(2000,300,[]))
        self.assertTrue(self.click(3))
        self.assertEqual((self.f.gold,self.f.lumber,self.f.hp),(1710,265,570))
        self.assertEqual(self.g["WC3PocShip"][1],"ship0")
        self.assertEqual(self.g["WC3PocShipClass"][1],3)
        self.key=2
        self.assertTrue(self.click(3))
        self.assertEqual(len(self.launched),1)

    def test_slot_change_requires_new_quote_and_wrong_customer_denied(self):
        self.click(1)
        self.assertFalse(self.click(1,"other"))
        self.click(1)
        self.key=2
        self.assertTrue(self.click(1))
        self.assertEqual(self.launched,[])
        self.assertTrue(self.click(1))
        self.assertEqual(self.g["WC3PocShip"][2],"ship0")

    def test_closed_blocked_original_access_and_full_registry(self):
        self.click(1);self.f.open=False
        self.assertFalse(self.click(1));self.f.open=True
        self.f.disallow=True;self.assertFalse(self.click(1));self.f.disallow=False
        self.g["WC3PocOriginalYard"][2]="native"
        self.native_access=False;self.assertFalse(self.click(1));self.native_access=True
        self.key=0;self.assertFalse(self.click(1))
        self.assertEqual((self.f.gold,self.launched),(2000,[]))

    def test_failed_launch_real_refund(self):
        self.click(2);self.spawn=False
        self.assertFalse(self.click(2))
        self.assertEqual((self.f.gold,self.f.lumber),(2000,300))
        self.assertIsNone(self.g["WC3PocShip"][1])

    def test_all_generic_specialist_stock_ports_and_no_more_than_four(self):
        records=[]
        self.g["AddItemToStock"]=lambda contact,raw,*_:records.append(raw)
        seen=set()
        for port in PORTS:
            records.clear()
            self.g["WC3Poc_NativeCommissionStock"]("smith",port)
            expected=[n for n in (1,2,3) if self.g["WC3Poc_Shipyard"](port,n)]
            expected.extend(n for n,p in ((4,8),(5,6),(6,4)) if p==port)
            self.assertEqual(records,["ZQN"+str(n) for n in expected])
            self.assertLessEqual(len(records),4);seen.update(records)
        self.assertEqual(seen,{"ZQN"+str(n) for n in range(1,7)})

    def test_specialist_requirements_and_real_variant(self):
        self.f.near=8;self.g["WC3PocWorldPort"][1]=8
        self.g["WC3PocPortRespect"][8]=6
        self.assertFalse(self.click(4))
        self.g["WC3PocPortRespect"][8]=7
        self.assertTrue(self.click(4));self.assertTrue(self.click(4))
        self.assertEqual((self.g["WC3PocShipVariant"][1],self.f.gold,self.f.lumber),(4,1600,252))
        self.assertFalse(self.click(5))
        self.assertFalse(self.click(6))

    def test_guardship_date_research_and_service_gates(self):
        self.f.near=4;self.g["WC3PocWorldPort"][1]=4
        self.g["WC3PocPortRespect"][4]=10
        self.g["WC3PocResearchStage"][0]=3
        self.g["WC3PocBranchStudyDone"][7]=True
        self.g["WC3PocSeaDrills"][0]=2
        self.assertFalse(self.click(6))
        self.g["udg_Date"][0]=1665
        self.assertTrue(self.click(6));self.assertTrue(self.click(6))
        self.assertEqual((self.g["WC3PocShipVariant"][1],self.f.gold,self.f.lumber),(6,1460,228))
