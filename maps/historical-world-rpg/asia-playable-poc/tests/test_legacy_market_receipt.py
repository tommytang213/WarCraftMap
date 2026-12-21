from collections import defaultdict
from pathlib import Path
import unittest

from build import record_legacy_market_sale
from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class OriginalMarketReceiptTests(unittest.TestCase):
    def test_native_sales_use_shared_standing_once_per_market_capped_at_three(self):
        out = []
        seen = defaultdict(bool)
        count = defaultdict(int)
        score = defaultdict(int, {0: 4, 2: 200})
        env = dict(
            GetPlayerId=int, GetUnitTypeId=lambda s: "h03U" if s != "shed" else "h000",
            GetUnitUserData=lambda s: 0 if s == "fake" else int(s),
            GetItemTypeId=str, udg_WuPingLeiXing={26: "exactNativeGood"},
            udg_MaiMaiChang={str_index: str(str_index) for str_index in range(30)},
            WC3PocLegacyMarketCredit=seen, WC3PocLegacyMarketCount=count, WC3PocMerchantScore=score,
            DisplayTextToPlayer=lambda p, *_: out.append(p),
        )
        run_functions(env, [(SRC / "legacy_market.j", "WC3Poc_ObserveLegacySale")])
        claim = env["WC3Poc_ObserveLegacySale"]
        for stall, good, item, value in (
            ("0", 26, "exactNativeGood", 0), ("0", 26, "quest", 10),
            ("shed", 26, "exactNativeGood", 10), ("fake", 26, "exactNativeGood", 10),
            ("31", 26, "exactNativeGood", 10), ("0", 27, "exactNativeGood", 10)
        ):
            claim(0, stall, good, item, value)
        self.assertFalse(out)
        for stall in ("0", "0", "1", "10", "2"):
            claim(0, stall, 26, "exactNativeGood", 10)
        claim(1, "0", 26, "exactNativeGood", 10)
        claim(2, "0", 26, "exactNativeGood", 10)
        claim(6, "0", 26, "exactNativeGood", 10)
        self.assertEqual((score[0], score[1], score[2], count[0], count[1]), (7, 1, 200, 3, 1))
        self.assertEqual(out, [0, 0, 0, 1])
        self.assertFalse(seen[2])

    def test_changed_native_sale_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "receipt witness changed"):
            record_legacy_market_sale(b"function Trig_MaiChuShangPingActions takes nothing returns nothing\nendfunction")
