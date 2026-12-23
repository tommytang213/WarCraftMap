from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class OriginalMarketViewTests(unittest.TestCase):
    def test_quotes_only_the_present_units_exact_native_goods_in_one_market(self):
        notes = []
        x = {"actor": 200, "stall": 1, "rival": 600, "fake": 1}
        exact = {2: "stall", 3: "rival"}
        goods = {"timber": ("02 timber", "I00H", 5, 0),
                 "relic": ("02 unrelated", "I999", 50, 0),
                 "artifact": ("02 artifact", "I00H", 99, 3)}
        def int_prefix(s):
            return int(s) if s.isdecimal() else 0
        env = dict(GetPlayerId=int, GetUnitTypeId=lambda _: "h03U", GetWidgetLife=lambda _: 100.0,
                   IsUnitHidden=lambda _: False, GetOwningPlayer=lambda _: 0, WC3Poc_PortVisitorValid=lambda _: True,
                   GetUnitUserData=lambda u: 3 if u == "rival" else 2,
                   udg_MaiMaiChang=defaultdict(lambda: None, exact),
                   GetUnitX=x.__getitem__, GetUnitY=lambda _: 0, RAbsBJ=abs,
                   WC3PocMerchantScore={0: 7}, I2S=str, WC3Poc_Say=lambda p,m:notes.append((p,m)),
                   UnitInventorySize=lambda _: 4, UnitItemInSlot=lambda _,s: ("timber","relic",None,"artifact")[s],
                   GetItemName=lambda i:goods[i][0], S2I=int_prefix, SubStringBJ=lambda s,a,b:s[a-1:b],
                   GetItemTypeId=lambda i:goods[i][1], udg_WuPingLeiXing={2:"I00H"},
                   GetItemType=lambda i:goods[i][3], GetItemCharges=lambda i:goods[i][2],
                   ITEM_TYPE_CHARGED=1, ITEM_TYPE_POWERUP=2, ITEM_TYPE_ARTIFACT=3, ITEM_TYPE_CAMPAIGN=4,
                   ITEM_TYPE_MISCELLANEOUS=5, R2I=int, udg_Price23_20={54:499.9})
        run_functions(env, [(SRC / "legacy_market_view.j", "WC3Poc_LegacyMarketReady"), (SRC / "legacy_market_view.j", "WC3Poc_InspectLegacyMarket")])
        inspect = env["WC3Poc_InspectLegacyMarket"]
        self.assertFalse(inspect(1, "actor", "stall"))
        self.assertFalse(inspect(0, "actor", "fake"))
        x["actor"] = 226
        self.assertFalse(inspect(0, "actor", "stall"))
        x["actor"] = 200
        x["rival"] = 450
        self.assertFalse(inspect(0, "actor", "stall"))
        self.assertEqual(notes, [])
        x["rival"] = 451
        self.assertTrue(inspect(0, "actor", "stall"))
        self.assertEqual(len(notes), 2)
        localized = "商譽：" in (SRC / "legacy_market_view.j").read_text()
        self.assertIn("商譽： 7" if localized else "Merchant standing: 7", notes[0][1])
        self.assertIn("02 timber：現時估算額外銀兩 24" if localized else "02 timber: estimated extra silver at this market 24", notes[1][1])
        self.assertEqual(env["WC3PocMerchantScore"], {0: 7})
        self.assertEqual(env["udg_Price23_20"], {54: 499.9})
