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
        self.assertIn(f"set WC3PocHistoryCount = {len(data)}\n".encode(), result)
        slots = {event["id"]: i for i, event in enumerate(data, 1)}
        # The facts and exact prior choices are fixed. An insertion earlier in
        # the timeline must not require silently renumbering those witnesses.
        expected = {
            "poc_jinju_civil_letters": dict(StartDate=15930901, Port=11, Good=1),
            "poc_early_peace_receipts": dict(StartDate=15951201, Port=2, Good=1, LegacyBranch=423, LegacyAsk=-2),
            "poc_jeongyu_relief_orders": dict(StartDate=15970901, LegacyBranch=134),
            "poc_ambon_news_haojing": dict(StartDate=16050701, LegacyBranch=151),
            "poc_hirado_vermilion_pass": dict(StartDate=16131101, LegacyBranch=139),
            "poc_hirado_trade_limits": dict(StartDate=16161101, LegacyBranch=298),
            "batavia_commercial_pressure": dict(StartDate=16190530, LegacyBranch=153),
            "amboyna_crisis": dict(StartDate=16230309, LegacyBranch=188),
            "poc_tayouan_transfer_news": dict(StartDate=16241001, Round=47),
            "poc_tayouan_silk_dispute": dict(StartDate=16281001, LegacyBranch=372),
            "poc_hirado_reopening": dict(StartDate=16330601, LegacyBranch=267),
            "sakoku_edicts": dict(LegacyBranch=142),
            "poc_shimabara_rice_accounts": dict(StartDate=16371217, Round=53, Port=11, Good=1, Duration=7, LegacyBranch=98, NormalAsk=-1, NormalBid=1, DivertedAsk=3, DivertedBid=0, LegacyAsk=-2, LegacyBid=2),
            "poc_nagasaki_portuguese_departure": dict(StartDate=16391001, LegacyBranch=98),
            "malacca_strait_competition": dict(StartDate=16410114, LegacyBranch=178),
            "poc_munster_manila": dict(StartDate=16481001, LegacyBranch=150),
            "poc_manila_clove_arbitration": dict(StartDate=16520701, LegacyBranch=260),
            "poc_qing_maritime_restrictions": dict(StartDate=16560701),
            "poc_tayouan_accounts_1661": dict(StartDate=16610801, LegacyBranch=268),
            "poc_jilong_north_news": dict(StartDate=16640910, Round=70, LegacyBranch=292),
            "makassar_war": dict(LegacyBranch=153, Year=1666, StartDate=16661219),
            "poc_tayouan_english_orders": dict(StartDate=16700701, LegacyBranch=292),
            "poc_feudatory_crisis": dict(StartDate=16731230, LegacyBranch=220),
            "poc_fujian_surrender_news": dict(StartDate=16761201, LegacyBranch=220),
            "poc_dongnai_arrivals": dict(StartDate=16790801, LegacyBranch=246),
            "poc_dongnai_awning_renewal": dict(StartDate=16820301, Round=76, LegacyBranch=288),
            "poc_kangxi_coastal_reopening": dict(StartDate=16841230, LegacyBranch=230),
            "siamese_revolution": dict(LegacyBranch=172, StartDate=16880601),
            "poc_kaempfer_notes": dict(StartDate=16901101),
            "poc_nagasaki_tally": dict(StartDate=16940701, LegacyBranch=274),
            "poc_nagasaki_kaisho": dict(StartDate=16980601, LegacyBranch=274),
            "johor_riau_network": dict(StartDate=16990903, LegacyBranch=212, RecoveryPolicy=2),
            "poc_genroku_relief_orders": dict(StartDate=17040201, LegacyBranch=280, RecoveryPolicy=1),
            "kangxi_atlas": dict(LegacyBranch=156, Year=1708, RecoveryPolicy=1),
            "poc_joseon_embassy_news": dict(StartDate=17111201, LegacyBranch=340),
            "poc_johor_correspondence": dict(StartDate=17130701, LegacyBranch=229),
            "poc_shotoku_port_orders": dict(StartDate=17150701, LegacyBranch=380),
            "poc_quanzhou_crate_audit": dict(StartDate=17171101, Round=97, LegacyBranch=388),
            "poc_kyohou_book_orders": dict(StartDate=17200801, LegacyBranch=386),
        }
        for event, witnesses in expected.items():
            with self.subTest(event=event):
                for field, value in witnesses.items():
                    self.assertIn(f"set WC3PocHistory{field}[{slots[event]}] = {value}\n".encode(), result)

        with self.assertRaises(ValueError):
            altered = [dict(row, campaignDate="1557-07-01") if row is data[0] else row for row in data]
            compile_history(altered, SRC.read_bytes(), history, 11, 6, stories)
        with self.assertRaises(ValueError):
            altered = [dict(row, campaignDate="1656-07-31") if row["id"] == "poc_qing_maritime_restrictions" else row for row in data]
            compile_history(altered, SRC.read_bytes(), history, 11, 6, stories)
        with self.assertRaisesRegex(ValueError, "must be ordered"):
            swapped = data.copy()
            i = slots["poc_dongnai_awning_renewal"] - 1
            swapped[i-1], swapped[i] = swapped[i], swapped[i-1]
            compile_history(swapped, SRC.read_bytes(), history, 11, 6, stories)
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
        s.update(WC3PocHistoryCount=1, WC3PocHistoryRecoveryPolicy=defaultdict(int), WC3PocHistoryLegacyBranch=defaultdict(int), WC3PocStoryWorldBranch=defaultdict(int), WC3PocCouncilRounds=11, WC3Poc_WorldAnnounce=notes.append,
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
        s.update(WC3PocHistoryCount=1, WC3PocHistoryRecoveryPolicy=defaultdict(int), WC3PocHistoryLegacyBranch=defaultdict(int), WC3PocStoryWorldBranch=defaultdict(int), WC3PocCouncilRounds=600, udg_Date=[0, 0, 0],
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
                "HistoryRecoveryPolicy": {}, "HistoryLegacyBranch": {1: 138}, "HistoryLegacyAsk": {1: -2}, "HistoryLegacyBid": {1: 2},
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
            self.assertNotIn("-chronicle", announcements[0])
            if getattr(self, "packed_locale", False):
                self.assertIn("「航海日誌」選擇「年代大事記」", announcements[0])
            else:
                self.assertIn("Open Dated chronicle in your captain's logbook", announcements[0])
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
        self.assertIn("Older entries are available from Dated chronicle.",messages)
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

    def test_recovery_effect_is_one_time_and_needs_current_occupation(self):
        for former, legacy, expected, change in ((2,0,2,3),(1,0,4,-2),(1,20,3,-1)):
            with self.subTest(former=former, legacy=legacy):
                s={f"WC3Poc{k}":defaultdict(int,v) for k,v in {
                    "HistoryPort":{1:11},"HistoryGood":{1:2},"HistoryStartDate":{1:17040201},
                    "HistoryOccurredOn":{},"HistoryOutcome":{},"HistoryRound":{1:85},
                    "HistoryCondition":{1:1},"HistoryNormalAsk":{1:0},"HistoryNormalBid":{1:0},
                    "HistoryDivertedAsk":{1:3},"HistoryDivertedBid":{1:1},"HistoryUntil":{},
                    "HistoryAsk":{},"HistoryBid":{},"HistoryDuration":{1:5},"GazetteAskNow":{178:4},
                    "GazetteBidNow":{178:2},"CivicLevel":{11:2 if legacy else 0},
                    "PoliticalOwner":{11:1},"OccupationOwner":{11:former},"OccupationChoice":{11:1},
                    "HistoryTitle":{1:"Relief"},"HistoryRecoveryPolicy":{1:1},
                    "HistoryRecoveryAsk":{1:-2},"HistoryRecoveryBid":{1:0},
                    "HistoryLegacyBranch":{1:20},"HistoryLegacyAsk":{1:-1},"HistoryLegacyBid":{1:0},
                    "StoryWorldBranch":{10:legacy},
                }.items()}
                notices=[]
                s.update(WC3PocHistoryCount=1, WC3PocCouncilRounds=85,
                         WC3Poc_WorldAnnounce=notices.append, udg_Date=[1704,1,30],
                         WC3Poc_GarrisonStrength=lambda *_: 0)
                run_functions(s, [(SRC, "WC3Poc_History"+n) for n in ("Prepared","LegacyReady","Date","Tick")])
                tick=s["WC3Poc_HistoryTick"]
                tick()
                self.assertEqual(s["WC3PocHistoryOutcome"][1],0)
                s["udg_Date"]=[1704,2,1]
                tick()
                self.assertEqual(s["WC3PocHistoryOutcome"][1],expected)
                self.assertEqual(s["WC3PocGazetteAskNow"][178],4+change)
                s["WC3PocOccupationChoice"][11]=2
                tick()
                self.assertEqual(len(notices),1)
                self.assertEqual(s["WC3PocHistoryOutcome"][1],expected)
                s["WC3PocCouncilRounds"]=90
                tick()
                self.assertEqual(s["WC3PocGazetteAskNow"][178],4)
                self.assertEqual(s["WC3PocGazetteBidNow"][178],2)
