from collections import defaultdict
from pathlib import Path
import unittest
from jass_subset import run_functions
ROOT=Path(__file__).resolve().parents[1];SRC=ROOT/"src"

class NativeCivicTests(unittest.TestCase):
    def setUp(self):
        self.g=g={}
        fields="CivicLevel CivicGood PortRepairEpisode PortRepairUntil CommonwealthForm Steward PortRespect CivicCredits CivicWorkName ResearchStage PoliticalPressure PolityFormRepairGold CommonwealthTreasury MarketOffer OfferCap GranaryReady CouncilName TechTitle GoodName SponsorWorksSpent WarehouseCount WarehouseGood WarehouseBasis WarehouseOrigin".split()
        for f in fields:g["WC3Poc"+f]=defaultdict(int)
        for f in ("Site","Kind","Gold","Wood","Tier","Episode","End","Form"):g["WC3PocNativeCivic"+f]=defaultdict(int)
        g["WC3PocNativeCivicActor"]=defaultdict(lambda:None)
        g["WC3PocNativeCivicTimber"]=defaultdict(lambda:None)
        g["WC3PocCivicGood"][1]=6;g["WC3PocCivicWorkName"][1]="works";g["WC3PocPortRespect"][1]=6
        g["WC3PocCouncilName"][1]="council";g["WC3PocGoodName"][6]="hardwood";g["WC3PocTechTitle"][1]="school"
        self.cash=300;self.wood=100;self.sponsor=6;self.open=True;self.valid=True;self.local=1;self.pings=[];self.governs=True
        g.update(WC3PocWorldRole={1:4,2:4},WC3PocWorldCouncil=4,WC3PocWorldSite={1:"council",2:"other council"},WC3PocWorldPort={1:1,2:2},WC3PocPortName={1:"harbor",2:"other"},
            WC3PocCivicSelectionCount={0:1},WC3PocCivicWoodActor={0:"council"},WC3PocUiPage=defaultdict(lambda:None),
            WC3PocWorldBoundSite={0:1},WC3PocWorldBoundActor={0:"captain"},
            GetPlayerId=int,Player=int,GetPlayerName=str,WC3Poc_UsesBerth=lambda u:u=="ship",
            WC3Poc_WorldActorAllowed=lambda p,s,u:self.valid and p==0 and s==1 and u=="captain",
            WC3Poc_PoliticalTradeOpen=lambda p,port:self.open and port==1,WC3Poc_LocalPort=lambda _:self.local,
            WC3PocCouncilRounds=10,WC3PocPortCount=11,WC3Poc_StoryCost=self.pay,WC3Poc_Say=lambda *_:None,I2S=str,
            WC3Poc_SponsorWorksKind=lambda p:0 if g["WC3PocSponsorWorksSpent"][p] else self.sponsor,
            WC3Poc_CommonwealthGoverns=lambda *_:self.governs,
            GetUnitX=lambda _:100,GetUnitY=lambda _:200,PingMinimapForPlayer=lambda *a:self.pings.append(a))
        run_functions(g,[(SRC/"country.j","WC3Poc_SponsorWorks"+n) for n in ("Price","Pay")]+
            [(SRC/"warehouse.j","WC3Poc_Warehouse"+n) for n in ("Row","KindCount","Remove","Spend")]+
            [(SRC/"civic.j","WC3Poc_Civic"+n) for n in ("Claim","Improve","Collect","CanRebuild","Rebuild","PublicRepairCommit","RebuildPublic","Granary")]+
            [(SRC/"world_native_contacts.j","WC3Poc_NativeCivic"+n) for n in ("Number","Clear","Ready","Maintain","Action")])
        self.click=lambda n,actor="captain",site=1:g["WC3Poc_NativeCivicAction"](0,0,site,actor,n)
    def pay(self,p,g,l):
        if self.cash<g or self.wood<l:return False
        self.cash-=g;self.wood-=l;return True
    def commit(self,n):
        self.assertTrue(self.click(n));self.assertTrue(self.click(n))
    def test_charter_quote_then_real_steward_no_duplicate(self):
        self.click(1);self.assertEqual(self.cash,300)
        self.assertTrue(self.click(1));self.assertEqual((self.cash,self.wood,self.g["WC3PocSteward"][1]),(230,85,1))
        self.assertFalse(self.click(1));self.assertEqual(len(self.pings),1)
    def test_upgrade_requotes_on_sponsor_price_change_real_market_capacity(self):
        g=self.g;g["WC3PocSteward"][1]=1;g["WC3PocResearchStage"][0]=1
        self.click(2);self.sponsor=0;self.click(2);self.assertEqual(self.cash,300)
        self.assertTrue(self.click(2))
        self.assertEqual((self.cash,g["WC3PocCivicLevel"][1],g["WC3PocOfferCap"][22],g["WC3PocMarketOffer"][22]),(240,1,2,1))
        self.assertFalse(self.click(2))
    def test_collect_only_real_credit_once(self):
        g=self.g;g["WC3PocSteward"][1]=1;g["WC3PocCivicCredits"][1]=23
        self.assertTrue(self.click(3));self.assertFalse(self.click(3));self.assertEqual(self.cash,323)
    def damaged(self):
        self.g["WC3PocSteward"][1]=1;self.g["WC3PocCivicLevel"][1]=1;self.g["WC3PocPortRepairUntil"][1]=14
    def test_private_repair_episode_changed_requires_confirmation(self):
        self.damaged();g=self.g;self.click(4);g["WC3PocPortRepairEpisode"][1]=2
        self.click(4);self.assertEqual(self.cash,300)
        self.assertTrue(self.click(4));self.assertEqual((self.cash,self.wood,g["WC3PocPortRepairUntil"][1]),(265,92,10))
    def test_public_repair_uses_treasury_and_actual_market_timber(self):
        self.damaged();g=self.g;g["WC3PocCommonwealthForm"][0]=2;g["WC3PocPolityFormRepairGold"][2]=8
        g["WC3PocCommonwealthTreasury"][0]=20;g["WC3PocMarketOffer"][22]=1
        self.commit(5);self.assertEqual((self.cash,self.wood,g["WC3PocCommonwealthTreasury"][0],g["WC3PocMarketOffer"][22]),(300,100,12,0))
    def test_granary_actual_warehouse_stock_consumed_and_delayed_ready(self):
        g=self.g;g["WC3PocSteward"][1]=1;g["WC3PocCivicLevel"][1]=1;g["WC3PocCivicGood"][1]=1;g["WC3PocResearchStage"][0]=1
        g["WC3PocWarehouseCount"][1]=2;g["WC3PocWarehouseGood"][8]=6;g["WC3PocWarehouseGood"][9]=6
        self.commit(6);self.assertEqual((self.cash,g["WC3PocWarehouseCount"][1],g["WC3PocGranaryReady"][1]),(250,0,12))
        self.assertFalse(self.click(6))
    def test_wrong_local_unit_or_closed_port_or_treasury_gate(self):
        self.click(1);self.open=False;self.assertFalse(self.click(1));self.open=True
        self.assertFalse(self.click(1,"ship"));self.assertFalse(self.click(1,site=2))
        self.assertEqual(self.cash,300)
        self.damaged();self.governs=False;self.assertFalse(self.click(5))
