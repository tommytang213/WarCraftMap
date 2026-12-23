from collections import defaultdict
from pathlib import Path
import unittest
from jass_subset import run_functions
from native_company_controls import BOOK,ORDERS

ROOT=Path(__file__).resolve().parents[1];SRC=ROOT/"src"

class NativeCompanyTests(unittest.TestCase):
    def setUp(self):
        self.g=defaultdict(int)
        g=self.g
        self.ability=defaultdict(set);self.owner={"guard":0,"other":0,"ship":0,"foreign":1}
        self.loc={"guard":1,"other":1,"ship":1,"foreign":1};self.price=16;self.cash=100
        self.loaded=False;self.open=True;self.saved=True;self.added=True
        self.messages=[]
        fields="CompanyUnit CompanyRations CompanySpeed CompanyFieldWork MarketOffer Cargo CargoUsed Carrier DispatchActive DispatchGood DispatchLots LotBasis LotOrigin LotIllicit MerchantProfit MerchantScore WarehouseCount WarehouseGood WarehouseBasis WarehouseOrigin ResearchStage PortRespect Allegiance CoastalWar FactionCampaignGoal PoliticalOwner PoliticalSortieRound PoliticalReliefRound PoliticalPressure FrontSupportRound Steward PiracyRiskUntil HarborWatchAfter HarborWatchPort HarborWatchCompany HarborWatchKey HarborWatchReview CompanyRole CompanyKit CompanyVariant CompanyOfferSupportCost FrontStage FrontSupportKey FrontSupportUnit BranchStudyDone FactionSupplyReserve FrontRationAfter OccupationOwner PortRepairUntil EngineerWorksAfter ScoutReportAfter FrontPostX FrontPostY FrontResistance LocalReserve CourierSupplyAfter FactionSeat WarEpisode FrontAssault FieldSupplySource FieldSupplyTarget FieldSupplyFaction FieldSupplyRival FieldSupplyEpoch FieldSupplyKey FieldSupplyCourier FieldSupplyFront".split()
        for f in fields:g["WC3Poc"+f]=defaultdict(int)
        g["WC3PocCompanyUnit"].update({1:"guard",2:"other"})
        g["WC3PocCompanyRations"].update({1:2,2:2})
        g["WC3PocMarketOffer"][17]=8
        g["WC3PocCompanySpeed"][1]=250
        g["WC3PocMerchantScore"][0]=6
        g["WC3PocNativeCompanyQuoteActor"]=defaultdict(lambda:None)
        g["WC3PocNativeCompanyQuoteFront"]=defaultdict(lambda:None)
        for f in ("Port","Price","Rations","Kind","Target","Epoch","Faction"):g["WC3PocNativeCompanyQuote"+f]=defaultdict(int)
        g.update(WC3PocWorldLive=True,WC3PocNativeCompanyRegistry={},
            WC3PocCivicSelectionCount={0:1,1:1},WC3PocCivicWoodActor={0:"guard",1:"foreign"},
            WC3PocUiPage=defaultdict(lambda:None), WC3PocPortCount=11, WC3PocCouncilRounds=1,
            GetPlayerId=int,GetOwningPlayer=self.owner.get,GetHandleId=str,
            GetUnitTypeId=lambda u:"ZHL1" if u in ("guard","other") else "hfoo",
            WC3Poc_PortVisitorValid=lambda u:u in self.owner and not self.loaded,
            WC3Poc_UsesBerth=lambda u:u=="ship",IsUnitIllusion=lambda _:False,IsUnitHidden=lambda _:False,IsUnitLoaded=lambda _:self.loaded,
            GetUnitAbilityLevel=lambda u,a:int(a in self.ability[u]),UnitAddAbility=self.add,UnitRemoveAbility=lambda u,a:self.ability[u].discard(a),
            LoadUnitHandle=lambda h,k,n:h.get((k,n)),SaveUnitHandle=self.save,RemoveSavedHandle=lambda h,k,n:h.pop((k,n),None),
            OrderId=lambda x:next((n+1 for n,r in enumerate(ORDERS) if r[4]==x),0),
            WC3Poc_CrewAlive=lambda u,p:self.owner.get(u)==p,
            WC3Poc_FindPort=lambda p,u:self.loc.get(u,0),WC3Poc_FindPortMatching=lambda p,u,port:port if self.loc.get(u)==port else 0,
            WC3Poc_PoliticalTradeOpen=lambda p,port:self.open and port>0,WC3Poc_BuyPrice=lambda *a:self.price,WC3Poc_StoryCost=self.pay,
            GetUnitName=str,I2S=str,IMinBJ=min,IMaxBJ=max,GetPlayerTechCount=lambda *_:0,SetUnitMoveSpeed=lambda *_:None,
            WC3Poc_DoctrineLandApply=lambda *_:None,Player=int,R2S=str,udg_KeJiLeiXing=defaultdict(int),WC3Poc_OperatingCompany=lambda k,u,f,p:self.loc.get(u)==p,WC3Poc_FrontAlive=lambda u:bool(u),WC3Poc_RationBurn=lambda _:1,PingMinimapForPlayer=lambda *_:None,WC3PocPortName=defaultdict(lambda:"port"),WC3Poc_Say=lambda p,m:self.messages.append(m),
            WC3PocMerchantRoutes={},LoadInteger=lambda h,k,n:h.get((k,n),0),SaveInteger=lambda h,k,n,v:h.update({(k,n):v}),
            GetTriggerPlayer=lambda:0,GetSpellAbilityId=lambda:"ZOC1",GetTriggerUnit=lambda:"guard")
        run_functions(g,[(SRC/"world_services.j","WC3Poc_WorldCompanySlot")]+
            [(SRC/"merchant.j","WC3Poc_"+n) for n in ("LotBase","LawfulCargoAt","LotUseRange")]+
            [(SRC/"warehouse.j","WC3Poc_Warehouse"+n) for n in ("Row","Access","KindCount","Spend","Remove")]+
            [(SRC/"company.j","WC3Poc_"+n) for n in ("CompanyResupplyGain","CompanyFeed","CompanySupply","CompanyCargoSupply","CompanyStoreSupply","CompanyWarOrder","HarborWatchOrder","CompanyOutfitPrice","CompanyFit","CompanyFrontSupport","FrontRationEligible","FrontRationIssue","EngineerRecovery","CompanySpecial","FieldSupplyCampaign","FieldSupplyPickup","FieldSupplyClear","FieldSupplyDeliver")]+
            [(SRC/"world_native_company.j","WC3Poc_NativeCompany"+n) for n in ("Clear","Compatible","Attach","QuoteSelect","FitReady","PickupReady","Logistics","Maintain","Action","Cast")])
        self.attach=lambda u="guard":g["WC3Poc_NativeCompanyAttach"](0,0,u)
        self.click=lambda n,u="guard":g["WC3Poc_NativeCompanyAction"](0,0,u,"ZOC"+str(n))
        self.assertTrue(self.attach())

    def add(self,u,a):
        if not self.added:return False
        self.ability[u].add(a);return True

    def save(self,h,k,n,u):
        if not self.saved:return False
        h[k,n]=u;return True
    def pay(self,p,gold,lumber):
        if self.cash<gold:return False
        self.cash-=gold;return True

    def test_real_market_quote_and_exact_company_cash_rations(self):
        self.assertTrue(self.click(1));self.assertEqual(self.cash,100)
        self.price=19;self.assertTrue(self.click(1));self.assertEqual(self.cash,100)
        self.assertTrue(self.click(1));self.assertEqual(self.cash,81)
        self.assertEqual((self.g["WC3PocCompanyRations"][1],self.g["WC3PocCompanyRations"][2],self.g["WC3PocMarketOffer"][17]),(7,2,7))
        self.assertFalse(self.click(1))

    def test_transfer_selection_and_captured_ability_cannot_act(self):
        self.click(1)
        self.g["WC3PocCivicWoodActor"][0]="other"
        self.g["WC3Poc_NativeCompanyQuoteSelect"](0,"other")
        self.assertFalse(self.click(1))
        self.assertTrue(self.attach("other"))
        self.assertTrue(self.click(1,"other"))
        self.owner["other"]=1
        self.assertFalse(self.click(1,"other"))
        self.assertFalse(self.attach("other"))
        self.assertNotIn("ZOCB",self.ability["other"])
        self.assertEqual(self.cash,100)

    def test_quote_invalidated_when_leaving_port(self):
        self.click(1);self.loc["guard"]=2
        self.g["WC3Poc_NativeCompanyMaintain"](0,0)
        self.loc["guard"]=1;self.click(1);self.assertEqual(self.cash,100)
        self.assertTrue(self.click(1));self.assertEqual(self.cash,84)

    def test_actual_cargo_fifo_preserves_reserved_first_lot(self):
        g=self.g;g["WC3PocCarrier"][0]="ship";g["WC3PocCargo"][1]=2;g["WC3PocCargoUsed"][0]=2
        g["WC3PocDispatchActive"][0]=1;g["WC3PocDispatchGood"][1]=1;g["WC3PocDispatchLots"][1]=1
        base=g["WC3Poc_LotBase"](0,1);g["WC3PocLotBasis"][base]=9;g["WC3PocLotBasis"][base+1]=11
        g["WC3PocLotIllicit"][base+1]=True
        self.assertFalse(self.click(2));g["WC3PocLotIllicit"][base+1]=False
        self.assertTrue(self.click(2));self.assertEqual(g["WC3PocCargo"][1],1)
        self.assertEqual(g["WC3PocLotBasis"][base],9);self.assertEqual(g["WC3PocLotBasis"][base+1],0)
        self.assertEqual(g["WC3PocCompanyRations"][1],7)

    def test_actual_private_warehouse_exact_port_and_receiving_company(self):
        g=self.g;g["WC3PocWarehouseCount"][1]=2;g["WC3PocWarehouseGood"][8]=3;g["WC3PocWarehouseGood"][9]=1
        self.assertTrue(self.click(3));self.assertEqual(g["WC3PocWarehouseCount"][1],1)
        self.assertEqual(g["WC3PocWarehouseGood"][8],3)
        self.assertEqual(g["WC3PocCompanyRations"][1],7)

    def test_actual_war_pressure_assault_relief_and_watch(self):
        g=self.g;g["WC3PocCompanyRations"][1]=8;g["WC3PocAllegiance"][0]=1
        g["WC3PocCoastalWar"].update({1:2,2:1});g["WC3PocFactionCampaignGoal"][1]=1
        g["WC3PocPoliticalOwner"][1]=2;g["WC3PocPoliticalPressure"][1]=3
        self.assertTrue(self.click(4));self.assertEqual(g["WC3PocPoliticalPressure"][1],5);self.assertFalse(self.click(4))
        g["WC3PocPoliticalOwner"][1]=1;g["WC3PocFactionCampaignGoal"][2]=1
        self.assertTrue(self.click(5));self.assertEqual(g["WC3PocPoliticalPressure"][1],2)
        g["WC3PocSteward"][1]=1;g["WC3PocPiracyRiskUntil"][1]=5
        self.assertTrue(self.click(6));self.assertEqual(g["WC3PocHarborWatchCompany"][0],"guard");self.assertFalse(self.click(6))
        self.assertEqual(g["WC3PocCompanyRations"][1],2)

    def test_ability_collision_and_failed_attach_are_not_adopted(self):
        self.g["WC3PocCivicWoodActor"][0]="other"
        self.ability["other"].add("ZOCB")
        self.assertFalse(self.attach("other"));self.ability["other"].clear()
        self.saved=False;self.assertFalse(self.attach("other"));self.assertNotIn("ZOCB",self.ability["other"])
        self.saved=True;self.ability["other"].add("A03Z");self.assertFalse(self.attach("other"))

    def test_other_ui_page_blocks_action_and_periodic_tick_discards_quote(self):
        self.click(1);self.g["WC3PocUiPage"][0]="unrelated dialog"
        self.assertFalse(self.click(1));self.g["WC3Poc_NativeCompanyMaintain"](0,0)
        self.g["WC3PocUiPage"][0]=None;self.assertTrue(self.click(1))
        self.assertEqual(self.cash,100)

    def test_spell_effect_event_routes_only_exact_recognized_order(self):
        self.g["WC3Poc_NativeCompanyCast"]()
        self.assertEqual(self.cash,100);self.g["WC3Poc_NativeCompanyCast"]()
        self.assertEqual(self.cash,84)

    def prepare_fit(self):
        g=self.g;g["WC3PocCompanyRations"][1]=4;g["WC3PocResearchStage"][0]=2;g["WC3PocSteward"][1]=1;g["WC3PocCompanyFieldWork"][1]=True
        g["WC3PocCompanyRole"][1]=1

    def test_native_fit_two_click_and_exclusive_choice(self):
        self.prepare_fit()
        self.assertTrue(self.click("A"));self.assertEqual(self.cash,100)
        self.assertTrue(self.click("X"));self.assertEqual(self.cash,100)
        self.assertTrue(self.click("X"));self.assertEqual((self.cash,self.g["WC3PocCompanyKit"][1]),(35,2))
        self.assertFalse(self.click("A"));self.assertFalse(self.click("X"))

    def test_native_fit_quote_rechecks_price_and_location(self):
        self.prepare_fit()
        self.assertTrue(self.click("A"))
        self.g["udg_KeJiLeiXing"][1]=111;self.g["GetPlayerTechCount"]=lambda *_:2
        self.g["WC3Poc_NativeCompanyMaintain"](0,0)
        self.assertTrue(self.click("A"));self.assertEqual(self.cash,100)
        self.assertTrue(self.click("A"));self.assertEqual(self.cash,45)

    def test_actual_front_support_and_issue(self):
        g=self.g;g["WC3PocAllegiance"][0]=1;g["WC3PocCoastalWar"].update({1:2,2:1});g["WC3PocFactionCampaignGoal"][1]=1
        g["WC3PocPoliticalOwner"][1]=2;g["WC3PocFrontStage"][1]=2;g["WC3PocCompanyRations"][1]=6
        self.assertTrue(self.click(8));self.assertEqual(g["WC3PocFrontSupportUnit"][1],"guard");self.assertFalse(self.click(8))
        g["WC3PocBranchStudyDone"][6]=True;g["WC3PocFactionSupplyReserve"][1]=2
        self.assertTrue(self.click(9));self.assertEqual((g["WC3PocCompanyRations"][1],g["WC3PocFactionSupplyReserve"][1]),(7,1))
        self.assertFalse(self.click(9))

    def test_actual_specialist_scout_and_dispatch_work(self):
        g=self.g;g["WC3PocAllegiance"][0]=1;g["WC3PocCoastalWar"].update({1:2,2:1});g["WC3PocFactionCampaignGoal"][1]=1;g["WC3PocPoliticalOwner"][1]=2
        g["WC3PocFrontStage"][1]=2;g["WC3PocCompanyRations"][1]=6;g["WC3PocCompanyVariant"][1]=8
        self.assertTrue(self.click(7));self.assertEqual(g["WC3PocCompanyRations"][1],5)
        self.assertFalse(self.click(7));g["WC3PocCompanyVariant"][1]=6;g["WC3PocCompanyRations"][1]=6
        self.assertTrue(self.click(7));self.assertEqual((g["WC3PocCompanyRations"][1],g["WC3PocFactionSupplyReserve"][1]),(2,1))
    def test_actual_engineers_spend_hardwood_and_rations_on_recovery(self):
        g=self.g;g["WC3PocCompanyVariant"][1]=7;g["WC3PocAllegiance"][0]=1
        g["WC3PocPoliticalOwner"][1]=1;g["WC3PocOccupationOwner"][1]=1;g["WC3PocSteward"][1]=1
        g["WC3PocPortRepairUntil"][1]=5;g["WC3PocCompanyRations"][1]=6
        g["WC3PocWarehouseCount"][1]=1;g["WC3PocWarehouseGood"][8]=6
        self.assertTrue(self.click(7));self.assertEqual((g["WC3PocPortRepairUntil"][1],g["WC3PocCompanyRations"][1],g["WC3PocWarehouseCount"][1]),(4,4,0))
        self.assertTrue(g["WC3PocCompanyFieldWork"][1]);self.assertFalse(self.click(7))

    def test_native_company_new_base_conflict_detaches_book(self):
        self.ability["guard"].add("A07E")
        self.assertFalse(self.click("A"));self.assertFalse(self.attach());self.assertNotIn("ZOCB",self.ability["guard"])

    def test_native_field_supply_actual_pickup_route_and_delivery(self):
        g=self.g
        g["WC3PocAllegiance"][0]=1;g["WC3PocCoastalWar"].update({1:2,2:1})
        g["WC3PocFactionSeat"][1]=1;g["WC3PocFactionCampaignGoal"][1]=2
        g["WC3PocPoliticalOwner"].update({1:1,2:2});g["WC3PocWarEpisode"][1]=5
        g["WC3PocFrontAssault"][1]="front";g["WC3PocFrontStage"][1]=2
        g["WC3PocWarehouseCount"][1]=1;g["WC3PocWarehouseGood"][8]=1
        self.assertTrue(self.click(9));self.assertEqual(g["WC3PocWarehouseCount"][1],1)
        g["WC3PocWarEpisode"][1]=6;self.assertTrue(self.click(9));self.assertEqual(g["WC3PocWarehouseCount"][1],1)
        self.assertTrue(self.click(9));self.assertEqual((g["WC3PocWarehouseCount"][1],g["WC3PocFieldSupplyCourier"][0]),(0,"guard"))
        self.assertTrue(self.click(9));self.assertEqual(g["WC3PocFactionSupplyReserve"][1],0)
        self.loc["guard"]=2;self.assertTrue(self.click(9));self.assertEqual(g["WC3PocFactionSupplyReserve"][1],1)
        self.assertTrue(g["WC3PocCompanyFieldWork"][1]);self.assertEqual(g["WC3PocFieldSupplyTarget"][0],0)
        self.assertFalse(self.click(9))
