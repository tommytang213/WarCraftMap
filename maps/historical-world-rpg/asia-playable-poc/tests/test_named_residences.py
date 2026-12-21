from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions
from original_residences import RESIDENCES, bind_named_residence_lookup, capture_named_residences

SRC = Path(__file__).resolve().parents[1] / "src"


class NamedResidencesTests(unittest.TestCase):
    def base(self):
        tags, buildings = [], defaultdict(list)
        for _, region, label, owner, x, y in RESIDENCES:
            bounds = tuple(int(value) for value in (float(x)-400, float(y)-400, float(x)+400, float(y)+400))
            tags += [b"set gg_rct_%s=Rect(%d.,%d.,%d.,%d.)\n" % (region, *bounds),
                     b'call CreateTextTagLocBJ("%s",GetRectCenter(gg_rct_%s),0,30.,100,100,100,0)\n' % (label.encode(),region)]
            buildings[owner].append(b"set u=CreateUnit(p,'h00T',%s,%s,270.)\n" % (x,y))
        for owner, lines in buildings.items():
            tags += [b"function CreateBuildingsForPlayer%d takes nothing returns nothing\n" % owner,
                     *lines, b"endfunction\n"]
        return b"".join(tags)

    def test_bind_only_original_named_residence_and_reject_ambiguous_city(self):
        original = self.base()
        compiled = capture_named_residences(original)
        self.assertEqual(compiled.count(b"CreateUnit("), 3)
        for port, _, _, _, x, y in RESIDENCES:
            self.assertIn(b"set u=CreateUnit(p,'h00T',%s,%s,270.)\nset WC3PocNamedResidence[%d]=u\n" % (x,y,port), compiled)
        altered = original.replace(b"set u=CreateUnit(p,'h00T',3520.,", b"set u=CreateUnit(p,'h00T',3519.,")
        with self.assertRaisesRegex(ValueError, "residence changed"):
            capture_named_residences(altered)
        ambiguous = original.replace(b"set u=CreateUnit(p,'h00T',3520.", b"set u=CreateUnit(p,'h00T',3550.,-17024.,270.)\nset u=CreateUnit(p,'h00T',3520.")
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            capture_named_residences(ambiguous)

    def test_bound_residence_uses_live_owner_and_ignores_unmapped_port(self):
        source = bind_named_residence_lookup((SRC / "sovereignty.j").read_bytes())
        from tempfile import TemporaryDirectory
        owner = {"hue": 10, "hao": 10, "pasalun": 9}
        live = defaultdict(lambda: 100.0)
        env = dict(gg_unit_h00T_0359="Guangzhou", gg_unit_h00T_0043="Tainan", gg_unit_h00T_0616="Manila",
                   WC3PocNamedResidence={7:"hue",9:"hao",10:"pasalun"}, GetOwningPlayer=owner.get,
                   GetUnitTypeId=lambda _:"h00T", GetWidgetLife=live.__getitem__, GetPlayerId=int,
                   IsPlayerEnemy=lambda a,b: {a,b} == {0,10},
                   WC3PocOriginalDeclaredWar=defaultdict(bool, {10:True}))
        with TemporaryDirectory() as d:
            p = Path(d)/"verified.j"
            p.write_bytes(source)
            run_functions(env, [(p, "WC3Poc_OriginalResidence"), (p, "WC3Poc_OriginalSovereign"),
                                (SRC / "trade_access.j", "WC3Poc_OriginalTradeRestricted")])
        read = env["WC3Poc_OriginalSovereign"]
        self.assertEqual([read(p) for p in (7,9,10,6)], [10,10,9,None])
        restricted = env["WC3Poc_OriginalTradeRestricted"]
        self.assertEqual([restricted(0,p) for p in (7,9,10,6)], [True,True,False,False])
        owner["hue"] = 2
        live["hao"] = 0.0
        self.assertEqual([read(p) for p in (7,9,10,6)], [2,None,9,None])
        self.assertEqual([restricted(0,p) for p in (7,9,10,6)], [False,False,False,False])
