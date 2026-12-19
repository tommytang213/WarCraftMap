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
