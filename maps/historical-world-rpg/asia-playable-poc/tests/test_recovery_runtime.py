from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/recovery.j"


class RecoveryProtectionTests(unittest.TestCase):
    def setUp(self):
        self.owners = {"hero": 0, "structure": 0, "ship": 0, "enemy": 1}
        self.damage, self.target = 45.0, "hero"
        self.s = dict(
            WC3PocRecoveryHumanSlots=1, WC3PocRecoveryProtection=defaultdict(bool),
            GetPlayerId=int, GetOwningPlayer=self.owners.get, MAP_CONTROL_USER=1,
            GetPlayerController=lambda p: int(p == 0), PLAYER_SLOT_STATE_PLAYING=1,
            GetPlayerSlotState=lambda p: 1, WC3Poc_Say=lambda *_: None, GetEventDamage=lambda: self.damage,
            BlzGetEventDamageTarget=lambda: self.target, BlzSetEventDamage=lambda v: setattr(self, "damage", v),
        )
        run_functions(self.s, [(SRC, "WC3Poc_" + n) for n in ("RecoverySet", "RecoveryProtects",
                       "RecoveryProtectDamage", "RecoveryProtectionReset")])

    def test_on_off_and_native_load_reset_are_explicit_idempotent(self):
        mode, protects = self.s["WC3Poc_RecoverySet"], self.s["WC3Poc_RecoveryProtects"]
        self.assertFalse(protects("hero"))
        mode(0, "-god on")
        mode(0, "-god on")
        self.assertTrue(protects("ship"))
        self.assertTrue(protects("structure"))
        self.assertFalse(protects("enemy"))
        self.s["WC3Poc_RecoveryProtectionReset"]()
        self.assertFalse(protects("hero"))
        mode(0, "-god off")
        self.assertFalse(protects("ship"))
        mode(0, "-god")
        self.assertTrue(protects("hero"))
        mode(0, "-god")
        self.assertFalse(protects("hero"))

    def test_damage_checks_current_ownership_and_never_enables_shared_match(self):
        mode = self.s["WC3Poc_RecoverySet"]
        damage_event = self.s["WC3Poc_RecoveryProtectDamage"]
        mode(0, "-god on")
        damage_event()
        self.assertEqual(self.damage, 0.0)
        self.owners["new summon"] = 0
        self.target = "new summon"
        self.damage = 45.0
        damage_event()
        self.assertEqual(self.damage, 0.0)
        self.owners["new summon"] = 1
        self.damage = 45.0
        damage_event()
        self.assertEqual(self.damage, 45.0)
        self.s["WC3PocRecoveryHumanSlots"] = 2
        self.s["WC3Poc_RecoveryProtectionReset"]()
        mode(0, "-god on")
        self.assertFalse(self.s["WC3Poc_RecoveryProtects"]("hero"))


class ShipRecoveryTests(unittest.TestCase):
    def test_recovery_requires_recent_safe_berth_and_same_unassigned_ship(self):
        keys = ("Ship LastBerthShip LastBerthPort LastBerthAt PortBerthX PortBerthY UnstuckAgain "
                "StoryTraveler ExploreScout Carrier DispatchCarrier CaptiveEscort PatrolPort PatrolShip EscortAssignment ImportEscortHull")
        s = {f"WC3Poc{k}": defaultdict(int) for k in keys.split()}
        s["WC3PocShip"][1] = "ship"
        s["WC3PocPortBerthX"][1] = 1000.0
        where = {"x": 1040.0, "y": 0.0, "blocked_destination": False}
        s.update(WC3PocRecoveryClock=10, WC3PocPortCount=1, PATHING_TYPE_FLOATABILITY=0,
                 WC3PocRecentCombat={}, GetUnitTypeId=lambda _: 1, GetOwningPlayer=lambda _: 0,
                 GetWidgetLife=lambda _: 100, IsUnitHidden=lambda _: False,
                 IsUnitLoaded=lambda _: False, WC3Poc_UsesBerth=lambda _: True,
                 GetUnitX=lambda _: where["x"], GetUnitY=lambda _: where["y"],
                 IsTerrainPathable=lambda x,y,p: 1050 < x < 1110,
                 GetUnitCurrentOrder=lambda _: 0, GetHandleId=lambda _: 100,
                 LoadInteger=lambda h, k, s: h.get(k, 0), LoadBoolean=lambda *_:False, WC3PocOriginalHullCustody={},
                 SetUnitPosition=lambda u,x,y: where.update(x=1300.0 if where["blocked_destination"] else x, y=y),
                 SetUnitX=lambda u,x: where.update(x=x), SetUnitY=lambda u,y: where.update(y=y))
        run_functions(s, [(SRC.with_name("ship_assignment.j"), "WC3Poc_ShipAssigned")] +
                      [(SRC, "WC3Poc_" + n) for n in
                       ("RecoveryShipLive", "RecoveryRememberBerth", "RecoveryShip")])
        remember, unstuck = s["WC3Poc_RecoveryRememberBerth"], s["WC3Poc_RecoveryShip"]
        remember(0, 1)
        self.assertEqual(s["WC3PocLastBerthPort"][1], 1)
        where["x"] = 1080.0
        s["WC3PocCarrier"][0] = "ship"
        self.assertFalse(unstuck(0, 0, 1))
        s["WC3PocCarrier"][0] = None
        s["WC3PocEscortAssignment"][0] = 3
        s["WC3PocImportEscortHull"][3] = "ship"
        self.assertFalse(unstuck(0, 0, 1))
        self.assertEqual(where["x"],1080.0)
        self.assertEqual(s["WC3PocUnstuckAgain"][0],0)
        s["WC3PocImportEscortHull"][3] = "other ship"  # Do not block unrelated hulls.
        s["WC3PocShip"][1] = "replacement"
        self.assertFalse(unstuck(0, 0, 1))
        s["WC3PocShip"][1] = "ship"
        s["WC3PocRecoveryClock"] = 56
        self.assertFalse(unstuck(0, 0, 1))
        s["WC3PocRecoveryClock"] = 20
        where["blocked_destination"] = True
        self.assertFalse(unstuck(0, 0, 1))
        self.assertEqual(where["x"], 1080.0)
        where["blocked_destination"] = False
        self.assertTrue(unstuck(0, 0, 1))
        self.assertEqual(where["x"], 1000.0)
        self.assertEqual(s["WC3PocUnstuckAgain"][0], 140)


class CompanionRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.pawn = "companion"
        self.xy = (1080.0, 40.0)
        self.placement = (1002.0, 40.0)
        self.owner, self.life = 0, 70.0
        self.dead = self.hidden = self.loaded = self.flying = False
        self.order = 0
        self.calls = []
        self.s = {f"WC3Poc{k}": defaultdict(int) for k in
                  ("CrewUnit CrewLandX CrewLandY UnstuckAgain StoryTraveler ExploreScout "
                   "Carrier CrewPersonal").split()}
        self.s["WC3PocCrewUnit"][1] = self.pawn
        self.s["WC3PocCrewLandX"][1] = 1000.0
        self.s["WC3PocCrewLandY"][1] = 40.0
        self.s.update(
            WC3PocRecoveryClock=20, WC3PocRecentCombat={},
            UNIT_TYPE_DEAD=1, UNIT_TYPE_FLYING=2, PATHING_TYPE_WALKABILITY=3,
            GetOwningPlayer=lambda _: self.owner, GetWidgetLife=lambda _: self.life,
            IsUnitType=lambda u, t: self.dead if t == 1 else self.flying,
            IsUnitHidden=lambda _: self.hidden, IsUnitLoaded=lambda _: self.loaded,
            GetUnitCurrentOrder=lambda _: self.order, GetHandleId=lambda _: 42,
            LoadInteger=lambda h, k, s: h.get(k, 0), WC3Poc_Say=lambda *_: None,
            GetUnitX=lambda _: self.xy[0], GetUnitY=lambda _: self.xy[1],
            IsTerrainPathable=lambda x, y, t: 1050.0 < x < 1100.0,
            SetUnitPosition=self.place,
            SetUnitX=lambda u, x: setattr(self, "xy", (x, self.xy[1])),
            SetUnitY=lambda u, y: setattr(self, "xy", (self.xy[0], y)),
        )
        run_functions(self.s, [(SRC.with_name("crew.j"), "WC3Poc_CrewAlive"),
                               (SRC, "WC3Poc_RecoveryUnstuck")])

    def place(self, unit, x, y):
        self.calls.append((unit, x, y))
        self.xy = self.placement

    def unstuck(self):
        self.s["WC3Poc_RecoveryUnstuck"](0, 0, 1)

    def test_rejects_objective_combat_and_invalid_units_before_attempting_placement(self):
        for attr, bad in (("owner", 1), ("life", 0.0), ("dead", True), ("hidden", True),
                          ("loaded", True), ("flying", True), ("order", 1)):
            with self.subTest(attr=attr):
                old = getattr(self, attr)
                setattr(self, attr, bad)
                self.unstuck()
                self.assertEqual(self.calls, [])
                setattr(self, attr, old)
        for key, slot, value in (("StoryTraveler", 0, self.pawn), ("ExploreScout", 0, self.pawn),
                                 ("Carrier", 0, self.pawn), ("CrewPersonal", 1, 1),
                                 ("RecentCombat", 42, 21), ("UnstuckAgain", 0, 21)):
            with self.subTest(key=key):
                state = self.s["WC3Poc" + key]
                state[slot] = value
                self.unstuck()
                self.assertEqual(self.calls, [])
                del state[slot]
        self.assertEqual(self.xy, (1080.0, 40.0))

    def test_no_move_offsite_or_on_walkable_tile_then_restore_failed_native_placement(self):
        for where in ((1080.0, 200.0), (1049.0, 40.0)):
            self.xy = where
            self.unstuck()
            self.assertEqual(self.xy, where)
            self.assertEqual(self.calls, [])
        self.xy = (1080.0, 40.0)
        self.placement = (1060.0, 30.0)
        self.unstuck()
        self.assertEqual(self.xy, (1080.0, 40.0))
        self.assertEqual(self.s["WC3PocUnstuckAgain"][0], 0)
        self.placement = (1002.0, 40.0)
        self.unstuck()
        self.assertEqual(self.xy, (1002.0, 40.0))
        self.assertEqual(self.life, 70.0)
        self.assertEqual(self.s["WC3PocUnstuckAgain"][0], 140)
        self.xy = (1080.0, 40.0)
        self.unstuck()
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self.xy, (1080.0, 40.0))
