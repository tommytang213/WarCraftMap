from collections import defaultdict
from pathlib import Path
import json
import unittest

from jass_subset import run_functions
from port_catalog import compile_relics


HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "src/relics.j"


class RelicTests(unittest.TestCase):
    def test_catalog_is_bounded_and_local_unlocks_match_the_port(self):
        rows = json.loads((HERE / "scenario/relics.json").read_text())
        self.assertIn(b"WC3PocRelicCount = 25", compile_relics(rows, SOURCE.read_bytes(), 11, 4, 206))
        with self.assertRaises(ValueError):
            compile_relics([*rows[:5], dict(rows[5], key=1), *rows[6:]], SOURCE.read_bytes(), 11, 4, 206)
        with self.assertRaises(ValueError):
            compile_relics(rows + rows[:2], SOURCE.read_bytes(), 11, 4, 206)
        full = rows + [dict(rows[0], name=f"Test slot {i}") for i in range(7)]
        self.assertIn(b"WC3PocRelicCount = 31", compile_relics(full[:-1], SOURCE.read_bytes(), 11, 4, 206))
        with self.assertRaises(ValueError):
            compile_relics(full, SOURCE.read_bytes(), 11, 4, 206)

    def test_late_accessories_match_their_alternate_story_destinations(self):
        items = json.loads((HERE / "scenario/relics.json").read_text())
        stories = json.loads((HERE / "scenario/ports.json").read_text())["stories"]
        for item, expected in zip(items[21:], [(196, 0), (196, 1), (197, 0), (197, 1)], strict=True):
            story, side = expected
            self.assertEqual((item["key"], item["gate"]), (story, "storyA" if side == 0 else "storyB"))
            self.assertEqual(item["port"], stories[story - 1]["routes"][side]["destination"])
            self.assertGreaterEqual(item["level"], 7)


    def test_exact_transfer_conserves_single_bonus_and_rejects_wrong_port(self):
        fields = "RelicWearer RelicOwned RelicAtCrew CrewUnit RelicLevel CrewName RelicName RelicValue RelicStat RelicRefined RelicPort CivicLevel ResearchStage"
        s = {f"WC3Poc{name}": defaultdict(int) for name in fields.split()}
        s["WC3PocCrewUnit"].update({1:"a", 2:"b"})
        s["WC3PocRelicOwned"][1] = True
        s["WC3PocRelicValue"][1] = 3
        s["WC3PocRelicStat"][1] = 3
        s["WC3PocRelicLevel"][1] = 2
        s["WC3PocRelicName"][1] = "Tide Table"
        s["WC3PocCrewName"].update({1:"A", 2:"B"})
        intellect = {"a": 10, "b": 8}
        strength = {"a": 6, "b": 4}
        port = {"a": 1, "b": 4}
        costs = []
        s["WC3PocRelicPort"][1] = 1
        s["WC3PocCivicLevel"][1] = 2
        s.update(
            WC3PocWorldLive=False, WC3PocWorldBoundSite=defaultdict(int), GetPlayerId=int, WC3Poc_LocalPort=lambda _:0,
            WC3Poc_CrewAlive=lambda u, p: u in intellect,
            WC3Poc_FindPort=lambda p, u: port[u],
            WC3Poc_FindPortMatching=lambda p, u, n: n if u is None or port[u] == n else 0,
            WC3Poc_StoryCost=lambda p, g, w: costs.append((p,g,w)) is None,
            WC3Poc_PoliticalTradeOpen=lambda p, n: True,
            GetHeroLevel=lambda u: 2, WC3Poc_Say=lambda p, msg: None,
            I2S=str, GetHeroInt=lambda u, bonus: intellect[u],
            SetHeroInt=lambda u, value, hide: intellect.update({u:value}),
            SetHeroStr=lambda u, value, hide: strength.update({u:value}),
            GetHeroStr=lambda u, bonus: strength[u],
            SetHeroAgi=lambda *a: None, GetHeroAgi=lambda *a: 0,
        )
        run_functions(s, [(SOURCE, "WC3Poc_Relic"+name) for name in ("Effect", "MasterStat", "MasterLabel", "SlotStat", "Apply", "Equip", "WorkshopReady", "Refine", "Unequip")])
        equip = s["WC3Poc_RelicEquip"]
        equip(0, 0, 1, 1)
        equip(0, 0, 1, 2)
        self.assertEqual(intellect, {"a": 13, "b": 8})
        port["b"] = 1
        equip(0, 0, 1, 2)
        equip(0, 0, 1, 2)
        self.assertEqual(intellect, {"a": 10, "b": 11})
        self.assertEqual(s["WC3PocRelicWearer"][1], 2)
        refine = s["WC3Poc_RelicRefine"]
        store = s["WC3Poc_RelicUnequip"]
        refine(0, 0, 1)
        self.assertEqual(costs, [])  # Not enough research.
        s["WC3PocResearchStage"][0] = 2
        port["b"] = 4
        refine(0, 0, 1)
        self.assertEqual(costs, [])  # Wearer must be present.
        port["b"] = 1
        refine(0, 0, 1)
        refine(0, 0, 1)
        self.assertEqual(costs, [(0,65,10)])
        self.assertEqual(intellect, {"a": 10, "b": 12})
        equip(0, 0, 1, 1)
        self.assertEqual(intellect, {"a": 14, "b": 8})
        store(0, 0, 1)
        store(0, 0, 1)
        self.assertEqual(intellect, {"a": 10, "b": 8})
        self.assertTrue(s["WC3PocRelicOwned"][1])
        self.assertEqual(s["WC3PocRelicRefined"][1], 1)
        equip(0, 0, 1, 2)
        self.assertEqual(intellect, {"a": 10, "b": 12})
        s["WC3PocResearchStage"][0] = 3
        refine(0, 0, 1)  # No tier 3 workshop yet.
        self.assertEqual(costs, [(0,65,10)])
        s["WC3PocCivicLevel"][1] = 3
        refine(0, 0, 1)
        refine(0, 0, 1)
        self.assertEqual(costs, [(0,65,10), (0,120,18)])
        self.assertEqual(intellect, {"a": 10, "b": 12})
        self.assertEqual(strength, {"a": 6, "b": 5})
        self.assertEqual(s["WC3PocRelicWearer"][1], 2)
        self.assertEqual(s["WC3PocRelicRefined"][1], 2)
        equip(0, 0, 1, 1)
        self.assertEqual((intellect, strength), ({"a": 14, "b": 8}, {"a": 7, "b": 4}))
        store(0, 0, 1)
        self.assertEqual((intellect, strength), ({"a": 10, "b": 8}, {"a": 6, "b": 4}))
        equip(0, 0, 1, 2)
        self.assertEqual((intellect, strength), ({"a": 10, "b": 12}, {"a": 6, "b": 5}))


    def test_world_claim_and_refine_require_exact_wharf_visitor_not_bystander(self):
        s={f"WC3Poc{name}":defaultdict(int) for name in
           ("RelicWearer RelicOwned RelicAtCrew RelicRefined RelicPort CivicLevel ResearchStage").split()}
        s.update(WC3PocWorldLive=True, WC3PocWorldBoundSite={0:1}, WC3PocWorldPort={1:1,2:2,3:2},
                 WC3PocWorldRole={1:2,2:2,3:4}, WC3PocWorldWharf=2,
                 WC3PocWorldBoundVessel={0:None}, WC3PocWorldBoundCompany={0:None},
                 WC3PocWorldBoundActor={0:"captain"}, WC3PocPortVisitor={0:"bystander"},
                 WC3PocCrewUnit=defaultdict(lambda:None), WC3PocRelicName={1:"Jade"},
                 WC3PocRelicSource={1:"Reward"}, WC3PocPortName={2:"Target"},
                 WC3Poc_RelicAvailable=lambda *_:True, WC3Poc_PoliticalTradeOpen=lambda *_:True,
                 WC3Poc_RelicMasterLabel=lambda *_:"Bonus", GetPlayerId=int, WC3Poc_CrewAlive=lambda *_:False,
                 WC3Poc_RelicEffect=lambda *_:None, WC3Poc_RelicMasterStat=lambda *_:1,
                 WC3Poc_Say=lambda *_:None)
        s["WC3PocRelicPort"][1]=2
        s["WC3PocResearchStage"][0]=3
        s["WC3PocCivicLevel"][2]=3
        costs=[]
        s["WC3Poc_StoryCost"]=lambda p,g,w:costs.append((g,w)) is None
        s["WC3Poc_FindPortMatching"]=lambda *_:2  # Independent bystander always present.
        ready=[True]
        def local(p):
            s["WC3PocPortVisitor"][p]=s["WC3PocWorldBoundActor"][p] if ready[0] else "bystander"
            return s["WC3PocWorldPort"][s["WC3PocWorldBoundSite"][p]]
        s["WC3Poc_LocalPort"]=local
        run_functions(s, [(SOURCE,"WC3Poc_Relic"+n) for n in ("WorkshopReady","Claim","Refine")])
        claim,refine=s["WC3Poc_RelicClaim"],s["WC3Poc_RelicRefine"]
        claim(0,0,1)
        self.assertFalse(s["WC3PocRelicOwned"][1])
        s["WC3PocWorldBoundSite"][0]=3  # Same port but not wharf.
        claim(0,0,1)
        self.assertFalse(s["WC3PocRelicOwned"][1])
        s["WC3PocWorldBoundSite"][0]=2
        ready[0]=False
        claim(0,0,1)
        self.assertFalse(s["WC3PocRelicOwned"][1])
        ready[0]=True
        claim(0,0,1);claim(0,0,1)
        self.assertTrue(s["WC3PocRelicOwned"][1])
        s["WC3PocWorldBoundSite"][0]=1
        refine(0,0,1)
        self.assertEqual(costs,[])
        s["WC3PocWorldBoundSite"][0]=2
        s["WC3PocWorldBoundVessel"][0]="other ship"
        refine(0,0,1)
        self.assertEqual(costs,[])
        s["WC3PocWorldBoundVessel"][0]=None
        refine(0,0,1);refine(0,0,1);refine(0,0,1)
        self.assertEqual(costs,[(65,10),(120,18)])
        self.assertEqual(s["WC3PocRelicRefined"][1],2)

    def test_higher_relic_indices_are_private_and_branch_unlock_is_exact(self):
        s = {f"WC3Poc{name}": defaultdict(int) for name in
             ("RelicGate", "RelicGateKey", "StoryResult", "RelicPort", "RelicOwned", "RelicName", "RelicSource")}
        s["WC3PocRelicGate"][14] = 6
        s["WC3PocRelicGateKey"][14] = 39
        s["WC3PocRelicPort"][14] = 1
        s["WC3PocRelicName"][14] = "Witness seal"
        s["WC3PocRelicSource"][14] = "First branch"
        s["WC3PocPortName"] = {1: "Guangzhou"}
        s.update(WC3PocWorldLive=False, WC3PocWorldBoundSite=defaultdict(int), GetPlayerId=int, WC3Poc_LocalPort=lambda _:0,
                 WC3Poc_FindPortMatching=lambda p, u, n: n, I2S=str,
                 WC3Poc_Say=lambda *_: None, WC3Poc_PoliticalTradeOpen=lambda *_: True,
                 WC3Poc_CommonwealthGoverns=lambda *_: False, WC3Poc_AllyOf=lambda *_: 0)
        run_functions(s, [(SOURCE, name) for name in ("WC3Poc_RelicAvailable", "WC3Poc_RelicWorkshopReady", "WC3Poc_RelicClaim")])
        s["WC3PocStoryResult"][39] = 79
        s["WC3PocStoryResult"][256+39] = 78
        claim = s["WC3Poc_RelicClaim"]
        claim(0, 0, 14)
        claim(1, 1, 14)
        claim(1, 1, 14)
        self.assertEqual(dict(s["WC3PocRelicOwned"]), {14: 0, 46: True})
        s["WC3PocRelicGate"][15] = 6
        s["WC3PocRelicGateKey"][15] = 165
        s["WC3PocRelicPort"][15] = 1
        s["WC3PocRelicName"][15] = "Slipwright gauge"
        s["WC3PocRelicSource"][15] = "Brace the slip"
        s["WC3PocStoryResult"][165] = 331
        s["WC3PocStoryResult"][256+165] = 330
        claim(0, 0, 15)
        claim(1, 1, 15)
        claim(1, 1, 15)
        self.assertEqual(dict(s["WC3PocRelicOwned"]), {14: 0, 15: 0, 46: True, 47: True})
        s["WC3PocRelicGate"][21] = 11
        s["WC3PocRelicGateKey"][21] = 187
        s["WC3PocRelicPort"][21] = 1
        s["WC3PocRelicName"][21] = "Private yard chalk"
        s["WC3PocRelicSource"][21] = "Finish second branch"
        s["WC3PocStoryResult"][187] = 374
        s["WC3PocStoryResult"][256+187] = 375
        claim(0,0,21)
        claim(1,1,21)
        claim(1,1,21)
        self.assertFalse(s["WC3PocRelicOwned"][21])
        self.assertTrue(s["WC3PocRelicOwned"][53])

    def test_companion_inventory_reads_native_bag_and_separate_slots_privately(self):
        s = {f"WC3Poc{name}": defaultdict(int) for name in (
             "RelicAtCrew", "RelicWearer", "RelicRefined", "RelicValue", "RelicName",
             "RelicStat", "CrewUnit", "CrewCoat", "CrewKit", "CrewName")}
        s["WC3PocCrewUnit"][1] = "hero"
        s["WC3PocCrewName"][1] = "Pilot"
        s["WC3PocCrewCoat"][1] = 2
        s["WC3PocRelicAtCrew"][1] = 1
        s["WC3PocRelicWearer"][1] = 1
        s["WC3PocRelicValue"][1] = 3
        s["WC3PocRelicRefined"][1] = 1
        s["WC3PocRelicName"][1] = "Chart"
        s["WC3PocRelicStat"][1] = 3
        calls = []
        bag = ["Quest letter", None, "Map"]
        s.update(WC3PocCrewCount=4, GetPlayerId=int, I2S=str, GetItemName=str,
                 WC3Poc_Say=lambda p,m: calls.append((p,m)),
                 WC3Poc_CrewAlive=lambda u,p: u == "hero" and p == 0,
                 WC3Poc_GearStat=lambda coat,kit,n: 2 if n == coat else 0,
                 UnitInventorySize=lambda u: len(bag), UnitItemInSlot=lambda u,n:bag[n])
        run_functions(s, [(SOURCE, "WC3Poc_ReadNativeBag")] +
                         [(SOURCE, "WC3Poc_Relic"+name) for name in ("StatLabel","SlotStat","MasterStat","MasterLabel","Line","Slots")])
        report = s["WC3Poc_RelicSlots"]
        report(0,1)
        self.assertIn((0,"Bag slot 1: Quest letter"),calls)
        self.assertIn((0,"Bag slot 3: Map"),calls)
        self.assertIn((0,"Pilot | Native bag used: 2/3."),calls)
        self.assertIn((0,"Separate accessory slot: Chart | +4 INT"),calls)
        calls.clear()
        report(1,1)
        report(0,5)
        self.assertEqual(calls, [(1,"Inventory is available for your own living companion.")])
        self.assertEqual(bag, ["Quest letter",None,"Map"])

    def test_chart_unlock_reads_only_the_exact_captains_cache_receipt(self):
        s = dict(WC3PocRelicGate={1:1}, WC3PocRelicGateKey={1:4},
                 WC3PocExploreFound=defaultdict(bool), WC3Poc_CommonwealthGoverns=lambda *_:False, WC3Poc_AllyOf=lambda *_:0)
        run_functions(s,[(SOURCE,"WC3Poc_RelicAvailable")])
        gate = s["WC3Poc_RelicAvailable"]
        s["WC3PocExploreFound"][20] = True
        self.assertTrue(gate(1,1))
        self.assertFalse(gate(2,1))
        self.assertFalse(gate(0,1))
        s["WC3PocExploreFound"][36] = True
        self.assertTrue(gate(2,1))

    def test_accessory_comparison_shows_both_signed_deltas_without_mutation(self):
        s = {f"WC3Poc{k}":defaultdict(int,v) for k,v in dict(
            CrewUnit={1:"pilot",2:"guard"}, CrewName={1:"Pilot",2:"Guard"},
            RelicAtCrew={1:1,2:2}, RelicOwned={1:True,2:True},
            RelicWearer={1:1,2:2}, RelicStat={1:1,2:3}, RelicValue={1:3,2:4},
            RelicRefined={1:2,2:2}, RelicName={1:"Coat pin",2:"Archive seal"},
            RelicLevel={2:6},
        ).items()}
        messages = []
        s.update(WC3Poc_CrewAlive=lambda u,p:u in ("pilot","guard") and p==0,
                 GetHeroLevel=lambda u:4,I2S=str,WC3Poc_Say=lambda p,m:messages.append((p,m)))
        run_functions(s,[(SOURCE,"WC3Poc_Relic"+name) for name in ("MasterStat","SlotStat","Compare")])
        compare = s["WC3Poc_RelicCompare"]
        compare(0,0,2,1)
        self.assertEqual(messages,[(0,"Archive seal | required level 6, companion level 4."),
            (0,"Preview accessory slot only, change to STR / AGI / INT: -3 / -1 / 5."),
            (0,"Its current wearer: Guard. Actual transfer requires both living companions at the same open port.")])
        compare(0,0,2,2)
        self.assertIn((0,"Preview accessory slot only, change to STR / AGI / INT: 0 / 0 / 0."),messages)
        compare(1,1,2,1)
        self.assertEqual(messages[-1][0],1)
        self.assertNotIn("Seal",messages[-1][1])
        self.assertEqual(dict(s["WC3PocRelicWearer"]),{1:1,2:2,34:0})
        self.assertEqual(dict(s["WC3PocRelicRefined"]),{1:2,2:2})

    def test_selected_original_bag_requires_single_visible_owned_unit(self):
        calls = []
        items = ["Original Timber", None]
        selection = {0: 1, 1: 2}
        alive = True
        hidden = False
        loaded = False
        s = dict(GetPlayerId=int, I2S=str, GetItemName=str, GetUnitName=str,
                 WC3PocCivicWoodActor={0: "Captain", 1: "Captain"},
                 WC3PocCivicSelectionCount=selection, WC3PocCarrier={0: "Other unit"},
                 WC3PocCargoUsed={0: 5}, WC3Poc_HoldCapacity=lambda i,u:16,
                 WC3Poc_CrewAlive=lambda u,p: p == 0 and u == "Captain" and alive,
                 IsUnitHidden=lambda _: hidden, IsUnitIllusion=lambda _: False, IsUnitLoaded=lambda _: loaded,
                 WC3Poc_Say=lambda p,m: calls.append((p,m)),
                 UnitInventorySize=lambda _: len(items), UnitItemInSlot=lambda _,n: items[n])
        run_functions(s, [(SOURCE, "WC3Poc_ReadNativeBag"), (SOURCE, "WC3Poc_RelicSelectedBag")])
        report = s["WC3Poc_RelicSelectedBag"]
        report(0)
        self.assertEqual(calls, [(0, "Bag slot 1: Original Timber"), (0, "Captain | Native bag used: 1/2.")])
        calls.clear()
        report(1)
        selection[1] = 1
        report(1)
        loaded = True
        report(0)
        loaded = False
        hidden = True
        report(0)
        hidden = False
        alive = False
        report(0)
        self.assertEqual(len(calls), 5)
        self.assertTrue(all(m.startswith("Select a single") for _,m in calls))
        self.assertEqual(items, ["Original Timber", None])
        calls.clear()
        alive = True
        s["WC3PocCarrier"][0] = "Captain"
        report(0)
        self.assertEqual(calls[-1], (0, "Separate trade hold: 5/16. See -market manifest for lots and freight bonds."))
        self.assertEqual(len(calls), 3)
        calls.clear()
        items.clear()
        report(0)
        self.assertEqual(calls, [(0, "The selected unit has no native inventory."),
                                 (0, "Separate trade hold: 5/16. See -market manifest for lots and freight bonds.")])
        self.assertEqual(s["WC3PocCargoUsed"], {0: 5})
        self.assertEqual(s["WC3PocCarrier"], {0: "Captain"})

    def test_relic_chat_pages_keep_exact_ids_and_player_state(self):
        count = 25
        messages, actions = [], []
        command = ["-relic"]
        state = dict(
            WC3PocRelicCount=count, WC3PocCrewCount=4, WC3PocPortName={11: "Nagasaki"},
            WC3PocRelicSource={i: "A story choice." for i in range(1, count + 1)},
            WC3PocRelicName={i: f"Accessory {i}" for i in range(1, count + 1)},
            WC3PocRelicPort=defaultdict(lambda: 11), WC3PocRelicGrade=defaultdict(lambda: "Rare"),
            WC3PocRelicLevel=defaultdict(lambda: 7), WC3PocRelicValue=defaultdict(lambda: 5),
            WC3PocRelicOwned=defaultdict(bool, {25: True, 57: True}),
            WC3PocRelicWearer=defaultdict(int, {25: 3}),
            WC3PocRelicRefined=defaultdict(int, {25: 1}),
            GetTriggerPlayer=lambda: 1, GetPlayerId=int, I2S=str, S2I=int,
            GetEventPlayerChatString=lambda: command[0], StringLength=len,
            SubString=lambda value, start, stop: value[start:stop],
            WC3Poc_RelicAvailable=lambda player, relic: player == 1 and relic == 21,
            WC3PocRelicStat=defaultdict(lambda: 3),
            WC3Poc_Say=lambda player, message: messages.append((player, message)),
        )
        for name in ("SelectedBag", "Slots", "Claim", "Unequip", "Refine", "Compare", "Equip"):
            state["WC3Poc_Relic" + name] = lambda *args, op=name: actions.append((op, args))
        run_functions(state, [(SOURCE, "WC3Poc_Relic" + n) for n in ("StatLabel","SlotStat","MasterStat","MasterLabel","Line","Page", "Chat")])
        chat = state["WC3Poc_RelicChat"]
        chat()
        self.assertEqual([int(msg.split(".")[0]) for _, msg in messages if ". Accessory " in msg], list(range(1, 7)))
        self.assertEqual(messages[-1], (1, "Next page: -relic list 2."))
        messages.clear()
        command[0] = "-relic list 5"
        chat()
        self.assertEqual(len(messages), 3)
        self.assertIn("25. Accessory 25", messages[1][1])
        self.assertIn("+5 INT. Owned, not equipped.", messages[1][1])
        self.assertEqual(messages[-1], (1, "Previous page: -relic list 4."))
        messages.clear()
        command[0] = "-relic list 6"
        chat()
        self.assertEqual(messages, [(1, "Choose an accessory page from 1 to 5.")])
        self.assertEqual(actions, [])
        command[0] = "-relic equip 25 4"
        chat()
        self.assertEqual(actions, [("Equip", (1, 1, 25, 4))])
