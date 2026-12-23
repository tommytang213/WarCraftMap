import unittest
import struct
from pathlib import Path
from native_service_icons import assets_for, icon_catalog, dispatch_catalog, verify_catalog, PRIVATE, STD
from native_talk_fixture import SERVICE_LABELS,add_service_tokens
from original_vessels import _unit_rows

class NativeServiceIconTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dispatches=dispatch_catalog()
        cls.icons=icon_catalog(SERVICE_LABELS,cls.dispatches)
        cls.assets=assets_for(cls.dispatches)
    def test_every_stock_token_has_icon_and_all_new_art_is_distinct(self):
        self.assertEqual(set(self.icons),set(SERVICE_LABELS))
        self.assertEqual(len(self.icons),151)
        self.assertEqual(len(self.assets),46)
        self.assertEqual(len(set(self.assets.values())),46)
    def test_card_choices_and_identical_commodity_semantics(self):
        groups=[
            [f"ZQB{n}" for n in range(1,7)]+["ZQOF"],
            [f"ZQN{n}" for n in range(1,7)],
            [f"ZQS{n}" for n in range(1,10)]+["ZQSA","ZQSC"],
            [f"ZQM{n}" for n in range(1,10)]+[f"ZQC{n}" for n in range(1,5)],
            [f"ZQL{n}" for n in range(1,6)]+["ZQTK"],
            [f"ZQV{n}" for n in range(1,7)],
            [f"ZVU{n}" for n in range(1,5)],
            [f"ZVU{n}" for n in range(5,10)]+["ZVUA"],
            [f"ZRR{n}" for n in range(1,5)],
        ]
        for group in groups:self.assertEqual(len({self.icons[x.encode()] for x in group}),len(group),group)
        for mode in "GTWX":self.assertEqual(len({self.icons[f"ZQ{mode}{n}".encode()] for n in range(1,7)}),6)
        for n in range(1,7):self.assertEqual(len({self.icons[f"ZQ{mode}{n}".encode()] for mode in "GTWX"}),1)
    def test_exact_object_metadata_and_missing_witness_refused(self):
        original=struct.pack("<III",2,0,1)+b"pheaIxyz"+struct.pack("<I",0)
        result=add_service_tokens(original,self.icons)
        decoded={raw:f[b"iico"].decode() for raw,old,f in _unit_rows(result,{b"iico"}) if raw in SERVICE_LABELS}
        self.assertEqual(decoded,self.icons)
        with self.assertRaises(ValueError):verify_catalog(self.icons,b"",self.assets)
        with self.assertRaises(ValueError):add_service_tokens(original,{})
