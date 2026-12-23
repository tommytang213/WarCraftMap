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

    def _settlement_fixture(self, *stories_to_load):
        import json
        stories = {r["id"]:r for r in json.loads((SRC.parent/"scenario/ports.json").read_text())["stories"]}
        chosen = {n:stories[n] for n in stories_to_load}
        fields = ("StoryGateKind StoryGateValue StoryPort StoryTitle StoryResult StoryDestination StoryLabel "
                  "StoryOutcome StoryImpactType StoryImpactGood StoryRespect StoryRewardGold "
                  "StoryRewardLumber StoryImpactSettled StoryWorldBranch StoryWorldPlayer OfferCap DemandCap "
                  "MarketOffer MarketDemand PoliticalDefense CivilianSignalWatch GoodName PortName CurrentStory CurrentBranch "
                  "StoryTraveler QuestNpcActor PortRespect StoryRepairDeadline StoryRepairEpisode")
        g = {"WC3Poc"+key:defaultdict(int) for key in fields.split()}
        paid, positions = [], {}
        g.update(Player=int, GetPlayerId=int, GetUnitTypeId=lambda _:1, GetWidgetLife=lambda _:100,
                 GetOwningPlayer=lambda u:u[0], WC3PocQuestNpcReady=True,
                 WC3PocDeedDone=defaultdict(bool,{i*4+deed:True for i in (0,1,2,11) for deed in (1,3)}),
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
            gate = row["gate"]
            value = gate["value"]
            g["WC3PocStoryGateKind"][n] = 19 if gate["kind"] == "originalDeed" else 12
            g["WC3PocStoryGateValue"][n] = value if isinstance(value, int) else 2*value["story"] + value["side"]
            for idx,r in enumerate(row["routes"]):
                branch = n*2+idx
                for field,key in (("StoryDestination","destination"),("StoryOutcome","outcome"),("StoryLabel","label"),
                                  ("StoryRespect","reputation"),("StoryRewardGold","rewardGold"),
                                  ("StoryRewardLumber","rewardLumber")):
                    g["WC3Poc"+field][branch] = r[key]
                g["WC3PocStoryImpactType"][branch] = {"offer":1,"demand":2,"defense":3,"pilotWatch":6}[r["impact"]["kind"]]
                g["WC3PocStoryImpactGood"][branch] = r["impact"]["good"]
            g["WC3PocStoryPort"][n] = row["port"]
            g["WC3PocStoryTitle"][n] = row["title"]
        run_functions(g, [(SRC/"ports.j","WC3Poc_"+name) for name in
                          ("StoryPlayerGateOpen","StoryImpactText","StoryApplyImpact","StoryReceiptText","StoryClose")])
        check, close = g["WC3Poc_StoryPlayerGateOpen"], g["WC3Poc_StoryClose"]

        def settle(p,n,b,*,substitute=False):
            g["WC3PocCurrentStory"][p] = n
            g["WC3PocCurrentBranch"][p] = b
            g["WC3PocStoryTraveler"][p] = (p,"original")
            g["WC3PocQuestNpcActor"][p] = (p,"substitute" if substitute else "original")
            positions[p] = g["WC3PocStoryDestination"][b]
            close(p,p,True)

        return g, paid, check, settle

    def test_real_deed_to_sequel_settlement_keeps_personal_choices_and_world_effects_separate(self):
        g, paid, check, settle = self._settlement_fixture(244, 247, 248)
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
        self.assertTrue(g["WC3PocCivilianSignalWatch"][6])
        self.assertFalse(g["WC3PocCivilianSignalWatch"][11])
        self.assertEqual(g["WC3PocStoryWorldBranch"][247],494)
        settle(2,247,495)
        self.assertEqual(g["WC3PocPoliticalDefense"][11],0)
        self.assertEqual(g["WC3PocStoryResult"][2*256+247],495)
        settle(1,248,496)
        self.assertEqual(g["WC3PocOfferCap"][11*16+4],1)
        self.assertEqual(len(paid),6)

    def test_authored_manila_followup_keeps_choices_separate_across_result_boundary(self):
        g, paid, check, settle = self._settlement_fixture(246, 252, 256, 257)
        key = g["WC3Poc_StoryResultIndex"]
        for p in (0, 11):
            self.assertTrue(check(246,p))
            self.assertFalse(check(256,p))
            settle(p,246,493)
            self.assertTrue(check(252,p))
            settle(p,252,504)
            self.assertTrue(check(256,p))
            self.assertFalse(check(257,p))
        settle(0,256,513,substitute=True)
        self.assertFalse(check(257,0))
        self.assertEqual(len(paid),4)
        settle(0,256,513)
        settle(11,256,512)
        self.assertTrue(check(257,0))
        self.assertFalse(check(257,11))
        self.assertFalse(check(257,1))
        settle(0,257,514)
        for p, n, branch in ((0,252,504),(11,252,504),(0,256,513),
                             (11,256,512),(0,257,514),(11,257,0)):
            self.assertEqual(g["WC3PocStoryResult"][key(p,n)],branch)
        self.assertEqual(g["WC3PocStoryWorldBranch"][256],513)
        self.assertEqual(g["WC3PocStoryWorldBranch"][257],514)
        self.assertEqual(len(paid),7)
