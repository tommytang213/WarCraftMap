from collections import defaultdict
import json
from pathlib import Path
import unittest

from jass_subset import run_functions
from port_catalog import compile_history


HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "src/history.j"


class HistoryTests(unittest.TestCase):
    def test_catalog_rejects_drift_from_regional_year_and_timing(self):
        history = json.loads((HERE.parent / "age-of-sail-world/scenario/historical-events.json").read_text())
        data = json.loads((HERE / "scenario/chronicle.json").read_text())
        stories = json.loads((HERE / "scenario/ports.json").read_text())["stories"]
        result = compile_history(data, SRC.read_bytes(), history, 11, 6, stories)
        self.assertIn(b"set WC3PocHistoryCount = 14", result)
        self.assertIn(b"set WC3PocHistoryStartDate[9] = 16190530", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[9] = 153", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[10] = 142", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[12] = 153", result)
        self.assertIn(b"set WC3PocHistoryYear[12] = 1666", result)
        self.assertIn(b"set WC3PocHistoryStartDate[12] = 16661219", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[13] = 172", result)
        self.assertIn(b"set WC3PocHistoryStartDate[13] = 16880601", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[14] = 156", result)
        self.assertIn(b"set WC3PocHistoryYear[14] = 1708", result)
        data[1]["year"] += 1
        with self.assertRaises(ValueError):
            compile_history(data, SRC.read_bytes(), history, 11, 6, stories)

    def test_preparation_locks_one_outcome_and_removes_only_its_modifier(self):
        s = {
            f"WC3Poc{k}": defaultdict(int, v) for k, v in dict(
                HistoryPort={1: 9}, HistoryGood={1: 6}, HistoryYear={1: 1557}, HistoryStartDate={1:15570101}, HistoryOccurredOn={}, HistoryOutcome={}, HistoryRound={1: 12},
                HistoryCondition={1: 1}, HistoryNormalAsk={1: -2}, HistoryNormalBid={1: -1},
                HistoryDivertedAsk={1: 2}, HistoryDivertedBid={1: 2}, HistoryUntil={},
                HistoryAsk={}, HistoryBid={}, HistoryDuration={1: 5}, GazetteAskNow={150: 3},
                GazetteBidNow={150: 4}, CivicLevel={9: 2}, PoliticalOwner={9: 1},
                CoastalWar={}, PoliticalDefense={}, HistoryTitle={1: "Haojing"},
            ).items()
        }
        notes = []
        s.update(WC3PocHistoryCount=1, WC3PocHistoryLegacyBranch=defaultdict(int), WC3PocStoryWorldBranch=defaultdict(int), WC3PocCouncilRounds=11, WC3Poc_WorldAnnounce=notes.append,
                 WC3Poc_GarrisonStrength=lambda *_: 0, udg_Date=[1591, 1, 10])
        run_functions(s, [(SRC, "WC3Poc_History" + n) for n in ("Prepared", "LegacyReady", "Date", "Tick")])
        tick = s["WC3Poc_HistoryTick"]
        tick()
        self.assertEqual(notes, [])
        s["WC3PocCouncilRounds"] = 12
        tick()
        tick()
        self.assertEqual(len(notes), 1)
        self.assertEqual(s["WC3PocHistoryOccurredOn"][1], 15910110)
        self.assertEqual((s["WC3PocGazetteAskNow"][150], s["WC3PocGazetteBidNow"][150]), (1, 3))
        s["WC3PocCivicLevel"][9] = 0
        s["WC3PocCouncilRounds"] = 17
        tick()
        tick()
        self.assertEqual((s["WC3PocGazetteAskNow"][150], s["WC3PocGazetteBidNow"][150]), (3, 4))
        self.assertEqual(s["WC3PocHistoryOutcome"][1], 1)
        s["WC3PocHistoryOutcome"][1] = 0  # Independent replay with different world state.
        tick()
        self.assertEqual(s["WC3PocHistoryOutcome"][1], 2)
        self.assertEqual((s["WC3PocGazetteAskNow"][150], s["WC3PocGazetteBidNow"][150]), (5, 6))

    def test_future_milestone_uses_original_calendar_even_after_many_rounds(self):
        s = {f"WC3Poc{k}": defaultdict(int, v) for k, v in {
            "HistoryPort": {1: 8}, "HistoryGood": {1: 5}, "HistoryYear": {1: 1602},
            "HistoryRound": {1: 32}, "HistoryStartDate": {1: 16020320}, "HistoryOutcome": {}, "HistoryOccurredOn": {},
            "HistoryAsk": {}, "HistoryBid": {}, "HistoryNormalAsk": {1: 2}, "HistoryNormalBid": {1: 2},
            "HistoryDivertedAsk": {}, "HistoryDivertedBid": {}, "HistoryCondition": {1: 2},
            "HistoryDuration": {1: 5}, "HistoryUntil": {}, "HistoryTitle": {1: "Charter"},
            "GazetteAskNow": {}, "GazetteBidNow": {}, "PoliticalOwner": {}, "CoastalWar": {},
        }.items()}
        announced = []
        s.update(WC3PocHistoryCount=1, WC3PocHistoryLegacyBranch=defaultdict(int), WC3PocStoryWorldBranch=defaultdict(int), WC3PocCouncilRounds=600, udg_Date=[0, 0, 0],
                 WC3Poc_WorldAnnounce=announced.append, WC3Poc_GarrisonStrength=lambda *_: 0)
        run_functions(s, [(SRC, "WC3Poc_History" + n) for n in ("Prepared", "LegacyReady", "Date", "Tick")])
        tick = s["WC3Poc_HistoryTick"]
        for date in ([0, 0, 0], [1601, 12, 30], [1602, 1, 1], [1602, 3, 19]):
            s["udg_Date"] = date
            tick()
        self.assertEqual((s["WC3PocHistoryOutcome"][1], announced), (0, []))
        s["udg_Date"] = [1602, 3, 20]
        tick()
        tick()
        self.assertEqual(s["udg_Date"], [1602, 3, 20])
        self.assertEqual(s["WC3PocHistoryOccurredOn"][1], 16020320)
        self.assertEqual(len(announced), 1)
        self.assertEqual(s["WC3PocHistoryUntil"][1], 605)

    def test_exact_prior_world_choice_changes_later_history_once(self):
        def resolve(world_branch, defense):
            state = {f"WC3Poc{k}": defaultdict(int, v) for k,v in {
                "HistoryPort": {1: 6}, "HistoryGood": {1: 4}, "HistoryYear": {1: 1609},
                "HistoryRound": {1: 36}, "HistoryStartDate": {1: 16090405}, "HistoryOutcome": {}, "HistoryOccurredOn": {},
                "HistoryAsk": {}, "HistoryBid": {}, "HistoryNormalAsk": {1: 0}, "HistoryNormalBid": {1: 1},
                "HistoryDivertedAsk": {1: 3}, "HistoryDivertedBid": {1: 1}, "HistoryCondition": {1: 3},
                "HistoryDuration": {1: 6}, "HistoryUntil": {}, "HistoryTitle": {1: "Ryukyu"},
                "HistoryLegacyBranch": {1: 138}, "HistoryLegacyAsk": {1: -2}, "HistoryLegacyBid": {1: 2},
                "StoryWorldBranch": {69: world_branch}, "PoliticalOwner": {6: 3},
                "PoliticalDefense": {6:defense}, "GazetteAskNow": {}, "GazetteBidNow": {},
            }.items()}
            announcements = []
            state.update(WC3PocHistoryCount=1, WC3PocCouncilRounds=600, udg_Date=[1608,12,30],
                         WC3Poc_WorldAnnounce=announcements.append, WC3Poc_GarrisonStrength=lambda *_: 0)
            run_functions(state, [(SRC,"WC3Poc_History"+n) for n in ("Prepared","LegacyReady","Date","Tick")])
            tick=state["WC3Poc_HistoryTick"]
            tick()
            self.assertEqual(announcements,[])
            state["udg_Date"]=[1609,4,5]
            tick()
            result=(state["WC3PocHistoryOutcome"][1],state["WC3PocGazetteAskNow"][100],state["WC3PocGazetteBidNow"][100])
            state["WC3PocStoryWorldBranch"][69]=138
            tick()
            self.assertEqual(state["WC3PocHistoryOutcome"][1],result[0])
            self.assertEqual(len(announcements),1)
            state["WC3PocCouncilRounds"] = 606
            tick()
            self.assertEqual((state["WC3PocGazetteAskNow"][100],state["WC3PocGazetteBidNow"][100]),(0,0))
            return result
        self.assertEqual(resolve(138,4),(3,-2,2))
        self.assertEqual(resolve(139,4),(1,0,1))
        self.assertEqual(resolve(138,2),(2,3,1))
        self.assertEqual(resolve(0,4),(1,0,1))
