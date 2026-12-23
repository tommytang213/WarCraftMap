import copy
import json
import unittest
from pathlib import Path

from port_catalog import PORT_MARKER, compile_ports


HERE = Path(__file__).resolve().parents[1]


class PortCatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "scenario/ports.json").read_text())
        self.src = (HERE / "src/ports.j").read_bytes()
        self.milestones = [r["id"] for r in json.loads((HERE / "scenario/chronicle.json").read_text())]

    def milestone_binding(self, story, event):
        return f"set WC3PocStoryGateValue[{story}] = {self.milestones.index(event)+1}\n".encode()

    def test_all_authored_branches_are_emitted_with_distinct_indices(self):
        result = compile_ports(self.data, self.src, self.milestones)
        self.assertNotIn(PORT_MARKER, result)
        self.assertIn(b"set WC3PocPortCount = 11", result)
        self.assertIn(b"set WC3PocStoryCount = 263", result)
        for row in self.data["stories"]:
            for side, route in enumerate(row["routes"]):
                b = row["id"] * 2 + side
                for k, val in (("Destination", route["destination"]), ("Respect", route["reputation"])):
                    self.assertEqual(result.count(f"set WC3PocStory{k}[{b}] = {val}\n".encode()), 1)
        self.assertEqual(result.count(b"set WC3PocStoryOutcome["), 526)
        self.assertIn(self.milestone_binding(169, "poc_manila_clove_arbitration"), result)
        self.assertIn(self.milestone_binding(170, "poc_nagasaki_tally"), result)
        self.assertIn(self.milestone_binding(174, "poc_ambon_news_haojing"), result)

    def test_opening_freight_followups_belong_at_the_receiving_ports(self):
        compiled = compile_ports(self.data, self.src, self.milestones)
        for story_id, route, port in ((258,27,3),(259,28,9)):
            self.assertIn(f"set WC3PocStoryGateKind[{story_id}] = 20\n".encode(), compiled)
            self.assertIn(f"set WC3PocStoryGateValue[{story_id}] = {route}\n".encode(), compiled)
            self.assertIn(f"set WC3PocStoryPort[{story_id}] = {port}\n".encode(), compiled)
            self.assertIn(f"set WC3PocPortOpeningFollowup[{port}] = {story_id}\n".encode(), compiled)
        self.data["stories"][258]["port"] = 7
        with self.assertRaisesRegex(ValueError, "receiving wharf"):
            compile_ports(self.data, self.src, self.milestones)

    def test_each_original_aftermath_choice_has_a_local_consequential_sequel(self):
        result = compile_ports(self.data, self.src, self.milestones)
        for story in self.data["stories"][246:252]:
            i = story["id"]
            preceding = 244 + (i - 247) // 2
            side = (i - 247) % 2
            parent = self.data["stories"][preceding - 1]
            self.assertEqual(story["port"], parent["routes"][side]["destination"])
            self.assertIn(f"set WC3PocStoryGateValue[{i}] = {preceding * 2 + side}\n".encode(), result)
            a, b = story["routes"]
            self.assertNotEqual((a["destination"], a["impact"]), (b["destination"], b["impact"]))
            self.assertIn(f"set WC3PocStoryImpactType[{i * 2}]".encode(), result)
            self.assertIn(f"set WC3PocStoryImpactType[{i * 2 + 1}]".encode(), result)

    def test_authored_milestone_branch_continues_across_the_old_storage_boundary(self):
        result = compile_ports(self.data, self.src, self.milestones)
        self.assertIn(b"set WC3PocStoryGateValue[256] = 504\n", result)
        self.assertIn(b"set WC3PocStoryGateValue[257] = 513\n", result)
        self.assertIn(b"set WC3PocStoryPort[257] = 8\n", result)
        self.assertIn(b"set WC3PocStoryImpactType[514] = 1\n", result)
        self.assertIn(b"set WC3PocStoryImpactType[515] = 2\n", result)

    def test_every_harbor_has_authored_quiet_fallback_petition(self):
        offered = [row for row in self.data["stories"] if row.get("gate", {}).get("kind") == "townPetition"]
        self.assertEqual({row["port"] for row in offered if row["gate"] == {"kind":"townPetition","value":1}},set(range(1,12)))
        self.assertTrue(all(row["gate"]["kind"] == "townPetition" for row in offered))
        self.assertNotIn("Automatically generated",str(offered))

    def test_1659_wage_dispute_has_port_specific_civil_watch_sequels(self):
        result = compile_ports(self.data, self.src, self.milestones)
        self.assertIn(self.milestone_binding(241, "poc_quanzhou_night_register"), result)
        self.assertIn(b"set WC3PocStoryGateValue[242] = 482", result)
        self.assertIn(b"set WC3PocStoryGateValue[243] = 483", result)
        for branch,port in ((484,2),(486,1)):
            self.assertIn(f"set WC3PocStoryImpactType[{branch}] = 6".encode(), result)
            self.assertIn(f"set WC3PocStoryDestination[{branch}] = {port}".encode(), result)

    def test_jinju_and_peace_talks_gate_split_and_distinct_port_effects(self):
        result = compile_ports(self.data, self.src, self.milestones)
        self.assertIn(self.milestone_binding(211, "poc_jinju_civil_letters"), result)
        self.assertIn(self.milestone_binding(214, "poc_early_peace_receipts"), result)
        for story, key, origin in ((212,422,11), (213,423,2), (215,428,2), (216,429,4)):
            self.assertIn(f"set WC3PocStoryGateValue[{story}] = {key}\n".encode(), result)
            self.assertIn(f"set WC3PocStoryPort[{story}] = {origin}\n".encode(), result)
        for initial in (211,214):
            choices = self.data["stories"][initial-1]["routes"]
            self.assertNotEqual(choices[0]["destination"], choices[1]["destination"])
            self.assertNotEqual(choices[0]["rewardGold"]-choices[0]["costGold"],
                                choices[1]["rewardGold"]-choices[1]["costGold"])
        self.data["stories"][212]["gate"]["value"]["side"] = 0
        with self.assertRaisesRegex(ValueError,"prior branch destination"):
            compile_ports(self.data,self.src,self.milestones)

    def test_tayouan_english_trade_opens_distinct_personal_followups(self):
        result = compile_ports(self.data, self.src, self.milestones)
        self.assertIn(self.milestone_binding(177, "poc_tayouan_english_orders"), result)
        for story, branch, origin in ((178, 354, 5), (179, 355, 9)):
            self.assertIn(f"set WC3PocStoryGateValue[{story}] = {branch}\n".encode(), result)
            self.assertIn(f"set WC3PocStoryPort[{story}] = {origin}\n".encode(), result)

    def test_ambon_followups_use_the_captains_exact_bills(self):
        compiled = compile_ports(self.data,self.src,self.milestones)
        for story, branch, origin in ((175,348,9),(176,349,8)):
            self.assertIn(f"set WC3PocStoryGateValue[{story}] = {branch}\n".encode(),compiled)
            self.assertIn(f"set WC3PocStoryPort[{story}] = {origin}\n".encode(),compiled)
        self.data["stories"][175]["gate"]["value"]["side"] = 0
        with self.assertRaisesRegex(ValueError,"prior branch destination"):
            compile_ports(self.data,self.src,self.milestones)

    def test_country_petitions_compile_only_for_original_sponsors(self):
        result = compile_ports(self.data, self.src, self.milestones)
        for story, sponsor, harbor in ((171, 7, 1), (172, 10, 11), (173, 11, 9)):
            for field, value in (("GateKind", 17), ("GateValue", sponsor), ("Port", harbor)):
                self.assertIn(f"set WC3PocStory{field}[{story}] = {value}\n".encode(), result)
        self.data["stories"][170]["gate"]["value"] = 8
        with self.assertRaisesRegex(ValueError, "original sponsor slot"):
            compile_ports(self.data, self.src, self.milestones)

    def test_dong_nai_market_branches_have_distinct_local_followups(self):
        result = compile_ports(self.data, self.src, self.milestones)
        for row in (
            b"WC3PocStoryGateKind[143] = 4", self.milestone_binding(143, "poc_dongnai_arrivals")[4:-1],
            b"WC3PocStoryDestination[286] = 7", b"WC3PocStoryDestination[287] = 8",
            b"WC3PocStoryGateValue[144] = 286", b"WC3PocStoryGateValue[145] = 287",
        ):
            self.assertIn(b"set " + row + b"\n", result)

    def test_tayouan_register_uses_new_date_and_two_local_consequences(self):
        result = compile_ports(self.data, self.src, self.milestones)
        for row in (
            b"WC3PocStoryGateKind[146] = 4", self.milestone_binding(146, "poc_tayouan_accounts_1661")[4:-1],
            b"WC3PocStoryDestination[292] = 5", b"WC3PocStoryDestination[293] = 6",
            b"WC3PocStoryGateValue[147] = 292", b"WC3PocStoryGateValue[148] = 293",
        ):
            self.assertIn(b"set " + row + b"\n", result)

    def test_hirado_news_uses_mapped_ports_and_branch_specific_followups(self):
        result = compile_ports(self.data, self.src, self.milestones)
        for row in (
            self.milestone_binding(149, "poc_hirado_vermilion_pass")[4:-1], self.milestone_binding(150, "poc_hirado_trade_limits")[4:-1],
            b"WC3PocStoryDestination[300] = 11", b"WC3PocStoryDestination[301] = 2",
            b"WC3PocStoryGateValue[151] = 300", b"WC3PocStoryGateValue[152] = 301",
        ):
            self.assertIn(b"set " + row + b"\n", result)

    def test_original_rank_five_commissions_open_six_exact_civilian_followups(self):
        result = compile_ports(self.data, self.src, self.milestones)
        for sid, branch, port in zip(range(153, 159), range(162, 168), (1, 2, 11, 6, 9, 8)):
            for tag, value in (("GateKind", 12), ("GateValue", branch), ("Port", port)):
                self.assertIn(f"set WC3PocStory{tag}[{sid}] = {value}\n".encode(), result)

    def test_legacy_timber_followups_bind_the_actual_captains_branch(self):
        from collections import defaultdict
        from jass_subset import run_functions
        result = compile_ports(self.data, self.src, self.milestones)
        for field, story, value in (("GateKind",165,12),("GateValue",165,140),("Port",165,5),
                                    ("GateKind",166,12),("GateValue",166,141),("Port",166,2)):
            self.assertIn(f"set WC3PocStory{field}[{story}] = {value}\n".encode(), result)
        choices = defaultdict(int)
        s = dict(WC3PocStoryGateKind={165:12,166:12}, WC3PocStoryGateValue={165:140,166:141},
                 WC3PocStoryResult=choices, WC3Poc_TownPetitionChoice=lambda *_:0, WC3Poc_StoryGateOpen=lambda _:False,
                 WC3Poc_SponsorPetition=lambda *_:False, WC3Poc_SponsorAudience=lambda *_:False, WC3Poc_PoliticalTradeOpen=lambda *_:False, Player=int,
                 GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:50.)
        run_functions(s, [(HERE / "src/ports.j", "WC3Poc_StoryPlayerGateOpen")])
        gate = s["WC3Poc_StoryPlayerGateOpen"]
        self.assertFalse(gate(165,0))
        self.assertFalse(gate(166,0))
        choices[70] = 140
        choices[256+70] = 141
        self.assertTrue(gate(165,0))
        self.assertFalse(gate(166,0))
        self.assertTrue(gate(166,1))
        self.assertFalse(gate(165,1))
        self.assertFalse(gate(165,2))
        self.assertFalse(gate(166,2))

    def test_ordinary_route_network_reaches_every_port_without_story_gates_or_rotation(self):
        graph = {r["id"]: set() for r in self.data["ports"]}
        for row in self.data["stories"]:
            if not row.get("gate") and not row.get("rotation"):
                graph[row["port"]].update(r["destination"] for r in row["routes"])
        for start in graph:
            reached = {start}
            for _ in graph:
                reached.update({dst for port in reached for dst in graph[port]})
            self.assertEqual(reached, set(graph), f"opening routes out of harbor {start}")

    def test_exact_actor_port_match_uses_intended_berth_and_never_substitutes(self):
        from jass_subset import run_functions
        positions = {"ship": 1400.0, "land": 400.0, "foreign": 1000.0}
        owner = {"ship":0, "land":0, "foreign":1}
        state = {"loaded": False, "hidden": False, "ill": False}
        groups = []
        visitors = {}
        s = dict(GetPlayerId=int, GetOwningPlayer=owner.get, GetWidgetLife=lambda _: 20.,
                 GetUnitX=positions.get, GetUnitY=lambda _:0., IsUnitLoaded=lambda _:state["loaded"],
                 IsUnitHidden=lambda _:state["hidden"], IsUnitIllusion=lambda _:state["ill"],
                 IsUnitType=lambda *_:False, UNIT_TYPE_STRUCTURE=1, UNIT_TYPE_FLYING=2,
                 CreateGroup=lambda : groups.append([]), GroupAddUnit=lambda *_:None,
                 GroupEnumUnitsOfPlayer=lambda *_:None, FirstOfGroup=lambda _:None, GroupRemoveUnit=lambda *_:None,
                 DestroyGroup=lambda _:None, GetHandleId=lambda _:1, WC3Poc_UsesBerth=lambda u:u!="land",
                 WC3PocPortVisitor=visitors, WC3PocPortCount=1, WC3PocPortX={1:0.}, WC3PocPortY={1:0.},
                 WC3PocPortBerthX={1:1000.}, WC3PocPortBerthY={1:0.})
        run_functions(s, [(HERE/"src/ports.j","WC3Poc_"+name)
                          for name in ("PortVisitorValid","PortDistance","FindPortMatching")])
        find=s["WC3Poc_FindPortMatching"]
        self.assertEqual(find(0,"ship",1),1)
        self.assertEqual(visitors[0],"ship")
        self.assertEqual(find(0,"land",1),1)
        self.assertEqual(find(0,"foreign",1),0)
        for field in ("loaded","hidden","ill"):
            state[field]=True
            self.assertEqual(find(0,"ship",1),0)
            state[field]=False
        positions["ship"] = 1401.0
        self.assertEqual(find(0,"ship",1),0)
        self.assertEqual(find(0,"ship",2),0)
        self.assertIsNone(visitors[0])
        self.assertEqual(find(0,"ship",0),0)
        self.assertEqual(find(0,"land",0),1)
        self.assertEqual(visitors[0],"land")
        s["WC3PocPortCount"] = 2
        s["WC3PocPortX"][2], s["WC3PocPortY"][2] = 1800.0, 0.0
        s["WC3PocPortBerthX"][2], s["WC3PocPortBerthY"][2] = 1240.0, 0.0
        positions["ship"] = 1120.0
        self.assertEqual(find(0,"ship",0),1)  # Tie keeps the smaller index.
        positions["ship"] = 1121.0
        self.assertEqual(find(0,"ship",0),2)
        self.assertEqual(visitors[0],"ship")
        self.assertEqual(find(0,"foreign",0),0)
        self.assertIsNone(visitors[0])
        self.assertEqual(groups,[])

    def test_bad_data_rejected(self):
        def mutation(change):
            altered = copy.deepcopy(self.data)
            change(altered)
            with self.assertRaises(ValueError):
                compile_ports(altered, self.src, self.milestones)
        mutation(lambda d: d["ports"][0].update(x=True))
        mutation(lambda d: d["ports"][0].update(berthX=True))
        mutation(lambda d: d["ports"][0].update(roadsteadX=d["ports"][0]["berthX"],
                                               roadsteadY=d["ports"][0]["berthY"]))
        mutation(lambda d: d["stories"][0]["routes"][0].update(destination=12))
        mutation(lambda d: d["stories"][0]["routes"][0].update(rewardGold=-1))
        mutation(lambda d: d["stories"][0].update(rotation=4))
        mutation(lambda d: d["stories"][27]["routes"][0].update(impact={"kind": "offer", "good": 7}))
        mutation(lambda d: d["stories"][27]["routes"][0].update(impact={"kind": [], "good": 1}))
        mutation(lambda d: d["stories"][0].update(brief='injected"'))
        mutation(lambda d: d["stories"][0].update(brief='injected|r'))
        mutation(lambda d: d["stories"][0].update(brief='injected\\'))
        mutation(lambda d: d["stories"][0]["routes"].append({}))
        mutation(lambda d: d["stories"][0]["routes"][1].update(
            {k: v for k, v in d["stories"][0]["routes"][0].items() if type(v) is int}))
        with self.assertRaises(ValueError):
            compile_ports(self.data, self.src + PORT_MARKER, self.milestones)

    def test_story_notices_rotate_and_standard_stories_never_disappear(self):
        from jass_subset import run_functions
        s = {
            "WC3PocStoryRotation": {1: 0, 28: 2},
            "WC3PocStoryPort": {1: 1, 28: 1},
            "WC3PocStorySeed": 1, "WC3PocCouncilRounds": 0,
            "ModuloInteger": lambda x, n: x % n, "WC3Poc_StoryPlayerGateOpen": lambda story,i: True,
        }
        run_functions(s, [(HERE / "src/ports.j", "WC3Poc_StoryIsOffered")])
        offered = s["WC3Poc_StoryIsOffered"]
        for round_no in range(18):
            s["WC3PocCouncilRounds"] = round_no
            self.assertTrue(offered(1,0))
            self.assertEqual(offered(28,0), round_no % 9 < 3)
        s["WC3PocStorySeed"] = 2
        s["WC3PocCouncilRounds"] = 0
        self.assertFalse(offered(28,0))

    def test_shared_story_impact_applies_at_destination_once_across_players(self):
        from collections import defaultdict
        from jass_subset import run_functions
        fields = ("StoryImpactType StoryImpactGood StoryDestination StoryImpactSettled StoryWorldBranch StoryWorldPlayer "
                  "OfferCap DemandCap MarketOffer MarketDemand PoliticalDefense GoodName PortRepairUntil PiracyRiskUntil CivilianSignalWatch StoryRepairDeadline StoryRepairEpisode PortRepairEpisode")
        s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        s.update(IMinBJ=min, IMaxBJ=max, GetPlayerId=int, WC3PocCouncilRounds=25, WC3Poc_Say=lambda *_: None)
        s["WC3PocStoryImpactType"].update({56: 1, 57: 2, 58: 3, 60: 4, 62: 5, 64: 4, 66: 6, 67: 6})
        s["WC3PocStoryImpactGood"].update({56: 1, 57: 4})
        s["WC3PocStoryDestination"].update({56: 2, 57: 3, 58: 4, 60: 5, 62: 6, 64: 7, 66: 2, 67: 1})
        s["WC3PocPortRepairUntil"].update({5: 29, 7: 24})
        s["WC3PocPiracyRiskUntil"][6] = 26
        s["WC3PocGoodName"].update({1: "Rice", 4: "Sailcloth"})
        s["WC3PocOfferCap"][33] = 5
        s["WC3PocMarketOffer"][33] = 5
        s["WC3PocPoliticalDefense"][4] = 6
        run_functions(s, [(HERE / "src/ports.j", "WC3Poc_StoryImpactText"),
                          (HERE / "src/ports.j", "WC3Poc_StoryApplyImpact")])
        apply = s["WC3Poc_StoryApplyImpact"]
        apply(0, 28, 56)
        apply(1, 28, 56)
        apply(1, 28, 57)
        apply(1, 29, 58)
        self.assertEqual(s["WC3PocOfferCap"][33], 6)
        self.assertEqual(s["WC3PocMarketOffer"][33], 6)
        self.assertEqual(s["WC3PocDemandCap"][52], 0)
        self.assertEqual(s["WC3PocPoliticalDefense"][4], 6)
        s["WC3PocStoryRepairDeadline"][0] = 29
        apply(0, 30, 60)
        apply(1, 30, 60)
        apply(0, 31, 62)
        apply(1, 31, 62)
        apply(0, 32, 64)
        apply(0, 33, 66)
        apply(1, 33, 67)
        self.assertTrue(s["WC3PocCivilianSignalWatch"][2])
        self.assertFalse(s["WC3PocCivilianSignalWatch"][1])
        self.assertEqual(s["WC3PocPortRepairUntil"][5], 27)
        self.assertEqual(s["WC3PocPortRepairUntil"][7], 24)
        self.assertEqual(s["WC3PocPiracyRiskUntil"][6], 25)
        self.assertEqual(s["WC3PocPoliticalDefense"][6], 1)


    def test_content_unlocks_from_current_world_state(self):
        from collections import defaultdict
        from jass_subset import run_functions
        def a(values=()):
            return defaultdict(int, values)
        s = dict(WC3PocStoryGateKind=a({39: 1, 41: 2, 47: 3, 49: 4}),
                 WC3PocStoryGateValue=a({39: 2, 49: 7}), WC3PocStoryPort=a({39: 1, 41: 3, 47: 9, 49: 11}),
                 WC3PocCivicLevel=a(), WC3PocPoliticalOwner=a({3: 2, 9: 1}), WC3PocCoastalWar=a(),
                 WC3PocFreeFormerFaction=a(), WC3PocHistoryOutcome=a(), IMinBJ=min, IMaxBJ=max,
                 GetUnitTypeId=lambda u: 1, GetWidgetLife=lambda u: 50.0,
                 GetOwningPlayer=lambda u: 0, Player=int)
        run_functions(s, [(HERE / "src/accord_keys.j", "WC3Poc_Accord"+n) for n in ("Pair","Key")])
        run_functions(s, [(HERE / "src/ports.j", "WC3Poc_StoryGateOpen")])
        gate = s["WC3Poc_StoryGateOpen"]
        for story in (39, 41, 47, 49):
            self.assertFalse(gate(story))
        s["WC3PocCivicLevel"][1] = 2
        s["WC3PocCoastalWar"][2] = 1
        s["WC3PocPoliticalOwner"][9] = 0
        s["WC3PocFreeFormerFaction"][9] = 1
        s["WC3PocHistoryOutcome"][7] = 2
        for story in (39, 41, 47, 49):
            self.assertTrue(gate(story))
        s["WC3PocCoastalWar"][2] = 0
        self.assertFalse(gate(41))

    def test_new_notices_follow_reserves_local_office_institutions_and_live_treaty(self):
        from collections import defaultdict
        from jass_subset import run_functions
        fields = ("StoryGateKind StoryGateValue StoryPort PoliticalOwner LocalReserve "
                  "OfficeCaptain Steward CrewUnit OfficeCompanion FaithHost CivicLevel AccordEnd")
        s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        for name, values in {
            "StoryGateKind": {50: 5, 51: 6, 52: 7, 54: 8},
            "StoryGateValue": {50: 2, 52: 1, 54: 1},
            "StoryPort": {50: 1, 51: 2, 52: 6, 54: 9},
            "PoliticalOwner": {9: 2}, "FaithHost": {6: 1},
        }.items():
            s[f"WC3Poc{name}"].update(values)
        life = {"official": 50.0}
        s.update(WC3PocCouncilRounds=12, WC3PocFactionCount=5, IMinBJ=min, IMaxBJ=max,
                 GetUnitTypeId=lambda u: 1, GetWidgetLife=life.get,
                 GetOwningPlayer=lambda u: 0, Player=int)
        run_functions(s, [(HERE / "src/accord_keys.j", "WC3Poc_Accord"+n) for n in ("Pair","Key")])
        run_functions(s, [(HERE / "src/ports.j", "WC3Poc_StoryGateOpen")])
        gate = s["WC3Poc_StoryGateOpen"]
        for n in (50, 51, 52, 54):
            self.assertFalse(gate(n))
        s["WC3PocLocalReserve"][1] = 2
        s["WC3PocSteward"][2] = s["WC3PocOfficeCaptain"][2] = 1
        s["WC3PocOfficeCompanion"][2] = 3
        s["WC3PocCrewUnit"][3] = "official"
        s["WC3PocCivicLevel"][6] = 1
        s["WC3PocAccordEnd"][s["WC3Poc_AccordKey"](1,2,1)] = 15
        for n in (50, 51, 52, 54):
            self.assertTrue(gate(n))
        life["official"] = 0.0
        self.assertFalse(gate(51))
        s["WC3PocCouncilRounds"] = 15
        self.assertFalse(gate(54))

    def test_inserting_an_earlier_event_does_not_retarget_a_story(self):
        self.assertEqual(self.data["stories"][48]["gate"]["value"],"sakoku_edicts")
        fixture = self.data
        # This test inserts a synthetic event. Keep one free catalog slot
        # without removing any event that an actual story references.
        milestones = [key for key in self.milestones if key != "macau_lease"]
        expected = compile_ports(fixture,self.src,milestones)
        with_insert = compile_ports(fixture,self.src,["earlier_test_event",*milestones])
        for story, event in ((49, "sakoku_edicts"), (66, "imjin_war_pressure"), (67, "imjin_war_pressure"), (75, "dutch_voc_founded"), (80, "kangxi_atlas"), (130, "poc_munster_manila"), (133, "poc_tayouan_silk_dispute"), (136, "poc_hirado_reopening"), (137, "poc_kaempfer_notes"), (140, "poc_nagasaki_kaisho")):
            index = milestones.index(event) + 1
            self.assertIn(f"set WC3PocStoryGateValue[{story}] = {index}\n".encode(), expected)
            self.assertIn(f"set WC3PocStoryGateValue[{story}] = {index+1}\n".encode(), with_insert)
        with self.assertRaisesRegex(ValueError,"existing historical milestone ID"):
            compile_ports(self.data,self.src,[k for k in self.milestones if k != "sakoku_edicts"])
        with self.assertRaisesRegex(ValueError,"invalid milestone references"):
            compile_ports(self.data,self.src,[*self.milestones,self.milestones[0]])

    def test_civic_grant_story_requires_actual_stable_government(self):
        from collections import defaultdict
        from jass_subset import run_functions
        s = {f"WC3Poc{name}": defaultdict(int, v) for name, v in {
            "StoryGateKind": {62: 10}, "StoryGateValue": {}, "StoryPort": {62: 4},
            "PoliticalOwner": {}, "Steward": {4: 1}, "FreeFormerFaction": {4: 1},
            "FreePort": {0: 4}, "Commonwealth": {0: True}, "Allegiance": {},
            "FaithCivicGrant": {}, "PoliticalPressure": {},
        }.items()}
        s.update(GetUnitTypeId=lambda u: 1, GetWidgetLife=lambda u: 50.0,
                 GetOwningPlayer=lambda u: 0, Player=int, IMinBJ=min, IMaxBJ=max)
        run_functions(s, [(HERE / "src/accord_keys.j", "WC3Poc_Accord"+n) for n in ("Pair","Key")])
        run_functions(s, [(HERE / "src/ports.j", "WC3Poc_StoryGateOpen")])
        gate = s["WC3Poc_StoryGateOpen"]
        self.assertFalse(gate(62))
        s["WC3PocFaithCivicGrant"][0] = True
        self.assertTrue(gate(62))
        s["WC3PocPoliticalPressure"][4] = 5
        self.assertFalse(gate(62))
        s["WC3PocPoliticalPressure"][4] = 0
        s["WC3PocPoliticalOwner"][4] = 1
        self.assertFalse(gate(62))

    def test_rebuilding_story_closes_at_exact_end_of_disruption(self):
        from collections import defaultdict
        from jass_subset import run_functions
        compiled = compile_ports(self.data,self.src,self.milestones)
        self.assertIn(b"set WC3PocStoryGateKind[78] = 11",compiled)
        self.assertIn(b"set WC3PocStoryPort[78] = 1",compiled)
        for witness in (b"set WC3PocStoryGateKind[87] = 11", b"set WC3PocStoryPort[87] = 8",
                        b"set WC3PocStoryGateValue[88] = 174", b"set WC3PocStoryGateValue[89] = 175"):
            self.assertIn(witness, compiled)
        s = dict(WC3PocStoryGateKind={64: 11, 78: 11, 87: 11}, WC3PocStoryPort={64: 5, 78: 1, 87: 8},
                 WC3PocStoryGateValue={64: 0, 78: 0, 87: 0}, WC3PocPoliticalOwner={5: 1, 1: 2, 8: 4},
                 WC3PocPortRepairUntil=defaultdict(int), WC3PocCouncilRounds=7,
                 GetUnitTypeId=lambda u: 1, GetWidgetLife=lambda u: 50.0,
                 GetOwningPlayer=lambda u: 0, Player=int, IMinBJ=min, IMaxBJ=max)
        run_functions(s, [(HERE / "src/accord_keys.j", "WC3Poc_Accord"+n) for n in ("Pair","Key")])
        run_functions(s, [(HERE / "src/ports.j", "WC3Poc_StoryGateOpen")])
        gate = s["WC3Poc_StoryGateOpen"]
        self.assertFalse(gate(64))
        self.assertFalse(gate(87))
        s["WC3PocPortRepairUntil"][5] = 9
        self.assertTrue(gate(64))
        self.assertFalse(gate(78))
        s["WC3PocPortRepairUntil"][1] = 10
        s["WC3PocPortRepairUntil"][8] = 9
        self.assertTrue(gate(87))
        self.assertTrue(gate(78))
        s["WC3PocCouncilRounds"] = 9
        self.assertFalse(gate(87))
        self.assertFalse(gate(64))
        self.assertTrue(gate(78))
        s["WC3PocCouncilRounds"] = 10
        self.assertFalse(gate(78))

    def test_follow_up_requires_exact_personal_completed_branch(self):
        from collections import defaultdict
        from jass_subset import run_functions
        choices = defaultdict(int)
        s = dict(WC3PocStoryGateKind={68:12,69:12,70:2},
                 WC3PocStoryGateValue={68:132,69:133,70:0},
                 WC3PocStoryResult=choices, WC3Poc_TownPetitionChoice=lambda *_:0, WC3Poc_StoryGateOpen=lambda n: n == 70, WC3Poc_SponsorPetition=lambda *_:False, WC3Poc_SponsorAudience=lambda *_:False, WC3Poc_PoliticalTradeOpen=lambda *_:False)
        s.update(Player=int, GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:50.)
        run_functions(s, [(HERE / "src/ports.j", "WC3Poc_StoryPlayerGateOpen")])
        gate = s["WC3Poc_StoryPlayerGateOpen"]
        for not_done in (0,-1,130):
            choices[66] = not_done
            self.assertFalse(gate(68,0))
            self.assertFalse(gate(69,0))
        choices[66], choices[256+66] = 132, 133
        self.assertTrue(gate(68,0))
        self.assertFalse(gate(69,0))
        self.assertFalse(gate(68,1))
        self.assertTrue(gate(69,1))
        self.assertTrue(gate(70,1))
        self.assertFalse(gate(68,12))

    def test_follow_up_rejects_future_references_and_wrong_starting_port(self):
        import copy
        for field,value in (("story",69),("story",68),("side",-1),("side",1)):
            altered=copy.deepcopy(self.data)
            altered["stories"][67]["gate"]["value"][field]=value
            with self.assertRaises(ValueError):
                compile_ports(altered,self.src,self.milestones)

    def test_catalog_rejects_choices_that_only_change_payout_or_trust(self):
        import copy
        d = copy.deepcopy(self.data)
        routes = d["stories"][0]["routes"]
        routes[1]["destination"] = routes[0]["destination"]
        if "impact" in routes[0]:
            routes[1]["impact"] = routes[0]["impact"]
        else:
            routes[1].pop("impact",None)
        routes[1]["rewardGold"] = routes[0]["rewardGold"] + 1
        with self.assertRaisesRegex(ValueError, "currency and reputation"):
            compile_ports(d,self.src,self.milestones)

    def test_legacy_followup_only_opens_for_player_with_original_receipt(self):
        from collections import defaultdict
        from jass_subset import run_functions
        s = dict(WC3PocStoryGateKind={70:13},WC3PocStoryGateValue={70:0},
                 WC3PocLegacyWoodDelivered=defaultdict(bool),GetPlayerId=int, WC3Poc_TownPetitionChoice=lambda *_:0, WC3Poc_StoryGateOpen=lambda _:False, WC3Poc_SponsorPetition=lambda *_:False, WC3Poc_SponsorAudience=lambda *_:False, WC3Poc_PoliticalTradeOpen=lambda *_:False)
        s.update(Player=int, GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:50.)
        run_functions(s, [(HERE / "src/legacy_wood.j","WC3Poc_ObserveLegacyWood"),
                          (HERE / "src/ports.j","WC3Poc_StoryPlayerGateOpen")])
        gate=s["WC3Poc_StoryPlayerGateOpen"]
        record=s["WC3Poc_ObserveLegacyWood"]
        self.assertFalse(gate(70,2))
        record(2)
        record(2)
        record(1)
        self.assertTrue(gate(70,2))
        self.assertFalse(gate(70,3))
        self.assertFalse(gate(70,1))
        record(3)
        self.assertTrue(gate(70,3))

    def test_manila_charter_gates_both_exact_personal_sequels(self):
        from collections import defaultdict
        from jass_subset import run_functions
        result = compile_ports(self.data, self.src, self.milestones)
        idx = self.milestones.index("dutch_voc_founded") + 1
        for n, kind, value in ((75, 4, idx), (76, 12, 150), (77, 12, 151)):
            self.assertIn(f"set WC3PocStoryGateKind[{n}] = {kind}\n".encode(), result)
            self.assertIn(f"set WC3PocStoryGateValue[{n}] = {value}\n".encode(), result)
        s = dict(WC3PocStoryGateKind={75:4,76:12,77:12},
                 WC3PocStoryGateValue={75:idx,76:150,77:151}, WC3PocStoryPort={75:8},
                 WC3PocPoliticalOwner=defaultdict(int), WC3PocHistoryOutcome=defaultdict(int),
                 WC3PocStoryResult=defaultdict(int), WC3Poc_SponsorPetition=lambda *_:False, WC3Poc_SponsorAudience=lambda *_:False, WC3Poc_PoliticalTradeOpen=lambda *_:False, IMinBJ=min, IMaxBJ=max, Player=int,
                 GetUnitTypeId=lambda _:0, GetWidgetLife=lambda _:0.0, GetOwningPlayer=lambda _:0)
        run_functions(s, [(HERE / "src/accord_keys.j", "WC3Poc_Accord"+n) for n in ("Pair","Key")])
        s.update(Player=int, GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:50.)
        s["WC3Poc_TownPetitionChoice"] = lambda *_:0
        run_functions(s, [(HERE / "src/ports.j", f"WC3Poc_{name}") for name in
                          ("StoryGateOpen", "StoryPlayerGateOpen")])
        gate = s["WC3Poc_StoryPlayerGateOpen"]
        self.assertFalse(gate(75,0))
        for outcome in (1,2):
            s["WC3PocHistoryOutcome"][idx] = outcome
            self.assertTrue(gate(75,0))
        for n in (76,77):
            self.assertFalse(gate(n,0))
        s["WC3PocStoryResult"].update({75:150,256+75:151})
        self.assertEqual([gate(n,i) for i in (0,1,2) for n in (76,77)],
                         [True,False,False,True,False,False])


    def test_each_oathbound_companion_has_one_home_commission(self):
        crews = json.loads((HERE/"scenario/crew.json").read_text())["recruits"]
        stories = [s for s in self.data["stories"] if s.get("gate",{}).get("kind")=="crewOath"]
        self.assertEqual({s["gate"]["value"]:s["port"] for s in stories},
                         {c["id"]:c["port"] for c in crews})
        self.assertEqual(len(stories),len(crews))
        compiled=compile_ports(self.data,self.src,self.milestones,len(crews))
        for row in stories:
            self.assertIn(f"set WC3PocStoryGateValue[{row['id']}] = {row['gate']['value']}".encode(),compiled)
        with self.assertRaises(ValueError):
            compile_ports(self.data,self.src,self.milestones,len(crews)-1)

    def test_country_audiences_unlock_only_the_settling_captains_exact_aftermath(self):
        from collections import defaultdict
        import re
        from jass_subset import run_functions

        compiled = compile_ports(self.data, self.src, self.milestones).decode()
        state = {"WC3PocStoryResult": defaultdict(int), "Player": int,
                 "WC3PocOriginalRank": {0:5, 1:5, 2:5, 3:5, 4:5, 5:5}}
        state.update(WC3Poc_TownPetitionChoice=lambda *_:0, WC3Poc_StoryGateOpen=lambda _: False, WC3PocCrewCount=0,
                     WC3PocCrewUnit={}, GetOwningPlayer=lambda _: None,
                     GetWidgetLife=lambda _: 0, WC3PocCrewOath={},
                     WC3PocLegacyWoodDelivered={})
        allied = set()
        state["IsPlayerAlly"] = lambda a,b: (a,b) in allied
        state["WC3Poc_PoliticalTradeOpen"] = lambda *_:True
        for field in ("GateKind", "GateValue", "Port"):
            state["WC3PocStory"+field] = defaultdict(int, {
                int(k):int(v) for k,v in re.findall(rf"set WC3PocStory{field}\[(\d+)\] = (\d+)", compiled)
            })
        run_functions(state, [(HERE / "src/country_identity.j", "WC3Poc_OriginalSponsor"),
                              (HERE / "src/country_identity.j", "WC3Poc_SponsorAudience"),
                              (HERE / "src/country_identity.j", "WC3Poc_SponsorPetition"),
                              (HERE / "src/ports.j", "WC3Poc_StoryPlayerGateOpen")])
        open_gate = state["WC3Poc_StoryPlayerGateOpen"]
        receipts = state["WC3PocStoryResult"]
        for n,(parent,p,sponsor) in enumerate(((81,0,7),(82,2,10),(83,4,11))):
            with self.subTest(parent=parent):
                allied.add((p,sponsor))
                self.assertFalse(open_gate(parent,p))
                allied.add((sponsor,p))
                self.assertTrue(open_gate(parent,p))
                a,b = 100+2*n,101+2*n
                for status, expected in ((0,(False,False)),(-1,(False,False)),
                                         (2*parent,(True,False)), (2*parent+1,(False,True))):
                    receipts[p*256+parent] = status
                    self.assertEqual((open_gate(a,p),open_gate(b,p)), expected)
                    self.assertFalse(open_gate(a,p+1))
                    self.assertFalse(open_gate(b,p+1))
                allied.remove((sponsor,p))
                self.assertFalse(open_gate(parent,p))
                self.assertTrue(open_gate(b,p))
