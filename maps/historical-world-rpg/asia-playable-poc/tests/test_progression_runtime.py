from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/progression.j"


class ProgressionRuntimeTests(unittest.TestCase):
    def test_mastery_milestones_preserve_caps_revival_price_and_ownership(self):
        level = [1]
        changes = []
        messages = []
        price = []
        g = dict(GetHeroLevel=lambda u:level[0], GetPlayerId=int, GetOwningPlayer=lambda u:0,
                 UNIT_TYPE_HERO="hero",UNIT_TYPE_DEAD="dead",IsUnitType=lambda u,t:True,
                 GetWidgetLife=lambda u:0,WC3Poc_CrewRecruitVisitor=lambda p,i,port:"visitor",
                 WC3PocCrewPort={1:3},WC3PocCrewName={1:"hero"},WC3PocCrewLandX={1:0},WC3PocCrewLandY={1:0},
                 WC3PocPortName={3:"dock"},I2S=str,WC3Poc_FaithRelief=lambda i,k,gold:gold,
                 WC3Poc_StoryCost=lambda p,gold,wood:price.append((gold,wood)) is None,
                 ReviveHero=lambda *args:True,WC3Poc_CrewAlive=lambda u,p:u=="hero" and p==0,
                 WC3Poc_Say=lambda p,msg:messages.append(msg),GetHeroStr=lambda *a:8,
                 GetHeroAgi=lambda *a:7,GetHeroInt=lambda *a:6,
                 SetHeroStr=lambda *a:changes.append(("str",a)),
                 SetHeroAgi=lambda *a:changes.append(("agi",a)),
                 SetHeroInt=lambda *a:changes.append(("int",a)))
        for stat in ("Str","Agi","Int","Mastery"):
            g["WC3PocProgress"+stat]=defaultdict(int)
        run_functions(g,[(SRC,"WC3Poc_Progress"+n) for n in ("Foundation","Earned","Spend","ReviveGold","Revive")])
        for lv,points in ((1,0),(2,1),(9,8),(10,9),(24,9),(25,10),(59,10),(60,11),(89,11),(90,12),(100,12)):
            level[0]=lv
            self.assertEqual(g["WC3Poc_ProgressEarned"]("hero"),points)
        level[0] = 89
        spend=g["WC3Poc_ProgressSpend"]
        spend(1,"hero",1,1)
        self.assertEqual(changes,[])
        for stat in (1,2,3):
            for _ in range(5):
                spend(0,"hero",1,stat)
        self.assertEqual([g["WC3PocProgress"+s][1] for s in ("Str","Agi","Int")],[4,4,3])
        self.assertEqual(len(changes),11)
        level[0] = 90
        spend(0, "hero", 1, 3)
        self.assertEqual(len(changes), 11)
        spend(0, "hero", 1, 2)
        spend(0, "hero", 1, 1)
        self.assertEqual([g["WC3PocProgress"+s][1] for s in ("Str","Agi","Int")], [4,5,3])
        self.assertEqual(g["WC3PocProgressMastery"][1], 2)
        self.assertEqual(len(changes), 12)
        g["WC3Poc_ProgressRevive"](0,"hero",1)
        self.assertEqual(price,[(90,8)])


    def test_live_revival_uses_real_home_muster_and_refunds_native_failure(self):
        price=[]; messages=[]; fallen=[True]; native=[False]; actor=["visitor"]
        g=dict(GetHeroLevel=lambda _:3,GetPlayerId=int,GetOwningPlayer=lambda _:0,
               UNIT_TYPE_HERO="hero",UNIT_TYPE_DEAD="dead",
               IsUnitType=lambda u,t:t=="hero" or fallen[0],
               GetWidgetLife=lambda _:0 if fallen[0] else 100,
               WC3PocCrewPort={1:2}, WC3PocCrewName={1:"scout"},
               WC3PocCrewLandX={1:0},WC3PocCrewLandY={1:0},
               WC3PocPortName={2:"home"},I2S=str,
               WC3Poc_FaithRelief=lambda i,k,gold:gold,
               WC3Poc_StoryCost=lambda p,gold,wood:price.append((gold,wood)) is None,
               WC3Poc_Say=lambda p,msg:messages.append(msg),
               WC3PocWorldLive=True,WC3PocWorldMuster=6,
               WC3PocWorldRole={1:6,2:6,3:5},WC3PocWorldPort={1:3,2:2,3:2},
               WC3PocWorldBoundSite={0:1},WC3PocWorldBoundActor={0:"visitor"},
               WC3PocWorldBoundCompany=defaultdict(lambda:None),WC3PocWorldBoundVessel=defaultdict(lambda:None),
               WC3PocPortVisitor={0:"saved scratch"},
               WC3Poc_FindPortMatching=lambda *a:2)
        def loc(p):
            g["WC3PocPortVisitor"][p]=actor[0]
            return 2
        def revive(*a):
            if native[0]: fallen[0]=False
            return native[0]
        g.update(WC3Poc_LocalPort=loc,ReviveHero=revive)
        run_functions(g,[(SRC.with_name("crew.j"),"WC3Poc_CrewRecruitVisitor"),
                         *[(SRC,"WC3Poc_Progress"+n) for n in ("Foundation","ReviveGold","Revive")]])
        invoke=lambda:g["WC3Poc_ProgressRevive"](0,"scout",1)
        invoke()
        self.assertEqual(price,[])
        g["WC3PocWorldBoundSite"][0]=3; invoke()
        self.assertEqual(price,[])
        g["WC3PocWorldBoundSite"][0]=2; actor[0]="bystander"; invoke()
        self.assertEqual(price,[])
        actor[0]="visitor"; invoke()
        gold=g["WC3Poc_ProgressReviveGold"](0,"scout")
        self.assertEqual(price,[(gold,8),(-gold,-8)])
        self.assertEqual(g["WC3PocPortVisitor"][0],"saved scratch")
        native[0]=True; invoke(); invoke()
        self.assertEqual(price,[(gold,8),(-gold,-8),(gold,8)])
