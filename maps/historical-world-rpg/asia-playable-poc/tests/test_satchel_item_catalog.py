import json
from pathlib import Path
import struct
import unittest

from satchel_item_catalog import compile_fixture, FIELDS, IDS

ROOT=Path(__file__).resolve().parents[1]


class SatchelNativeObjects(unittest.TestCase):
    def setUp(self):
        self.doc=json.loads((ROOT/"scenario/satchel-items.json").read_text())
        self.icons={row["icon"]:b"BLP1"+bytes(12) for row in self.doc["fixtureItems"]}

    def test_decoded_object_rows_have_no_effect_speed_or_economy_mods(self):
        w3t=compile_fixture(self.doc,assets=self.icons,occupied_ids=set())
        self.assertEqual(struct.unpack_from("<III",w3t),(2,0,3))
        offset=12
        for expect in IDS:
            parent,raw,n=struct.unpack_from("<4s4sI",w3t,offset)
            self.assertEqual((parent,raw),(b"phea",expect))
            offset+=12
            decoded={}
            for _ in range(n):
                field,kind=struct.unpack_from("<4sI",w3t,offset); offset+=8
                if kind==0:
                    decoded[field],=struct.unpack_from("<I",w3t,offset); offset+=4
                else:
                    self.assertEqual(kind,3)
                    end=w3t.index(0,offset)
                    decoded[field]=w3t[offset:end].decode(); offset=end+1
                self.assertEqual(w3t[offset:offset+4],raw)
                offset+=4
            self.assertEqual({k:decoded.pop(k) for k in FIELDS},FIELDS)
            self.assertEqual(set(decoded),{b"unam",b"utip",b"utub",b"iico"})
        self.assertEqual(offset,len(w3t))
        self.doc["fixtureItems"].reverse()
        self.assertEqual(compile_fixture(self.doc,assets=self.icons,occupied_ids=set()),w3t)

    def test_fixture_build_needs_deliberate_filename_and_art(self):
        from build import build
        for name, art in (("player.w3x", Path("/missing-art.json")),
                          ("test.satchel-fixture.w3x", None)):
            with self.assertRaisesRegex(ValueError,"explicit fixture"):
                build(Path("/missing-base.w3x"),Path(name),authored_assets=art,satchel_fixture=True)

    def test_guard_rejects_old_object_replacement_injected_fields_and_missing_icon(self):
        with self.assertRaises(ValueError):
            compile_fixture(self.doc,assets=self.icons,occupied_ids={b"ZI02"})
        with self.assertRaises(ValueError):
            compile_fixture(self.doc,assets=self.icons,occupied_ids=set(),existing_w3t=b"old")
        with self.assertRaises(ValueError):
            compile_fixture(self.doc,assets={},occupied_ids=set())
        self.doc["fixtureItems"][0]["iabi"] = "AItg"
        with self.assertRaises(ValueError):
            compile_fixture(self.doc,assets=self.icons,occupied_ids=set())
