from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class TransferTests(unittest.TestCase):
    def setUp(self):
        g = {f"WC3Poc{k}": defaultdict(int) for k in (
            "ShipSelected Ship Carrier PreferredCarrier Cargo CargoUsed DispatchActive PatrolPort LotIllicit LotBasis LotOrigin"
        ).split()}
        for k, vals in {
            "ShipSelected": {0: 2}, "Ship": {2: "receiver"}, "Carrier": {0: "source"},
            "CargoUsed": {0: 14}, "Cargo": {1: 7, 4: 7},
            "LotBasis": {41: 3}, "LotOrigin": {41: 2},
        }.items():
            g["WC3Poc"+k].update(vals)
        self.capacity, self.open = 16, True
        self.owner = {"source": 0, "receiver": 0}
        self.port = {"source": 5, "receiver": 5}
        self.hp = {"source": 200, "receiver": 250}
        g.update(GetOwningPlayer=self.owner.get, GetWidgetLife=self.hp.get, GetUnitTypeId=lambda _: 1,
                 WC3Poc_FindPort=lambda p,u:self.port[u], WC3Poc_FindPortMatching=lambda p,u,n:self.port[u],
                 WC3Poc_UsesBerth=lambda u: True, WC3Poc_OriginalShipAtBerth=lambda *_: True, WC3Poc_HoldCapacity=lambda *args:self.capacity,
                 WC3PocMarketGoods=6, WC3Poc_PoliticalTradeOpen=lambda *_: self.open)
        run_functions(g, [(SRC/"merchant.j","WC3Poc_LotBase"), (SRC/"merchant.j","WC3Poc_HasIllicitPrefix"),
                          (SRC/"naval.j","WC3Poc_ShipTransfer")])
        self.g=g
        self.move=lambda: g["WC3Poc_ShipTransfer"](0,0)

    def test_transfer_preserves_lot_provenance_and_only_changes_carrier(self):
        g=self.g
        before = [dict(g["WC3Poc"+k]) for k in ("Cargo","CargoUsed","LotBasis","LotOrigin")]
        self.assertTrue(self.move())
        self.assertEqual(g["WC3PocCarrier"][0],"receiver")
        self.assertEqual(g["WC3PocPreferredCarrier"][0],"receiver")
        self.assertFalse(self.move())
        self.assertEqual(g["WC3PocCargoUsed"][0],14)
        self.assertEqual({k:v for k,v in g["WC3PocCargo"].items() if v},before[0])
        self.assertEqual([dict(g["WC3Poc"+k]) for k in ("CargoUsed","LotBasis","LotOrigin")],before[1:])

    def test_wrong_owner_port_capacity_bond_ban_and_illicit_cargo_all_refuse(self):
        g=self.g
        self.owner["receiver"]=1
        self.assertFalse(self.move())
        self.owner["receiver"]=0
        self.port["receiver"]=6
        self.assertFalse(self.move())
        self.port["receiver"]=5
        self.capacity=12
        self.assertFalse(self.move())
        self.capacity=16
        g["WC3PocDispatchActive"][0]=1
        self.assertFalse(self.move())
        g["WC3PocDispatchActive"][0]=0
        self.open=False
        self.assertFalse(self.move())
        self.open=True
        g["WC3PocLotIllicit"][g["WC3Poc_LotBase"](0,4)+6]=True
        self.assertFalse(self.move())
        self.assertEqual(g["WC3PocCarrier"][0],"source")
