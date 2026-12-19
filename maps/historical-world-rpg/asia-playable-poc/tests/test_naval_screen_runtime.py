from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "naval.j"


class NavalScreenTests(unittest.TestCase):
    def test_active_defender_can_disperse_exact_flotilla_once(self):
        fields = ("Allegiance PoliticalOwner CoastalWar FactionCampaignGoal "
                  "CampaignChallenger PoliticalPressure PortRespect")
        s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        for field, values in {
            "Allegiance": {0: 1, 1: 1},
            "PoliticalOwner": {3: 1}, "CoastalWar": {1: 2, 2: 1},
            "FactionCampaignGoal": {2: 3}, "CampaignChallenger": {2: 1},
            "PoliticalPressure": {3: 6},
        }.items():
            s[f"WC3Poc{field}"].update(values)
        fleets = {2: 1}
        s.update(IMaxBJ=max, WC3Poc_FlotillaBonus=lambda f, p: fleets.get(f, 0),
                 WC3Poc_FlotillaClear=lambda f: fleets.pop(f),
                 WC3Poc_FindPortMatching=lambda p, u, n: n if u == "local" else 0)
        run_functions(s, [(SRC, "WC3Poc_ScreenValid"), (SRC, "WC3Poc_ScreenResolve")])
        screen = s["WC3Poc_ScreenResolve"]
        self.assertFalse(screen(1, 1, 2, 3, "local"))
        self.assertFalse(screen(0, 0, 2, 3, "remote"))
        s["WC3PocCoastalWar"][2] = 0
        self.assertFalse(screen(0, 0, 2, 3, "local"))
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 6)
        s["WC3PocCoastalWar"][2] = 1
        self.assertTrue(screen(0, 0, 2, 3, "local"))
        self.assertFalse(screen(0, 0, 2, 3, "local"))
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 4)
        self.assertEqual(s["WC3PocPortRespect"][3], 2)
