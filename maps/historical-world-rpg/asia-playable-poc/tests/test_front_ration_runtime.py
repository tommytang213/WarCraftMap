from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/company.j"


class FrontRationTests(unittest.TestCase):
    def test_supply_uses_real_surplus_and_never_overdraws_or_refreshes_a_war(self):
        doctrine, notes = [], []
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
        g["WC3PocBranchStudyDone"][6]=True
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
        reserve[1]=3  # A separate donation replenishes the army.
        g["WC3PocCouncilRounds"]=51
        self.assertFalse(issue(0,0,2,4))  # Cooldown applies across companies.
        g["WC3PocCouncilRounds"]=52
        self.assertTrue(issue(0,0,2,4))
        self.assertEqual((reserve[1],rations[2]),(2,7))
        g["WC3PocCouncilRounds"]=54
        self.assertFalse(issue(0,0,2,4))  # Well-stocked unit cannot hoard.
        g["WC3PocFrontStage"][1]=4
        self.assertFalse(issue(0,0,1,4))  # Routed/ended army cannot distribute.
