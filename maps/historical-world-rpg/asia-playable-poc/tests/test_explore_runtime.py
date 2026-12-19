from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "explore.j"


class ExploreRuntimeTests(unittest.TestCase):
    def test_bound_scout_checks_waypoint_before_single_payout(self):
        fields = (
            "ExploreFound ExploreCharted ExploreActive ExploreWaypointSeen ExploreScout "
            "ExploreOrigin ExploreWaypoint ExploreDestination ExploreTitle ExploreClue "
            "ExploreWaypointText ExploreGold ExploreLumber PortName PortVisitor"
        )
        s = {f"WC3Poc{name}": defaultdict(int) for name in fields.split()}
        payment = []
        scout_locations = {"Scout": 3, "Bystander": 4}
        owners = {"Scout": 0, "Bystander": 0}

        def match(p, u, port):
            if u is None:
                u = next((q for q, at in scout_locations.items()
                          if at == port and owners[q] == p), None)
                s["WC3PocPortVisitor"][p] = u
            return port if scout_locations.get(u) == port and owners[u] == p else 0

        s.update(WC3Poc_FindPortMatching=match, WC3Poc_Say=lambda *_: None,
                 WC3Poc_StoryCost=lambda p, g, l: payment.append((p, g, l)) or True,
                 GetOwningPlayer=owners.get, GetWidgetLife=lambda _: 100,
                 IsUnitType=lambda *_: False, UNIT_TYPE_DEAD=0, I2S=str)
        s["WC3PocPortName"].update({2: "Quanzhou", 3: "Wenzhou", 4: "Hangzhou"})
        for k, v in {"Origin": 3, "Waypoint": 4, "Destination": 2,
                     "Title": "Two Halves", "Clue": "First stop Hangzhou",
                     "WaypointText": "Next stop Quanzhou", "Gold": 55, "Lumber": 8}.items():
            s[f"WC3PocExplore{k}"][4] = v
        run_functions(s, [(SRC, "WC3Poc_Explore" + k)
                          for k in ("Record", "Start", "NextPort", "Search")])
        start, search = s["WC3Poc_ExploreStart"], s["WC3Poc_ExploreSearch"]
        start(0, 0, 4)
        self.assertEqual(s["WC3PocExploreScout"][0], "Scout")
        scout_locations["Scout"] = 2
        search(0, 0)
        self.assertFalse(s["WC3PocExploreWaypointSeen"][0])
        self.assertEqual(payment, [])
        scout_locations["Scout"] = 4
        search(0, 0)
        self.assertEqual(s["WC3Poc_ExploreNextPort"](0, 4), 2)
        self.assertTrue(s["WC3PocExploreCharted"][4])
        self.assertEqual(payment, [])
        scout_locations["Scout"] = 2
        owners["Scout"] = 1
        search(0, 0)
        self.assertEqual(payment, [])
        owners["Scout"] = 0
        search(0, 0)
        search(0, 0)
        start(0, 0, 4)
        self.assertEqual(payment, [(0, -55, -8)])
        self.assertTrue(s["WC3PocExploreFound"][4])
        self.assertTrue(s["WC3PocExploreCharted"][2])
        self.assertEqual(s["WC3PocExploreActive"][0], 0)
