from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class CareerRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.g = g = {"WC3Poc"+name: defaultdict(int) for name in (
            "CareerPath CareerStage CareerCharterPaid CareerSupplyAfter CareerRecognitionExtended "
            "CrewPort CrewOath ExploreCharted MarketOffer OfferCap PoliticalOwner PortRespect "
            "WarehouseCount WarehouseGood WarehouseOrigin WarehouseBasis MarketDemand CompanyRations "
            "FactionSeat CoastalWar RecognitionUntil SurveyDone"
        ).split()}
        g["WC3PocCareerHero"] = defaultdict(lambda: None)
        g["WC3PocCrewUnit"] = {1:"hero"}
        g["WC3PocCompanyUnit"] = defaultdict(lambda: None)
        g["WC3PocCrewPort"][1] = 1
        g["WC3PocCrewOath"][1] = True
        g["WC3PocCrewCount"] = 4
        g["WC3PocCouncilRounds"] = 10
        self.live = {"owner":0,"hero":True,"level":90,"hero_port":1,"closed":set()}
        self.wallet = [400,100]
        self.payments = []
        self.cared = []
        def own(u):
            return self.live["owner"] if u=="hero" else 0
        def pay(_p, gold, wood):
            if self.wallet[0] < gold or self.wallet[1] < wood:
                return False
            self.wallet[0]-=gold
            self.wallet[1]-=wood
            self.payments.append((gold,wood))
            return True
        g.update(
            Player=int, PLAYER_STATE_RESOURCE_GOLD=1, GetPlayerState=lambda _p,_r:self.wallet[0], GetHeroLevel=lambda _:self.live["level"], GetUnitTypeId=lambda u:int(bool(u)),
            WC3Poc_CrewAlive=lambda u,p:own(u)==p and (self.live["hero"] if u=="hero" else bool(u)),
            IsUnitType=lambda *_:True, UNIT_TYPE_HERO=1, IsUnitLoaded=lambda _:False,
            IsUnitHidden=lambda _:False, IsUnitIllusion=lambda _:False,
            WC3Poc_FindPortMatching=lambda _p,u,target:target if (self.live["hero_port"] if u=="hero" else 2)==target else 0,
            WC3Poc_PoliticalTradeOpen=lambda _p,port:port not in self.live["closed"],
            WC3Poc_WarehouseAccess=lambda *_:True, WC3Poc_StoryCost=pay, WC3Poc_Say=lambda *_:None,
            WC3Poc_DoctrineLandApply=lambda *a:self.cared.append(a),
            WC3Poc_RecognitionLeft=lambda i,f:max(0,g["WC3PocRecognitionUntil"][i*16+f]-g["WC3PocCouncilRounds"]),
        )
        funcs = ("CareerLive","CareerEnroll","CareerDutyPort","CareerDutyAvailable","CareerDuty",
                 "CareerDepotTarget","CareerCharterGood","CareerCharterOrigin","CareerReceipt","CareerTerms","CareerReward")
        run_functions(g,[(SRC/"progression.j","WC3Poc_"+name) for name in funcs] +
                      [(SRC/"warehouse.j","WC3Poc_Warehouse"+name) for name in
                       ("Row","KindCount","Remove","Spend")])
        self.enroll,self.duty,self.receipt,self.reward=(g["WC3Poc_Career"+name] for name in
                                                       ("Enroll","Duty","Receipt","Reward"))

    def store(self, port, good, origin, basis=12):
        g=self.g
        row=port
        slot=row*8+g["WC3PocWarehouseCount"][row]
        g["WC3PocWarehouseCount"][row]+=1
        g["WC3PocWarehouseGood"][slot]=good
        g["WC3PocWarehouseOrigin"][slot]=origin
        g["WC3PocWarehouseBasis"][slot]=basis

    def test_navigator_after_cap_rejects_wrong_actor_and_duplicate_receipt(self):
        g=self.g
        self.live["level"]=89
        self.assertFalse(self.enroll(0,0,1,"hero",1))
        self.live["level"]=90
        g["WC3PocCrewOath"][1]=False
        self.assertFalse(self.enroll(0,0,1,"hero",1))
        g["WC3PocCrewOath"][1]=True
        self.assertTrue(self.enroll(0,0,1,"hero",1))
        self.assertFalse(self.enroll(0,0,1,"hero",2))
        self.live["level"]=100
        for stage, port in enumerate((6,5,11)):
            self.live["hero_port"]=port
            self.assertFalse(self.duty(0,0,1,"hero",port,stage))
            g["WC3PocExploreCharted"][port]=True
            self.assertFalse(self.duty(0,0,1,"substitute",port,stage))
            self.assertTrue(self.duty(0,0,1,"hero",port,stage))
            self.assertFalse(self.duty(0,0,1,"hero",port,stage))
        self.assertEqual(g["WC3PocCareerStage"][1],3)
        for port in (2,5):
            self.live["hero_port"]=port
            g["WC3PocMarketDemand"][port*16+4]=2
            self.store(port,4,port)
            self.store(port,4,6)
            receipt=self.receipt(0,0,1,"hero",port)
            self.assertEqual(receipt,2)
            self.assertFalse(self.reward(0,0,1,"hero",port,receipt,13,None))
            self.assertTrue(self.reward(0,0,1,"hero",port,receipt,12,None))
            self.store(port,4,6)
            self.assertFalse(self.reward(0,0,1,"hero",port,receipt,12,None))
            self.assertEqual(g["WC3PocWarehouseOrigin"][port*8],port)
            self.assertEqual(g["WC3PocMarketDemand"][port*16+4],1)
        self.assertEqual(self.payments,[(-38,0),(-38,0)])

    def test_actual_survey_circuits_unlock_distinct_local_navigator_charters(self):
        g=self.g
        self.assertTrue(self.enroll(0,0,1,"hero",1))
        for stage,port in enumerate((6,5,11)):
            self.live["hero_port"]=port
            g["WC3PocExploreCharted"][port]=True
            self.assertTrue(self.duty(0,0,1,"hero",port,stage))
        # Prepare real legal lots at the distinct destinations. Both need
        # a physical cutter's completed return circuit, not just charting.
        for port,good,origin in ((8,2,2),(11,6,8)):
            g["WC3PocMarketDemand"][port*16+good]=2
            self.store(port,good,port) # wrong origin
            self.store(port,good,origin)
            self.live["hero_port"]=port
            self.assertEqual(self.receipt(0,0,1,"hero",port),0)
        for name in ("SurveySerial SurveyCourse SurveyKey SurveyHull SurveyOutbound SurveySecond Ship ShipSelected ShipClass ShipVariant ShipFreight BranchStudyDone").split():
            g["WC3Poc"+name]=defaultdict(int)
        g["WC3PocShip"][1]="cutter"
        g["WC3PocShipSelected"][0]=1
        g["WC3PocShipClass"][1]=2
        g["WC3PocShipVariant"][1]=5
        g["WC3PocBranchStudyDone"].update({2:True,7:True,10:True})
        g["WC3PocExploreCharted"].update({2:True,5:True,6:True,8:True,11:True})
        position=[6]; service=[]
        g.update(I2S=str, GetPlayerId=int, GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:100,
                 WC3Poc_CoastalHonor=lambda *_:False,WC3Poc_ShipAssigned=lambda *_:False,
                 WC3Poc_ExactVesselPort=lambda *_:position[0], WC3PocPortName=defaultdict(str),
                 WC3PocBranchStudyName=defaultdict(str),WC3PocBranchStudyPort=defaultdict(int),
                 WC3Poc_VeteranUpdate=lambda k:service.append(k))
        run_functions(g,[(SRC/"survey.j","WC3Poc_"+n) for n in
                         ("SurveyStop","SurveyNext","SurveyHullValid","SurveyCancel","SurveyGold","SurveyStart","SurveyCheck")]+
                      [(SRC/"naval.j","WC3Poc_ConvoyService")])
        start,check=g["WC3Poc_SurveyStart"],g["WC3Poc_SurveyCheck"]
        for course,stop in ((1,5),(2,8),(3,11)):
            self.assertTrue(start(0,0,course))
            position[0]=stop; self.assertTrue(check(0,0))
            if course==2:
                self.live["hero_port"]=8
                self.assertEqual(self.receipt(0,0,1,"hero",8),0)
            if course==3:
                position[0]=2;self.assertTrue(check(0,0))
                self.live["hero_port"]=11
                self.assertEqual(self.receipt(0,0,1,"hero",11),0)
            position[0]=6;self.assertTrue(check(0,0))
        self.assertEqual(g["WC3PocShipFreight"][1],4)
        self.assertEqual(service,[1,1,1,1])
        for port,good in ((8,2),(11,6)):
            self.live["hero_port"]=port
            self.assertEqual(self.receipt(0,0,1,"hero",port),2)
            self.assertFalse(self.reward(0,0,1,"hero",port,1,12,None))
            self.assertTrue(self.reward(0,0,1,"hero",port,2,12,None))
            self.assertFalse(self.reward(0,0,1,"hero",port,2,12,None))
            self.assertEqual(g["WC3PocMarketDemand"][port*16+good],1)
            self.assertEqual(g["WC3PocWarehouseCount"][port],1)
            self.assertEqual(g["WC3PocWarehouseOrigin"][port*8],port)
        self.assertEqual(g["WC3PocShipFreight"][1],4)
        self.assertEqual(self.payments,[(30,4),(50,6),(75,10),(-38,0),(-38,0)])

    def test_quartermaster_uses_exact_company_pays_once_and_uses_real_rice(self):
        g=self.g
        self.assertTrue(self.enroll(0,0,1,"hero",2))
        for stage, port in enumerate((1,2,8)):
            self.live["hero_port"]=port
            self.store(port,1,port)
            k=port*16+1
            g["WC3PocOfferCap"][k]=1
            self.assertTrue(self.duty(0,0,1,"hero",port,stage))
            self.assertEqual(g["WC3PocMarketOffer"][k],1)
            self.assertEqual(g["WC3PocWarehouseCount"][port],0)
        self.live["hero_port"]=2
        g["WC3PocCompanyUnit"].update({1:"first",2:"second",3:"distant"})
        g["WC3PocCompanyRations"].update({1:5,2:6,3:3})
        self.store(2,1,2)
        self.assertEqual(self.receipt(0,0,1,"hero",2),1)
        eligible=g["WC3Poc_CareerDepotTarget"]
        self.assertTrue(eligible(0,0,1,"hero",2,2))
        self.assertFalse(eligible(0,0,1,"hero",2,9))
        g["WC3PocCompanyUnit"][2]="replacement"
        self.assertFalse(self.reward(0,0,1,"hero",2,2,6,"second"))
        self.assertFalse(self.reward(0,0,1,"hero",2,2,5,"replacement"))
        self.live["hero_port"]=1
        self.assertFalse(self.reward(0,0,1,"hero",2,2,6,"replacement"))
        self.live["hero_port"]=2
        before=g["WC3Poc_FindPortMatching"]
        g["WC3Poc_FindPortMatching"]=lambda p,u,port:0 if u=="replacement" else before(p,u,port)
        self.assertFalse(self.reward(0,0,1,"hero",2,2,6,"replacement"))
        g["WC3Poc_FindPortMatching"]=before
        self.assertTrue(self.reward(0,0,1,"hero",2,2,6,"replacement"))
        self.assertEqual([g["WC3PocCompanyRations"][1],g["WC3PocCompanyRations"][2]],[5,10])
        self.store(2,1,2)
        self.assertFalse(self.reward(0,0,1,"hero",2,1,5,"first"))
        self.assertEqual(self.payments,[(18,0)])
        self.assertEqual(g["WC3PocWarehouseCount"][2],1)
        self.assertEqual(self.cared,[(0,2)])
        g["WC3PocCouncilRounds"]+=2
        self.assertFalse(eligible(0,0,1,"hero",2,2))
        self.assertTrue(self.reward(0,0,1,"hero",2,1,5,"first"))
        self.assertEqual(g["WC3PocCompanyRations"][1],9)

    def test_envoy_prices_permission_and_binds_real_recognition_term(self):
        g=self.g
        self.assertTrue(self.enroll(0,0,1,"hero",3))
        for stage, port in enumerate((2,6,7)):
            self.live["hero_port"]=port
            g["WC3PocPoliticalOwner"][port]=stage+2
            g["WC3PocFactionSeat"][stage+2]=port
            g["WC3PocPortRespect"][port]=5
            self.live["closed"].add(port)
            self.assertFalse(self.duty(0,0,1,"hero",port,stage))
            self.live["closed"].clear()
            self.assertTrue(self.duty(0,0,1,"hero",port,stage))
            self.assertEqual(g["WC3PocPortRespect"][port],6)
        self.live["hero_port"]=2
        g["WC3PocFactionSeat"][2]=2
        self.assertEqual(self.receipt(0,0,1,"hero",2),0)
        g["WC3PocRecognitionUntil"][2]=13
        self.assertEqual(self.receipt(0,0,1,"hero",2),2)
        self.assertFalse(self.reward(0,0,1,"hero",2,2,12,None))
        self.live["owner"]=1
        self.assertFalse(self.reward(0,0,1,"hero",2,2,13,None))
        self.live["owner"]=0
        self.assertTrue(self.reward(0,0,1,"hero",2,2,13,None))
        self.assertEqual(g["WC3PocRecognitionUntil"][2],17)
        self.assertFalse(self.reward(0,0,1,"hero",2,2,17,None))
        self.assertEqual(self.payments,[(8,0),(8,0),(8,0),(24,4)])


    def test_depot_duty_preview_is_read_only_and_commit_rechecks_capacity(self):
        g=self.g
        self.assertTrue(self.enroll(0,0,1,"hero",2))
        available=g["WC3Poc_CareerDutyAvailable"]
        g["WC3PocOfferCap"][17]=1
        self.assertFalse(available(0,0,1,"hero",1,0))
        self.store(1,1,1)
        self.assertTrue(available(0,0,1,"hero",1,0))
        self.assertEqual((g["WC3PocWarehouseCount"][1],g["WC3PocCareerStage"][1]),(1,0))
        g["WC3PocMarketOffer"][17]=1
        self.assertFalse(self.duty(0,0,1,"hero",1,0))
        self.assertEqual((g["WC3PocWarehouseCount"][1],g["WC3PocCareerStage"][1]),(1,0))
        g["WC3PocMarketOffer"][17]=0
        self.assertTrue(self.duty(0,0,1,"hero",1,0))
        self.assertEqual((g["WC3PocWarehouseCount"][1],g["WC3PocCareerStage"][1]),(0,1))
