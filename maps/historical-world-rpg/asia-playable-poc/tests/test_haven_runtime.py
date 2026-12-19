from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/haven.j"


class HavenTests(unittest.TestCase):
    def setUp(self):
        self.s = {f"WC3Poc{k}": defaultdict(int, v) for k, v in {
            "HavenPort": {}, "HavenRepairAfter": {}, "Allegiance": {}, "PirateInfamy": {0: 6},
            "ShipSelected": {0: 2}, "Ship": {2: "escort", 3: "packet"},
            "ShipClass": {2: 2, 3: 1}, "MarketOffer": {54: 2}, "PatrolPort": {},
            "MarketDemand": {52: 2, 116: 1}, "PiracyRiskUntil": {3: 1, 7: 10},
            "PortName": {3: "Wenzhou", 7: "Hue"}, "PatrolShip": {}, "EscortAssignment": {}, "ImportEscortHull": {}, "ShipRigged": {},
        }.items()}
        self.open, self.hp, self.funds, self.escort_port = True, 100.0, 100, 3
        self.costs = []
        self.rig_updates = []
        self.messages = []
        self.closed_ports = set()
        self.s.update(
            WC3PocCouncilRounds=5, WC3Poc_PoliticalTradeOpen=lambda p, port: self.open and port not in self.closed_ports,
            WC3Poc_Say=lambda p, msg: self.messages.append(msg), WC3Poc_StoryCost=self.pay,
            WC3Poc_Bid=lambda *_: 14, IMaxBJ=max, I2S=str,
            GetUnitTypeId=lambda u: 1, GetOwningPlayer=lambda u: 0,
            IsUnitLoaded=lambda u: False, IsUnitHidden=lambda u: False,
            WC3Poc_VeteranUpdate=self.rig_updates.append,
            GetWidgetLife=lambda u: self.hp, BlzGetUnitMaxHP=lambda u: 500,
            WC3Poc_FindPortMatching=lambda p, u, port: self.escort_port,
            SetWidgetLife=lambda u, hp: setattr(self, "hp", hp), I2R=float, RMinBJ=min,
        )
        run_functions(self.s, [(SRC, f"WC3Poc_Haven{name}") for name in
                              ("Site", "MemberAt", "Join", "Leave", "Repair")] +
                      [(SRC.with_name("naval.j"), f"WC3Poc_{name}") for name in ("HavenRig", "InstallRig")] +
                      [(SRC.with_name("market.j"), "WC3Poc_FencePrice"), (SRC.with_name("prize.j"), "WC3Poc_HavenReport")])

    def pay(self, player, gold, lumber):
        if self.funds < gold:
            return False
        self.costs.append(gold)
        self.funds -= gold
        return True

    def test_standing_and_access_cannot_be_bypassed(self):
        join = self.s["WC3Poc_HavenJoin"]
        member = self.s["WC3Poc_HavenMemberAt"]
        join(0, 0, 4)
        self.s["WC3PocPirateInfamy"][0] = 5
        join(0, 0, 3)
        self.assertEqual(self.costs, [])
        self.s["WC3PocPirateInfamy"][0] = 6
        join(0, 0, 3)
        join(0, 0, 3)
        join(0, 0, 7)
        self.assertEqual(self.costs, [50])
        self.assertTrue(member(0, 0, 3))
        self.open = False
        self.assertFalse(member(0, 0, 3))
        self.open = True
        self.s["WC3PocAllegiance"][0] = 1
        self.assertFalse(member(0, 0, 3))

    def test_exact_escort_partial_paid_repairs_and_no_cooldown_reset(self):
        self.s["WC3Poc_HavenJoin"](0, 0, 3)
        repair = self.s["WC3Poc_HavenRepair"]
        self.s["WC3PocShipSelected"][0] = 3
        repair(0, 0, 3)
        self.s["WC3PocShipSelected"][0] = 2
        self.escort_port = 4
        repair(0, 0, 3)
        self.escort_port = 3
        self.s["WC3PocPatrolPort"][0] = 3
        repair(0, 0, 3)
        self.assertEqual(self.costs, [50])
        self.s["WC3PocPatrolPort"][0] = 0
        repair(0, 0, 3)
        self.assertEqual(self.hp, 300.0)
        self.assertEqual(self.s["WC3PocMarketOffer"][54], 1)
        self.assertEqual(self.costs, [50, 19])
        self.s["WC3Poc_HavenLeave"](0, 0)
        self.s["WC3PocHavenPort"][0] = 3
        repair(0, 0, 3)
        self.assertEqual(self.hp, 300.0)
        self.s["WC3PocCouncilRounds"] = 8
        repair(0, 0, 3)
        self.assertEqual(self.hp, 500.0)
        self.assertEqual(self.costs, [50, 19, 19])

    def test_haven_rig_is_exact_paid_and_nonstacking(self):
        s = self.s
        rig = s["WC3Poc_HavenRig"]
        s["WC3PocHavenPort"][0] = 3
        self.escort_port = 7
        rig(0, 0)
        self.escort_port = 3
        s["WC3PocShipSelected"][0] = 3
        rig(0, 0)
        s["WC3PocShipSelected"][0] = 2
        s["WC3PocEscortAssignment"][0] = 1
        s["WC3PocImportEscortHull"][1] = "escort"
        rig(0, 0)
        s["WC3PocEscortAssignment"][0] = 0
        s["WC3PocPatrolPort"][0] = 3
        s["WC3PocPatrolShip"][0] = 2
        rig(0, 0)
        s["WC3PocPatrolPort"][0] = 0
        self.open = False
        rig(0, 0)
        self.open = True
        s["WC3PocMarketOffer"][54] = 1
        rig(0, 0)
        s["WC3PocMarketOffer"][54] = 2
        self.funds = 84
        rig(0, 0)
        self.assertEqual((self.costs, self.rig_updates, s["WC3PocMarketOffer"][54]), ([], [], 2))
        self.funds = 500
        rig(0, 0)
        s["WC3PocMarketOffer"][54] = 2
        rig(0, 0)
        self.assertEqual((self.costs, self.rig_updates, s["WC3PocMarketOffer"][54]), ([85], [2], 2))
        self.assertTrue(s["WC3PocShipRigged"][2])
        self.assertFalse(s["WC3PocShipRigged"][3])

    def test_member_report_matches_fence_quote_without_reserving_or_charging(self):
        s = self.s
        report = s["WC3Poc_HavenReport"]
        report(0, 0, 3)
        self.assertEqual(self.messages, ["Ask for a haven report at your own active berth."])
        s["WC3PocHavenPort"][0] = 3
        self.messages.clear()
        report(0, 0, 3)
        self.assertIn("Wenzhou | fence demand: 2 | indicative gold per lot: 8 | hardwood: 2 | shipping risk rounds: 0", self.messages)
        self.assertIn("Hue | fence demand: 1 | indicative gold per lot: 7 | hardwood: 0 | shipping risk rounds: 5", self.messages)
        self.closed_ports.add(7)
        self.messages.clear()
        report(0, 0, 3)
        self.assertIn("Hue | inaccessible. No market figures available.", self.messages)
        self.assertFalse(any(msg.startswith("Hue | fence") for msg in self.messages))
        self.assertEqual(self.costs, [])
        self.assertEqual(s["WC3PocMarketDemand"][52], 2)
        self.assertEqual(s["WC3PocMarketOffer"][54], 2)
