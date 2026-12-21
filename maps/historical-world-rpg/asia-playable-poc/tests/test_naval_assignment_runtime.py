from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/naval.j"


class NavalAssignmentTests(unittest.TestCase):
    def setUp(self):
        fields = ("Ship ShipSelected ShipClass EscortAssignment PatrolPort PatrolCleared PatrolRaider PatrolAuthority "
                  "PatrolIssuer PatrolJurisdiction PatrolLetter PatrolShip PatrolSeconds PatrolRaid PatrolCampaign PatrolPublicWatch Steward PoliticalPressure PiracyRiskUntil "
                  "Allegiance PoliticalOwner LetterSerial CoastalWar FactionCampaignGoal CampaignChallenger "
                  "PortRoadsteadX PortRoadsteadY FactionSeaService MarketOffer")
        self.s = {f"WC3Poc{x}": defaultdict(int) for x in fields.split()}
        self.spawned, self.removed, self.notices = [], [], []
        self.order_accepted = True
        g = self.s
        g["WC3PocShip"].update({1: "convoy escort", 2: "other escort"})
        g["WC3PocShipClass"].update({1: 2, 2: 2})
        g["WC3PocShipSelected"][0] = 1
        g["WC3PocCoastalWar"][0] = 2
        g["WC3PocFactionCampaignGoal"][2] = 9
        g["WC3PocMarketOffer"][9 * 16 + 4] = 5
        g.update(GetPlayerId=int, Player=int, PLAYER_NEUTRAL_AGGRESSIVE=15,
                 PATHING_TYPE_FLOATABILITY=1, WC3PocFactionGuardDamagePerService=1.0, WC3PocCouncilRounds=10,
                 WC3Poc_PoliticalTradeOpen=lambda *_: True,
                 I2R=float, R2I=int, GetWidgetLife=lambda _: 450,
                 WC3Poc_FindPort=lambda *_: 9, WC3Poc_FindPortMatching=lambda p,u,port: port,
                 WC3Poc_PatrolAuthorityNow=lambda *_: 1, WC3Poc_ScreenValid=lambda *_: True,
                 WC3Poc_RaidEligible=lambda *_: True, IsPlayerEnemy=lambda *_: True,
                 IsTerrainPathable=lambda *_: False, WC3Poc_EffectiveService=float,
                 CreateUnit=self.spawn, RemoveUnit=self.removed.append,
                 WC3Poc_Say=lambda _, msg: self.notices.append(msg),
                 BlzSetUnitName=lambda *_: None, BlzSetUnitMaxHP=lambda *_: None,
                 SetWidgetLife=lambda *_: None, BlzSetUnitBaseDamage=lambda *_: None,
                 IssueTargetOrder=lambda *_: self.order_accepted)
        g["GetOwningPlayer"] = lambda _:0
        g["WC3Poc_OriginalScreenReady"] = lambda *_:False
        run_functions(g, [(SRC, "WC3Poc_" + n) for n in
                          ("Shipyard", "PublicWatchReady", "ShipPatrol", "ShipRaid", "ShipScreen")])

    def spawn(self, *_):
        self.spawned.append("target")
        return "target"

    def test_active_convoy_blocks_all_local_sorties_even_with_alternate_hull(self):
        g = self.s
        g["WC3PocEscortAssignment"][0] = 2
        for method in ("ShipPatrol", "ShipRaid", "ShipScreen"):
            for key in (1, 2):
                g["WC3PocShipSelected"][0] = key
                g["WC3Poc_" + method](0)
                self.assertIn("Naval orders", self.notices[-1])
                self.assertNotIn("-convoy leave", self.notices[-1])
                self.assertEqual(g["WC3PocEscortAssignment"][0], 2)
                self.assertEqual(g["WC3PocPatrolPort"][0], 0)
        self.assertEqual(self.spawned, [])
        g["WC3PocEscortAssignment"][0] = 0
        g["WC3Poc_ShipPatrol"](0)
        self.assertEqual(self.spawned, ["target"])
        self.assertEqual(g["WC3PocPatrolShip"][0], 2)
        self.assertEqual(g["WC3PocPatrolPort"][0], 9)

    def test_failed_raider_order_releases_the_created_target_without_sortie(self):
        self.order_accepted = False
        self.s["WC3Poc_ShipPatrol"](0)
        self.assertEqual(self.removed, ["target"])
        self.assertEqual(self.s["WC3PocPatrolPort"][0], 0)
        self.assertEqual(self.s["WC3PocPatrolRaider"][0], 0)
        self.order_accepted = True
        self.s["WC3Poc_ShipPatrol"](0)
        self.assertEqual(self.s["WC3PocPatrolRaider"][0], "target")


    def test_spent_bounty_reopens_only_as_high_risk_steward_watch(self):
        g = self.s
        g["WC3PocPatrolCleared"][9] = True
        g["WC3PocSteward"][9] = 1
        watch = g["WC3Poc_ShipPatrol"]
        for risk, pressure, steward in ((15, 0, 1), (16, 5, 1), (16, 0, 2)):
            g["WC3PocPiracyRiskUntil"][9] = risk
            g["WC3PocPoliticalPressure"][9] = pressure
            g["WC3PocSteward"][9] = steward
            watch(0)
        self.assertEqual(self.spawned, [])
        g["WC3PocSteward"][9] = 1
        watch(0)
        self.assertEqual(self.spawned, ["target"])
        self.assertTrue(g["WC3PocPatrolPublicWatch"][0])
        self.assertTrue(g["WC3PocPatrolCleared"][9])
        self.assertIn("No gold", self.notices[-1])
