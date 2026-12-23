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
                  "FrontStage FrontStrength FrontResistance PoliticalSortieRound FrontPostX FrontPostY FrontMarchStep FrontMarchObserved FrontStalled FrontMarchDistance MarchCount MarchX MarchY FactionLandService FrontReserveWaves FrontSupportKey FrontSupportRound FrontSupportUnit".split()}
        self.s["WC3PocFrontAssault"] = {1: self.a}
        self.s["WC3PocFrontGuard"] = {1: self.d}
        self.s.update(IMaxBJ=max, IMinBJ=min, RMaxBJ=max, I2R=float,
                      WC3PocFactionAttackPerService=0.15, WC3PocFactionDefensePerService=0.25, WC3PocCouncilRounds=5,
                      WC3Poc_FrontAlive=lambda u: u == self.a,
                      WC3Poc_FrontAtPost=lambda a, p: a == self.a and p == 3 and self.arrived,
                      WC3Poc_ProvisionOriginalPost=lambda p,rival,n:n, WC3Poc_FrontGarrison=lambda p, rival: self.defenders,
                      WC3Poc_FrontRemove=self.removed.append,
                      GetUnitX=lambda _: 0.0, GetUnitY=lambda _: 0.0,
                      GetUnitCurrentOrder=lambda _: 0,
                      IssuePointOrder=lambda *_: True,
                      WC3Poc_FrontDeploy=self.deploy, WC3Poc_ReserveWave=lambda *_: False, WC3Poc_ApplyFrontSupport=lambda *_: 0.0, WC3Poc_ProvisionOriginalAssault=lambda *_:0.0)
        run_functions(self.s, [(SRC.parent / "service_curve.j", "WC3Poc_EffectiveService")])
        run_functions(self.s, [(SRC, n) for n in ("WC3Poc_MarchKey", "WC3Poc_MarchAdvance", "WC3Poc_FrontMarchSustain", "WC3Poc_FrontRound", "WC3Poc_FrontClear")])

    def deploy(self, faction, rival, port):
        self.assertEqual((faction, rival, port), (1, 2, 3))
        self.s["WC3PocFrontStage"][1] = 1
        self.s["WC3PocFrontMarchObserved"][1] = -1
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

    def test_a_late_defender_breaks_consecutive_occupation_rounds(self):
        self.arrived = True
        for _ in range(3):
            self.assertFalse(self.step())
        self.assertEqual(self.s["WC3PocFrontStage"][1], 3)
        self.defenders = 1
        self.assertFalse(self.step())
        self.assertEqual(self.s["WC3PocFrontStage"][1], 2)
        self.defenders = 0
        self.assertFalse(self.step())
        self.assertTrue(self.step())

    def test_clear_resistance_under_defense_does_not_count_as_unopposed(self):
        self.arrived = True
        self.assertFalse(self.step())
        self.defenders = 1
        self.s["WC3PocFrontResistance"][1] = 1.0
        self.assertFalse(self.step())
        self.assertEqual(self.s["WC3PocFrontResistance"][1], 0)
        self.assertEqual(self.s["WC3PocFrontStage"][1], 2)
        self.assertEqual(self.removed, [self.d])
        self.defenders = 0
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

    def test_overland_column_can_deploy_without_flotilla_but_must_march(self):
        self.s["WC3PocMarchCount"][3] = 3
        self.s["WC3PocMarchX"].update({49: 200.0, 50: 400.0})
        self.arrived = True  # Proximity to the post cannot substitute for the itinerary.
        self.assertFalse(self.step(landed=0))
        self.assertEqual(self.s["WC3PocFrontStage"][1], 1)
        self.s["WC3PocFrontMarchStep"][1] = 1
        self.assertFalse(self.step(landed=0))
        self.assertEqual(self.s["WC3PocFrontResistance"][1], 3)
        march = self.s["WC3Poc_MarchAdvance"]
        self.s["GetUnitX"] = lambda _: 200.0
        march(1, 3)
        self.assertEqual(self.s["WC3PocFrontMarchStep"][1], 2)
        self.assertFalse(self.step(landed=0))
        self.s["GetUnitX"] = lambda _: 400.0
        march(1, 3)
        self.assertEqual(self.s["WC3PocFrontMarchStep"][1], 3)
        self.assertFalse(self.step(landed=0))
        self.assertEqual(self.s["WC3PocFrontResistance"][1], 1)

    def test_blocked_column_withdraws_and_removes_both_units_without_capture(self):
        g = self.s
        g["WC3PocFrontPostX"][3] = 320.0
        self.assertFalse(self.step())
        self.assertFalse(self.step())
        self.assertFalse(self.step())
        g["GetUnitX"] = lambda _: 120.0
        self.assertFalse(self.step())
        self.assertEqual(g["WC3PocFrontStalled"][1], 0)
        for _ in range(3):
            self.assertFalse(self.step())
        self.assertEqual(g["WC3PocFrontStage"][1], 4)
        self.assertEqual(self.removed, [self.a, self.d])

    def test_en_route_supply_attrition_and_destroyed_column_cleanup(self):
        g = self.s
        self.step()
        g["WC3PocFrontStrength"][1] = 1
        self.assertFalse(self.step(supplied=False))
        self.assertEqual(g["WC3PocFrontStage"][1], 4)
        self.setUp()
        self.step()
        self.s["WC3Poc_FrontAlive"] = lambda _: False
        self.assertFalse(self.step())
        self.assertEqual(self.s["WC3PocFrontStage"][1], 4)
        self.assertEqual(self.removed, [self.a, self.d])

    def test_inland_service_requires_actual_extra_damage_by_the_exact_company(self):
        g = self.s
        self.arrived = True
        self.defenders = 0
        messages = []
        scout, replacement = "scout", "replacement"
        positions = {scout: 0.0, replacement: 0.0}
        g.update(Player=int, GetUnitTypeId=lambda u: 1, IsUnitHidden=lambda u:False,
                 IsUnitLoaded=lambda u:False, GetWidgetLife=lambda u:100.0,
                 GetOwningPlayer=lambda u:0, GetUnitX=positions.get,
                 WC3Poc_Say=lambda *pair: messages.append(pair),
                 WC3PocCompanyUnit={1:scout}, WC3PocAllegiance={0:1},
                 WC3PocCompanyRations={1:2}, WC3PocCompanyRole={1:2},
                 WC3PocCompanyVariant={1:8}, WC3PocCompanyOfferSupport={8:5},
                 WC3PocCompanyFieldWork=defaultdict(bool))
        g["WC3PocFrontSupportKey"][1] = 1
        g["WC3PocFrontSupportUnit"][1] = scout
        g["WC3PocFrontSupportRound"][1] = 5
        run_functions(g, [(SRC.parent / "garrison.j", "WC3Poc_" + n) for n in
                          ("OperatingCompany", "FrontSupportBonus", "ApplyFrontSupport")])
        def front(resistance, supply=True):
            g["WC3PocFrontStage"][1] = 2
            g["WC3PocFrontResistance"][1] = resistance
            g["WC3PocFrontStrength"][1] = 8
            self.step(supplied=supply)
            return g["WC3PocFrontResistance"][1]

        self.assertEqual(front(5.0,False), 5.0)
        self.assertFalse(g["WC3PocCompanyFieldWork"][1])
        self.assertEqual(front(2.0),0.0)  # The assault needs no support at this point.
        self.assertFalse(g["WC3PocCompanyFieldWork"][1])
        positions[scout] = 241.0
        self.assertEqual(front(5.0),3.0)
        positions[scout] = 240.0
        g["WC3PocCompanyUnit"][1] = replacement
        self.assertEqual(front(5.0),3.0)
        g["WC3PocCompanyUnit"][1] = scout
        g["WC3PocCompanyRations"][1] = 0
        self.assertEqual(front(5.0),3.0)
        g["WC3PocCompanyRations"][1] = 2
        self.assertEqual(messages, [])
        self.assertEqual(front(5.0),1.75)
        self.assertTrue(g["WC3PocCompanyFieldWork"][1])
        self.assertEqual(g["WC3PocCompanyRations"][1],2)  # Paid at order, not at resolution.
        self.assertEqual(front(5.0),1.75)
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0][0], 0)
