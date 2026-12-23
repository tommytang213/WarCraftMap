from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class LegacyPhysicalFreight(unittest.TestCase):
    def setUp(self):
        self.inventory = ["rice crate", "unrelated quest item", "rice crate", None, "porcelain crate", None]
        self.env = dict(WC3PocShip=defaultdict(lambda:None, {1:"new packet",2:"new junk"}),
                        WC3PocShipClass={1:1,2:3}, WC3PocShipMerchantFit={2:1}, WC3PocShipVariant={2:4},
                        Player=int, GetOwningPlayer=lambda u:0 if u!="other" else 1,
                        GetUnitTypeId=lambda u:1, GetWidgetLife=lambda u:100,
                        WC3Poc_UsesBerth=lambda u:u!="captain", UnitInventorySize=lambda u:len(self.inventory),
                        UnitItemInSlot=lambda u,n:self.inventory[n],
                        GetItemTypeId=lambda item:{"rice crate":100,"porcelain crate":101}.get(item,999),
                        udg_WuPingLeiXing=defaultdict(int,{0:100,1:100,26:101}))
        run_functions(self.env,[(SRC/"market.j","WC3Poc_"+n) for n in ("OriginalShipPhysicalLots","HoldCapacity")])

    def test_legacy_goods_share_space_without_mutating_any_item_or_counting_quest_items(self):
        count=self.env["WC3Poc_OriginalShipPhysicalLots"]
        hold=self.env["WC3Poc_HoldCapacity"]
        prior=self.inventory[:]
        self.assertEqual(count("legacy hull"),3)
        self.assertEqual(hold(0,"legacy hull"),9)
        self.assertEqual(self.inventory,prior)
        self.inventory[0]=None
        self.assertEqual(hold(0,"legacy hull"),10)
        self.inventory.extend(["rice crate"]*3)
        self.assertEqual(hold(0,"legacy hull"),10)

    def test_commissioned_and_original_hulls_share_physical_cargo_capacity(self):
        hold=self.env["WC3Poc_HoldCapacity"]
        self.assertEqual(hold(0,"new packet"),9)
        self.assertEqual(hold(0,"new junk"),22)
        self.assertEqual(hold(0,"legacy hull"),9)
        self.inventory.clear()
        self.assertEqual(hold(0,"new packet"),12)
        self.assertEqual(hold(0,"new junk"),25)
        self.assertEqual(hold(0,"captain"),12)
        self.assertEqual(hold(0,"other"),12)
        self.assertEqual(hold(0,None),12)
