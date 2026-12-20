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
                  "MarketOffer DemandCap MarketDemand PoliticalDefense StoryImpactSettled StoryWorldBranch StoryImpactType StoryImpactGood GoodName StoryRepairDeadline StoryRepairEpisode PortRepairEpisode PortRepairUntil")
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
        self.s.update(WC3PocQuestNpcReady=False, WC3PocQuestNpcActor=defaultdict(lambda:None), WC3Poc_QuestNpcSessionPort=lambda p,i:0)
        run_functions(self.s, [(SRC / "accord_keys.j", "WC3Poc_Accord"+n) for n in ("Pair","Key")])
        run_functions(self.s, [(SRC / "ports.j", f"WC3Poc_{name}") for name in
                              ("StoryGateOpen","StoryPlayerGateOpen","StoryImpactText","StoryApplyImpact","StoryPick","StoryClose")])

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
        scripts = (
            (compile_ports(catalog, (SRC / "ports.j").read_bytes(), ids), "WC3PocStory"),
            (compile_history(events, (SRC / "history.j").read_bytes(), regions, 11, 6, catalog["stories"]), "WC3PocHistory"),
        )
        g = self.s
        for source, prefix in scripts:
            for kind, index, literal in re.findall(r"set (WC3Poc\w+)\[(\d+)\] = (.+)", source.decode("ascii")):
                if kind.startswith(prefix):
                    g.setdefault(kind, defaultdict(int))[int(index)] = json.loads(literal)
        for name in ("HistoryAsk", "HistoryBid", "HistoryUntil", "HistoryOccurredOn",
                     "GazetteAskNow", "GazetteBidNow"):
            g["WC3Poc" + name] = defaultdict(int)
        g["WC3PocHistoryCount"] = len(ids)
        g["WC3Poc_GarrisonStrength"] = lambda *_: 0
        g["WC3Poc_WorldAnnounce"] = lambda msg: self.messages.append((None, msg))
        run_functions(g, [(SRC / "history.j", "WC3Poc_History" + suffix)
                          for suffix in ("Prepared", "LegacyReady", "Date", "Tick")])
        return ids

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
