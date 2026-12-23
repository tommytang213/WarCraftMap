from collections import defaultdict
from pathlib import Path
import unittest
from jass_subset import run_functions

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"src"

class NativeMusterTests(unittest.TestCase):
    def setUp(self):
        self.source=SRC/"world_native_contacts.j"
        self.charges=[]; self.spawned=[]; self.messages=[]
        self.units={"visitor":(0,100,True),"bystander":(0,100,True)}
        self.visitor="visitor";self.open=True;self.canpay=True;self.spawn_ok=True;self.revive_ok=True
        self.g={f"WC3Poc{k}":defaultdict(int) for k in
                ("PortRespect CrewPort CrewLandX CrewLandY CompanyRole CompanySpeed CompanyLaunchArmor "
                 "CompanyLaunchDamage CompanyRations CompanyFieldWork CompanyKit ScoutReportAfter ResearchStage CompanyVariant CompanyOfferPort OriginalRank "
                 "CompanyOfferRank CompanyOfferStudy CompanyOfferTrust CompanyOfferSponsor CompanyOfferRole CompanyOfferGold "
                 "CompanyOfferLumber CompanyOfferRations CompanyOfferSpeed CompanyOfferArmor CompanyOfferDamage CrewRespect CrewGold CrewLumber CrewType "
                 "NativeMusterSite NativeMusterChoice NativeMusterGold NativeMusterWood").split()}
        g=self.g
        g.update(WC3PocCompanyUnit=defaultdict(lambda:None),WC3PocCrewUnit=defaultdict(lambda:None),
                 WC3PocNativeMusterActor=defaultdict(lambda:None),WC3PocNativeMusterUnit=defaultdict(lambda:None),
                 WC3PocCompanyOfferName={4:"Shield guard"},WC3PocCrewName={1:"Partner"},WC3PocPortName={1:"Harbor"},
                 WC3PocNativeCompanyRegistry=None,LoadUnitHandle=lambda *_:None,GetHandleId=str,UnitRemoveAbility=lambda *_:None,RemoveSavedHandle=lambda *_:None,
                 WC3PocWorldLive=True,WC3PocWorldMuster=6,WC3PocWorldRole={1:6,2:6,3:5},
                 WC3PocWorldPort={1:1,2:2,3:1},WC3PocWorldSite={1:"muster",2:"other",3:"school"},
                 WC3PocWorldBoundSite={0:1},WC3PocWorldBoundActor={0:"visitor"},
                 WC3PocWorldBoundVessel={0:None},WC3PocWorldBoundCompany={0:None},WC3PocPortVisitor={0:"scratch"},
                 WC3PocUiPage=defaultdict(lambda:None),
                 WC3Poc_WorldActorAllowed=lambda p,s,u:s==1 and u==self.visitor and self.units[u][0]==p,
                 GetPlayerId=int,Player=int,GetOwningPlayer=lambda u:self.units.get(u,(None,0,False))[0],
                 GetWidgetLife=lambda u:self.units.get(u,(None,0,False))[1],
                 IsUnitType=lambda u,t:self.units.get(u,(None,0,False))[2] if t=="hero" else self.units.get(u,(None,0,False))[1]<=0,
                 UNIT_TYPE_HERO="hero",UNIT_TYPE_DEAD="dead",I2S=str,I2R=float,GetUnitName=str,GetUnitTypeId=lambda _:1,
                 WC3Poc_LocalPort=self.local,WC3Poc_FindPortMatching=lambda p,u,home:home if self.visitor=="visitor" else 0,
                 WC3Poc_PoliticalTradeOpen=lambda p,port:self.open and port==1,WC3Poc_MarketClosedMessage=lambda *_:"closed",
                 WC3Poc_Say=lambda p,m:self.messages.append(m),WC3Poc_StoryCost=self.pay,
                 WC3PocCrewCount=1,WC3PocCompanyOfferLast=9,WC3Poc_BranchStudyReady=lambda *_:self.branch_ready,
                 WC3Poc_SponsorPetition=lambda *_:True,PATHING_TYPE_WALKABILITY=1,IsTerrainPathable=lambda *_:False,
                 CreateUnit=self.spawn,WC3Poc_SkinSpawn=lambda kind,n,p,raw,*args:self.spawn(p,raw,*args),RemoveUnit=lambda u:self.units.pop(u,None),
                 BlzSetHeroProperName=lambda *_:None,BlzSetUnitName=lambda *_:None,
                 SetUnitMoveSpeed=lambda *_:None,BlzSetUnitArmor=lambda *_:None,BlzSetUnitBaseDamage=lambda *_:None,
                 GetUnitMoveSpeed=lambda _:270,BlzGetUnitArmor=lambda _:2,BlzGetUnitBaseDamage=lambda *_:20,
                 WC3Poc_DoctrineLandApply=lambda *_:None,
                 WC3Poc_FaithRelief=lambda i,k,gold:gold,GetHeroLevel=lambda _:3,ReviveHero=self.revive)
        g["WC3PocCrewPort"][1]=1;g["WC3PocCrewRespect"][1]=3;g["WC3PocCrewGold"][1]=60;g["WC3PocCrewLumber"][1]=10
        g["WC3PocCrewType"][1]="hero";g["WC3PocPortRespect"][1]=8;g["WC3PocResearchStage"][0]=2
        g["WC3PocCompanyOfferPort"][4]=1;g["WC3PocCompanyOfferRole"][4]=1
        g["WC3PocCompanyOfferGold"][4]=80;g["WC3PocCompanyOfferLumber"][4]=12;g["WC3PocCompanyOfferRations"][4]=7
        self.branch_ready=True
        run_functions(g,[(SRC/"crew.j","WC3Poc_"+n) for n in ("CrewAlive","CrewRecruitVisitor","CrewRecruit")]+
                      [(SRC/"company.j","WC3Poc_"+n) for n in ("CompanyName","CompanyRelease","CompanyHire")]+
                      [(SRC/"progression.j","WC3Poc_Progress"+n) for n in ("Foundation","ReviveGold","Revive")]+
                      [(self.source,"WC3Poc_NativeMuster"+n) for n in ("Number","Token","Clear","Ready","Maintain","Action")])
        self.click=g["WC3Poc_NativeMusterAction"]
        self.tick=g["WC3Poc_NativeMusterMaintain"]

    def local(self,p):
        self.g["WC3PocPortVisitor"][p]=self.visitor
        return 1

    def pay(self,p,gold,wood):
        self.charges.append((p,gold,wood))
        return self.canpay or gold<0

    def spawn(self,p,raw,*_):
        if not self.spawn_ok:return None
        u="new"+str(len(self.spawned));self.spawned.append(u)
        self.units[u]=(p,100,raw=="hero")
        return u

    def revive(self,u,*_):
        if self.revive_ok:self.units[u]=(0,100,True)
        return self.revive_ok

    def test_real_company_spawn_only_on_confirmation_and_repeat_quotes_new(self):
        self.assertTrue(self.click(0,0,1,"visitor",1));self.assertEqual(self.charges,[])
        self.assertTrue(self.click(0,0,1,"visitor",1))
        self.assertEqual(self.charges,[(0,45,9)])
        self.assertEqual(self.g["WC3PocCompanyUnit"][1],"new0")
        self.assertEqual(self.g["WC3PocCompanyRations"][1],5)
        self.assertTrue(self.click(0,0,1,"visitor",1))
        self.assertEqual(len(self.spawned),1)

    def test_specialist_research_and_exact_offer_at_same_muster(self):
        self.branch_ready=False
        self.assertFalse(self.click(0,0,1,"visitor",4))
        self.branch_ready=True
        self.assertTrue(self.click(0,0,1,"visitor",4))
        self.g["WC3PocCompanyOfferGold"][4]=85
        self.assertTrue(self.click(0,0,1,"visitor",4))
        self.assertEqual(self.charges,[])
        self.assertTrue(self.click(0,0,1,"visitor",4))
        self.assertEqual(self.charges,[(0,85,12)])
        self.assertEqual(self.g["WC3PocCompanyVariant"][1],4)
        self.assertEqual(self.g["WC3PocCompanyRations"][1],7)

    def test_companion_recruit_then_native_revival_same_exact_unit(self):
        self.assertTrue(self.click(0,0,1,"visitor",-1))
        self.assertTrue(self.click(0,0,1,"visitor",-1))
        u=self.g["WC3PocCrewUnit"][1];self.assertEqual(self.charges,[(0,60,10)])
        self.assertFalse(self.click(0,0,1,"visitor",-1))
        self.units[u]=(0,0,True)
        self.assertTrue(self.click(0,0,1,"visitor",-1))
        price=self.g["WC3Poc_ProgressReviveGold"](0,u)
        self.assertTrue(self.click(0,0,1,"visitor",-1))
        self.assertEqual(self.charges,[(0,60,10),(0,price,8)])
        self.assertEqual(self.g["WC3PocCrewUnit"][1],u)
        self.assertEqual(len(self.spawned),1)

    def test_failed_spawn_and_revival_refund_using_shared_handlers(self):
        self.spawn_ok=False
        self.click(0,0,1,"visitor",1);self.assertFalse(self.click(0,0,1,"visitor",1))
        self.assertEqual(self.charges,[(0,45,9),(0,-45,-9)])
        self.g["WC3PocCrewUnit"][1]="fallen";self.units["fallen"]=(0,0,True)
        self.revive_ok=False
        self.click(0,0,1,"visitor",-1);self.assertFalse(self.click(0,0,1,"visitor",-1))
        gold=self.g["WC3Poc_ProgressReviveGold"](0,"fallen")
        self.assertEqual(self.charges[-2:],[(0,gold,8),(0,-gold,-8)])

    def test_wrong_actor_port_capacity_and_changed_political_access(self):
        self.click(0,0,1,"visitor",1)
        self.visitor="bystander"
        self.assertFalse(self.click(0,0,1,"visitor",1))
        self.visitor="visitor"; self.click(0,0,1,"visitor",1); self.open=False
        self.assertFalse(self.click(0,0,1,"visitor",1));self.open=True
        self.assertFalse(self.click(0,0,2,"visitor",-1))
        for n in range(1,5):
            u="full"+str(n);self.units[u]=(0,100,False);self.g["WC3PocCompanyUnit"][n]=u
        self.assertFalse(self.click(0,0,1,"visitor",1))
        self.assertEqual(self.charges,[])

    def test_catalog_stock_no_more_than_six_per_muster(self):
        g=self.g;stock=[]
        g["WC3PocCrewCount"]=4;g["WC3PocCrewPort"]=dict(enumerate((1,2,6,8),1))
        g["WC3PocCompanyOfferPort"]=dict(enumerate((1,6,8,1,6,8),4))
        g["AddItemToStock"]=lambda u,item,a,b:stock.append(item)
        run_functions(g,[(self.source,"WC3Poc_NativeMusterStock")])
        all_stock=set()
        for p in (1,2,6,8):
            stock.clear();g["WC3Poc_NativeMusterStock"]("muster",p);all_stock.update(stock)
            self.assertLessEqual(len(stock),6)
            self.assertEqual(len(stock),len(set(stock)))
        self.assertEqual(all_stock,set(["ZQM"+str(n) for n in range(1,10)]+["ZQC"+str(n) for n in range(1,5)]))
