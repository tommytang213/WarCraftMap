from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions
from original_goal_text import align_original_goal_text

SRC = Path(__file__).resolve().parents[1] / "src"


class DeedAftermathTests(unittest.TestCase):
    def test_personal_original_deed_flag_opens_only_its_own_port_story(self):
        env = dict(WC3PocStoryGateKind={244:19,245:19,246:19,247:19},
                   WC3PocStoryGateValue={244:1,245:2,246:3,247:4},
                   WC3PocDeedDone=defaultdict(bool,{1:True,6:True,11:True,4:True}),
                   Player=int, GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:100,
                   WC3Poc_SponsorAudience=lambda *_:False, WC3Poc_PoliticalTradeOpen=lambda *_:False,
                   WC3Poc_TownPetitionChoice=lambda *_:0, WC3Poc_SponsorPetition=lambda *_:False,
                   WC3Poc_StoryGateOpen=lambda _:self.fail("must not use global gate"))
        run_functions(env, [(SRC/"ports.j","WC3Poc_StoryPlayerGateOpen")])
        f=env["WC3Poc_StoryPlayerGateOpen"]
        for player in range(3):
            self.assertEqual([f(n,player) for n in range(244,248)],
                             [idx==player for idx in range(4)])
        self.assertFalse(f(244,12))

    def test_unknown_native_objective_text_requires_review(self):
        with self.assertRaisesRegex(ValueError,"witness changed"):
            align_original_goal_text('call CreateQuestBJ(bj_QUESTTYPE_REQ_DISCOVERED,"勝利","unexpected","icon")'.encode())

    def test_real_deed_to_sequel_settlement_keeps_personal_choices_and_world_effects_separate(self):
        import json
        stories = {r["id"]:r for r in json.loads((SRC.parent/"scenario/ports.json").read_text())["stories"]}
        chosen = {n:stories[n] for n in (244, 247, 248)}
        fields = ("StoryGateKind StoryGateValue StoryPort StoryTitle StoryResult StoryDestination "
                  "StoryOutcome StoryImpactType StoryImpactGood StoryRespect StoryRewardGold "
                  "StoryRewardLumber StoryImpactSettled StoryWorldBranch OfferCap DemandCap "
                  "MarketOffer MarketDemand PoliticalDefense GoodName PortName CurrentStory CurrentBranch "
                  "StoryTraveler QuestNpcActor PortRespect StoryRepairDeadline StoryRepairEpisode")
        g = {"WC3Poc"+key:defaultdict(int) for key in fields.split()}
        paid, positions = [], {}
        g.update(Player=int, GetPlayerId=int, GetUnitTypeId=lambda _:1, GetWidgetLife=lambda _:100,
                 GetOwningPlayer=lambda u:u[0], WC3PocQuestNpcReady=True,
                 WC3PocDeedDone=defaultdict(bool,{1:True,5:True,9:True}),
                 WC3Poc_QuestNpcSessionPort=lambda p,i:positions.get(i,0),
                 WC3Poc_FindPortMatching=lambda p,u,port:port if positions.get(p)==port else 0,
                 WC3Poc_StoryCost=lambda *a:paid.append(a) or True,
                 WC3Poc_Say=lambda *_:None, I2S=str, IMinBJ=min, IMaxBJ=max,
                 WC3Poc_CrewBondCredit=lambda *_:None,
                 WC3Poc_SponsorAudience=lambda *_:False, WC3Poc_PoliticalTradeOpen=lambda *_:True,
                 WC3Poc_TownPetitionChoice=lambda *_:0, WC3Poc_SponsorPetition=lambda *_:False,
                 WC3Poc_StoryGateOpen=lambda *_:False, WC3PocCouncilRounds=25)
        g["WC3PocGoodName"].update({4:"Sailcloth",6:"Hardwood"})
        for n,row in chosen.items():
            g["WC3PocStoryGateKind"][n] = 19 if n==244 else 12
            g["WC3PocStoryGateValue"][n] = 1 if n==244 else 488 + int(n==248)
            for idx,r in enumerate(row["routes"]):
                branch = n*2+idx
                for field,key in (("StoryDestination","destination"),("StoryOutcome","outcome"),
                                  ("StoryRespect","reputation"),("StoryRewardGold","rewardGold"),
                                  ("StoryRewardLumber","rewardLumber")):
                    g["WC3Poc"+field][branch] = r[key]
                g["WC3PocStoryImpactType"][branch] = {"offer":1,"demand":2,"defense":3}[r["impact"]["kind"]]
                g["WC3PocStoryImpactGood"][branch] = r["impact"]["good"]
            g["WC3PocStoryPort"][n] = row["port"]
            g["WC3PocStoryTitle"][n] = row["title"]
        run_functions(g, [(SRC/"ports.j","WC3Poc_"+name) for name in
                          ("StoryPlayerGateOpen","StoryImpactText","StoryApplyImpact","StoryClose")])
        check, close = g["WC3Poc_StoryPlayerGateOpen"], g["WC3Poc_StoryClose"]

        def settle(p,n,b,*,substitute=False):
            g["WC3PocCurrentStory"][p] = n
            g["WC3PocCurrentBranch"][p] = b
            g["WC3PocStoryTraveler"][p] = (p,"original")
            g["WC3PocQuestNpcActor"][p] = (p,"substitute" if substitute else "original")
            positions[p] = g["WC3PocStoryDestination"][b]
            close(p,p,True)

        self.assertTrue(check(244,0))
        self.assertFalse(check(247,0))
        settle(0,244,488,substitute=True)
        self.assertFalse(check(247,0))
        self.assertEqual(paid,[])
        settle(0,244,488)
        settle(1,244,489)
        settle(2,244,488)
        self.assertEqual((check(247,0),check(248,0),check(247,1),check(248,1)),(True,False,False,True))
        self.assertEqual(g["WC3PocStoryWorldBranch"][244],488)
        self.assertEqual(g["WC3PocDemandCap"][11*16+4],0)
        settle(0,247,494)
        self.assertEqual(g["WC3PocDemandCap"][6*16+6],1)
        self.assertEqual(g["WC3PocStoryWorldBranch"][247],494)
        settle(2,247,495)
        self.assertEqual(g["WC3PocPoliticalDefense"][11],0)
        self.assertEqual(g["WC3PocStoryResult"][2*256+247],495)
        settle(1,248,496)
        self.assertEqual(g["WC3PocOfferCap"][11*16+4],1)
        self.assertEqual(len(paid),6)
