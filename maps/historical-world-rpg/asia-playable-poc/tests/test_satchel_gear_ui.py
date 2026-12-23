from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions
from satchel_gear_ui_codegen import wire
from satchel_ui_codegen import inject
import test_satchel_custody as custody

ROOT = Path(__file__).resolve().parents[1] / "src"


class SelectedHeroGearControls(unittest.TestCase):
    def test_actual_input_requires_exact_shown_piece_port_and_hero(self):
        app=custody.PhysicalSatchelCustody()
        app.setUp()
        g=app.env
        app.items["handle-a",0]="ZE01"
        app.items["handle-b",0]="ZE01"
        actual=[1]
        g.update(GetItemTypeId=lambda it:app.items.get((it,0),0),
                 WC3Poc_FindPort=lambda p,u:actual[0], WC3Poc_PoliticalTradeOpen=lambda p,n:True,
                 WC3PocGearUiBag=defaultdict(lambda:-1), WC3PocGearUiSlot=defaultdict(lambda:-1),
                 WC3PocGearUiPort=defaultdict(int), WC3PocGearUiItem=defaultdict(lambda:None),
                 WC3PocGearUiWorn=defaultdict(lambda:None), WC3PocGearUiShown=defaultdict(lambda:None),
                 WC3PocSatchelUiQuick=defaultdict(lambda:None), WC3PocSatchelUiShown=defaultdict(lambda:None),
                 WC3PocInvViewVisible={0:True}, WC3PocInvViewHeroToken={0:"hero"})
        run_functions(g, [(ROOT/"satchel_equipment.j","WC3Poc_Satchel"+n)
                          for n in ("GearSlot","GearItem","ChangeGear")])
        run_functions(g, [(ROOT/"satchel_gear_ui.j","WC3Poc_GearUi"+n)
                          for n in ("Clear","Input")])
        click=g["WC3Poc_GearUiInput"]
        self.assertTrue(app.stow(0,"hero",0,0,"handle-a"))
        self.assertTrue(app.stow(0,"hero",1,1,"handle-b"))
        g["WC3PocSatchelUiShown"].update({0:"handle-a",1:"handle-b"})
        self.assertTrue(click(0,0,"hero",0,-1))
        self.assertFalse(click(0,0,"other",-1,0))
        actual[0]=2
        self.assertTrue(click(0,0,"hero",-1,0))
        self.assertIsNone(g["WC3Poc_SatchelGearItem"](0,"hero",0))
        actual[0]=1
        self.assertTrue(click(0,0,"hero",0,-1))
        self.assertTrue(click(0,0,"hero",-1,0))
        self.assertEqual(g["WC3Poc_SatchelGearItem"](0,"hero",0),"handle-a")
        g["WC3PocGearUiShown"][0]="handle-a"
        g["WC3PocSatchelUiShown"][0]=None
        self.assertTrue(click(0,0,"hero",1,-1))  # Prepare a same-type replacement.
        self.assertTrue(click(0,0,"hero",-1,0))
        self.assertEqual(g["WC3Poc_SatchelGearItem"](0,"hero",0),"handle-b")
        self.assertEqual(app.get(0,"hero",1),"handle-a")
        self.assertTrue(click(0,0,"hero",-1,0))  # Stale rendered handle cannot arm a different item.
        self.assertIsNone(g["WC3PocGearUiWorn"][0])
        g["WC3PocGearUiShown"][0]="handle-b"
        self.assertTrue(click(0,0,"hero",-1,0))
        self.assertTrue(click(0,0,"hero",0,-1))
        self.assertIsNone(g["WC3Poc_SatchelGearItem"](0,"hero",0))
        self.assertEqual(app.get(0,"hero",0),"handle-b")
        self.assertEqual(app.charges,{"handle-a":2,"handle-b":7})

    def test_comparison_uses_live_exact_incoming_and_worn_handles(self):
        g = {
            "WC3PocGearUiSlot": {0: 1}, "WC3PocGearUiBag": {0: 8},
            "WC3PocGearUiItem": {0: "replacement"}, "WC3PocGearUiWorn": {0: "old"},
            "WC3PocGearUiPort": {0: 1},
            "GetItemTypeId": lambda it: {"old":"ZE02", "replacement":"ZE08"}.get(it, 0),
            "WC3Poc_SatchelGearItem": lambda p, h, slot: "old" if (p,h,slot)==(0,"hero",1) else None,
            "WC3Poc_SatchelItem": lambda p, h, bag: "replacement" if (p,h,bag)==(0,"hero",8) else None,
            "WC3Poc_SatchelGearSlot": lambda it: 1,
        }
        run_functions(g, [(getattr(self,"packed_script",ROOT/"satchel_gear_ui.j"),"WC3Poc_GearUi"+n)
                          for n in ("Effect","Comparison")])
        compare=g["WC3Poc_GearUiComparison"]
        self.assertEqual(compare(0,0,"hero"),"待裝：普通遠攻 +2（非建築）｜現裝：普通近攻 +2（非建築）" if hasattr(self,"packed_script") else "Incoming gear: Normal ranged +2 against nonbuildings / Current gear: Normal melee +2 against nonbuildings")
        self.assertEqual(compare(1,0,"hero"),"")
        self.assertEqual(compare(0,0,"other"),"")
        g["WC3PocGearUiItem"][0]="other"
        self.assertEqual(compare(0,0,"hero"),"")
        g["WC3PocGearUiItem"][0]=None
        self.assertEqual(compare(0,0,"hero"),"現裝：普通近攻 +2（非建築）" if hasattr(self,"packed_script") else "Current gear effect: Normal melee +2 against nonbuildings")
        g["WC3PocGearUiPort"][0]=0
        self.assertEqual(compare(0,0,"hero"),"")
        g["WC3PocGearUiPort"][0]=1
        g["WC3PocGearUiWorn"][0]="different-handle"
        self.assertEqual(compare(0,0,"hero"),"")

    def test_comparison_covers_every_typed_gear_effect(self):
        g = {"GetItemTypeId": lambda it: it}
        run_functions(g, [(ROOT/"satchel_gear_ui.j","WC3Poc_GearUiEffect")])
        effect=g["WC3Poc_GearUiEffect"]
        from satchel_item_catalog import GEAR_IDS
        self.assertEqual(effect(None),"Empty gear slot comparison")
        self.assertEqual(effect("unknown"),"")
        self.assertTrue(all(effect(raw.decode()) for raw in GEAR_IDS))
        self.assertIn("40%",effect("ZE07"))
        self.assertIn("40%",effect("ZE0B"))
        self.assertIn("capped at 6",effect("ZE05"))
        self.assertIn("health +2",effect("ZE06"))
        self.assertIn("mana +3",effect("ZE0C"))

    def test_gear_sheet_is_in_existing_inventory_and_never_enables_fixture_issue(self):
        sheet, bag = wire(inject((ROOT/"inventory_view.j").read_bytes()),
                          (ROOT/"satchel_ui.j").read_bytes())
        self.assertIn(b"WC3Poc_GearUiInit(click)",sheet)
        self.assertIn(b"elseif WC3Poc_SatchelUiClick(p, i, f, hero) then",sheet)
        self.assertIn(b"source == WC3PocSatchelUiIssue and not WC3PocGearUiReady",bag)
