from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src/front.j"


class FrontRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.a, self.d = "landing unit", "post guard"
        self.arrived, self.defenders, self.removed = False, 0, []
        self.s = {f"WC3Poc{k}": defaultdict(int) for k in
                  "FrontStage FrontStrength FrontResistance PoliticalSortieRound FrontPostX FrontPostY".split()}
        self.s["WC3PocFrontAssault"] = {1: self.a}
        self.s["WC3PocFrontGuard"] = {1: self.d}
        self.s.update(IMaxBJ=max, IMinBJ=min, WC3PocCouncilRounds=5,
                      WC3Poc_FrontAlive=lambda u: u == self.a,
                      WC3Poc_FrontAtPost=lambda a, p: a == self.a and p == 3 and self.arrived,
                      WC3Poc_FrontGarrison=lambda p, rival: self.defenders,
                      WC3Poc_FrontRemove=self.removed.append,
                      IssuePointOrder=lambda *_: True,
                      WC3Poc_FrontDeploy=self.deploy)
        run_functions(self.s, [(SRC, "WC3Poc_FrontRound"), (SRC, "WC3Poc_FrontClear")])

    def deploy(self, faction, rival, port):
        self.assertEqual((faction, rival, port), (1, 2, 3))
        self.s["WC3PocFrontStage"][1] = 1
        self.s["WC3PocFrontStrength"][1] = 8
        self.s["WC3PocFrontResistance"][1] = 3
        return True

    def step(self, supplied=True, landed=1):
        return self.s["WC3Poc_FrontRound"](1, 2, 3, supplied, landed)

    def test_supply_landing_and_physical_presence_required(self):
        for supplied, landed in ((False, 1), (True, 0)):
            self.assertFalse(self.step(supplied, landed))
            self.assertEqual(self.s["WC3PocFrontStage"][1], 0)
        self.assertFalse(self.step())
        for _ in range(3):
            self.assertFalse(self.step())
            self.assertEqual(self.s["WC3PocFrontResistance"][1], 3)
        self.arrived = True
        self.assertFalse(self.step())
        self.assertFalse(self.step())
        self.assertEqual(self.s["WC3PocFrontStage"][1], 3)
        self.assertEqual(self.removed, [self.d])
        self.assertTrue(self.step(landed=0))  # Already landed; still consumes rice.

    def test_a_supply_gap_interrupts_occupation(self):
        self.arrived = True
        for _ in range(3):
            self.assertFalse(self.step())
        self.assertFalse(self.step(supplied=False))
        self.assertEqual(self.s["WC3PocFrontStage"][1], 2)
        self.assertFalse(self.step())
        self.assertTrue(self.step())

    def test_defenders_rout_force_without_a_free_respawn(self):
        self.defenders, self.arrived = 2, True
        for _ in range(4):
            self.assertFalse(self.step())
        self.assertEqual(self.s["WC3PocFrontStage"][1], 4)
        self.assertEqual(self.removed, [self.a, self.d])
        self.assertFalse(self.step())
        self.assertEqual(self.s["WC3PocFrontStage"][1], 4)
