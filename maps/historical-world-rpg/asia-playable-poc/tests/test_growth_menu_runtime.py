from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src" / "panel.j"


class GrowthMenuRuntimeTests(unittest.TestCase):
    def test_stale_stat_allocation_revival_quote_and_foreign_buttons(self):
        g = {}
        for name in ("Slot Pending Str Agi Int Earned Gold Berth Ship CareerPath CareerStage CareerPort CareerOwner CareerReceipt CareerTerms ReviveSite DepotRations").split():
            g["WC3PocGrowth" + name] = defaultdict(int)
        for name in ("Button Unit Witness CareerTarget DepotUnit").split():
            g["WC3PocGrowth" + name] = defaultdict(lambda:None)
        for name in ("Str","Agi","Int","Mastery"):
            g["WC3PocProgress" + name] = defaultdict(int)
        live = {"alive":True, "cost":50, "career":False, "duty":True}
        calls, buttons = [], []
        def button(*args):
            buttons.append(args)
            return len(buttons)
        def spend(p,u,key,stat):
            calls.append(("spend",p,u,key,stat))
            g["WC3PocProgressStr"][key] += 1
        g.update(WC3PocGrowthMenu={0:"growth",1:"other"},
                 WC3PocHarborPanel={0:"ledger",1:"other ledger"}, WC3PocCrewCount=4,
                 WC3PocCrewUnit={1:"scout",9:"other scout"},WC3PocCrewPort={1:2},
                 WC3PocCrewName={1:"scout"}, WC3PocPortName={2:"home"},
                 WC3PocPortVisitor={0:"witness"}, WC3PocWorldLive=False, WC3PocWorldBoundSite=defaultdict(int),
                 WC3Poc_CrewRecruitVisitor=lambda *_:g["WC3PocPortVisitor"][0], WC3PocShip={1:"ship"},
                 WC3PocLastBerthPort={1:2}, WC3PocLastBerthShip={1:"ship"},
                 DialogClear=lambda *_:None, DialogDisplay=lambda *_:None,
                 DialogSetMessage=lambda *_:None, DialogAddButton=button,
                 GetUnitName=str, GetOwningPlayer=lambda _:0, GetHeroLevel=lambda _:3,
                 IsUnitType=lambda u,t:t=="hero" or not live["alive"],
                 UNIT_TYPE_HERO="hero", UNIT_TYPE_DEAD="dead", I2S=str,
                 WC3Poc_CrewAlive=lambda *_:live["alive"], WC3Poc_Say=lambda *_:None,
                 WC3Poc_ProgressEarned=lambda _:2, WC3Poc_ProgressSpend=spend,
                 WC3Poc_FindPortMatching=lambda p,u,port:port,
                 WC3Poc_ProgressReviveGold=lambda *_:live["cost"],
                 WC3Poc_ProgressRevive=lambda *a:calls.append(("revive",*a)),
                 WC3Poc_RecoveryUnstuck=lambda *a:calls.append(("unstuck",*a)),
                 WC3Poc_RecoveryShip=lambda *a:calls.append(("berth",*a)) or True,
                 WC3PocCareerPath=defaultdict(int), WC3PocCareerStage=defaultdict(int), WC3PocPoliticalOwner=defaultdict(int),
                 WC3Poc_CareerLive=lambda *_:live["career"], WC3Poc_CareerName=lambda n:f"path {n}",
                 WC3Poc_CareerDutyPort=lambda *_:2, WC3Poc_CareerDutyAvailable=lambda *_:live["duty"], WC3Poc_PoliticalTradeOpen=lambda *_:True,
                 WC3Poc_FindPort=lambda *_:2, WC3Poc_CareerReceipt=lambda *_:1,
                 WC3Poc_CareerCharterGood=lambda *_:4, WC3Poc_CareerDepotTarget=lambda p,i,n,u,port,receipt:receipt in (1,2), WC3PocCompanyRations={1:4,2:6},
                 WC3Poc_CareerTerms=lambda *_:10, WC3PocCompanyUnit={1:"company",2:"second company"},
                 WC3Poc_CareerEnroll=lambda *a:calls.append(("enroll",*a)) or True,
                 WC3Poc_CareerDuty=lambda *a:calls.append(("duty",*a)) or True,
                 WC3Poc_CareerReward=lambda *a:calls.append(("reward",*a)) or True)
        run_functions(g, [(SRC,"WC3Poc_Growth"+k) for k in ("Add","Stat","Show","Action","Click")])
        show, click = g["WC3Poc_GrowthShow"],g["WC3Poc_GrowthClick"]
        b=g["WC3PocGrowthButton"]
        show(0,0,1,False,0)
        click(0,0,b[1])
        old=b[7]
        click(1,1,old)
        g["WC3PocProgressAgi"][1]=1
        click(0,0,old)
        self.assertEqual(calls,[])
        click(0,0,b[1])
        confirm=b[7]
        click(0,0,confirm)
        click(0,0,confirm)
        self.assertEqual(calls,[("spend",0,"scout",1,1)])
        live["alive"]=False
        show(0,0,1,False,0)
        click(0,0,b[4])
        live["cost"]=55
        click(0,0,b[7])
        self.assertEqual(len(calls),1)
        click(0,0,b[4])
        click(0,0,b[7])
        self.assertEqual(calls[-1],("revive",0,"scout",1))
        # Real world quote binds the particular muster and visitor. A stale
        # click from another home site or actor never calls the transaction.
        live["alive"]=False
        visitor=["visitor A"]
        g.update(WC3PocWorldLive=True,WC3PocWorldBoundSite={0:4},
                 WC3Poc_CrewRecruitVisitor=lambda *_:visitor[0])
        show(0,0,1,False,0); click(0,0,b[4]); stale=b[7]
        g["WC3PocWorldBoundSite"][0]=5
        click(0,0,stale)
        self.assertEqual(len(calls),2)
        show(0,0,1,False,0); click(0,0,b[4]); stale=b[7]
        visitor[0]="visitor B"; click(0,0,stale)
        self.assertEqual(len(calls),2)
        visitor[0]=None
        show(0,0,1,False,0); click(0,0,b[4])
        self.assertIsNone(b[7])
        visitor[0]="visitor A"
        g["WC3PocWorldLive"]=False
        show(0,0,1,True,0)
        stale=b[6]
        g["WC3PocLastBerthPort"][1]=3
        click(0,0,stale)
        self.assertEqual(len(calls),2)
        show(0,0,1,True,0)
        click(0,0,b[6])
        self.assertEqual(calls[-1],("berth",0,0,1))
        live.update(alive=True,career=True)
        show(0,0,1,False,0)
        click(0,0,b[11])
        old=b[7]
        assert old is not None
        click(1,1,old)
        click(0,0,old)
        click(0,0,old)
        self.assertEqual(calls[-1],("enroll",0,0,1,"scout",3))
        self.assertEqual(sum(a[0]=="enroll" for a in calls),1)
        g["WC3PocCareerPath"][1]=2
        live["duty"]=False
        show(0,0,1,False,0)
        click(0,0,b[9])
        self.assertIsNone(b[7])
        self.assertFalse(any(a[0]=="duty" for a in calls))
        live["duty"]=True
        click(0,0,b[8])
        click(0,0,b[9])
        old=b[7]
        g["WC3PocCareerStage"][1]=1
        click(0,0,old)
        self.assertFalse(any(a[0]=="duty" for a in calls))
        click(0,0,b[9]); click(0,0,b[7])
        self.assertEqual(calls[-1],("duty",0,0,1,"scout",2,1))
        g["WC3PocCareerStage"][1]=3
        show(0,0,1,False,0)
        click(0,0,b[10])
        self.assertIsNone(b[7])
        self.assertIsNotNone(b[1]);self.assertIsNotNone(b[2])
        old=b[2]
        g["WC3PocCompanyUnit"][2]="replaced company"
        click(0,0,old)
        self.assertIsNone(b[7])
        click(0,0,b[2])
        self.assertIsNotNone(b[7])
        click(0,0,b[8])
        self.assertIsNotNone(b[2]);self.assertIsNone(b[7])
        click(0,0,b[2])
        confirm=b[7]
        click(0,0,confirm);click(0,0,confirm)
        self.assertEqual(calls[-1],("reward",0,0,1,"scout",2,2,10,"replaced company"))
        self.assertEqual(sum(x[0]=="reward" for x in calls),1)
