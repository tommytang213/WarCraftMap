from pathlib import Path
import struct
import tempfile
import unittest

from original_vessels import compile_berths, floating_types, verify_tradition_consumers
from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/ports.j"
N = struct.Struct("<I")


def fixture(rows):
    out = [N.pack(2), N.pack(0), N.pack(len(rows))]
    for parent, var, movement in rows:
        out += [parent,var,N.pack(int(movement is not None))]
        if movement is not None:
            out += [b"umvt",N.pack(3),movement,b"\0",var]
    return b"".join(out)


class OriginalVesselTests(unittest.TestCase):
    def test_exact_legacy_floating_objects_get_berths_only(self):
        data = fixture([(b"hdes",b"ship",None),(b"hfoo",b"boat",b"float"),
                        (b"hbot",b"locl",b"foot"),(b"hfoo",b"walk",b"amph")])
        naval = floating_types(data)
        self.assertTrue({b"hbot",b"hbsh",b"ship",b"boat"}.issubset(naval))
        self.assertTrue({b"locl",b"walk",b"hfoo"}.isdisjoint(naval))
        with tempfile.TemporaryDirectory() as work:
            src=Path(work)/"ports.j"
            src.write_bytes(compile_berths(SRC.read_bytes(),data))
            g={"GetUnitTypeId":lambda u:u}
            run_functions(g,[(src,"WC3Poc_UsesBerth")])
            self.assertTrue(g["WC3Poc_UsesBerth"]("ship"))
            self.assertFalse(g["WC3Poc_UsesBerth"]("walk"))

    def test_malformed_or_ambiguous_objects_stop_the_build(self):
        data = fixture([(b"hdes",b"ship",b"float")])
        for bad in (data[:-1],data+b"junk",data[:-2]+b"??",
                    fixture([(b"hdes",b"ship",None),(b"hfoo",b"ship",None)])):
            with self.assertRaises(ValueError):
                floating_types(bad)

    def test_selected_original_hull_can_carry_next_purchase_but_never_moves_current_cargo(self):
        selection={0:1}
        owner={"old":0,"land":0,"foreign":1}
        messages=[]
        coal={0:3}
        g=dict(GetPlayerId=int,GetUnitTypeId=lambda u:1,GetOwningPlayer=owner.get,
               GetUnitName=str,WC3PocCivicWoodActor={0:"old"},WC3PocCivicSelectionCount=selection,
               WC3PocCargoUsed={0:0},WC3PocDispatchActive={0:0},
               WC3PocPreferredCarrier={0:None},WC3PocCarrier={0:None},WC3PocCargo=coal,
               WC3Poc_UsesBerth=lambda ship:ship!="land",
               WC3Poc_FindPort=lambda p,ship:1,
               WC3Poc_PoliticalTradeOpen=lambda p,port:True,
               WC3Poc_Say=lambda p,m:messages.append(m))
        run_functions(g,[(SRC.with_name("market.j"),"WC3Poc_MarketSelectHull")])
        select=g["WC3Poc_MarketSelectHull"]
        for actor,count,mode in (("old",2,"ok"),("land",1,"ok"),("foreign",1,"ok"),("old",1,"closed"),("old",1,"loaded"),("old",1,"booked")):
            g["WC3PocCivicWoodActor"][0]=actor
            selection[0]=count
            g["WC3Poc_PoliticalTradeOpen"]=lambda p,port:mode!="closed"
            g["WC3PocCargoUsed"][0]=int(mode=="loaded")
            g["WC3PocDispatchActive"][0]=int(mode=="booked")
            select(0)
            self.assertIsNone(g["WC3PocPreferredCarrier"][0])
        g["WC3PocDispatchActive"][0]=0
        select(0)
        self.assertEqual(g["WC3PocPreferredCarrier"][0],"old")
        self.assertIsNone(g["WC3PocCarrier"][0])
        self.assertEqual(coal,{0:3})

    def test_legacy_upgrade_consumers_stay_separate_from_commissioned_stock_bodies(self):
        fields = (b"R00F", b"R00E", b"R00C", b"R00D")
        original = [N.pack(2),N.pack(0),N.pack(len(fields))]
        def item(parent, raw, upgrades):
            return b"".join((parent,raw,N.pack(1),b"upgr",N.pack(3),upgrades,b"\0",raw))
        for n, tech in enumerate(fields, 1):
            original.append(item(b"hfoo", f"X00{n}".encode(), tech))
        valid = b"".join(original)
        c, naval = (SRC.with_name(name).read_bytes() for name in ("company.j", "naval.j"))
        verify_tradition_consumers(valid, c, naval)
        leak = b"".join((N.pack(2),N.pack(1),item(b"hfoo",b"\0"*4,b"R00E"),*original[2:]))
        with self.assertRaisesRegex(ValueError, "also consumes"):
            verify_tradition_consumers(leak, c, naval)
        with self.assertRaisesRegex(ValueError, "stock unit types changed"):
            verify_tradition_consumers(valid, c.replace(b"'hfoo'", b"'new1'"), naval)
        with self.assertRaisesRegex(ValueError, "consumer witness changed"):
            verify_tradition_consumers(valid.replace(b"R00F",b"R00E"), c, naval)
