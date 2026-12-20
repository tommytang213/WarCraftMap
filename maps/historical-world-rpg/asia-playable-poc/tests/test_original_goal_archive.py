"""Validate the exact-packaging goal witness with synthetic JASS fixtures."""
import unittest

from verify_private_candidate import verify_original_goal_bindings


def fixture():
    names = ("SHENGLITIAOJIAN1", "SHENGLITOAOJIAN2", "SHENGLITOAOJIAN3")
    handlers = ("DragonDeed", "PalaceDeed", "TreasuryDeed")

    def func(name, *lines):
        return f"function {name} takes nothing returns nothing\n" + "\n".join(lines) + "\nendfunction\n"

    out = func("main", "call InitCustomTriggers()", "call RunInitializationTriggers()", "call WC3Poc_Init()")
    out += func("WC3Poc_Init", "call WC3Poc_DeedsInit()")
    finale = "gg_trg_SHENGLITIAOJIAN9"
    for index, name in enumerate(names):
        handle = "gg_trg_" + name
        out += func("Trig_" + name + "Actions",
                    f"call EnableTrigger({finale})" if index in (0, 2) else "")
        out += func("InitTrig_" + name,
                    f"call TriggerRegisterAnyUnitEventBJ({handle}, EVENT_PLAYER_UNIT_DEATH)",
                    f"call TriggerAddCondition({handle}, Condition(function OriginalCondition))",
                    f"call TriggerAddAction({handle}, function Trig_{name}Actions)")
    out += func("InitTrig_SHENGLITIAOJIAN9", f"call DisableTrigger({finale})")
    calls = []
    for name, handler in zip(names, handlers):
        calls += [f"call TriggerClearActions(gg_trg_{name})",
                  f"call TriggerAddAction(gg_trg_{name}, function WC3Poc_{handler})"]
    out += func("WC3Poc_DeedsInit", *calls, f"call DisableTrigger({finale})")
    return out.encode("ascii")


class OriginalGoalArchiveTests(unittest.TestCase):
    def test_only_one_rebind_of_each_original_goal(self):
        self.assertEqual(verify_original_goal_bindings(fixture()), 3)

    def test_wrong_startup_order_and_duplicate_or_wrong_rebind_reject(self):
        for old, replacement in (
            (b"RunInitializationTriggers()\ncall WC3Poc_Init()", b"WC3Poc_Init()\ncall RunInitializationTriggers()"),
            (b"call TriggerClearActions(gg_trg_SHENGLITIAOJIAN1)", b""),
            (b"function WC3Poc_DragonDeed)", b"function WC3Poc_PalaceDeed)"),
            (b"call WC3Poc_DeedsInit()", b"call WC3Poc_DeedsInit()\ncall WC3Poc_DeedsInit()"),
        ):
            with self.subTest(old=old), self.assertRaises(ValueError):
                verify_original_goal_bindings(fixture().replace(old, replacement))

    def test_original_actions_and_finale_cannot_gain_an_external_caller(self):
        for line in (b"call Trig_SHENGLITOAOJIAN2Actions()",
                     b"call EnableTrigger(gg_trg_SHENGLITIAOJIAN9)"):
            with self.subTest(line=line), self.assertRaises(ValueError):
                verify_original_goal_bindings(fixture() +
                                              b"function Unrelated takes nothing returns nothing\n"
                                              + line + b"\nendfunction\n")
