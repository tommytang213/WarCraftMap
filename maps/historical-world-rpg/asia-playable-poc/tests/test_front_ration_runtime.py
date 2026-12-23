from collections import defaultdict
import json
from pathlib import Path
import re
import unittest

from institution_catalog import compile_institutions
from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/company.j"


class FrontRationTests(unittest.TestCase):
    def test_supply_uses_real_surplus_and_never_overdraws_or_refreshes_a_war(self):
        doctrine, notes, payments = [], [], []
        balances = [169, 27]

        def tuition(player, gold, lumber):
            if player != 0 or gold > balances[0] or lumber > balances[1]:
                return False
            balances[0] -= gold
            balances[1] -= lumber
            payments.append((player, gold, lumber))
            return True

        in_range = [True]
        g = {
            "WC3PocAllegiance": {0: 1},
            "WC3PocCompanyUnit": {1: "guard", 2: "riders"},
            "WC3PocCoastalWar": {1: 2, 2: 1},
            "WC3PocBranchStudyDone": defaultdict(bool),
            "WC3PocFactionCampaignGoal": {1: 4},
            "WC3PocPoliticalOwner": {4: 2},
            "WC3PocFrontStage": {1: 2},
            "WC3PocFactionSupplyReserve": {1: 2},
            "WC3PocFrontRationAfter": defaultdict(int),
            "WC3PocCompanyRations": {1: 1, 2: 4},
            "WC3PocCouncilRounds": 50,
            "Player": int,
            "IsUnitIllusion": lambda _: False,
            "WC3Poc_OperatingCompany": lambda k, u, f, p: in_range[0] and u == ("guard" if k == 1 else "riders"),
            "WC3Poc_DoctrineLandApply": lambda *a: doctrine.append(a),
            "WC3Poc_Say": lambda *a: notes.append(a),
        }
        run_functions(g, [(SRC,"WC3Poc_FrontRation"+name) for name in ("Eligible","Issue")])
        issue = g["WC3Poc_FrontRationIssue"]
        reserve = g["WC3PocFactionSupplyReserve"]
        rations = g["WC3PocCompanyRations"]
        self.assertFalse(issue(0,0,1,4))  # No field-school entitlement.
        catalog = SRC.parent.parent / "scenario"
        config = json.loads((catalog / "branch-research.json").read_text())
        companies = {r["id"]: r for r in json.loads((catalog / "company-roster.json").read_text())["companies"]}
        licensed = json.loads((catalog / "dispatches.json").read_text())["licensed"]
        institutions = SRC.with_name("institutions.j")
        compiled = compile_institutions(config, institutions.read_bytes(), companies, licensed).decode()
        for name, key, value in re.findall(r"set (WC3PocBranchStudy\w+)\[(\d+)\] = (.*)", compiled):
            g.setdefault(name, defaultdict(int))[int(key)] = json.loads(value)
        g.update(
            WC3PocBranchStudyCount=len(config["institutions"]),
            WC3PocResearchStage={0: 2}, WC3PocPortRespect={1: 7},
            udg_Date=[1638], GetPlayerId=int, I2S=str, IMaxBJ=max,
            WC3Poc_PoliticalTradeOpen=lambda _, port: port == 1,
            WC3Poc_SchoolFundCredit=lambda *_: 0, WC3Poc_StoryCost=tuition,
        )
        g["WC3Poc_SchoolVisitReady"] = lambda *_: True  # Economy model; physical visit checked separately.
        run_functions(g, [(institutions, "WC3Poc_" + name) for name in
                          ("BranchStudyPrice", "BranchStudyBlock", "BranchStudyLocalPrice", "StudyBranch")])
        study = g["WC3Poc_StudyBranch"]
        study(0, 1, 6)  # Can't skip Garrison Muster Rolls.
        study(0, 1, 1)
        study(0, 2, 6)  # Can't fund Guangzhou's school from another port.
        self.assertEqual(payments, [(0, 70, 9)])
        self.assertFalse(issue(0, 0, 1, 4))
        study(0, 1, 6)
        study(0, 1, 6)
        self.assertEqual(payments, [(0, 70, 9), (0, 99, 18)])
        self.assertEqual(balances, [0, 0])
        self.assertFalse(g["WC3PocBranchStudyDone"][38])
        self.assertFalse(issue(1,0,1,4))  # Wrong player.
        self.assertFalse(issue(0,0,1,3))  # Stale objective.
        in_range[0]=False
        self.assertFalse(issue(0,0,1,4))
        self.assertEqual((reserve[1],rations[1],doctrine),(2,1,[]))
        in_range[0]=True
        self.assertTrue(issue(0,0,1,4))
        self.assertEqual((reserve[1],rations[1],doctrine),(1,4,[(0,1)]))
        g["WC3PocCouncilRounds"]=52
        self.assertFalse(issue(0,0,2,4))  # Army's last reserve remains.
        # Rice from the existing warehouse, not free scripted rations.
        g.update(
            WC3PocFactionSeat={1: 1}, WC3PocPoliticalOwner={1: 1, 4: 2},
            WC3PocPortCount=11, WC3PocMerchantScore=defaultdict(int),
            WC3PocWarehouseCount={1: 2}, WC3PocWarehouseGood={8: 1, 9: 1},
            WC3PocWarehouseBasis={8: 19, 9: 22}, WC3PocWarehouseOrigin={8: 1, 9: 5},
            WC3Poc_WarObjective=lambda _: 4,
            WC3Poc_FindPortMatching=lambda p, u, port: port if in_range[0] else 0, WC3PocWorldLive=False, WC3Poc_CompanySupplyLocal=lambda *_:True,
        )
        run_functions(g, [(SRC, "WC3Poc_" + name) for name in ("CompanySupplySeat", "CompanyConvoyStore")] +
                      [(SRC.with_name("warehouse.j"), "WC3Poc_Warehouse" + name)
                       for name in ("Row", "Access", "KindCount", "Spend", "Remove")])
        donate = g["WC3Poc_CompanyConvoyStore"]
        in_range[0] = False
        donate(0, 0)
        self.assertEqual((reserve[1], g["WC3PocWarehouseCount"][1]), (1, 2))
        in_range[0] = True
        for _ in range(3):
            donate(0, 0)
        self.assertEqual((reserve[1], g["WC3PocWarehouseCount"][1]), (3, 0))
        g["WC3PocCouncilRounds"]=51
        self.assertFalse(issue(0,0,2,4))  # Cooldown applies across companies.
        g["WC3PocCouncilRounds"]=52
        self.assertTrue(issue(0,0,2,4))
        self.assertEqual((reserve[1],rations[2]),(2,7))
        g["WC3PocCouncilRounds"]=54
        self.assertFalse(issue(0,0,2,4))  # Well-stocked unit cannot hoard.
        g["WC3PocFrontStage"][1]=4
        self.assertFalse(issue(0,0,1,4))  # Routed/ended army cannot distribute.
