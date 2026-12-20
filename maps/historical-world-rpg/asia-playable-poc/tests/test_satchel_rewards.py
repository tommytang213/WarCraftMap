from collections import defaultdict
import json
from pathlib import Path
import unittest

from jass_subset import run_functions
from satchel_reward_ui_codegen import wire
import test_satchel_custody as custody

ROOT = Path(__file__).resolve().parents[1]
REWARDS = ROOT / "src/satchel_rewards.j"


class LocalGearRewards(unittest.TestCase):
    def test_recipe_references_exact_existing_achievements(self):
        read = lambda f: json.loads((ROOT / "scenario" / (f + ".json")).read_text())
        story = {v["id"]: v for v in read("ports")["stories"]}
        self.assertEqual((story[1]["port"], story[1]["title"]), (1, "A Bell Below the Tide"))
        self.assertEqual((story[45]["port"], story[45]["title"]), (7, "Tide Marks on the New Ferry Steps"))
        freight = {v["id"]: v for v in read("dispatches")["dispatches"]}
        self.assertEqual((freight[22]["destination"], freight[22]["title"]), (2, "Sealed Sailcloth for Quanzhou"))
        school = {v["id"]: v for v in read("branch-research")["institutions"]}
        self.assertEqual((school[4]["port"], school[4]["name"]), (4, "Silk Inspection Guild"))
        self.assertIn(b'call WC3Poc_StoryMenuOption(i, 18, "Collect a gift', wire((ROOT / "src/panel.j").read_bytes()))

    def test_real_clerk_session_issues_to_bound_hero_once_and_never_in_full_bag(self):
        inv = custody.PhysicalSatchelCustody()
        inv.setUp()
        g = inv.env
        inv.selected[0] = None  # The neutral clerk, not the hero, is selected in the world.
        region = [1]
        eligible, raw_for, status = defaultdict(int), {}, {"hide": True}
        near={"hero"}
        minted, removed, notes, reentry = [], [], [], []
        def create(raw, *_):
            handle = "awarded-" + str(len(minted))
            minted.append(handle)
            raw_for[handle] = raw
            reentry.append(claim(0, 0, "hero", 1, 1))
            return handle
        def visible(item, v):
            if status["hide"]:
                inv.visible[item] = v
        def remove(item):
            removed.append(item)
            del raw_for[item]
        g.update(UNIT_TYPE_HERO="heroType", IsUnitType=lambda u,t:u in {"hero","other"} and t=="heroType",
                 WC3PocQuestNpcActor={0:"hero"}, WC3PocWorldLive=True, WC3PocQuestNpcReady=True,
                 WC3PocQuestNpcPort={0:1}, WC3PocPortCount=11, WC3PocWorldQuest=1,
                 WC3PocWorldBoundSite={0:1}, WC3PocWorldRole={1:1}, WC3PocWorldSite={1:"clerk"},
                 WC3Poc_QuestNpcNear=lambda p,npc,u,port:region[0]==port and u in near and npc=="clerk",
                 WC3PocCivicSelectionCount={0:1}, WC3PocCivicWoodActor={0:"clerk"},
                 WC3PocQuestNpcUnit={1:"clerk"}, WC3PocWorldTarget={0:"clerk"},
                 WC3Poc_PoliticalTradeOpen=lambda p,n:True, WC3PocStoryResult=eligible,
                 WC3PocDispatchFulfilled=defaultdict(bool), WC3PocSurveyDone=defaultdict(bool),
                 WC3PocWatchPaid=defaultdict(bool), WC3PocBranchStudyDone=defaultdict(bool),
                 WC3PocSatchelRewardBusy=defaultdict(bool), WC3PocSatchelRewardClaimed=defaultdict(bool),
                 GetItemTypeId=lambda item:raw_for.get(item,0),
                 CreateItem=create, RemoveItem=remove, SetItemVisible=visible,
                 GetUnitX=lambda u:30, GetUnitY=lambda u:50, GetItemName=lambda x:x,
                 WC3Poc_Say=lambda *x:notes.append(x))
        run_functions(g, [(REWARDS,"WC3Poc_Satchel"+name) for name in
                          ("RewardKind","RewardRaw","RewardContact","RewardNear","RewardReady","FirstFree","RewardClaim")])
        claim=g["WC3Poc_SatchelRewardClaim"]
        self.assertFalse(claim(0,0,"hero",1,1))
        eligible[1]=-1
        self.assertFalse(claim(0,0,"hero",1,1))
        eligible[1]=2
        self.assertFalse(claim(0,0,"other",1,1))
        self.assertFalse(claim(0,0,"hero",1,2))
        region[0]=2
        self.assertFalse(claim(0,0,"hero",1,1))
        region[0]=1
        g["WC3PocCivicWoodActor"][0]="unknown"
        self.assertFalse(claim(0,0,"hero",1,1))
        g["WC3PocCivicWoodActor"][0]="clerk"
        near.remove("hero")
        near.add("other")
        self.assertFalse(claim(0,0,"hero",1,1))  # No substitution of a nearer hero for the quote.
        near.add("hero")
        near.remove("other")
        self.assertEqual(minted,[])
        for index in range(32,56):
            g["WC3PocSatchelCell"][index]="full"
        self.assertFalse(claim(0,0,"hero",1,1))
        self.assertEqual(minted,[])
        g["WC3PocSatchelCell"][32]=None
        status["hide"]=False
        self.assertFalse(claim(0,0,"hero",1,1))
        self.assertEqual(removed,["awarded-0"])
        self.assertFalse(g["WC3PocSatchelRewardClaimed"][1])
        status["hide"]=True
        self.assertTrue(claim(0,0,"hero",1,1))
        self.assertFalse(claim(0,0,"hero",1,1))
        self.assertEqual(reentry,[False,False])
        self.assertEqual(len(notes),1)
        inv.selected[0]="hero"
        self.assertEqual(inv.get(0,"hero",0),"awarded-1")
        self.assertNotIn("awarded-1",inv.held["hero"])
        self.assertIn("native-quest",inv.held["hero"])

    def test_distinct_ryukyu_circuits_can_award_two_different_pieces_in_order(self):
        p=1
        ctx=dict(WC3PocSurveyDone=defaultdict(bool,{p*4+1:True,p*4+2:True}),
                 WC3PocSatchelRewardClaimed=defaultdict(bool),WC3PocStoryResult=defaultdict(int),
                 WC3PocDispatchFulfilled=defaultdict(bool),WC3PocWatchPaid=defaultdict(bool),
                 WC3PocBranchStudyDone=defaultdict(bool))
        run_functions(ctx,[(REWARDS,"WC3Poc_Satchel"+n) for n in ("RewardKind","RewardRaw")])
        kind, raw=(ctx["WC3Poc_Satchel"+n] for n in ("RewardKind","RewardRaw"))
        self.assertEqual(raw(kind(p,6)),"ZE03")
        ctx["WC3PocSatchelRewardClaimed"][p*16+3]=True
        self.assertEqual(raw(kind(p,6)),"ZE09")
        ctx["WC3PocSurveyDone"][p*4+2]=False
        self.assertEqual(kind(p,6),0)
        ctx["WC3PocDispatchFulfilled"][p*64+6]=True
        self.assertEqual(raw(kind(p,5)),"ZE0A")
        self.assertEqual(kind(0,5),0)
