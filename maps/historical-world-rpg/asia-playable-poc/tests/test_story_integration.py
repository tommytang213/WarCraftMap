from collections import defaultdict
import json
from pathlib import Path
import unittest

from jass_subset import run_functions

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "src"


class StoryIntegrationTests(unittest.TestCase):
    def setUp(self):
        catalog = json.loads((HERE / "scenario/ports.json").read_text())
        self.row = catalog["stories"][41 - 1]  # War-gated Wenzhou request.
        self.n = self.row["id"]
        fields = ("CurrentStory CurrentBranch StoryPort StoryPreferredTraveler StoryTraveler "
                  "StoryCostGold StoryCostLumber StoryRewardGold StoryRewardLumber StoryGateKind StoryGateValue "
                  "StoryDestination StoryLabel StoryOutcome StoryRespect StoryResult StoryTitle PortVisitor PortName "
                  "PoliticalOwner OccupationOwner OccupationChoice CoastalWar PiracyRiskUntil CivicLevel FreeFormerFaction HistoryOutcome PortRespect OfferCap "
                  "MarketOffer DemandCap MarketDemand PoliticalDefense StoryImpactSettled StoryWorldBranch StoryWorldPlayer StoryImpactType StoryImpactGood GoodName StoryRepairDeadline StoryRepairEpisode PortRepairEpisode PortRepairUntil")
        self.s = {f"WC3Poc{field}": defaultdict(int) for field in fields.split()}
        for field in ("StoryPreferredTraveler", "StoryTraveler", "PortVisitor"):
            self.s[f"WC3Poc{field}"] = defaultdict(lambda: None)
        self.costs, self.bonds, self.messages = [], [], []
        self.positions = {"p0a": 3, "p0b": 3, "p1a": 3}
        self.owners = {"p0a": 0, "p0b": 0, "p1a": 1}
        self.s.update(
            WC3Poc_SponsorAudience=lambda *_:False, WC3Poc_SponsorPetition=lambda *_:False,
            WC3Poc_PoliticalTradeOpen=lambda *_:True,
            WC3Poc_StoryCost=self.cost, WC3Poc_FindPortMatching=self.find,
            GetUnitName=lambda u:u, Player=int, GetPlayerId=int, IMaxBJ=max, GetUnitTypeId=lambda u:int(u in self.positions),
            WC3PocCouncilRounds=20, GetWidgetLife=lambda u:10.0 if u in self.positions else 0.0, GetOwningPlayer=self.owners.get,
            I2S=str, IMinBJ=min, WC3Poc_Say=lambda p,m:self.messages.append((p,m)),
            WC3Poc_CrewBondCredit=lambda *r:self.bonds.append(r),
        )
        self.s["WC3PocStoryPort"][self.n] = self.row["port"]
        self.s["WC3PocStoryGateKind"][self.n] = 2
        self.s["WC3PocPoliticalOwner"][3] = 2
        self.s["WC3PocCoastalWar"][2] = 1
        self.s["WC3PocStoryTitle"][self.n] = self.row["title"]
        for port in catalog["ports"]:
            self.s["WC3PocPortName"][port["id"]] = port["name"]
        self.s["WC3PocGoodName"].update({1:"Rice",2:"Porcelain",3:"Silk",4:"Sailcloth",5:"Cloves",6:"Hardwood"})
        for i, route in enumerate(self.row["routes"]):
            b = self.n*2+i
            mapping = dict(Destination="destination", CostGold="costGold", CostLumber="costLumber",
                           RewardGold="rewardGold", RewardLumber="rewardLumber", Respect="reputation",
                           Outcome="outcome", Label="label")
            for symbol,key in mapping.items():
                self.s[f"WC3PocStory{symbol}"][b] = route[key]
            impact = route["impact"]
            self.s["WC3PocStoryImpactGood"][b] = impact["good"]
            self.s["WC3PocStoryImpactType"][b] = {"offer":1,"demand":2,"defense":3,"repair":4,"signal":5,"pilotWatch":6}[impact["kind"]]
        self.s["WC3Poc_TownPetitionChoice"] = lambda *_:0
        self.s.update(WC3PocQuestNpcReady=False, WC3PocQuestNpcActor=defaultdict(lambda:None), WC3Poc_QuestNpcSessionPort=lambda p,i:0,
                      WC3Poc_StoryDestinationReady=lambda *_:True)
        run_functions(self.s, [(SRC / "accord_keys.j", "WC3Poc_Accord"+n) for n in ("Pair","Key")])
        run_functions(self.s, [(SRC / "ports.j", f"WC3Poc_{name}") for name in
                              ("StoryGateOpen","StoryPlayerGateOpen","StoryImpactText","StoryApplyImpact","StoryReceiptText","StoryPick","StoryClose")])

    def find(self,p,bound,port):
        self.s["WC3PocPortVisitor"][p] = None
        candidates = [bound] if bound is not None else list(self.positions)
        for unit in candidates:
            if self.owners.get(unit) == p and self.positions.get(unit) == port:
                self.s["WC3PocPortVisitor"][p] = unit
                return port
        return 0

    def cost(self,p,g,l):
        self.costs.append((p,g,l))
        return True

    def test_unavailable_destination_removes_only_that_paid_choice(self):
        options=[]
        self.s["WC3PocCurrentStory"][0]=self.n
        self.s["WC3PocStoryDestination"][self.n*2]=3
        self.s["WC3PocStoryDestination"][self.n*2+1]=4
        self.s.update(WC3PocQuestNpcReady=True, WC3PocStoryBrief={self.n:"brief"},
            WC3PocStoryMenu={0:"menu"},WC3PocStoryMenuShown={},WC3PocStoryMenuBranch={},
            WC3Poc_StoryMenuClear=lambda *_:options.clear(),WC3Poc_StoryMenuBoard=lambda *_:None,
            WC3Poc_StoryMenuOption=lambda i,cell,label:options.append(cell),
            WC3Poc_StoryMenuQuote=lambda *_:None,WC3Poc_StoryDestinationReady=lambda port:port==4,
            DialogSetMessage=lambda *_:None,DialogDisplay=lambda *_:None)
        run_functions(self.s,[(SRC/"panel.j","WC3Poc_StoryMenuDetail")])
        self.s["WC3Poc_StoryMenuDetail"](0,0,False)
        self.assertNotIn(10,options)
        self.assertIn(6,options)
        self.assertIn(17,options)
        self.assertFalse(self.costs)
        self.assertEqual(self.s["WC3PocCurrentBranch"][0],0)

    def test_missing_destination_contact_blocks_payment_and_rechecks_restored_site(self):
        port=self.s["WC3PocStoryDestination"][self.n*2+1]
        state={"present":False,"hidden":False,"owner":15,"role":1,"registered":True,"alive":True}
        self.s.update(WC3PocQuestNpcReady=True,WC3Poc_QuestNpcSessionPort=lambda *_:3,
            WC3PocPortCount=11,WC3PocWorldObject="registry",WC3PocWorldCount=1,
            WC3PocQuestNpcUnit=defaultdict(lambda:None),WC3PocWorldSite={1:"destination"},
            WC3PocWorldPort={1:port},WC3PocWorldRole={1:1},WC3PocWorldQuest=1,
            PLAYER_NEUTRAL_PASSIVE=15,
            LoadInteger=lambda *a:1 if state["registered"] else 0,GetHandleId=lambda _:91,
            IsUnitHidden=lambda _:state["hidden"],
            GetUnitTypeId=lambda u:1 if u!="destination" or state["present"] else 0,
            GetWidgetLife=lambda u:10.0 if u!="destination" or state["alive"] else 0.0,
            GetOwningPlayer=lambda u:state["owner"] if u=="destination" else self.owners.get(u))
        self.s["WC3PocWorldRole"][1]=1
        self.s["WC3PocQuestNpcActor"][0]="p0b"
        self.s["WC3PocCurrentStory"][0]=self.n
        run_functions(self.s,[(SRC/"ports.j","WC3Poc_StoryDestinationReady")])
        pick=self.s["WC3Poc_StoryPick"]
        pick(0,0,1)
        self.assertEqual(self.costs,[])
        self.s["WC3PocQuestNpcUnit"][port]="destination"
        state["present"]=True
        for key,invalid,valid in (("hidden",True,False),("owner",0,15),("registered",False,True),("alive",False,True)):
            state[key]=invalid
            pick(0,0,1)
            self.assertEqual(self.costs,[])
            self.assertEqual(self.s["WC3PocCurrentBranch"][0],0)
            state[key]=valid
        self.s["WC3PocWorldRole"][1]=2
        pick(0,0,1)
        self.assertEqual(self.costs,[])
        self.s["WC3PocWorldRole"][1]=1
        pick(0,0,1)
        self.assertEqual(len(self.costs),1)
        self.assertEqual(self.s["WC3PocCurrentBranch"][0],self.n*2+1)
        self.assertEqual(self.s["WC3PocStoryTraveler"][0],"p0b")
        pick(0,0,1)
        self.assertEqual(len(self.costs),1)

    def test_npc_binding_blocks_legacy_acceptance_and_wrong_payout(self):
        self.s["WC3PocQuestNpcReady"] = True
        session = [0]
        self.s["WC3Poc_QuestNpcSessionPort"] = lambda p,i:session[0]
        self.s["WC3PocQuestNpcActor"][0] = "p0b"
        self.s["WC3PocCurrentStory"][0] = self.n
        self.s["WC3Poc_StoryPick"](0,0,1)
        self.assertFalse(self.costs)
        session[0] = 3
        self.s["WC3Poc_StoryPick"](0,0,1)
        self.assertEqual(self.s["WC3PocStoryTraveler"][0], "p0b")
        self.positions["p0a"] = self.positions["p0b"] = 4
        self.s["WC3PocQuestNpcActor"][0] = "p0a"
        session[0] = 4
        self.s["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(len(self.costs),1)
        self.s["WC3PocQuestNpcActor"][0] = "p0b"
        session[0] = 3
        self.s["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(len(self.costs),1)
        session[0] = 4
        self.s["WC3Poc_StoryClose"](0,0,True)
        self.s["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(self.costs,[(0,0,1),(0,-51,-4)])

    def test_alternate_actor_does_not_finish_and_expiring_war_does_not_void_commitment(self):
        self.s["WC3PocCurrentStory"][0] = self.n
        self.s["WC3PocStoryPreferredTraveler"][0] = "p0b"
        self.s["WC3Poc_StoryPick"](0,0,1)
        self.assertEqual(self.costs, [(0,0,1)])
        self.assertEqual(self.s["WC3PocStoryTraveler"][0],"p0b")
        self.s["WC3PocCoastalWar"][2] = 0
        self.positions["p0a"] = 4
        self.s["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(len(self.costs),1)
        self.positions["p0b"] = 4
        self.s["WC3Poc_StoryClose"](0,0,True)
        self.s["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(self.costs,[(0,0,1),(0,-51,-4)])
        self.assertEqual(self.s["WC3PocStoryResult"][self.n], self.n*2+1)
        self.assertEqual(self.bonds,[(0,"p0b",1)])
        self.assertEqual(self.s["WC3PocDemandCap"][65], 1)

    def test_paid_story_ends_once_on_exact_traveler_transfer_and_recapture(self):
        g, n = self.s, self.n
        current = ["p0b", 0]
        g.update(GetTriggerUnit=lambda:current[0], GetChangingUnitPrevOwner=lambda:current[1])
        run_functions(g, [(SRC/"ports.j", "WC3Poc_"+name) for name in ("StoryOwnerChanged","StoryDeath")])
        script = (SRC/"ports.j").read_text()
        self.assertIn("call TriggerRegisterAnyUnitEventBJ(transfers, EVENT_PLAYER_UNIT_CHANGE_OWNER)", script)
        self.assertIn("call TriggerAddAction(transfers, function WC3Poc_StoryOwnerChanged)", script)
        self.positions["p2a"] = 3
        self.owners["p2a"] = 2
        for captain, actor in ((0,"p0b"), (2,"p2a")):
            g["WC3PocCurrentStory"][captain] = n
            g["WC3PocStoryPreferredTraveler"][captain] = actor
            g["WC3Poc_StoryPick"](captain,captain,0)
        self.assertEqual(len(self.costs),2)
        # A same-owner event must not terminate a valid commission.
        g["WC3Poc_StoryOwnerChanged"]()
        self.assertEqual(g["WC3PocCurrentBranch"][0],n*2)
        self.owners["p0b"] = 1
        g["WC3Poc_StoryOwnerChanged"]()
        g["WC3Poc_StoryOwnerChanged"]()
        self.assertEqual(g["WC3PocStoryResult"][n],-1)
        self.assertEqual(g["WC3PocPortRespect"][3],-1)
        self.assertIsNone(g["WC3PocStoryTraveler"][0])
        self.assertEqual(g["WC3PocCurrentBranch"][2],n*2)
        g["WC3PocCurrentStory"][1] = n
        g["WC3PocStoryPreferredTraveler"][1] = "p0b"
        g["WC3Poc_StoryPick"](1,1,0)
        self.assertEqual(g["WC3PocStoryTraveler"][1],"p0b")
        current[1] = 1
        self.owners["p0b"] = 0
        g["WC3Poc_StoryOwnerChanged"]()
        g["WC3Poc_StoryDeath"]()
        self.assertEqual(g["WC3PocStoryResult"][256+n],-1)
        self.assertEqual(g["WC3PocPortRespect"][35],-1)
        self.assertEqual(g["WC3PocCurrentBranch"][0],0)
        self.assertEqual(g["WC3PocCurrentBranch"][1],0)
        self.assertEqual(g["WC3PocCurrentBranch"][2],n*2)
        self.assertEqual(len(self.costs),3)
        self.assertFalse(self.bonds)
        self.assertFalse(g["WC3PocStoryImpactSettled"][n])
        self.assertEqual(g["WC3PocOfferCap"][49],0)
        # Defensive cleanup of duplicate stale commitments from an older save.
        for captain in (0,1):
            g["WC3PocCurrentStory"][captain] = n
            g["WC3PocCurrentBranch"][captain] = n*2
            g["WC3PocStoryTraveler"][captain] = "p0b"
        g["WC3Poc_StoryDeath"]()
        g["WC3Poc_StoryDeath"]()
        self.assertEqual(g["WC3PocCurrentBranch"][0],0)
        self.assertEqual(g["WC3PocCurrentBranch"][1],0)
        self.assertEqual(g["WC3PocPortRespect"][3],-2)
        self.assertEqual(g["WC3PocPortRespect"][35],-2)
        self.assertEqual(g["WC3PocStoryTraveler"][2],"p2a")
        self.assertEqual(len(self.costs),3)

    def test_offer_expires_before_payment_when_war_ends(self):
        self.s["WC3PocCurrentStory"][0] = self.n
        self.s["WC3PocCoastalWar"][2] = 0
        self.s["WC3Poc_StoryPick"](0,0,0)
        self.assertEqual(self.costs,[])
        self.assertEqual(self.s["WC3PocCurrentBranch"][0],0)

    def test_second_player_can_settle_but_cannot_repeat_world_change(self):
        for p in (0,1):
            self.s["WC3PocCurrentStory"][p] = self.n
            self.s["WC3Poc_StoryPick"](p,p,0)
            self.s["WC3Poc_StoryClose"](p,p,True)
        self.assertEqual(self.costs,[(0,13,2),(0,-44,-3),(1,13,2),(1,-44,-3)])
        self.assertEqual(self.s["WC3PocOfferCap"][49],1)
        self.assertEqual(self.s["WC3PocStoryResult"][self.n],self.n*2)
        self.assertEqual(self.s["WC3PocStoryResult"][256+self.n],self.n*2)

    def test_personal_receipt_never_claims_another_captains_world_outcome(self):
        marker = ("這次協議並未改變港口局勢" if getattr(self,"packed_locale",False)
                  else "no new shared harbor change")
        for later_side in (0, 1):
            with self.subTest(later_side=later_side):
                self.setUp()
                g, n = self.s, self.n
                # Player 1 is first; zero is not a sentinel for their attribution.
                for player, side, traveler in ((1, 0, "p1a"), (0, later_side, "p0a")):
                    g["WC3PocCurrentStory"][player] = n
                    g["WC3Poc_StoryPick"](player, player, side)
                    self.positions[traveler] = g["WC3PocStoryDestination"][2*n+side]
                    g["WC3Poc_StoryClose"](player, player, True)
                self.assertEqual(g["WC3PocStoryWorldBranch"][n], 2*n)
                self.assertEqual(g["WC3PocStoryWorldPlayer"][n], 2)
                self.assertEqual(len(self.costs), 4)
                self.assertIn((1,g["WC3PocStoryOutcome"][2*n]),self.messages)
                self.assertNotIn((0,g["WC3PocStoryOutcome"][2*n+later_side]),self.messages)
                self.assertTrue(any(p==0 and marker in m for p,m in self.messages))
                g["WC3PocStoryCount"] = n
                run_functions(g,[(SRC/"ports.j","WC3Poc_PortRecordedStory")])
                self.messages.clear()
                g["WC3Poc_PortRecordedStory"](0,0,n)
                g["WC3Poc_PortRecordedStory"](1,1,n)
                self.assertIn(marker,self.messages[0][1])
                self.assertEqual(self.messages[1],(1,g["WC3PocStoryTitle"][n]+": "+g["WC3PocStoryOutcome"][2*n]))

    def test_risk_notice_closes_before_payment_and_stays_bound_after_choice(self):
        g = self.s
        g["WC3PocStoryGateKind"][self.n] = 9
        g["WC3PocStoryGateValue"][self.n] = 6
        g["WC3PocPiracyRiskUntil"][3] = 26
        self.assertTrue(g["WC3Poc_StoryGateOpen"](self.n))
        g["WC3PocPiracyRiskUntil"][3] = 25
        g["WC3PocCurrentStory"][0] = self.n
        g["WC3Poc_StoryPick"](0,0,0)
        self.assertEqual(self.costs, [])
        g["WC3PocPiracyRiskUntil"][3] = 29
        g["WC3PocCurrentStory"][0] = self.n
        g["WC3Poc_StoryPick"](0,0,0)
        g["WC3PocCouncilRounds"] = 29
        g["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(self.costs, [(0,13,2),(0,-44,-3)])

    def test_reconstruction_shortens_only_its_original_schedule(self):
        for same_deadline in (False, True):
            with self.subTest(reused_deadline=same_deadline):
                self.setUp()
                self.check_repair_schedule(same_deadline)

    def check_repair_schedule(self, same_deadline):
        s=self.s
        n=self.n
        s["WC3PocStoryGateKind"][n]=18
        s["WC3Poc_TownPetitionChoice"]=lambda *_:n
        s["WC3PocStoryImpactType"][2*n]=4
        s["WC3PocStoryImpactGood"][2*n]=0
        s["WC3PocStoryDestination"][2*n]=3
        s["WC3PocPortRepairUntil"][3]=24
        s["WC3PocPortRepairEpisode"][3]=2
        s["WC3PocCurrentStory"][0]=n
        s["WC3Poc_StoryPick"](0,0,0)
        self.assertEqual(s["WC3PocStoryRepairDeadline"][0],24)
        self.assertEqual(s["WC3PocStoryRepairEpisode"][0],2)
        if same_deadline:
            s["WC3PocPortRepairEpisode"][3]=3
        else:
            s["WC3PocCouncilRounds"]=25
            s["WC3PocPortRepairUntil"][3]=33
        current=s["WC3PocPortRepairUntil"][3]
        s["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(s["WC3PocPortRepairUntil"][3],current)
        self.assertEqual(s["WC3PocStoryResult"][n],n*2)
        self.assertFalse(s["WC3PocStoryImpactSettled"][n])
        self.assertEqual(s["WC3PocStoryRepairDeadline"][0],0)
        s["WC3PocCurrentStory"][1]=n
        s["WC3Poc_StoryPick"](1,1,0)
        s["WC3Poc_StoryClose"](1,1,True)
        self.assertEqual(s["WC3PocPortRepairUntil"][3],current-2)
        self.assertTrue(s["WC3PocStoryImpactSettled"][n])
        self.assertIn("no new shared harbor change",s["WC3Poc_StoryReceiptText"](0,n,2*n))
        self.assertEqual(s["WC3Poc_StoryReceiptText"](1,n,2*n),s["WC3PocStoryOutcome"][2*n])

    def test_journal_pages_list_only_the_requesting_captains_closed_stories(self):
        g = self.s
        run_functions(g, [(SRC / "ports.j", "WC3Poc_PortJournal")])
        g["WC3PocStoryCount"] = 86
        g["WC3PocStoryTitle"].update({n:f"title {n}" for n in range(1,87)})
        g["WC3PocStoryResult"].update({2:4, 4:8, 7:14, 10:20, 22:44, 28:56, 86:-1, 256+6:12})
        before = dict(g["WC3PocStoryResult"])
        g["WC3Poc_PortJournal"](0,0,1)
        self.assertEqual([m.split(" |")[0] for _,m in self.messages if m.startswith("-port log ")],
                         ["-port log 2","-port log 4","-port log 7","-port log 10","-port log 22","-port log 28"])
        self.assertIn((0,"Next page: -port journal 2"),self.messages)
        self.messages.clear()
        g["WC3Poc_PortJournal"](0,0,2)
        self.assertEqual(self.messages,[(0,"-port log 86 | title 86 [abandoned]"),
                                        (0,"Journal page 2/2 | closed stories: 7")])
        self.messages.clear()
        g["WC3Poc_PortJournal"](0,0,3)
        self.assertEqual(self.messages,[(0,"No such journal page. Last page: 2.")])
        self.messages.clear()
        g["WC3Poc_PortJournal"](1,1,1)
        self.assertEqual(self.messages[0],(1,"-port log 6 | title 6 [settled]"))
        for key,val in before.items():
            self.assertEqual(g["WC3PocStoryResult"][key],val)
        self.assertEqual(self.costs,[])

    def test_oath_commission_checks_actual_companion_and_locks_exact_traveler(self):
        s=self.s
        s.update(WC3PocCrewCount=2, WC3PocCrewUnit={1:"p0b",9:"p1a"},
                 WC3PocCrewOath={1:True,9:False})
        s["WC3PocStoryGateKind"][self.n]=15
        s["WC3PocStoryGateValue"][self.n]=1
        gate=s["WC3Poc_StoryPlayerGateOpen"]
        self.assertTrue(gate(self.n,0))
        self.assertFalse(gate(self.n,1))
        s["WC3PocCurrentStory"][0]=self.n
        s["WC3PocStoryPreferredTraveler"][0]="p0a"
        self.positions["p0b"]=4
        s["WC3Poc_StoryPick"](0,0,1)
        self.assertEqual(self.costs,[])
        self.positions["p0b"]=3
        self.owners["p0b"]=1
        s["WC3Poc_StoryPick"](0,0,1)
        self.assertEqual(self.costs,[])
        self.owners["p0b"]=0
        s["WC3Poc_StoryPick"](0,0,1)
        self.assertEqual(self.costs,[(0,0,1)])
        self.assertEqual(s["WC3PocStoryTraveler"][0],"p0b")

    def test_dense_port_board_pages_only_current_open_local_stories(self):
        s = self.s
        row = s["WC3PocStoryPort"]
        row.update({n:3 for n in range(1,14)})
        row[4] = 4
        s["WC3PocStoryTitle"].update({n:f"Title {n}" for n in range(1,14)})
        s["WC3PocStoryResult"].update({1:2,2:-1,256+5:10})
        s.update(WC3PocStoryCount=13, WC3Poc_LocalPort=lambda _:3,
                 WC3Poc_StoryIsOffered=lambda n,i:n != 3)
        run_functions(s, [(SRC / "ports.j", "WC3Poc_PortBoardPage"), (SRC / "ports.j", "WC3Poc_PortBoard")])
        s["WC3Poc_PortBoard"](0,0)
        def ids():
            return [int(msg.split()[1]) for _,msg in self.messages if msg.startswith("-port ")]
        self.assertEqual(ids(), [5,6,7,8,9])
        self.assertIn((0,"Next page: -port board 2"), self.messages)
        self.messages.clear()
        s["WC3Poc_PortBoardPage"](0,0,2)
        self.assertEqual(ids(), [10,11,12,13])
        self.messages.clear()
        s["WC3Poc_PortBoardPage"](1,1,1)
        self.assertEqual(ids(), [1,2,6,7,8])
        self.messages.clear()
        s["WC3Poc_PortBoardPage"](0,0,3)
        self.assertEqual(ids(), [])
        self.assertIn((0,"No such board page. The last current page is 2."),self.messages)
        self.assertEqual(self.costs, [])

    def test_granary_story_needs_a_completed_and_actually_stocked_reserve(self):
        s=self.s
        s["WC3PocStoryGateKind"][109]=16
        s["WC3PocStoryGateValue"][109]=3
        s["WC3PocStoryPort"][109]=1
        s["WC3PocGranaryReady"]={1:0}
        s["WC3PocLocalReserve"]={1:3}
        open_gate=s["WC3Poc_StoryPlayerGateOpen"]
        self.assertFalse(open_gate(109,0))
        s["WC3PocGranaryReady"][1]=21
        self.assertFalse(open_gate(109,0))
        s["WC3PocCouncilRounds"]=21
        s["WC3PocLocalReserve"][1]=2
        self.assertFalse(open_gate(109,0))
        s["WC3PocLocalReserve"][1]=3
        self.assertTrue(open_gate(109,0))
        self.assertEqual(self.costs,[])

    def test_rank_one_commission_uses_actual_branch_and_does_not_pay_twice(self):
        from port_catalog import compile_ports
        import re

        catalog = json.loads((HERE / "scenario/ports.json").read_text())
        events = json.loads((HERE / "scenario/chronicle.json").read_text())
        ports = compile_ports(catalog, (SRC / "ports.j").read_bytes(), [e["id"] for e in events]).decode("ascii")
        identity = SRC / "country_identity.j"
        for n, p, sponsor in ((171, 0, 7), (172, 2, 10), (173, 4, 11)):
            for side in (0, 1):
                with self.subTest(story=n, side=side):
                    self.setUp()
                    g = self.s
                    for name, idx, literal in re.findall(r"set (WC3PocStory\w+)\[(\d+)\] = (.+)", ports):
                        g.setdefault(name, defaultdict(int))[int(idx)] = json.loads(literal)
                    ties = {(p,sponsor),(sponsor,p)}
                    g.update(IsPlayerAlly=lambda a,b:(a,b) in ties, WC3PocOriginalRank=defaultdict(int),
                             WC3PocStoryCount=len(catalog["stories"]), ModuloInteger=lambda a,b:a%b,
                             WC3PocStorySeed=0)
                    run_functions(g, [(identity,x) for x in ("WC3Poc_OriginalSponsor","WC3Poc_SponsorPetition")])
                    run_functions(g, [(SRC / "ports.j", "WC3Poc_" + suffix) for suffix in
                                      ("StoryIsOffered","StoryStory", "StoryPreview")])
                    row = catalog["stories"][n-1]
                    route = row["routes"][side]
                    self.owners.update({"captain":p, "decoy":p})
                    self.positions.update({"captain":row["port"], "decoy":row["port"]})
                    g["WC3Poc_StoryStory"](p,p,n)
                    self.assertEqual(g["WC3PocCurrentStory"][p],0)
                    g["WC3PocOriginalRank"][p] = 1
                    g["WC3Poc_StoryStory"](p,p,n)
                    self.assertEqual(g["WC3PocCurrentStory"][p],n)
                    ties.remove((sponsor,p))
                    g["WC3Poc_StoryPick"](p,p,side)
                    self.assertEqual(self.costs,[])
                    ties.add((sponsor,p))
                    g["WC3PocStoryPreferredTraveler"][p] = "captain"
                    closed = {row["port"]}
                    g["WC3Poc_PoliticalTradeOpen"] = lambda _, port: port not in closed
                    g["WC3Poc_StoryPick"](p,p,side)
                    self.assertFalse(g["WC3Poc_StoryPlayerGateOpen"](n,p))
                    self.assertEqual(self.costs,[])
                    closed.clear()
                    g["WC3Poc_StoryPick"](p,p,side)
                    charge = (p,route["costGold"],route["costLumber"])
                    self.assertEqual(self.costs,[charge])
                    self.assertEqual(g["WC3PocStoryTraveler"][p],"captain")
                    ties.remove((sponsor,p))  # Already committed; no retroactive invalidation.
                    closed.add(row["port"])
                    self.positions["captain"] = 0
                    self.positions["decoy"] = route["destination"]
                    g["WC3Poc_StoryClose"](p,p,True)
                    self.assertEqual(self.costs,[charge])
                    self.positions["captain"] = route["destination"]
                    g["WC3Poc_StoryClose"](p,p,True)
                    self.assertEqual(g["WC3PocStoryResult"][p*256+n],2*n+side)
                    self.assertEqual(g["WC3PocStoryWorldBranch"][n],2*n+side)
                    ties.add((sponsor,p))
                    g["WC3PocOriginalRank"][p] = 5
                    closed.clear()
                    self.positions["captain"] = row["port"]
                    g["WC3Poc_StoryStory"](p,p,n)
                    g["WC3Poc_StoryClose"](p,p,True)
                    self.assertEqual(self.costs,[charge,(p,-route["rewardGold"],-route["rewardLumber"])])

    def load_compiled_campaign(self):
        from port_catalog import compile_history, compile_ports
        import re

        catalog = json.loads((HERE / "scenario/ports.json").read_text())
        events = json.loads((HERE / "scenario/chronicle.json").read_text())
        regions = json.loads((HERE.parent / "age-of-sail-world/scenario/historical-events.json").read_text())
        ids = [row["id"] for row in events]
        packed = getattr(self, "packed_story_script", None)
        if packed:
            def rows(family):
                text = packed.read_bytes()
                bodies = re.findall(rb"(?ms)^function WC3Poc_Load" + family + rb"\d+ takes nothing returns nothing\n(.*?)^endfunction", text)
                self.assertTrue(bodies, family)
                return b"\n".join(bodies)
            scripts = ((rows(b"PortRows"), "WC3PocStory"), (rows(b"HistoryRows"), "WC3PocHistory"))
        else:
            scripts = (
                (compile_ports(catalog, (SRC / "ports.j").read_bytes(), ids), "WC3PocStory"),
                (compile_history(events, (SRC / "history.j").read_bytes(), regions, 11, 6, catalog["stories"]), "WC3PocHistory"),
            )
        g = self.s
        for source, prefix in scripts:
            for kind, index, literal in re.findall(r"set (WC3Poc\w+)\[(\d+)\] = (.+)", source.decode("utf-8")):
                if kind.startswith(prefix):
                    g.setdefault(kind, defaultdict(int))[int(index)] = json.loads(literal)
        for name in ("HistoryAsk", "HistoryBid", "HistoryUntil", "HistoryOccurredOn",
                     "GazetteAskNow", "GazetteBidNow"):
            g["WC3Poc" + name] = defaultdict(int)
        g["WC3PocHistoryCount"] = len(ids)
        if packed:
            # Catalog rows above model completed boot; packed boot itself has
            # its own direct guard and phase tests.
            g["WC3PocBootComplete"] = True
        g["WC3Poc_GarrisonStrength"] = lambda *_: 0
        g["WC3Poc_WorldAnnounce"] = lambda msg: self.messages.append((None, msg))
        run_functions(g, [(packed or SRC / "history.j", "WC3Poc_History" + suffix)
                          for suffix in ("Prepared", "LegacyReady", "Date", "Tick")])
        return ids

    def test_choice_quote_reveals_actual_payout_trust_and_settled_public_effect(self):
        import re
        g=self.s
        packed=getattr(self,"packed_story_script",None)
        if packed:
            for name,index,literal in re.findall(r"set (WC3PocStory\w+)\[(\d+)\] = (.+)",packed.read_text()):
                try:
                    value=json.loads(literal)
                except (ValueError,TypeError):
                    continue
                g.setdefault(name,defaultdict(int))[int(index)]=value
            locale=json.loads((HERE/"scenario/zh-Hant-HK.json").read_text())
        else:
            self.load_compiled_campaign()
            locale={}
        locale_text=lambda s:locale.get(s,s)
        run_functions(g,[(SRC/"panel.j","WC3Poc_StoryMenuQuote")])
        quote=g["WC3Poc_StoryMenuQuote"]
        for n in range(260,264):
            for b in (n*2,n*2+1):
                with self.subTest(branch=b):
                    g["WC3PocStoryImpactSettled"][n]=False
                    prior=len(self.messages)
                    quote(0,b,"A: ")
                    lines=[m for _,m in self.messages[prior:]]
                    pay=(locale_text("Pay now: ")+str(g["WC3PocStoryCostGold"][b])+locale_text(" gold / ")+str(g["WC3PocStoryCostLumber"][b])+locale_text(" lumber. Completion payout: ")+str(g["WC3PocStoryRewardGold"][b])+locale_text(" gold / ")+str(g["WC3PocStoryRewardLumber"][b])+locale_text(" lumber."))
                    net=(locale_text("Net after completion: ")+str(g["WC3PocStoryRewardGold"][b]-g["WC3PocStoryCostGold"][b])+locale_text(" gold / ")+str(g["WC3PocStoryRewardLumber"][b]-g["WC3PocStoryCostLumber"][b])+locale_text(" lumber. Trust at "))
                    self.assertIn(pay,lines)
                    self.assertTrue(any(line.startswith(net) and line.endswith(str(g["WC3PocStoryRespect"][b])+locale_text(".")) for line in lines))
                    self.assertEqual(lines[-1],g["WC3Poc_StoryImpactText"](b))
                    if b>n*2:
                        # A prior captain chose the opposite world outcome; this
                        # captain's personal reward stays unchanged.
                        g["WC3PocStoryImpactSettled"][n]=True
                        g["WC3PocStoryWorldBranch"][n]=n*2
                        g["WC3PocStoryWorldPlayer"][n]=2
                        prior=len(self.messages)
                        quote(0,b,"B: ")
                        settled=[m for _,m in self.messages[prior:]]
                        self.assertIn(pay,settled)
                        self.assertEqual(settled[-1],locale_text("Shared outcome already settled: ")+g["WC3PocStoryLabel"][n*2]+locale_text(". Your personal payout and trust remain available."))
                        self.assertNotIn(g["WC3Poc_StoryImpactText"](b),settled)
        # Personal warehouse access continues to be described independently.
        g["WC3PocStoryImpactSettled"][215]=True
        quote(0,430,"A: ")
        self.assertEqual(self.messages[-1][1],g["WC3Poc_StoryImpactText"](430))
        self.assertEqual(self.costs,[])

    def test_opening_freight_choices_lead_to_exact_second_commissions(self):
        import re
        for parent,order in ((258,27),(259,28)):
            for first in (0,1):
                for second in (0,1):
                    with self.subTest(parent=parent,first=first,second=second):
                        self.setUp()
                        g=self.s
                        self.load_compiled_campaign() if not getattr(self,"packed_story_script",None) else None
                        packed=getattr(self,"packed_story_script",None)
                        if packed:
                            # Replay numeric and text catalog from the actual archive,
                            # not a separately-compiled source copy.
                            for name,index,literal in re.findall(r"set (WC3PocStory\w+)\[(\d+)\] = (.+)",packed.read_text()):
                                try:
                                    value=json.loads(literal)
                                except (ValueError,TypeError):
                                    continue
                                g.setdefault(name,defaultdict(int))[int(index)]=value
                        g["WC3PocDispatchOpening"]=defaultdict(bool,{order:True})
                        g["WC3PocDispatchFulfilled"]=defaultdict(bool)
                        n=260 + (parent-258)*2+first
                        other=260 + (parent-258)*2+(1-first)
                        gate=g["WC3Poc_StoryPlayerGateOpen"]
                        self.assertFalse(gate(parent,0))
                        self.assertFalse(gate(n,0))
                        g["WC3PocDispatchFulfilled"][order]=True
                        self.assertTrue(gate(parent,0))
                        self.assertFalse(gate(parent,1))
                        self.assertFalse(gate(n,0))
                        def play(story,side):
                            branch=story*2+side
                            actor="p0a"
                            start=len(self.costs)
                            self.positions[actor]=g["WC3PocStoryPort"][story]
                            g["WC3PocCurrentStory"][0]=story
                            g["WC3Poc_StoryPick"](0,0,side)
                            self.assertEqual(g["WC3PocCurrentBranch"][0],branch)
                            dest=g["WC3PocStoryDestination"][branch]
                            self.positions[actor]=dest
                            kind=g["WC3PocStoryImpactType"][branch]
                            good=g["WC3PocStoryImpactGood"][branch]
                            key=dest*16+good
                            g["WC3PocOfferCap"][key]=g["WC3PocDemandCap"][key]=4
                            g["WC3PocMarketOffer"][key]=g["WC3PocMarketDemand"][key]=2
                            g["WC3PocPoliticalDefense"][dest]=2
                            g["WC3Poc_StoryClose"](0,0,True)
                            self.assertEqual(g["WC3PocStoryResult"][g["WC3Poc_StoryResultIndex"](0,story)],branch)
                            self.assertEqual(self.costs[start:],[(0,g["WC3PocStoryCostGold"][branch],g["WC3PocStoryCostLumber"][branch]),(0,-g["WC3PocStoryRewardGold"][branch],-g["WC3PocStoryRewardLumber"][branch])])
                            self.assertEqual(g["WC3PocOfferCap"][key],4+(kind==1))
                            self.assertEqual(g["WC3PocDemandCap"][key],4+(kind==2))
                            self.assertEqual(g["WC3PocPoliticalDefense"][dest],2+(kind==3))
                            self.assertEqual(g["WC3PocStoryWorldBranch"][story],branch)
                            self.assertEqual(g["WC3PocStoryWorldPlayer"][story],1)
                            # A repeated completion or another player's shared
                            # impact cannot change the economy or issue a payout.
                            g["WC3Poc_StoryClose"](0,0,True)
                            g["WC3Poc_StoryApplyImpact"](1,story,branch)
                            self.assertEqual(len(self.costs),start+2)
                            self.assertEqual(g["WC3PocOfferCap"][key],4+(kind==1))
                            self.assertEqual(g["WC3PocDemandCap"][key],4+(kind==2))
                            self.assertEqual(g["WC3PocPoliticalDefense"][dest],2+(kind==3))
                            return dest
                        self.assertEqual(play(parent,first),g["WC3PocStoryPort"][n])
                        self.assertTrue(gate(n,0))
                        self.assertFalse(gate(other,0))
                        self.assertFalse(gate(n,1))
                        # Reopen the actual local-board path at the finished branch's
                        # destination. More than five ordinary offers must not bury
                        # either captain's own next commission.
                        local = g["WC3PocStoryPort"][n]
                        visible=[]
                        session={0:local,1:local}
                        open_port=[True]
                        g.update(WC3PocQuestNpcReady=True,WC3Poc_QuestNpcSessionPort=lambda p,i:session[i] if p==i else 0,
                                 WC3Poc_PoliticalTradeOpen=lambda *_:open_port[0],
                                 WC3PocStoryCount=len(json.loads((HERE/"scenario/ports.json").read_text())["stories"]),
                                 WC3Poc_LocalPort=lambda _:local,
                                 WC3PocQuestNpcPort={0:local,1:local}, WC3Poc_StoryGiftOption=lambda *_:None,
                                 WC3PocPortOpeningFollowup=defaultdict(int),
                                 WC3PocStoryMenu={0:"menu0",1:"menu1"},
                                 WC3Poc_StoryMenuClear=lambda i:(visible.clear(),[g["WC3PocStoryMenuId"].__setitem__(i*24+k,0) for k in range(1,18)]),
                                 WC3Poc_StoryMenuOption=lambda i,k,label:visible.append((k,label)),
                                 DialogSetMessage=lambda *_:None,DialogDisplay=lambda *_:None,
                                 WC3Poc_UiTitle=lambda *_:None,WC3Poc_UiDisplay=lambda *_:None,
                                 WC3Poc_UiDialogTitle=lambda *_:None,WC3Poc_UiDialogDisplay=lambda *_:None)
                        for suffix in ("StoryMenuAt","StoryMenuPage","StoryMenuShown","StoryMenuBranch","StoryMenuId"):
                            g["WC3Poc"+suffix]=defaultdict(int)
                        g["WC3Poc_StoryIsOffered"]=lambda k,i:gate(k,i) if g["WC3PocStoryGateKind"][k] in (12,20) else True
                        run_functions(g,[(SRC/"ports.j","WC3Poc_StoryLocalFollowup"),(SRC/"ports.j","WC3Poc_StoryCompletionCue"),(SRC/"panel.j","WC3Poc_StoryMenuBoard")])
                        board=g["WC3Poc_StoryMenuBoard"]; cue=g["WC3Poc_StoryCompletionCue"]
                        before=list(self.costs)
                        cue(0,0,parent,parent*2+first)
                        self.assertTrue(self.messages[-1][1].endswith(g["WC3PocStoryTitle"][n]))
                        board(0,0,1)
                        self.assertEqual(g["WC3PocStoryMenuId"][1],n)
                        self.assertIn(7,[k for k,_ in visible])
                        page1={g["WC3PocStoryMenuId"][k] for k in range(1,6)}
                        board(0,0,2)
                        self.assertTrue(page1.isdisjoint({g["WC3PocStoryMenuId"][k] for k in range(1,6)}))
                        self.assertNotIn(other,[g["WC3PocStoryMenuId"][k] for k in range(1,6)])
                        board(1,1,1)
                        self.assertNotIn(n,[g["WC3PocStoryMenuId"][24+k] for k in range(1,6)])
                        # Wrong parent, moved visitor, closed site, or completed sequel
                        # may not manufacture a continuation cue.
                        num=len(self.messages)
                        cue(0,0,parent,parent*2+(1-first))
                        session[0]=0; cue(0,0,parent,parent*2+first)
                        session[0]=local;open_port[0]=False;cue(0,0,parent,parent*2+first)
                        open_port[0]=True
                        g["WC3PocStoryResult"][g["WC3Poc_StoryResultIndex"](0,n)]=n*2
                        cue(0,0,parent,parent*2+first)
                        self.assertEqual(len(self.messages),num)
                        g["WC3PocStoryResult"][g["WC3Poc_StoryResultIndex"](0,n)]=0
                        self.assertEqual(self.costs,before)
                        g["WC3PocQuestNpcReady"]=False
                        g["WC3Poc_PoliticalTradeOpen"]=lambda *_:True
                        # A later captain's own contract can unlock the same sequel
                        # even if another captain established the opposite market.
                        # The actual displayed brief must speak of submitted plans,
                        # not assert that the earlier shared effect was applied.
                        neutral={
                            260:"Xu has your counter proposal and points to the wet stones.",
                            261:"The Hangzhou weavers have your sample tally.",
                            262:"The ferry keeper has your proposal for rice by the bowl.",
                            263:"The Hue rice trader has the ferry tally you brought.",
                        }
                        brief=json.loads((HERE/"scenario/ports.json").read_text())["stories"][n-1]["brief"]
                        self.assertTrue(brief.startswith(neutral[n]))
                        expected=json.loads((HERE/"scenario/zh-Hant-HK.json").read_text())[brief] if packed else brief
                        self.assertEqual(g["WC3PocStoryBrief"][n],expected)
                        other_player_index=g["WC3Poc_StoryResultIndex"](1,parent)
                        g["WC3PocStoryResult"][other_player_index]=parent*2+first
                        g["WC3PocStoryWorldBranch"][parent]=parent*2+(1-first)
                        g["WC3PocStoryWorldPlayer"][parent]=1
                        self.assertTrue(gate(n,1))
                        self.assertFalse(gate(other,1))
                        self.assertEqual(g["WC3PocStoryBrief"][n],expected)
                        play(n,second)

    def test_early_port_stories_change_real_shared_state_only_once(self):
        g=self.s
        packed=getattr(self,"packed_story_script",None)
        if packed:
            import re
            for name,index,value in re.findall(r"set (WC3PocStory(?:Destination|ImpactType|ImpactGood))\[(\d+)\] = (\d+)",packed.read_text(encoding="utf-8",errors="replace")):
                g[name][int(index)]=int(value)
        else:
            self.load_compiled_campaign()
        cases={1:((3,0),(2,6)),2:((1,1),(2,1)),3:((3,0),(2,6)),
               4:((2,2),(1,2)),8:((3,0),(3,0)),9:((2,6),(1,6)),
               14:((3,0),(0,0)),16:((3,0),(2,6)),20:((3,0),(2,6)),
               21:((3,0),(2,6)),26:((3,0),(1,6))}
        for n, branches in cases.items():
            for side,(kind,good) in enumerate(branches):
                with self.subTest(story=n,side=side):
                    b=n*2+side
                    dst=g["WC3PocStoryDestination"][b]
                    k=dst*16+good
                    self.assertEqual(g["WC3PocStoryImpactType"][b],kind)
                    self.assertEqual(g["WC3PocStoryImpactGood"][b],good)
                    g["WC3PocStoryImpactSettled"][n]=False
                    g["WC3PocStoryWorldBranch"][n]=0
                    g["WC3PocOfferCap"][k]=g["WC3PocDemandCap"][k]=4
                    g["WC3PocMarketOffer"][k]=g["WC3PocMarketDemand"][k]=2
                    g["WC3PocPoliticalDefense"][dst]=2
                    apply=g["WC3Poc_StoryApplyImpact"]
                    apply(0,n,b)
                    self.assertEqual(g["WC3PocOfferCap"][k],4+(kind==1))
                    self.assertEqual(g["WC3PocDemandCap"][k],4+(kind==2))
                    self.assertEqual(g["WC3PocMarketOffer"][k],2+(kind==1))
                    self.assertEqual(g["WC3PocMarketDemand"][k],2+(kind==2))
                    self.assertEqual(g["WC3PocPoliticalDefense"][dst],2+(kind==3))
                    self.assertEqual(g["WC3PocStoryWorldBranch"][n],b if kind else 0)
                    apply(1,n,b)
                    self.assertEqual(g["WC3PocOfferCap"][k],4+(kind==1))
                    self.assertEqual(g["WC3PocDemandCap"][k],4+(kind==2))
                    self.assertEqual(g["WC3PocPoliticalDefense"][dst],2+(kind==3))
        self.assertEqual(self.costs,[])

    def test_compiled_cargo_choices_change_dated_markets_only_in_their_own_branch(self):
        ids = self.load_compiled_campaign()
        cases = (
            ("dutch_voc_founded", "poc_ambon_news_haojing", 75, 1, 9, 5,
             (1602,3,20), (1605,7,1), 174),
            ("poc_hirado_vermilion_pass", "poc_hirado_trade_limits", 149, 0, 11, 3,
             (1613,11,1), (1616,11,1), None),
            ("poc_tayouan_transfer_news", "poc_tayouan_silk_dispute", 186, 0, 5, 3,
             (1624,10,1), (1628,10,1), None),
            ("sakoku_edicts", "poc_nagasaki_portuguese_departure", 49, 0, 11, 6,
             (1635,1,1), (1639,10,1), 180),
            ("poc_munster_manila", "poc_manila_clove_arbitration", 130, 0, 8, 5,
             (1648,10,1), (1652,7,1), 169),
            ("poc_tayouan_accounts_1661", "poc_jilong_north_news", 146, 0, 5, 6,
             (1661,8,1), (1664,9,10), 204),
            ("poc_tayouan_accounts_1661", "poc_tayouan_english_orders", 146, 0, 5, 3,
             (1661,8,1), (1670,7,1), 177),
            ("poc_feudatory_crisis", "poc_fujian_surrender_news", 110, 0, 1, 1,
             (1673,12,30), (1676,12,1), 183),
            ("poc_kaempfer_notes", "poc_nagasaki_tally", 137, 0, 11, 4,
             (1690,11,1), (1694,7,1), 170),
            ("poc_nagasaki_tally", "poc_joseon_embassy_news", 170, 0, 11, 4,
             (1694,7,1), (1711,12,1), 189),
            ("poc_joseon_embassy_news", "poc_shotoku_port_orders", 190, 0, 11, 2,
             (1711,12,1), (1715,7,1), 192),
            ("poc_shotoku_port_orders", "poc_kyohou_book_orders", 193, 0, 11, 4,
             (1715,7,1), (1720,8,1), 195),
            ("poc_dongnai_arrivals", "poc_dongnai_awning_renewal", 144, 0, 7, 4,
             (1679,8,1), (1682,3,1), 198),
            ("poc_shotoku_port_orders", "poc_quanzhou_crate_audit", 194, 0, 2, 6,
             (1715,7,1), (1717,11,1), 201),
        )
        for prior_id, later_id, story, qualifying, city, good, first_date, next_date, followup in cases:
            prior, later = ids.index(prior_id) + 1, ids.index(later_id) + 1
            key = city * 16 + good
            for side in (0,1):
                with self.subTest(event=later_id, side=side):
                    self.setUp()
                    g = self.s
                    self.load_compiled_campaign()
                    g["WC3PocCivicLevel"][city] = 2
                    g["WC3PocCouncilRounds"] = 100
                    g["udg_Date"] = list(first_date)
                    tick = g["WC3Poc_HistoryTick"]
                    tick()
                    self.assertGreater(g["WC3PocHistoryOutcome"][prior], 0)
                    self.assertEqual(g["WC3PocHistoryOutcome"][later], 0)
                    if followup is not None:
                        self.assertFalse(g["WC3Poc_StoryPlayerGateOpen"](followup, 0))
                    if story == 110:
                        self.assertFalse(g["WC3Poc_StoryPlayerGateOpen"](story, 0))
                        g["WC3PocStoryResult"][109] = 2 * 109  # Earlier guard-desk branch, captain 0 only.
                        self.assertTrue(g["WC3Poc_StoryPlayerGateOpen"](story, 0))
                        self.assertFalse(g["WC3Poc_StoryPlayerGateOpen"](story, 1))
                    if story in (144, 190, 193, 194):
                        parent, selected = {144: (143, 0), 190: (189, 0),
                                            193: (192, 0), 194: (192, 1)}[story]
                        gate = g["WC3Poc_StoryPlayerGateOpen"]
                        self.assertFalse(gate(story, 0))
                        self.positions["p0a"] = g["WC3PocStoryPort"][parent]
                        g["WC3PocCurrentStory"][0] = parent
                        self.assertTrue(gate(parent, 0))
                        g["WC3Poc_StoryPick"](0, 0, selected)
                        self.positions["p0a"] = g["WC3PocStoryDestination"][2 * parent + selected]
                        g["WC3Poc_StoryClose"](0, 0, True)
                        self.assertTrue(gate(story, 0))
                        self.assertFalse(gate(story, 1))
                    self.positions["p0a"] = g["WC3PocStoryPort"][story]
                    g["WC3PocCurrentStory"][0] = story
                    g["WC3Poc_StoryPick"](0, 0, side)
                    expected_branch = 2 * story + side
                    self.assertEqual(g["WC3PocStoryWorldBranch"][story], 0)
                    self.positions["p0a"] = g["WC3PocStoryDestination"][expected_branch]
                    g["WC3Poc_StoryClose"](0, 0, True)
                    self.assertEqual(g["WC3PocStoryWorldBranch"][story], expected_branch)
                    if story == 186:
                        self.assertTrue(g["WC3Poc_StoryPlayerGateOpen"](187 + side, 0))
                        self.assertFalse(g["WC3Poc_StoryPlayerGateOpen"](188 - side, 0))
                        self.assertFalse(g["WC3Poc_StoryPlayerGateOpen"](187 + side, 1))
                    g["WC3PocCouncilRounds"] = 1000
                    y, m, day = next_date
                    g["udg_Date"] = [y, m - 1, 30] if day == 1 else [y, m, day - 1]
                    tick()
                    self.assertEqual(g["WC3PocHistoryOutcome"][later], 0)
                    before = g["WC3PocGazetteAskNow"][key], g["WC3PocGazetteBidNow"][key]
                    g["udg_Date"] = list(next_date)
                    tick()
                    tick()
                    qualifying_outcome = side == qualifying
                    self.assertEqual(g["WC3PocHistoryOutcome"][later], 3 if qualifying_outcome else 1)
                    for offset, quote in enumerate(("Ask","Bid")):
                        field = "Legacy" if qualifying_outcome else "Normal"
                        self.assertEqual(g["WC3PocGazette"+quote+"Now"][key] - before[offset],
                                         g["WC3PocHistory"+field+quote][later])
                    if followup is not None:
                        self.assertTrue(g["WC3Poc_StoryPlayerGateOpen"](followup, 0))
                    if followup in (174, 177, 180, 183, 189, 192, 195, 198, 201, 204):
                        # Different captains finish different routes at the same
                        # milestone. Each earns only their own personal sequel.
                        sequels = {174: (175, 176), 177: (178, 179), 180: (181, 182), 183: (184, 185), 189: (190, 191),
                                   192: (193, 194), 195: (196, 197),
                                   198: (199, 200), 201: (202, 203), 204: (205, 206)}[followup]
                        gate = g["WC3Poc_StoryPlayerGateOpen"]
                        for sequel in sequels:
                            for captain in (0, 1):
                                self.assertFalse(gate(sequel, captain))
                        for captain, selected in ((0, side), (1, 1 - side)):
                            actor = f"p{captain}a"
                            branch = 2 * followup + selected
                            self.positions[actor] = g["WC3PocStoryPort"][followup]
                            g["WC3PocCurrentStory"][captain] = followup
                            g["WC3Poc_StoryPick"](captain, captain, selected)
                            self.positions[actor] = g["WC3PocStoryDestination"][branch]
                            g["WC3Poc_StoryClose"](captain, captain, True)
                            self.assertTrue(gate(sequels[selected], captain))
                            self.assertFalse(gate(sequels[1 - selected], captain))
                        self.assertEqual(g["WC3PocStoryWorldBranch"][followup], 2 * followup + side)
                    g["WC3PocCouncilRounds"] += 7
                    tick()
                    self.assertEqual((g["WC3PocGazetteAskNow"][key], g["WC3PocGazetteBidNow"][key]), before)

    def test_funded_capital_opens_distinct_civic_stories_without_affiliation(self):
        self.load_compiled_campaign()
        g = self.s
        for field in ("FaithCivicGrant", "FreePort", "Steward", "Commonwealth",
                      "CommonwealthTreasury", "Allegiance", "PoliticalPressure",
                      "Faith", "CommonwealthMember", "SchoolFundDonor", "PortCount"):
            g["WC3Poc" + field] = defaultdict(int)
        g["WC3PocPortCount"] = 11
        run_functions(g, [(SRC / "commonwealth.j", "WC3Poc_SchoolFundClear")] + [(SRC / "commonwealth.j", "WC3Poc_Commonwealth" + name)
                          for name in ("Capital", "Governs")] +
                         [(SRC / "faith.j", "WC3Poc_FaithCivic")])
        grant = g["WC3Poc_FaithCivic"]
        gate = g["WC3Poc_StoryGateOpen"]
        for story, port, captain, field, index in (
            (209, 5, 0, "OfferCap", 5 * 16 + 6),
            (210, 9, 1, "PoliticalDefense", 9),
        ):
            self.assertFalse(gate(story))
            for name, slot, value in (
                ("FreePort", captain, port), ("Steward", port, captain + 1),
                ("Commonwealth", captain, True), ("Allegiance", captain, 0),
                ("CommonwealthTreasury", captain, 13), ("PoliticalOwner", port, 0),
                ("FreeFormerFaction", port, 1), ("Faith", captain, 2),
            ):
                g["WC3Poc" + name][slot] = value
            self.assertFalse(gate(story))
            self.assertTrue(grant(captain, captain, port, True))
            self.assertEqual(g["WC3PocCommonwealthTreasury"][captain], 4)
            self.assertEqual(g["WC3PocFaith"][captain], 2)
            self.assertTrue(gate(story))
            g["WC3PocPoliticalPressure"][port] = 5
            self.assertFalse(gate(story))
            g["WC3PocPoliticalPressure"][port] = 0
            self.assertTrue(gate(story))
            actor = f"p{captain}a"
            self.positions[actor] = port
            g["WC3PocCurrentStory"][captain] = story
            before = g["WC3Poc" + field][index]
            g["WC3Poc_StoryPick"](captain, captain, 0)
            g["WC3Poc_StoryClose"](captain, captain, True)
            self.assertEqual(g["WC3Poc" + field][index], before + 1)
            self.assertTrue(grant(captain, captain, port, False))
            self.assertFalse(gate(story))
            self.assertEqual(g["WC3Poc" + field][index], before + 1)
            self.assertEqual(g["WC3PocCommonwealthTreasury"][captain], 4)

    def test_early_and_late_routes_keep_live_journal_and_pay_once_in_one_campaign_state(self):
        for side in (0, 1):
            with self.subTest(route=side):
                self.setUp()
                ids = self.load_compiled_campaign()
                g = self.s
                gate, finish = g["WC3Poc_StoryPlayerGateOpen"], g["WC3Poc_StoryClose"]
                wallet = [25, 14]

                def pay(p, gold, lumber):
                    self.assertEqual(p, 0)
                    if wallet[0] < gold or wallet[1] < lumber:
                        return False
                    wallet[0] -= gold
                    wallet[1] -= lumber
                    return True

                g["WC3Poc_StoryCost"] = pay

                def advance(date, rounds):
                    g["udg_Date"] = [date // 10000, date // 100 % 100, date % 100]
                    g["WC3PocCouncilRounds"] = rounds
                    g["WC3Poc_HistoryTick"]()

                def play(story, choice):
                    self.assertTrue(gate(story, 0))
                    branch = 2 * story + choice
                    start = tuple(wallet)
                    actor = "p0a"
                    self.positions[actor] = g["WC3PocStoryPort"][story]
                    g["WC3PocCurrentStory"][0] = story
                    g["WC3Poc_StoryPick"](0, 0, choice)
                    self.assertEqual(g["WC3PocCurrentBranch"][0], branch)
                    self.positions[actor] = g["WC3PocStoryDestination"][branch]
                    finish(0, 0, True)
                    self.assertEqual(g["WC3PocStoryResult"][story], branch)
                    expected = tuple(start[i] - g["WC3PocStoryCost" + resource][branch] +
                                     g["WC3PocStoryReward" + resource][branch]
                                     for i, resource in enumerate(("Gold", "Lumber")))
                    self.assertEqual(tuple(wallet), expected)
                    finish(0, 0, True)
                    self.assertEqual(tuple(wallet), expected)

                imjin = ids.index("imjin_war_pressure") + 1
                johor = ids.index("johor_riau_network") + 1
                final_milestone = ids.index("poc_johor_correspondence") + 1
                advance(15911230, 24)
                self.assertFalse(gate(66, 0))
                advance(g["WC3PocHistoryStartDate"][imjin], 25)
                play(66, side)
                self.assertFalse(gate(69 - side, 0))
                self.assertFalse(gate(68 + side, 1))
                play(68 + side, side)
                # Hangzhou's other early Imjin quest also diverges, without
                # folding either captain into the earlier Nagasaki path.
                for sequel in (207, 208):
                    self.assertFalse(gate(sequel, 0))
                play(67, side)
                self.assertFalse(gate(208 - side, 0))
                self.assertFalse(gate(207 + side, 1))
                if side == 0:
                    ledger, field = g["WC3PocPoliticalDefense"], 2
                else:
                    ledger, field = g["WC3PocOfferCap"], 4 * 16 + 1
                before = ledger[field]
                play(207 + side, 0)
                self.assertEqual(ledger[field], before + 1)
                self.assertFalse(gate(112, 0))
                advance(g["WC3PocHistoryStartDate"][johor], 100000)
                play(112, side)
                self.assertFalse(gate(114 - side, 0))
                play(113 + side, side)
                g["WC3PocCivicLevel"][9] = 2
                advance(17130630, 140000)
                self.assertFalse(gate(127, 0))
                key = 9 * 16 + 2
                before = g["WC3PocGazetteAskNow"][key]
                advance(17130701, 140001)
                self.assertEqual(g["WC3PocHistoryOutcome"][final_milestone], 3 if side else 1)
                self.assertEqual(g["WC3PocGazetteAskNow"][key] - before, -1 if side else 0)
                advance(17140101, 141000)
                self.assertTrue(gate(127, 0))
                play(127, side)
                self.assertTrue(all(g["WC3PocStoryResult"][n] > 0
                                    for n in (66, 68 + side, 112, 113 + side, 127)))
