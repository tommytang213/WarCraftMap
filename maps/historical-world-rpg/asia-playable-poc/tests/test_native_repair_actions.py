from collections import defaultdict
from pathlib import Path
import unittest
import test_original_ship_dock as original
from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1]

class NativeRepairTests(unittest.TestCase):
    def setUp(self):
        self.f = original.OriginalShipDockTests()
        self.f.setUp()
        self.g=self.f.s
        self.messages=[]
        self.site_live=True
        self.g.update(WC3PocWorldPort=defaultdict(int,{1:1,2:1,3:1}),
                      WC3PocWorldRole=defaultdict(int,{1:3,2:3,3:2}), WC3PocWorldYard=3,
                      WC3PocWorldSite={1:"yard",2:"second yard",3:"wharf"},
                      WC3PocCivicSelectionCount={0:1},WC3PocCivicWoodActor={0:"yard"},
                      WC3PocUiPage=defaultdict(lambda:None),
                      WC3Poc_WorldActorAllowed=lambda p,s,u:self.site_live and s in (1,2) and self.f.owner.get(u)==p and self.f.distance<=32400,
                      WC3Poc_Say=lambda p,msg:self.messages.append(msg))
        self.g["WC3PocShipClass"][1]=1
        for f in ("Site","Damage","Gold","Wood"):
            self.g["WC3PocNativeRepair"+f]=defaultdict(int)
        self.g["WC3PocNativeRepairHull"]=defaultdict(lambda:None)
        run_functions(self.g,[(ROOT/"src/world_native_contacts.j","WC3Poc_NativeRepair"+name) for name in ("Clear","Key","Maintain","Action")])
        self.click=self.g["WC3Poc_NativeRepairAction"]
        self.tick=self.g["WC3Poc_NativeRepairMaintain"]

    def test_exact_original_repair_no_registration_or_charge_until_confirmation(self):
        self.assertTrue(self.click(0,0,1,"original"))
        self.assertEqual(self.f.costs,[])
        self.assertNotIn(7,self.g["WC3PocShip"])
        self.assertEqual(self.g["WC3PocNativeRepairGold"][0],11)
        self.assertEqual(self.g["WC3PocNativeRepairWood"][0],2)
        self.assertTrue(self.click(0,0,1,"original"))
        self.assertEqual(self.f.life,150)
        self.assertEqual(self.f.costs,[(0,11,2)])
        self.assertTrue(self.click(0,0,1,"original"))
        self.assertEqual(len(self.f.costs),1)

    def test_commissioned_ship_uses_real_shared_repair(self):
        self.assertTrue(self.click(0,0,1,"fleet"))
        self.assertTrue(self.click(0,0,1,"fleet"))
        self.assertEqual(self.f.costs,[(0,11,2)])
        self.assertEqual(self.f.life,150)
        self.assertEqual(self.g["WC3PocShipSelected"][0],1)

    def test_new_damage_and_price_require_new_confirmation(self):
        self.click(0,0,1,"original")
        self.f.life=70
        self.assertTrue(self.click(0,0,1,"original"))
        self.assertEqual(self.f.costs,[])
        self.g["WC3Poc_OriginalYardRepairDiscount"]=lambda *_:2
        self.assertTrue(self.click(0,0,1,"original"))
        self.assertEqual(self.f.costs,[])
        self.assertTrue(self.click(0,0,1,"original"))
        self.assertEqual(self.f.costs,[(0,10,2)])

    def test_closed_site_combat_motion_and_freight_deny_second_click(self):
        for field in ("closed","in_combat","moving"):
            self.assertTrue(self.click(0,0,1,"original"))
            setattr(self.f,field,True)
            self.assertFalse(self.click(0,0,1,"original"))
            setattr(self.f,field,False)
        self.click(0,0,1,"original")
        self.g["WC3PocDispatchActive"][0]=1
        self.g["WC3PocDispatchCarrier"][0]="original"
        self.assertFalse(self.click(0,0,1,"original"))
        self.assertEqual(self.f.costs,[])

    def test_switch_yard_or_hull_does_not_accept_stale_quote(self):
        self.click(0,0,1,"original")
        self.g["WC3PocCivicWoodActor"][0]="second yard"
        self.assertTrue(self.click(0,0,2,"original"))
        self.assertTrue(self.click(0,0,2,"fleet"))
        self.assertEqual(self.f.costs,[])
        self.assertTrue(self.click(0,0,2,"fleet"))
        self.assertEqual(self.f.costs,[(0,11,2)])

    def test_selection_invalidation_and_insufficient_funds(self):
        self.click(0,0,1,"original")
        self.g["WC3PocCivicWoodActor"][0]="wharf"
        self.tick(0,0)
        self.g["WC3PocCivicWoodActor"][0]="yard"
        self.assertTrue(self.click(0,0,1,"original"))
        self.assertEqual(self.f.costs,[])
        self.g["WC3Poc_StoryCost"]=lambda *_:False
        self.assertFalse(self.click(0,0,1,"original"))
        self.assertEqual(self.f.life,94)
        self.assertEqual(self.g["WC3PocNativeRepairSite"][0],0)

    def test_selection_event_cancels_quotes_before_next_tick(self):
        self.click(0,0,1,"original")
        self.g.update(WC3PocNativeBagSite={0:2},WC3PocNativeBagHero={0:"captain"},WC3PocNativeStudySite={0:0},WC3Poc_NativeStudyClear=lambda *_:None)
        for f in ("Number","Prior","Price"):
            self.g["WC3PocNativeBag"+f]=defaultdict(int)
        self.g.update(WC3PocNativeMusterSite=defaultdict(int), WC3PocNativeMusterActor=defaultdict(lambda:None), WC3Poc_NativeMusterClear=lambda *_:None, WC3PocNativeMarketSite=defaultdict(int), WC3PocNativeMarketHull=defaultdict(lambda:None), WC3Poc_NativeMarketClear=lambda *_:None, WC3PocNativeBookSite=defaultdict(int), WC3PocNativeBookHull=defaultdict(lambda:None), WC3Poc_NativeBookClear=lambda *_:None)
        self.g.update(WC3PocNativeCommissionSite=defaultdict(int),WC3PocNativeCommissionActor=defaultdict(lambda:None),WC3Poc_NativeCommissionClear=lambda *_:None,
                      WC3PocNativeQuestSite=defaultdict(int),WC3PocNativeQuestActor=defaultdict(lambda:None),WC3Poc_NativeQuestClear=lambda *_:None,
                      WC3PocNativeCivicSite=defaultdict(int),WC3PocNativeCivicActor=defaultdict(lambda:None),WC3Poc_NativeCivicClear=lambda *_:None)
        run_functions(self.g,[(ROOT/"src/world_native_contacts.j",n) for n in
                              ("WC3Poc_NativeBagClear","WC3Poc_NativeQuoteSelect")])
        select=self.g["WC3Poc_NativeQuoteSelect"]
        select(0,"yard")
        self.assertEqual(self.g["WC3PocNativeRepairSite"][0],1)
        self.assertEqual(self.g["WC3PocNativeBagSite"][0],0)
        select(0,"wharf")
        self.assertEqual(self.g["WC3PocNativeRepairSite"][0],0)
        self.assertTrue(self.click(0,0,1,"original"))
        self.assertEqual(self.f.costs,[])

    def test_invalid_target_and_occupied_original_slot_denied(self):
        for args in ((0,0,1,"other"),(0,0,1,"shore"),(0,0,3,"original"),(1,0,1,"original")):
            self.assertFalse(self.click(*args))
        self.click(0,0,1,"original")
        self.g["WC3PocShip"][7]="fleet2"
        self.g["WC3PocPatrolPort"][0]=1
        self.g["WC3PocPatrolShip"][0]=7
        self.assertFalse(self.click(0,0,1,"original"))
        self.assertEqual(self.f.costs,[])
        self.assertEqual(self.g["WC3PocShip"][7],"fleet2")
