"""Exercise the exact origin advice and its preexisting delivery gate."""
from pathlib import Path
from collections import defaultdict
import unittest
from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"

class OpeningOriginAdvice(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.g = dict(
            WC3PocBackground=defaultdict(int, {0:1, 1:2, 2:3}),
            WC3PocPortOpeningFollowup=defaultdict(int, {3:258, 9:259}),
            WC3PocStoryGateKind=defaultdict(int, {258:20, 259:20}),
            WC3PocStoryGateValue=defaultdict(int, {258:27, 259:28}),
            WC3PocStoryPort=defaultdict(int, {258:3, 259:9}),
            WC3PocStoryRotation=defaultdict(int), WC3PocStoryResult=defaultdict(int),
            WC3PocStoryWorldBranch=defaultdict(int), WC3PocStoryWorldPlayer=defaultdict(int),
            WC3PocStoryImpactType=defaultdict(lambda:1),
            WC3PocStoryLabel=defaultdict(lambda:"personal choice"),
            WC3PocStoryOutcome=defaultdict(lambda:"global outcome"),
            WC3PocDispatchOpening=defaultdict(bool, {27:True,28:True}),
            WC3PocDispatchFrom=defaultdict(int, {27:4,28:7}),
            WC3PocDispatchFulfilled=defaultdict(bool),
            WC3PocQuestNpcReady=True, WC3PocQuestNpcActor=defaultdict(lambda:None),
            WC3PocQuestNpcPort=defaultdict(int), WC3PocCurrentBranch=defaultdict(int),
            WC3PocStoryTraveler=defaultdict(lambda:None), WC3PocStoryDestination=defaultdict(int),
            GetPlayerId=int, GetOwningPlayer=lambda _:None, Player=int,GetWidgetLife=lambda _:0,ModuloInteger=lambda a,b:a%b,
            WC3Poc_StoryGateOpen=lambda *_:False, WC3Poc_SponsorAudience=lambda *_:False,
            WC3Poc_PoliticalTradeOpen=lambda *_:False, WC3Poc_TownPetitionChoice=lambda *_:0,
            WC3Poc_SponsorPetition=lambda *_:False,
            WC3Poc_QuestNpcNear=lambda p,npc,actor,port: npc==f"npc{port}" and actor==f"actor{p}",
            WC3Poc_Say=lambda *a:self.events.append(("say",*a)),
            WC3Poc_StoryMenuBoard=lambda *a:self.events.append(("board",*a)),
            WC3Poc_StoryMenuDetail=lambda *a:self.events.append(("detail",*a)))
        run_functions(self.g,[(SRC/"ports.j",n) for n in ("WC3Poc_StoryResultIndex","WC3Poc_StoryPlayerGateOpen","WC3Poc_StoryIsOffered","WC3Poc_StoryReceiptText")]+
            [(SRC/"panel.j",n) for n in ("WC3Poc_OpeningOriginStoryLine","WC3Poc_OpeningOriginFreightLine","WC3Poc_QuestNpcInteract")])
        self.story=self.g["WC3Poc_OpeningOriginStoryLine"]
        self.freight=self.g["WC3Poc_OpeningOriginFreightLine"]
        self.talk=self.g["WC3Poc_QuestNpcInteract"]

    def test_origin_advice_stays_on_exact_order_with_no_extra_rewards(self):
        for port,order in ((4,27),(7,28)):
            lines=[self.freight(i,port,order) for i in range(3)]
            self.assertTrue(all(lines))
            self.assertEqual(len(set(lines)),3)
            self.assertEqual(self.freight(3,port,order),"")
            self.assertEqual(self.freight(0,port+1,order),"")
            self.g["WC3PocDispatchFulfilled"][order]=True
            self.assertEqual(self.freight(0,port,order),"")
            self.assertTrue(self.freight(1,port,order))
            self.assertEqual(self.g["WC3PocDispatchFulfilled"][64+order],False)

    def test_actual_clerk_advice_requires_owned_fulfillment_and_respects_story_result(self):
        for port,order,lead in ((3,27,258),(9,28,259)):
            self.assertEqual(self.story(0,port),"")
            self.assertFalse(self.talk(0,f"npc{port}","actor1",port))
            for i in range(3): self.g["WC3PocDispatchFulfilled"][i*64+order]=True
            self.g["WC3PocDispatchFulfilled"][3*64+order]=True
            choices=[self.story(i,port) for i in range(3)]
            self.assertTrue(all(choices))
            self.assertEqual(len(set(choices)),3)
            self.assertEqual(self.story(3,port),"")
            self.assertTrue(self.talk(1,f"npc{port}","actor1",port))
            self.assertEqual(self.events[-2:],[("say",1,choices[1]),("board",1,1,1)])
            idx=self.g["WC3Poc_StoryResultIndex"](1,lead)
            self.g["WC3PocStoryResult"][idx]=lead*2
            self.g["WC3PocStoryWorldBranch"][lead]=lead*2
            self.g["WC3PocStoryWorldPlayer"][lead]=2
            first=self.story(1,port)
            self.g["WC3PocStoryResult"][idx]=lead*2+1
            self.g["WC3PocStoryWorldBranch"][lead]=lead*2+1
            second=self.story(1,port)
            self.assertTrue(first and second)
            self.assertNotEqual(first,second)
            self.assertNotIn(first,choices)
            self.assertNotIn(second,choices)
            self.assertEqual(self.story(0,port),choices[0])
            # Other captain's opposite OR matching resolution must not credit us
            # with a world impact. Reuse the canonical neutral receipt.
            other_idx=self.g["WC3Poc_StoryResultIndex"](0,lead)
            for result in (lead*2,lead*2+1):
                self.g["WC3PocStoryResult"][other_idx]=result
                self.assertEqual(self.story(0,port),self.g["WC3Poc_StoryReceiptText"](0,lead,result))
                self.assertNotIn(self.story(0,port),(first,second))
            self.g["WC3PocStoryResult"][other_idx]=0
            self.g["WC3PocStoryResult"][idx]=-1
            self.assertEqual(self.story(1,port),"")
            self.assertEqual(self.g["WC3PocStoryResult"][idx],-1)
            self.g["WC3PocCurrentBranch"][1]=lead*2
            self.g["WC3PocStoryTraveler"][1]="actor1"
            self.g["WC3PocStoryDestination"][lead*2]=port
            self.assertTrue(self.talk(1,f"npc{port}","actor1",port))
            self.assertEqual(self.events[-1],("detail",1,1,False))
            self.g["WC3PocCurrentBranch"][1]=0
