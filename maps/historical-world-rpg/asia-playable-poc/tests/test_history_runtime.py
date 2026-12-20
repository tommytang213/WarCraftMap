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
        self.assertIn(b"set WC3PocHistoryCount = 35", result)
        self.assertIn(b"set WC3PocHistoryStartDate[33] = 17040201", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[33] = 280", result)
        self.assertIn(b"set WC3PocHistoryStartDate[6] = 15970901", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[6] = 134", result)
        self.assertIn(b"set WC3PocHistoryStartDate[11] = 16131101", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[11] = 139", result)
        self.assertIn(b"set WC3PocHistoryStartDate[12] = 16161101", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[12] = 298", result)
        self.assertIn(b"set WC3PocHistoryStartDate[13] = 16190530", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[13] = 153", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[17] = 142", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[24] = 153", result)
        self.assertIn(b"set WC3PocHistoryYear[24] = 1666", result)
        self.assertIn(b"set WC3PocHistoryStartDate[23] = 16610801", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[23] = 268", result)
        self.assertIn(b"set WC3PocHistoryStartDate[24] = 16661219", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[28] = 172", result)
        self.assertIn(b"set WC3PocHistoryStartDate[28] = 16880601", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[34] = 156", result)
        self.assertIn(b"set WC3PocHistoryYear[34] = 1708", result)
        self.assertIn(b"set WC3PocHistoryStartDate[18] = 16410114", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[18] = 178", result)
        self.assertIn(b"set WC3PocHistoryStartDate[32] = 16990903", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[32] = 212", result)
        self.assertIn(b"set WC3PocHistoryStartDate[21] = 16520701", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[21] = 260", result)
        self.assertIn(b"set WC3PocHistoryStartDate[22] = 16560701", result)
        with self.assertRaises(ValueError):
            altered = [dict(row, campaignDate="1557-07-01") if row is data[0] else row for row in data]
            compile_history(altered, SRC.read_bytes(), history, 11, 6, stories)
        with self.assertRaises(ValueError):
            altered = [dict(row, campaignDate="1656-07-31") if row["id"] == "poc_qing_maritime_restrictions" else row for row in data]
            compile_history(altered, SRC.read_bytes(), history, 11, 6, stories)
        self.assertIn(b"set WC3PocHistoryStartDate[25] = 16731230", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[25] = 220", result)
        self.assertIn(b"set WC3PocHistoryStartDate[14] = 16230309", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[14] = 188", result)
        self.assertIn(b"set WC3PocHistoryStartDate[26] = 16790801", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[26] = 246", result)
        self.assertIn(b"set WC3PocHistoryStartDate[27] = 16841230", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[27] = 230", result)
        self.assertIn(b"set WC3PocHistoryStartDate[35] = 17130701", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[35] = 229", result)
        self.assertIn(b"set WC3PocHistoryStartDate[20] = 16481001", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[20] = 150", result)
        self.assertIn(b"set WC3PocHistoryStartDate[15] = 16281001", result)
        self.assertIn(b"set WC3PocHistoryStartDate[16] = 16330601", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[16] = 267", result)
        self.assertIn(b"set WC3PocHistoryStartDate[29] = 16901101", result)
        self.assertIn(b"set WC3PocHistoryStartDate[30] = 16940701", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[30] = 274", result)
        self.assertIn(b"set WC3PocHistoryStartDate[31] = 16980601", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[31] = 274", result)
        self.assertIn(b"set WC3PocHistoryStartDate[9] = 16050701", result)
        self.assertIn(b"set WC3PocHistoryLegacyBranch[9] = 151", result)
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

    def test_chronicle_pages_only_resolved_history_and_omit_expired_market_modifier(self):
        fields={
            "HistoryOutcome":{1:1,2:1,3:2,4:1,5:3},
            "HistoryYear":{i:1590+i for i in range(1,7)},
            "HistoryOccurredOn":{i:(1590+i)*10000+101 for i in range(1,6)},
            "HistoryTitle":{i:f"event {i}" for i in range(1,7)},
            "HistoryOpen":{i:"open" for i in range(1,6)},
            "HistoryClosed":{i:"closed" for i in range(1,6)},
            "HistoryLegacyText":{5:"alternate"}, "HistoryPort":{5:1},
            "HistoryUntil":{5:24}, "HistoryAsk":{5:3}, "HistoryBid":{5:-1}, "PortName":{1:"port"}
        }
        s={f"WC3Poc{name}":defaultdict(int,values) for name,values in fields.items()}
        messages=[]
        s.update(WC3PocHistoryCount=6,WC3PocCouncilRounds=24,udg_Date=[1595,2,4],
                 I2S=str, ModuloInteger=lambda a,b:a%b,WC3Poc_Say=lambda p,msg:messages.append(msg))
        run_functions(s,[(SRC,"WC3Poc_History"+n) for n in ("Date","DateText","Page")])
        page=s["WC3Poc_HistoryPage"]
        page(0,1)
        self.assertEqual([m.split(" | ")[1] for m in messages if "event" in m],
                         ["event 5: alternate","event 4: open","event 3: closed","event 2: open"])
        self.assertFalse(any("Active buy/sell" in m for m in messages))
        self.assertIn("Read older entries: -chronicle 2",messages)
        messages.clear()
        page(0,2)
        self.assertEqual([m.split(" | ")[1] for m in messages if "event" in m],["event 1: open"])
        self.assertIn("Chronicle page 2/2.",messages)

    def test_old_chronicle_pages_remain_reachable_after_more_than_twenty_milestones(self):
        requested = []
        message = []
        env = dict(GetTriggerPlayer=lambda:1, GetEventPlayerChatString=lambda:env["cmd"],
                   SubString=lambda t,start,end:t[start:end], StringLength=len, I2S=str, S2I=int,
                   WC3PocHistoryCount=24, WC3Poc_HistoryPage=lambda p,n:requested.append((p,n)),
                   WC3Poc_Say=lambda p,line:message.append((p,line)), cmd="-chronicle 6")
        run_functions(env, [(SRC,"WC3Poc_HistoryRead")])
        for cmd in ("-chronicle 6","-chronicle 7","-chronicle 0","-chronicle 06","-chronicle"):
            env["cmd"]=cmd
            env["WC3Poc_HistoryRead"]()
        self.assertEqual(requested,[(1,6),(1,1)])
        self.assertEqual(len(message),3)
