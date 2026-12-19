from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class ManifestTests(unittest.TestCase):
    def test_private_manifest_shows_cost_origin_and_flags_without_modifying_cargo(self):
        g = {f"WC3Poc{k}": defaultdict(int) for k in (
            "DispatchActive DispatchGood DispatchLots Carrier CargoUsed Cargo LotOrigin LotBasis LotIllicit GoodName PortName"
        ).split()}
        for k,d in {
            "DispatchActive": {1:2}, "DispatchGood": {2:4}, "DispatchLots": {2:1},
            "Carrier": {0:"other",1:"ship"}, "CargoUsed": {0:1,1:2},
            "Cargo": {4:1,20:2}, "GoodName": {4:"Sailcloth"}, "PortName": {6:"Ryukyu"}
        }.items():
            g["WC3Poc"+k].update(d)
        lines=[]
        g.update(GetPlayerId=int, GetOwningPlayer=lambda u: 1 if u=="ship" else 0, GetUnitTypeId=lambda _:1,
                 GetWidgetLife=lambda _:100.0, WC3PocPortCount=11, WC3PocMarketGoods=6,
                 GetUnitName=lambda u: u, I2S=str, WC3Poc_Say=lambda p,msg:lines.append((p,msg)))
        run_functions(g, [(SRC/"merchant.j","WC3Poc_LotBase"), (SRC/"market.j","WC3Poc_Manifest")])
        base=g["WC3Poc_LotBase"](1,4)
        g["WC3PocLotBasis"][base]=14
        g["WC3PocLotOrigin"][base]=6
        g["WC3PocLotIllicit"][base+1]=True
        g["WC3Poc_Manifest"](1)
        self.assertEqual(lines, [
            (1,"Cargo manifest for ship (2 lots)."),
            (1,"Sailcloth 1: Ryukyu | purchase cost: 14 [freight bond]"),
            (1,"Sailcloth 2: not purchased at a recorded market | purchase cost: 0 [contraband]"),
        ])
        self.assertEqual(g["WC3PocCargoUsed"][1],2)
        self.assertEqual(g["WC3PocLotBasis"][base],14)
        self.assertTrue(g["WC3PocLotIllicit"][base+1])
        self.assertEqual(g["WC3PocCarrier"][1],"ship")
