from pathlib import Path
import struct
import tempfile
import unittest

from original_vessels import compile_berths, floating_types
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
