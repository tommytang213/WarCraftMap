from collections import defaultdict
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
from locale_tc import localize, read_catalog

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "routes.j"


class LogbookTests(unittest.TestCase):
    def test_summary_and_companions_show_only_current_captains_state(self):
        fields = ("Ship ShipFreight ShipXP CompanyUnit CompanyRations DispatchActive "
                  "DispatchTitle DispatchDeadline ExploreCharted Steward CivicSavings PortName "
                  "FactionName PoliticalOwner PortRespect CivicLevel CrewUnit CrewTrust "
                  "CrewCoat CrewKit RelicAtCrew CargoUsed Allegiance ResearchStage MerchantScore "
                  "PirateInfamy CurrentStory CurrentBranch ExploreActive StoryTitle StoryDestination ExploreTitle")
        s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        messages = []
        values = {
            "CrewUnit": {1: "Other", 9: "Mine"}, "CrewTrust": {1: 7, 9: 3},
            "CrewCoat": {9: 1}, "CrewKit": {9: 2}, "RelicAtCrew": {9: 5},
            "FactionName": {0: "Independent"}, "CargoUsed": {1: 7},
        }
        for field, mapping in values.items():
            s[f"WC3Poc{field}"].update(mapping)
        s.update(
            WC3Poc_HoldCapacity=lambda *_: 12, WC3PocCarrier=defaultdict(int),
            GetPlayerId=lambda p: p, I2S=str, R2I=int, WC3PocCrewCount=1,
            WC3PocPortCount=1, WC3PocCouncilRounds=11, PLAYER_STATE_RESOURCE_GOLD=1,
            PLAYER_STATE_RESOURCE_LUMBER=2, GetPlayerState=lambda p, g: {1: 180, 2: 24}[g],
            WC3Poc_Say=lambda p, message: messages.append((p, message)),
            GetOwningPlayer=lambda unit: {"Mine": 1, "Other": 0}.get(unit),
            GetUnitName=lambda u: u, GetWidgetLife=lambda _: 500,
            BlzGetUnitMaxHP=lambda _: 500, GetHeroLevel=lambda _: 2,
            WC3Poc_ExploreNextPort=lambda *_: 0,
        )
        run_functions(s, [(SRC, "WC3Poc_Logbook")])
        s["WC3Poc_Logbook"](1, 0)
        s["WC3Poc_Logbook"](1, 3)
        self.assertTrue(all(p == 1 for p, _ in messages))
        body = "\n".join(m for _, m in messages)
        self.assertIn("Gold 180 | lumber 24 | cargo 7 | hold limit 12", body)
        self.assertIn("Mine | level 2 | loyalty 3 | coat 1 | kit 2 | accessory #5", body)
        self.assertNotIn("Other", body)
        self.assertEqual(s["WC3PocCargoUsed"][1], 7)
        self.assertEqual(s["WC3PocCrewTrust"][9], 3)

    def test_next_actions_show_current_scope_and_do_not_mutate_progress(self):
        fields = ("DispatchActive DispatchTitle DispatchDeadline CurrentStory CurrentBranch StoryTitle StoryDestination "
                  "StoryPort StoryResult ExploreActive ExploreTitle ExploreCharted PortName EscortAssignment ImportTarget")
        s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        s["WC3PocStoryPort"].update({1: 3, 2: 3, 3: 4, 4: 3})
        s["WC3PocStoryResult"][4] = 9  # Completed story at current harbor.
        s["WC3PocPortName"].update({3: "Here", 4: "Not visited"})
        s["WC3PocDispatchTitle"][1] = "Rice delivery"
        s["WC3PocDispatchDeadline"][0] = 16
        lines = []
        s.update(GetPlayerId=int, IMaxBJ=max, I2S=str, WC3PocCouncilRounds=13, WC3PocStoryCount=4, WC3PocPortCount=4,
                 WC3Poc_StoryPlayerGateOpen=lambda n,i: True, WC3Poc_StoryIsOffered=lambda n,i: n != 2,
                 WC3Poc_Say=lambda p, msg: lines.append((p, msg)),
                 WC3Poc_PoliticalTradeOpen=lambda *_: False)
        run_functions(s, [(SRC, "WC3Poc_NextChartedStories"), (SRC, "WC3Poc_NextAction")])
        s["WC3Poc_NextAction"](0, 3)
        messages = "\n".join(m for _, m in lines)
        self.assertIn("1 open local stories.", messages)
        self.assertIn("This market is closed", messages)
        self.assertIn("Record it from Charts and clues.", messages)
        self.assertNotIn("Not visited", messages)
        self.assertEqual(s["WC3PocStoryResult"][4], 9)
        lines.clear()
        s["WC3PocDispatchActive"][0] = 1
        s["WC3Poc_NextAction"](0, 3)
        self.assertEqual(len(lines), 1)
        self.assertIn("rounds left: 3", lines[0][1])
        self.assertEqual(s["WC3PocDispatchActive"][0], 1)
        s["WC3PocDispatchActive"][0] = 0
        s["WC3PocStoryResult"][1] = 2
        lines.clear()
        s["WC3Poc_NextAction"](0, 3)
        self.assertIn("No open story found", " ".join(m for _, m in lines))
        self.assertFalse(any("Not visited" in m for _, m in lines))
        s["WC3PocExploreCharted"][4] = True
        lines.clear()
        s["WC3Poc_NextAction"](0, 3)
        self.assertTrue(any("Stories at a charted harbor: Not visited. Pin it from Charted destinations." in m for _, m in lines))
        self.assertEqual(s["WC3PocStoryResult"][3], 0)

    def test_localized_next_steps_route_back_to_real_people_and_wharves(self):
        lexicon=read_catalog(SRC.parent.parent/"scenario/zh-Hant-HK.json")
        keys=(". Open Local stories to track or finish it.",
              ". Open Freight offers to mark or deliver it.")
        translated,_=localize(SRC.read_bytes(),{key:lexicon[key] for key in keys})
        fields=("DispatchActive DispatchTitle DispatchDeadline CurrentStory CurrentBranch StoryTitle StoryDestination "
                "StoryPort StoryResult ExploreActive ExploreTitle ExploreCharted PortName EscortAssignment ImportTarget")
        g={f"WC3Poc{k}":defaultdict(int) for k in fields.split()}
        lines=[]
        g.update(GetPlayerId=int,IMaxBJ=max,I2S=str,WC3PocCouncilRounds=13,WC3PocStoryCount=4,WC3PocPortCount=4,
                 WC3Poc_StoryPlayerGateOpen=lambda *_:False, WC3Poc_StoryIsOffered=lambda *_:False,
                 WC3Poc_Say=lambda p,msg:lines.append((p,msg)),
                 WC3Poc_PoliticalTradeOpen=lambda *_:False)
        g["WC3PocStoryTitle"][2]="城門信印"
        g["WC3PocPortName"].update({3:"廣州",4:"泉州"})
        g["WC3PocStoryDestination"][4]=4
        g["WC3PocCurrentStory"][0]=2
        g["WC3PocCurrentBranch"][0]=4
        g["WC3PocDispatchTitle"][1]="白米運單"
        g["WC3PocDispatchDeadline"][0]=18
        g["WC3PocDispatchActive"][0]=1
        with TemporaryDirectory() as tmp:
            script=Path(tmp)/"routes-tc.j"
            script.write_bytes(translated)
            run_functions(g,[(script,"WC3Poc_"+n) for n in ("NextChartedStories","NextAction")])
        g["WC3Poc_NextAction"](0,3)
        self.assertEqual(len(lines),2)
        self.assertIn("白米運單",lines[0][1])
        self.assertIn("原有貨船到碼頭",lines[0][1])
        self.assertIn("城門信印 -> 泉州",lines[1][1])
        self.assertIn("聯絡人交差",lines[1][1])
        self.assertEqual((g["WC3PocDispatchActive"][0],g["WC3PocCurrentBranch"][0],dict(g["WC3PocStoryResult"])),
                         (1,4,{}))
