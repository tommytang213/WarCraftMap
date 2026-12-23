from collections import defaultdict
from pathlib import Path
import unittest
from test_native_repair_actions import NativeRepairTests
from jass_subset import run_functions
from native_ship_orders import SHIP_ORDERS

ROOT=Path(__file__).resolve().parents[1];SRC=ROOT/"src"

class NativeShipOrderTests(unittest.TestCase):
    def setUp(self):
        self.r=NativeRepairTests();self.r.setUp();self.g=self.r.g;self.f=self.r.f
        g=self.g
        self.raw={"fleet":"ZHS2","original":"o005","other":"o001"}
        self.f.owner["other"]=0
        self.ability=defaultdict(set,{"original":{"ZQ02","A029","A008","S000","Slo3","Sdro"},"other":{"A029","A008","S000","Slo3","Sdro"}})
        self.order_accepted=True;self.saved=True;self.capacity=16;self.spawned=[];self.removed=[]
        self.g["WC3PocCivicWoodActor"][0]="fleet"
        self.g["WC3PocShipClass"][1]=2
        self.g["WC3PocShip"]=defaultdict(lambda:None,self.g["WC3PocShip"])
        fields="PatrolCleared PatrolRaider PatrolAuthority PatrolIssuer PatrolJurisdiction PatrolLetter PatrolSeconds PatrolRaid PatrolCampaign PatrolPublicWatch Steward PoliticalPressure PiracyRiskUntil Allegiance PoliticalOwner LetterSerial CoastalWar FactionCampaignGoal CampaignChallenger PortRoadsteadX PortRoadsteadY FactionSeaService MarketOffer Cargo LotIllicit LotBasis LotOrigin SurveyCourse SurveySerial SurveyKey SurveyOutbound SurveySecond SurveyDone ShipVariant ShipFreight PirateRaidSpent PortBerthX PortBerthY NativeShipSurveySerial NativeShipSurveyCourse".split()
        for f in fields:g["WC3Poc"+f]=defaultdict(int)
        g["WC3PocSurveyHull"]=defaultdict(lambda:None)
        g["WC3PocNativeShipSurveyActor"]=defaultdict(lambda:None)
        g["WC3PocNativeShipEscortMarker"]=defaultdict(lambda:None)
        self.survey_port=1;self.pings=[]
        g["WC3PocEscortAssignment"]=defaultdict(int)
        g["WC3PocImportEscortHull"]=defaultdict(lambda:None)
        g["WC3PocImportShip"]=defaultdict(lambda:None)
        g["WC3Poc_ImportEscortValid"]=lambda n:True
        g["WC3Poc_ImportLive"]=lambda u:u is not None
        g["WC3PocCoastalWar"][0]=2;g["WC3PocFactionCampaignGoal"][2]=1
        g.update(WC3PocWorldLive=True,WC3PocNativeShipOrderRegistry={},WC3PocNativeHullRegistry={},WC3PocStarterHull={0:"original"},
            GetUnitTypeId=lambda u:self.raw.get(u,0),GetUnitAbilityLevel=lambda u,a:int(a in self.ability[u]),
            GetHandleId=str,LoadUnitHandle=lambda h,k,c:h.get((k,c)),SaveUnitHandle=self.save,RemoveSavedHandle=lambda h,k,c:h.pop((k,c),None),
            UnitAddAbility=lambda u,a:not self.ability[u].add(a),UnitRemoveAbility=lambda u,a:self.ability[u].discard(a),
            WC3Poc_PortVisitorValid=lambda u:u in self.raw and self.f.life>0.405,
            IsUnitType=lambda *_:False,UNIT_TYPE_HERO="hero",IsUnitIllusion=lambda _:False,
            WC3Poc_ImportOriginalEscortActive=lambda *_:False,WC3Poc_OriginalWarship=lambda u:self.raw.get(u) in ("h01M","h01N","h01R","h01S","h01U","h01X"),WC3Poc_ExactVesselPort=lambda p,u:self.survey_port,
            WC3PocPortName=defaultdict(lambda:"harbor"),PingMinimapForPlayer=lambda *a:self.pings.append(a),
            WC3Poc_WorldServiceYardSite=lambda p,port,u:1,
            OrderId=lambda x:next((n+1 for n,r in enumerate(SHIP_ORDERS) if r[4]==x),0),
            WC3Poc_HoldCapacity=lambda *_:self.capacity,WC3PocMarketGoods=6,
            UnitInventorySize=lambda _:0,UnitItemInSlot=lambda *_:None,GetItemName=str,WC3Poc_OriginalShipPhysicalLots=lambda *_:0,
            WC3Poc_Manifest=lambda *_:None,WC3Poc_StarterSailingLead=lambda *_:True,
            PLAYER_NEUTRAL_AGGRESSIVE=15,WC3PocFactionGuardDamagePerService=1.0,WC3PocCouncilRounds=10,
            WC3Poc_PatrolAuthorityNow=lambda *_:1,WC3Poc_ScreenValid=lambda *_:True,IsPlayerEnemy=lambda *_:True,
            WC3Poc_EffectiveService=float,CreateUnit=self.spawn,RemoveUnit=self.removed.append,
            BlzSetUnitName=lambda *_:None,BlzSetUnitMaxHP=lambda *_:None,BlzSetUnitBaseDamage=lambda *_:None,
            IssueTargetOrder=lambda *_:self.order_accepted,WC3Poc_OriginalScreenReady=lambda *_:True,
            WC3Poc_ShipSpecial=lambda p,i,k,port:self.special.append((p,i,k,port)) or True,
            GetTriggerPlayer=lambda:0,GetTriggerUnit=lambda:"fleet",GetSpellAbilityId=lambda:"ZOS1")
        self.special=[]
        run_functions(g,[(SRC/"world_services.j","WC3Poc_"+n) for n in ("WorldHelmSlot","WorldHullReadReady","WorldHullReport")]+
            [(SRC/"world_native_hulls.j","WC3Poc_NativeHull"+n) for n in ("Compatible","Attach")]+
            [(SRC/"merchant.j","WC3Poc_"+n) for n in ("LotBase","HasIllicitPrefix")]+
            [(SRC/"naval.j","WC3Poc_"+n) for n in ("ShipTransfer","ShipCargoOrder","PublicWatchReady","ShipPatrol","ShipScreen","RaidEligible","ShipRaid","ConvoyService")]+
            [(SRC/"survey.j","WC3Poc_"+n) for n in ("SurveyStop","SurveyNext","SurveyHullValid","SurveyCancel","SurveyCheck")]+
            [(SRC/"routes.j","WC3Poc_RoutePing")]+
            [(SRC/"world_native_ship_orders.j","WC3Poc_NativeShip"+n) for n in ("Commissioned","OrderBaseReady","EscortMarkerEligible","EscortMarkerClear","EscortMarkerSync","EscortMarkerCast","OrderAttach","OrderReady","SurveyClear","SurveyReady","SurveySelect","SurveyMaintain","SurveyAction","OrderAction","OrderCast")])
        self.attach=lambda u="fleet":g["WC3Poc_NativeShipOrderAttach"](0,0,u)
        self.click=lambda n,u="fleet":g["WC3Poc_NativeShipOrderAction"](0,0,u,"ZOS"+str(n))
        self.assertTrue(self.attach())
    def save(self,h,k,c,u):
        if not self.saved:return False
        h[k,c]=u;return True
    def spawn(self,*args):
        self.spawned.append(args);return "raider"
    def test_actual_report_does_not_bind_or_open_panel(self):
        self.assertTrue(self.click(1));self.assertEqual(self.g["WC3PocShipSelected"][0],0)
        self.assertEqual(self.f.costs,[])
        self.g["WC3PocCivicWoodActor"][0]="original"
        self.assertTrue(self.click(1,"original"));self.assertIsNone(self.g["WC3PocShip"][7])
    def test_actual_bind_and_unbind_exact_empty_hold(self):
        self.assertTrue(self.click(2));self.assertEqual(self.g["WC3PocPreferredCarrier"][0],"fleet")
        self.assertTrue(self.click(4));self.assertIsNone(self.g["WC3PocPreferredCarrier"][0])
        self.g["WC3PocCargoUsed"][0]=1
        self.assertFalse(self.click(2))
    def test_actual_transfer_preserves_lot_and_required_capacity(self):
        g=self.g;g["WC3PocCarrier"][0]="other";g["WC3PocCargoUsed"][0]=2;g["WC3PocCargo"][1]=2
        base=g["WC3Poc_LotBase"](0,1);g["WC3PocLotBasis"][base]=9
        self.capacity=1;self.assertFalse(self.click(3));self.capacity=16
        self.assertTrue(self.click(3));self.assertEqual((g["WC3PocCarrier"][0],g["WC3PocCargoUsed"][0],g["WC3PocLotBasis"][base]),("fleet",2,9))
        self.assertFalse(self.click(3))
    def test_actual_original_repair_exact_quote_in_ship_book(self):
        self.g["WC3PocCivicWoodActor"][0]="original"
        self.assertTrue(self.click(5,"original"));self.assertEqual(self.f.costs,[])
        self.assertTrue(self.click(5,"original"));self.assertEqual((self.f.life,self.f.costs),(150,[(0,11,2)]))
    def test_real_patrol_screen_spawn_and_selected_ship_binding(self):
        self.assertTrue(self.click(6));self.assertEqual((self.g["WC3PocPatrolPort"][0],self.g["WC3PocPatrolShip"][0]),(1,1))
        self.assertFalse(self.click(6));self.assertEqual(len(self.spawned),1)
        self.g["WC3PocPatrolPort"][0]=0
        self.assertTrue(self.click(7));self.assertEqual(len(self.spawned),2)
    def test_specialist_dispatch_exact_registered_hull(self):
        self.assertTrue(self.click(8));self.assertEqual(self.special,[(0,0,1,1)])
        self.g["WC3PocCivicWoodActor"][0]="original";self.assertFalse(self.click(8,"original"))
    def test_escort_mark_only_for_actual_assigned_hull(self):
        g=self.g;g["WC3PocEscortAssignment"][0]=1;g["WC3PocImportEscortHull"][1]="fleet";g["WC3PocImportShip"][1]="convoy"
        g["GetUnitX"]=lambda _:532;g["GetUnitY"]=lambda _:74
        self.assertTrue(self.click(8));self.assertEqual(self.pings,[(0,532,74,5.0)])
        self.assertEqual(self.special,[])
        g["WC3PocImportEscortHull"][1]="other"
        self.assertTrue(self.click(8));self.assertEqual(self.special,[(0,0,1,1)])
        self.assertEqual(len(self.pings),1)
    def test_original_ship_native_marker_cleanup_and_exact_assignment(self):
        g=self.g;self.raw["original"]="h01R"
        self.ability["original"]={"A09U","A02W","S002","Slo3","Sdro"}
        g["WC3PocCivicWoodActor"][0]="original"
        g["WC3PocEscortAssignment"][0]=1;g["WC3PocImportEscortHull"][1]="original";g["WC3PocImportShip"][1]="convoy"
        g["WC3Poc_ImportOriginalEscortActive"]=lambda i,u:g["WC3PocEscortAssignment"][i]==1 and u=="original"
        g["GetUnitX"]=lambda _:543;g["GetUnitY"]=lambda _:75
        self.assertTrue(self.attach("original"));self.assertIn("ZOS8",self.ability["original"]);self.assertNotIn("ZQ02",self.ability["original"])
        self.assertTrue(self.click(8,"original"));self.assertEqual(self.pings,[(0,543,75,5.0)])
        g["WC3PocEscortAssignment"][0]=0
        self.assertFalse(self.click(8,"original"))
        g["WC3Poc_NativeShipSurveyMaintain"](0,0)
        self.assertNotIn("ZOS8",self.ability["original"])
        self.assertEqual(self.ability["original"],{"A09U","A02W","S002","Slo3","Sdro"})
        g["WC3PocEscortAssignment"][0]=1;self.assertTrue(self.attach("original"))
        g["WC3Poc_NativeShipSurveySelect"](0,"other");self.assertNotIn("ZOS8",self.ability["original"])
        self.ability["original"].add("ZOS8")
        self.assertFalse(self.attach("original")) # never claim an unknown ability
        self.assertFalse(self.click(8,"original"))
        self.assertIn("ZOS8",self.ability["original"])
    def test_captured_unregistered_and_multiselect_reject(self):
        self.f.owner["fleet"]=1
        self.assertFalse(self.click(2));self.f.owner["fleet"]=0
        self.g["WC3PocCivicSelectionCount"][0]=2
        self.assertFalse(self.click(2));self.g["WC3PocCivicSelectionCount"][0]=1
        self.g["WC3PocShip"][1]=None;self.assertFalse(self.click(2))
        self.assertFalse(self.attach());self.assertNotIn("ZQ02",self.ability["fleet"])
    def test_actual_acquired_hull_uses_same_native_slot(self):
        self.g["WC3PocCivicWoodActor"][0]="other"
        self.assertTrue(self.g["WC3Poc_NativeHullAttach"](0,0,"other"))
        self.assertTrue(self.click(1,"other"))
        self.ability["other"].add("A09U");self.assertFalse(self.click(1,"other"))
    def test_native_event_and_other_ui_dialog_guard(self):
        self.g["WC3Poc_NativeShipOrderCast"]()
        self.g["WC3PocUiPage"][0]="unrelated dialog";self.assertFalse(self.click(2))
        self.assertEqual(self.g["WC3PocShipSelected"][0],0)

    def active_survey(self):
        g=self.g;g["WC3PocShipVariant"][1]=5;g["WC3PocSurveyHull"][0]="fleet"
        g["WC3PocSurveyCourse"][0]=1;g["WC3PocSurveyKey"][0]=1;g["WC3PocSurveySerial"][0]=1

    def test_selected_cutter_marks_then_records_actual_legs_once(self):
        self.active_survey()
        self.survey_port=6
        self.assertTrue(self.click(9));self.assertEqual(len(self.pings),1)
        self.assertFalse(self.g["WC3PocSurveyOutbound"][0])
        self.survey_port=5;self.assertTrue(self.click(9));self.assertTrue(self.g["WC3PocSurveyOutbound"][0])
        self.survey_port=6;self.assertTrue(self.click(9));self.assertTrue(self.g["WC3PocSurveyDone"][1])
        self.assertEqual(self.g["WC3PocShipFreight"][1],1);self.assertFalse(self.click(9))

    def test_abandon_quote_invalidated_by_selection_or_serial(self):
        self.active_survey()
        self.assertTrue(self.click("A"));self.assertEqual(self.g["WC3PocSurveyCourse"][0],1)
        self.g["WC3Poc_NativeShipSurveySelect"](0,"other")
        self.assertTrue(self.click("A"));self.assertEqual(self.g["WC3PocSurveyCourse"][0],1)
        self.g["WC3PocSurveySerial"][0]=2
        self.assertTrue(self.click("A"));self.assertEqual(self.g["WC3PocSurveyCourse"][0],1)
        self.assertTrue(self.click("A"));self.assertEqual(self.g["WC3PocSurveyCourse"][0],0)
        self.assertEqual(self.f.costs,[])

    def test_only_actual_cutter_can_check_or_abandon(self):
        self.active_survey();self.g["WC3PocCivicWoodActor"][0]="original"
        self.assertFalse(self.click(9,"original"));self.assertFalse(self.click("A","original"))
        self.assertEqual(self.g["WC3PocSurveyCourse"][0],1)

    def test_raid_creates_real_shared_encounter_once(self):
        g=self.g;g["WC3Poc_FindPort"]=lambda *_:5;g["WC3PocPoliticalOwner"][5]=2;g["WC3PocMarketOffer"][84]=1
        self.assertTrue(self.click("B"));self.assertEqual(g["WC3PocPatrolShip"][0],1)
        self.assertTrue(g["WC3PocPatrolRaid"][0]);self.assertEqual(len(self.spawned),1)
        self.assertFalse(self.click("B"));self.assertEqual(len(self.spawned),1)
