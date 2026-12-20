import unittest

from satchel_event_audit import action_plan, guard_fixture


ORIGINAL = b"""function LegacyCondition takes nothing returns boolean
return true
endfunction
function LegacyPickup takes nothing returns nothing
call ApplyTrade()
endfunction
function LegacyDrop takes nothing returns nothing
call ResetItemEffect()
endfunction
function InitLegacy takes nothing returns nothing
call TriggerRegisterAnyUnitEventBJ(oldPick,EVENT_PLAYER_UNIT_PICKUP_ITEM)
call TriggerAddAction(oldPick,function LegacyPickup)
call TriggerRegisterAnyUnitEventBJ(oldDrop,EVENT_PLAYER_UNIT_DROP_ITEM)
call TriggerAddAction(oldDrop,function LegacyDrop)
endfunction
"""


class ExactInheritedItemScreen(unittest.TestCase):
    def test_new_types_only_are_guarded_at_pickup_and_drop(self):
        plan, witness = action_plan(ORIGINAL)
        self.assertEqual(len(plan),2)
        out = guard_fixture(ORIGINAL,[b"ZI01",b"ZI02"],expected=witness)
        condition = b"if GetItemTypeId(GetManipulatedItem())=='ZI01' or GetItemTypeId(GetManipulatedItem())=='ZI02' then\nreturn\nendif\n"
        self.assertEqual(out.count(condition),2)
        self.assertEqual(out.replace(condition,b""),ORIGINAL)
        self.assertIn(b"return true",out)

    def test_pawn_and_sell_use_the_sold_item_witness(self):
        fixture=ORIGINAL.replace(b"PICKUP_ITEM",b"SELL_ITEM").replace(b"DROP_ITEM",b"PAWN_ITEM")
        _, witness=action_plan(fixture)
        result=guard_fixture(fixture,[b"ZI01"],expected=witness)
        self.assertEqual(result.count(b"GetItemTypeId(GetSoldItem())=='ZI01'"),2)
        self.assertNotIn(b"GetManipulatedItem",result)

    def test_fails_closed_on_changed_handler_alternate_registration_and_id_collision(self):
        _, witness = action_plan(ORIGINAL)
        for case in (ORIGINAL.replace(b"ApplyTrade()",b"AwardTreasure()"),
                     ORIGINAL.replace(b"TriggerRegisterAnyUnitEventBJ(oldPick,",b"TriggerRegisterPlayerUnitEvent(oldPick,P,"),
                     ORIGINAL.replace(b"call ResetItemEffect()",b"local integer foo = 1\ncall ResetItemEffect()")):
            with self.assertRaises(ValueError):
                guard_fixture(case,[b"ZI01"],expected=witness)
        for ids in ([b"I001"], [b"ZI01",b"ZI01"], []):
            with self.assertRaises(ValueError):
                guard_fixture(ORIGINAL,ids,expected=witness)
        with self.assertRaises(ValueError):
            guard_fixture(ORIGINAL+b"// 'ZI01'\n",[b"ZI01"],expected=witness)
