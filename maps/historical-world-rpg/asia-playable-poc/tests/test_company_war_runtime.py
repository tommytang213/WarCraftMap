from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "company.j"


class CompanyWarRuntimeTests(unittest.TestCase):
    def test_only_local_commissioned_companies_can_spend_rations_on_war_orders(self):
        fields = (
            "Allegiance CoastalWar CompanyUnit CompanyRations FactionCampaignGoal "
            "PoliticalOwner PoliticalSortieRound PoliticalReliefRound PoliticalPressure"
        )
        s = {f"WC3Poc{field}": defaultdict(int) for field in fields.split()}
        for field, values in {
            "Allegiance": {0: 1, 1: 2, 2: 0}, "CoastalWar": {1: 2, 2: 1},
            "CompanyUnit": {1: "attacker", 2: "sameSide", 9: "defender", 17: "neutral"},
            "CompanyRations": {1: 7, 2: 7, 9: 7, 17: 7},
            "FactionCampaignGoal": {1: 3}, "PoliticalOwner": {3: 2, 4: 2},
            "PoliticalPressure": {3: 7},
        }.items():
            s[f"WC3Poc{field}"].update(values)
        location = {"attacker": 4, "sameSide": 3, "defender": 3, "neutral": 3}
        owner = {"attacker": 0, "sameSide": 0, "defender": 1, "neutral": 2}
        s.update(GetPlayerId=lambda p: p, WC3Poc_CrewAlive=lambda u, p: owner.get(u) == p,
                 WC3Poc_FindPort=lambda p, u: location[u], WC3PocCouncilRounds=4,
                 IMinBJ=min, IMaxBJ=max, WC3Poc_Say=lambda *_: None)
        run_functions(s, [(SRC, "WC3Poc_CompanyWarOrder")])
        order = s["WC3Poc_CompanyWarOrder"]
        pressure, rations = s["WC3PocPoliticalPressure"], s["WC3PocCompanyRations"]
        order(2, 17, False)
        order(0, 1, True)
        self.assertEqual(pressure[3], 7)
        self.assertEqual([rations[17], rations[1]], [7, 7])
        location["attacker"] = 3
        order(0, 1, True)
        self.assertEqual(pressure[3], 8)
        self.assertEqual(s["WC3PocPoliticalOwner"][3], 2)
        self.assertEqual(rations[1], 5)
        order(1, 9, False)
        self.assertEqual(pressure[3], 5)
        order(0, 2, True)
        order(1, 9, False)
        self.assertEqual(pressure[3], 5)
        self.assertEqual([rations[2], rations[9]], [7, 5])
        s["WC3PocCouncilRounds"] += 1
        order(0, 2, True)
        self.assertEqual(pressure[3], 7)
        self.assertEqual(rations[2], 5)

    def test_convoy_requires_exact_carrier_and_unreserved_rice(self):
        fields = (
            "Allegiance FactionSeat DispatchActive DispatchGood DispatchLots Carrier "
            "PoliticalOwner CoastalWar FactionCampaignGoal FactionSupplyReserve Cargo CargoUsed PortName"
        )
        s = {f"WC3Poc{field}": defaultdict(int) for field in fields.split()}
        for field, values in {
            "Allegiance": {0: 1}, "FactionSeat": {1: 1},
            "DispatchActive": {0: 4}, "DispatchGood": {4: 1}, "DispatchLots": {4: 1},
            "Carrier": {0: "packet"}, "PoliticalOwner": {1: 1, 3: 2},
            "CoastalWar": {1: 2}, "FactionCampaignGoal": {1: 3},
            "Cargo": {1: 2}, "CargoUsed": {0: 2}, "PortName": {1: "Seat"},
        }.items():
            s[f"WC3Poc{field}"].update(values)
        spent, local = [], {"packet": 0, "bystander": 1}
        s.update(WC3Poc_FindPortMatching=lambda p, u, n: local[u],
                 WC3Poc_LotUseRange=lambda *args: spent.append(args), WC3Poc_Say=lambda *_: None,
                 WC3Poc_WarObjective=lambda _: 3)
        run_functions(s, [(SRC, "WC3Poc_CompanyConvoy")])
        deliver = s["WC3Poc_CompanyConvoy"]
        deliver(0, 0)
        self.assertFalse(spent)
        local["packet"] = 1
        deliver(0, 0)
        deliver(0, 0)
        self.assertEqual(spent, [(0, 0, 1, 1, 1, 0, 0)])
        self.assertEqual(s["WC3PocCargo"][1], 1)
        self.assertEqual(s["WC3PocFactionSupplyReserve"][1], 1)
        self.assertEqual(s["WC3PocCarrier"][0], "packet")
