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
        result = compile_history(data, SRC.read_bytes(), history, 11, 6)
        self.assertIn(b"set WC3PocHistoryCount = 5", result)
        data[1]["year"] += 1
        with self.assertRaises(ValueError):
            compile_history(data, SRC.read_bytes(), history, 11, 6)

    def test_preparation_locks_one_outcome_and_removes_only_its_modifier(self):
        s = {
            f"WC3Poc{k}": defaultdict(int, v) for k, v in dict(
                HistoryPort={1: 9}, HistoryGood={1: 6}, HistoryOutcome={}, HistoryRound={1: 12},
                HistoryCondition={1: 1}, HistoryNormalAsk={1: -2}, HistoryNormalBid={1: -1},
                HistoryDivertedAsk={1: 2}, HistoryDivertedBid={1: 2}, HistoryUntil={},
                HistoryAsk={}, HistoryBid={}, HistoryDuration={1: 5}, GazetteAskNow={150: 3},
                GazetteBidNow={150: 4}, CivicLevel={9: 2}, PoliticalOwner={9: 1},
                CoastalWar={}, PoliticalDefense={}, HistoryTitle={1: "Haojing"},
            ).items()
        }
        notes = []
        s.update(WC3PocHistoryCount=1, WC3PocCouncilRounds=11, WC3Poc_WorldAnnounce=notes.append,
                 WC3Poc_GarrisonStrength=lambda *_: 0)
        run_functions(s, [(SRC, "WC3Poc_HistoryPrepared"), (SRC, "WC3Poc_HistoryTick")])
        tick = s["WC3Poc_HistoryTick"]
        tick()
        self.assertEqual(notes, [])
        s["WC3PocCouncilRounds"] = 12
        tick()
        tick()
        self.assertEqual(len(notes), 1)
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
