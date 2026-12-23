import copy
import json
import unittest
from pathlib import Path

from port_catalog import compile_civic
HERE = Path(__file__).resolve().parents[1]


class CivicCatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "scenario/civic.json").read_text())
        self.src = (HERE / "src/civic.j").read_bytes()

    def test_in_world_council_report_does_not_direct_players_to_chat_commands(self):
        port = self.src.decode().split("function WC3Poc_CivicBoard takes ", 1)[1].split("endfunction", 1)[0]
        office = (HERE / "src/offices.j").read_text().split("function WC3Poc_OfficeBoard takes ", 1)[1].split("endfunction", 1)[0]
        self.assertNotRegex(port + office, r"-(?:civic|warehouse)\s")
        self.assertIn("Public reconstruction uses", port)
        self.assertIn("24 gold and 1 stored rice", port)
        self.assertIn("18 gold and 2 public rice", port)
        self.assertIn("council bank controls", port)
        self.assertIn("return the post to the resident", office)

    def test_every_port_gets_work_and_every_tier_has_school(self):
        result = compile_civic(self.data, self.src, 11, 6)
        self.assertEqual(result.count(b"set WC3PocCivicWorkName["), 11)
        self.assertIn(b"set WC3PocTechRequires[3] = 2", result)
        good = json.loads((HERE / "scenario/markets.json").read_text())
        for civic, market in zip(self.data["ports"], good["ports"]):
            self.assertEqual(civic["port"], market["port"])
            self.assertIn(civic["good"], market["surplus"])

    def test_reject_missing_school_invalid_good_or_bypassed_prerequisite(self):
        missing = copy.deepcopy(self.data)
        for port in missing["ports"]:
            if port["school"] == 3:
                port["school"] = 0
        with self.assertRaises(ValueError):
            compile_civic(missing, self.src, 11, 6)
        invalid = copy.deepcopy(self.data)
        invalid["ports"][0]["good"] = 7
        with self.assertRaises(ValueError):
            compile_civic(invalid, self.src, 11, 6)
        bypass = copy.deepcopy(self.data)
        bypass["research"][2]["requires"] = 0
        with self.assertRaises(ValueError):
            compile_civic(bypass, self.src, 11, 6)

    def test_pilotage_uses_live_original_tech_but_cannot_skip_or_repeat_study(self):
        from jass_subset import run_functions
        treasury = [72]
        payments = []
        messages = []
        native = {0:2,1:0}
        relief = [6]
        def pay(p,g,l):
            payments.append((p,g,l))
            return g <= treasury[0]
        g = dict(GetPlayerId=int,I2S=str,IMinBJ=min,udg_KeJiLeiXing={0:99},
                 GetPlayerTechCount=lambda p, code, specific: native[p] if (code,specific)==(99,True) else 0,
                 WC3PocCivicSchool={6:2}, WC3PocTechGold={1:45,2:85,3:130},
                 WC3PocTechTitle={1:"Warehouse",2:"Pilotage"}, WC3PocTechRequires={2:1},
                 WC3PocTechLumber={2:12},WC3PocTechTrust={2:3},WC3PocPortRespect={6:3},
                 WC3PocResearchStage={0:0}, WC3Poc_FaithRelief=lambda p,k,b:b-relief[0],
                 WC3Poc_Say=lambda p,msg:messages.append(msg), WC3Poc_StoryCost=pay, IMaxBJ=max, WC3Poc_SchoolFundCredit=lambda *_:0)
        g["WC3Poc_SchoolVisitReady"] = lambda *_: True  # Economy model; physical visit checked separately.
        run_functions(g, [(HERE/"src/civic.j", "WC3Poc_"+n)
                          for n in ("PilotageCredit","CivicStudyPrice","CivicStudyNotice","CivicStudyLocalPrice","CivicStudy")])
        price, study=g["WC3Poc_CivicStudyPrice"],g["WC3Poc_CivicStudy"]
        self.assertEqual((price(0,2),price(1,2),price(0,3)),(73,79,124))
        notice = g["WC3Poc_CivicStudyNotice"]
        notice(0,2)
        self.assertIn("original naval technology applies a tuition credit of 12", messages[-1])
        relief[0]=14
        self.assertEqual(price(0,2),71)  # Not 59; never stack relief.
        notice(0,2)
        self.assertIn("faith network applies a tuition credit of 14", messages[-1])
        self.assertEqual(payments, [])
        relief[0]=6
        study(0,6)
        self.assertEqual(payments,[])
        g["WC3PocResearchStage"][0]=1
        g["WC3PocPortRespect"][6]=2
        study(0,6)
        self.assertEqual(payments,[])
        g["WC3PocPortRespect"][6]=3
        study(0,6)
        self.assertEqual(g["WC3PocResearchStage"][0],1)
        treasury[0]=73
        study(0,6)
        study(0,6)
        self.assertEqual(payments,[(0,73,12),(0,73,12)])
        self.assertEqual(g["WC3PocResearchStage"][0],2)
        notice(0,2)
        self.assertIn("already funded", messages[-1])
        self.assertEqual(native,{0:2,1:0})

    def test_research_survives_native_war_and_customs_capture_without_double_debit(self):
        from collections import defaultdict
        from jass_subset import run_functions

        payments, notices = [], []
        enemies = {(0, 7), (7, 0)}
        g = dict(
            GetTriggerPlayer=lambda: 0, GetEventPlayerChatString=lambda: "-civic study",
            GetPlayerId=int, SubString=lambda s, a, b: s[a:b],
            I2S=str, StringLength=len, S2I=int, IMinBJ=min,
            WC3Poc_LocalPort=lambda p: 6,
            WC3Poc_OriginalSovereign=lambda port: 7,
            WC3PocOriginalDeclaredWar=defaultdict(bool),
            IsPlayerEnemy=lambda p, q: (p, q) in enemies,
            WC3PocPoliticalOwner={6: 1}, WC3PocAllegiance={0: 1}, WC3PocCoastalWar={1: 2},
            WC3PocPirateBanUntil=defaultdict(int), WC3PocCouncilRounds=20,
            WC3PocResearchStage={0: 1}, WC3PocCivicSchool={6: 2},
            WC3PocTechGold={2: 85}, WC3PocTechLumber={2: 12},
            WC3PocTechTrust={2: 3}, WC3PocTechRequires={2: 1},
            WC3PocTechTitle={2: "Pilotage"}, WC3PocPortRespect={6: 6},
            udg_KeJiLeiXing={0: 99}, GetPlayerTechCount=lambda p, tech, exact: 2,
            WC3Poc_FaithRelief=lambda p, port, gold: gold, IMaxBJ=max, WC3Poc_SchoolFundCredit=lambda *_:0,
            WC3Poc_Say=lambda p, msg: notices.append(msg),
            WC3Poc_StoryCost=lambda p, gold, wood: payments.append((p, gold, wood)) is None,
        )
        def unrelated_command(*args):
            self.fail(f"Unrelated civic command ran: {args!r}")

        for name in (
            "BranchStudyInspect", "CivicPublicRepairOrder", "CivicBoard",
            "CivicClaim", "GrainPolicy", "CivicGranary", "CivicRebuild", "CivicRebuildWood",
            "CivicRebuildPublic", "CivicRebuildStore", "OccupationPolicy",
            "CivicImprove", "BranchStudyBoard", "StudyBranch", "OfficeVacate",
            "OfficeAppoint", "OfficeBoard", "CivicBank", "CivicCollect", "OfficeRelease",
        ):
            g["WC3Poc_" + name] = unrelated_command

        g["WC3Poc_SchoolVisitReady"] = lambda *_: True  # Economy model; physical visit checked separately.
        run_functions(g, [
            (HERE / "src" / source, "WC3Poc_" + name)
            for source, names in (
                ("trade_access.j", ("OriginalTradeRestricted", "TradeRestriction", "PoliticalTradeOpen")),
                ("civic.j", ("CivicChat", "PilotageCredit", "CivicStudy", "CivicStudyPrice", "CivicStudyLocalPrice")),
            )
            for name in names
        ])
        chat = g["WC3Poc_CivicChat"]
        g["WC3PocOriginalDeclaredWar"][7] = True
        chat()
        self.assertIn("services are suspended", notices[-1])
        self.assertEqual(payments, [])
        self.assertEqual(g["WC3PocResearchStage"][0], 1)
        g["WC3PocOriginalDeclaredWar"][7] = False
        g["WC3Poc_SchoolVisitReady"]=lambda *_:False
        chat()
        self.assertEqual(payments, [])
        self.assertEqual(g["WC3PocResearchStage"][0], 1)
        g["WC3Poc_SchoolVisitReady"]=lambda *_:True
        chat()
        self.assertEqual(payments, [(0, 73, 12)])
        self.assertEqual(g["WC3PocResearchStage"][0], 2)

        g["WC3PocPoliticalOwner"][6] = 2  # Enemy customs capture, original city title unchanged.
        chat()
        self.assertIn("services are suspended", notices[-1])
        self.assertEqual(g["WC3PocResearchStage"][0], 2)
        g["WC3PocCoastalWar"][1] = 0     # Truce restores access, not a second charge.
        chat()
        self.assertEqual(payments, [(0, 73, 12)])
        self.assertEqual(g["WC3PocResearchStage"][0], 2)

    def test_finance_statement_distinguishes_original_debt_and_local_public_money(self):
        from collections import defaultdict
        from jass_subset import run_functions
        lines=[]
        s=dict(udg_ChunKuang={0:500,1:-100}, WC3PocFreePort=defaultdict(int,{1:3}),
               WC3PocCommonwealthTreasury={1:14}, WC3PocPortCount=3,
               WC3PocCivicSavings=defaultdict(int,{1:119,33:21,35:34,193:7}),
               WC3PocPortName={1:"First",2:"Second",3:"Third"},PLAYER_STATE_RESOURCE_GOLD=1,
               GetPlayerId=int,GetPlayerState=lambda p,r:180,I2S=str,
               WC3Poc_CommonwealthGoverns=lambda p,n:p==1 and n==3,
               WC3Poc_Say=lambda p,m:lines.append((p,m)))
        run_functions(s,[(HERE/"src/civic.j","WC3Poc_"+n) for n in ("OriginalBankPlayer","OriginalBalance","FinanceStatement")])
        statement=s["WC3Poc_FinanceStatement"]
        statement(1)
        self.assertEqual(lines,[(1,"Personal cash: 180 gold."),
             (1,"Original bank balance (negative means debt): -100. Use the original bank for its funds."),
             (1,"First | civic savings: 21 gold, withdraw at that harbor."),
             (1,"Third | civic savings: 34 gold, withdraw at that harbor."),
             (1,"Commonwealth public treasury: 14 gold. Not personal savings.")])
        lines.clear()
        statement(6)
        self.assertIn((6,"No verified original bank account for this player slot."),lines)
        self.assertNotIn("debt","\n".join(m for _,m in lines))
        self.assertEqual(s["udg_ChunKuang"],{0:500,1:-100})
        self.assertEqual(s["WC3PocCivicSavings"][33],21)
        self.assertEqual(s["WC3PocCommonwealthTreasury"],{1:14})
