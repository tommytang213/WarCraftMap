from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from jass_subset import run_functions
from original_hires import STOCK, compile_original_hires, wire_shop_gear

SRC = Path(__file__).resolve().parents[1] / "src"


class OriginalHires(unittest.TestCase):
    def test_only_the_stock_sale_gets_equipment_on_the_actual_owned_hero(self):
        base = b"\n".join(b"call AddUnitToStockBJ('%s',gg_unit_%s,1,1)" % row for row in STOCK)
        template = (SRC / "legacy_hire.j").read_bytes()
        with self.assertRaisesRegex(ValueError, "roster changed"):
            compile_original_hires(base.replace(b"H02M", b"H02N"), template)
        src = compile_original_hires(base, template)
        attached, opened = {}, []
        own = {"buyer":0,"ally":1,"hires":0,"other":0}
        defs = {b"H02M": "hires", b"H01V": "other"}
        code = {u:r.decode() for r,u in defs.items()}
        current = ["hires"]
        selected = ["hires"]
        receiving = ["buyer"]
        vendor = [STOCK[0][1].decode()]
        add = lambda u,a: attached.update({u:a}) is None
        env = dict(GetPlayerId=int, GetOwningPlayer=own.__getitem__, GetUnitTypeId=code.get, GetWidgetLife=lambda _:100.0,
                   IsUnitType=lambda *_:True, IsUnitIllusion=lambda _:False, UNIT_TYPE_HERO=1,
                   GetUnitAbilityLevel=lambda u, a:int(attached.get(u)==a), UnitAddAbility=add,
                   GetSoldUnit=lambda:current[0], GetSellingUnit=lambda:vendor[0], GetBuyingUnit=lambda:receiving[0],
                   GetSpellAbilityId=lambda:"ZQ01", GetTriggerPlayer=lambda:0, GetTriggerUnit=lambda:current[0],
                   WC3Poc_InvSelectedHero=lambda p:selected[0], WC3Poc_InvViewOpen=opened.append)
        env.update({"gg_unit_"+v.decode():v.decode() for _,v in STOCK})
        with TemporaryDirectory() as root:
            hires=Path(root)/"hires.j"
            hires.write_bytes(src)
            view=Path(root)/"view.j"
            view.write_bytes(wire_shop_gear((SRC/"inventory_view.j").read_bytes()))
            run_functions(env, [(hires,"WC3Poc_"+n) for n in ("OriginalHireAt","OriginalHireAttach","OriginalHireSale")]
                          + [(view,"WC3Poc_OriginalCaptainAction")])
        sale=env["WC3Poc_OriginalHireSale"]
        action=env["WC3Poc_OriginalCaptainAction"]
        receiving[0]="ally"
        sale()
        receiving[0]="buyer"
        current[0]="other"
        sale()
        action()
        self.assertFalse(attached or opened)
        current[0]="hires"
        sale()
        sale()
        self.assertEqual(attached,{"hires":"ZQ01"})
        selected[0]="other"
        action()
        self.assertFalse(opened)
        selected[0]="hires"
        action()
        self.assertEqual(opened,[0])


class OriginalHirePositions(unittest.TestCase):
    @staticmethod
    def unit():
        import struct
        n = lambda *seq: struct.pack("<" + "I"*len(seq), *seq)
        return (n(2, 0, 1) + b"HmkgH02M" + n(2) +
                b"uabi" + n(3) + b"A111\x00H02M" +
                b"uhab" + n(3) + b"A222\x00H02M")

    def test_checks_native_and_learned_command_positions_and_unknown_profile(self):
        from original_hires import verify_original_hire_positions
        opts = {"roster": STOCK[:1]}
        p = b"[A111]\nButtonpos=2,1\n[A222]\nButtonpos=3,2\nUnButtonpos=,2\n"
        verify_original_hire_positions(self.unit(), p, **opts)
        for patched in (p.replace(b"2,1",b"3,1"), p.replace(b"UnButtonpos=,2",b"UnButtonpos=3,1")):
            with self.assertRaisesRegex(ValueError, "occupied"):
                verify_original_hire_positions(self.unit(), patched, **opts)
        with self.assertRaisesRegex(ValueError, "profile changed"):
            verify_original_hire_positions(self.unit(), p.replace(b"[A222]",b"[A333]"), **opts)
