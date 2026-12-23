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
            DisplayTextToPlayer=lambda p, *_: out.append(p), WC3Poc_ObserveLegacyDemand=lambda *_:None,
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

    def test_exact_named_market_can_reduce_only_matching_shared_demand_once(self):
        from original_market_ports import MARKETS, bind_market_ports
        from tempfile import TemporaryDirectory
        # Synthetic witnesses mirror only placement structure, not original coordinates.
        base = b""
        for market, port, city, label in MARKETS:
            base += (b"set gg_rct_"+city+b"=Rect(0.,0.,100.,100.)\n" +
                     b'call CreateTextTagLocBJ("'+label.encode()+b'",GetRectCenter(gg_rct_'+city+b'),0,0)\n')
            mmc=b"MMC"+str(market+1).encode()
            owner=b"PLAYER_NEUTRAL_PASSIVE" if market<15 else b"bj_PLAYER_NEUTRAL_EXTRA"
            base += (b"set gg_rct_"+mmc+b"=Rect(20.,20.,30.,30.)\n"+
                     b"call CreateNUnitsAtLoc(1,'h03U',Player("+owner+b"),GetRectCenter(gg_rct_"+mmc+b"),bj_UNIT_FACING)\n"+
                     b"set udg_MaiMaiChang["+str(market).encode()+b"]=GetLastCreatedUnit()\n")
        base += b"set udg_WuPingLeiXing[0]='I01J'\nset udg_WuPingLeiXing[4]='I01A'\n"
        template=(SRC/"legacy_market.j").read_bytes()
        bound=bind_market_ports(base,template)
        with self.assertRaises(ValueError):
            bind_market_ports(base.replace(b"Rect(20.,20.,30.,30.)",b"Rect(200.,200.,300.,300.)",1),template)
        with self.assertRaises(ValueError):
            bind_market_ports(base.replace(b"I01A",b"I000"),template)
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"bound.j"
            path.write_bytes(getattr(self,"packed_script",path).read_bytes() if getattr(self,"packed_script",None) else bound)
            env=dict(WC3PocBootComplete=False,WC3PocCouncilRounds=10,
                     WC3PocMarketDemand=defaultdict(int,{19:3,18:2,35:1}),
                     WC3PocLegacyDemandRound=defaultdict(int),
                     DisplayTextToPlayer=lambda *_:None,
                     GetPlayerId=int, GetUnitTypeId=lambda s:"h03U",
                     GetUnitUserData=lambda s:int(s) if s!="fake" else 12,
                     GetItemTypeId=str, udg_WuPingLeiXing={0:"I01J",4:"I01A",2:"I00H"},
                     udg_MaiMaiChang={i:str(i) for i in range(30)},
                     WC3PocLegacyMarketCredit=defaultdict(bool),
                     WC3PocLegacyMarketCount=defaultdict(int,{0:3}),
                     WC3PocMerchantScore=defaultdict(int,{0:5}))
            run_functions(env,[(path,"WC3Poc_"+n) for n in
                               ("LegacyMarketPort","ObserveLegacyDemand","ObserveLegacySale")])
            sale=env["WC3Poc_ObserveLegacySale"]
            sale(0,"12",0,"I01J",15)
            self.assertEqual(env["WC3PocMarketDemand"][19],3)
            env["WC3PocBootComplete"]=True
            for p,stall,good,item,premium in ((0,"fake",0,"I01J",10),(0,"12",0,"I000",10),
              (0,"12",0,"I01J",0),(0,"12",2,"I00H",10),(0,"0",0,"I01J",10)):
                sale(p,stall,good,item,premium)
            self.assertEqual(env["WC3PocMarketDemand"][19],3)
            sale(0,"12",0,"I01J",15)
            sale(1,"12",0,"I01J",20)
            sale(0,"12",4,"I01A",10)
            sale(0,"26",0,"I01J",15)
            self.assertEqual((env["WC3PocMarketDemand"][19],env["WC3PocMarketDemand"][18],
                              env["WC3PocMarketDemand"][35]),(2,1,0))
            self.assertEqual(env["WC3PocMerchantScore"][0],5)
            env["WC3PocCouncilRounds"]=11
            sale(0,"12",0,"I01J",15)
            sale(0,"26",0,"I01J",15)
            self.assertEqual((env["WC3PocMarketDemand"][19],env["WC3PocMarketDemand"][35]),(1,0))
