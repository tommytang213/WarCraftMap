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

    def test_contextual_transfer_click_keeps_the_exact_cargo_and_hull(self):
        g = self.g
        panel = SRC / "panel.j"
        g.update(
            WC3PocDockSlot={0: 2}, WC3PocDockShip={0: "receiver"},
            WC3PocDockCargo={0: "source"}, WC3PocDockPort={0: 5},
            WC3PocDockView={0: 0}, WC3PocDockYard={0: 5}, WC3PocDockOrder={0: 0},
            WC3PocSurveyCourse={0: 0}, WC3PocShipVariant={2: 0},
            WC3PocDockQuotedPort={}, WC3PocDockQuotedHull={}, WC3PocDockQuotedGold={},
            WC3PocWorldBoundSite={0:0}, WC3PocWorldRole={}, WC3PocWorldWharf=2, WC3PocWorldBoundActor={},
            WC3PocWorldBoundVessel={0:None}, WC3Poc_DockBoundSlot=lambda *_:0,
            WC3PocDockQuotedWharf=defaultdict(int), WC3PocDockQuotedYardSite=defaultdict(int), WC3Poc_WorldServiceYardSite=lambda *_:0,
            WC3PocDockQuotedDamage={}, WC3PocDockRepairDamage={0: 0}, WC3PocDockOffer={},
            WC3PocDockButton=defaultdict(lambda: None), WC3PocDockMenu={0: "dock"},
            WC3Poc_DockShow=lambda *_: None, DialogDisplay=lambda *_: None,
            WC3Poc_Say=lambda *_: None, GetUnitName=str, R2I=int, BlzGetUnitMaxHP=lambda _: 300,
            **{name: lambda *_: self.fail("unexpected dock action") for name in (
                "WC3Poc_GrowthShow WC3Poc_PrizeMenuShow WC3Poc_LocalPort WC3Poc_DockYardOffer "
                "WC3Poc_ShipCommission WC3Poc_DockWorkGold WC3Poc_Refit WC3Poc_DockSurveyAction "
                "WC3Poc_DockVoyageAction WC3Poc_DockNavalMatches WC3Poc_OriginalScreenReady WC3Poc_OriginalWarship WC3Poc_OriginalShipAtBerth WC3Poc_ShipScreen "
                "WC3Poc_ShipSpecial WC3Poc_OriginalShipDock"
            ).split()},
        )
        run_functions(g, [(SRC / "naval.j", "WC3Poc_ShipSelect"),
                          (SRC / "naval.j", "WC3Poc_ShipCargoOrder"),
                          (panel, "WC3Poc_DockAction"), (panel, "WC3Poc_DockClick")])
        click = g["WC3Poc_DockClick"]
        g["WC3PocDockButton"][8] = "old button"
        g["WC3PocShip"][2] = "a different receiving ship"
        click(0, 0, "old button")
        self.assertEqual(g["WC3PocCarrier"][0], "source")
        g["WC3PocShip"][2] = "receiver"
        click(0, 0, "old button")
        self.assertEqual(g["WC3PocCarrier"][0], "source")
        g["WC3PocDockButton"][8] = "fresh button"
        g["WC3PocShipSelected"][0] = 1  # The explicit dock quote, not this previously active slot, supplies the target.
        click(0, 0, "fresh button")
        self.assertEqual(g["WC3PocCarrier"][0], "receiver")
        self.assertEqual(g["WC3PocCargoUsed"][0], 14)
        self.assertEqual(g["WC3PocLotOrigin"][41], 2)
        self.assertEqual(g["WC3PocLotBasis"][41], 3)
