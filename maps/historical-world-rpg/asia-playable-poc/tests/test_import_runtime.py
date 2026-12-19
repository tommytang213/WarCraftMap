"""Exercise real market-movement logic; Warcraft movement is mocked."""
from pathlib import Path
from collections import defaultdict
import json
import unittest

from jass_subset import run_functions
from port_catalog import compile_imports

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "src" / "imports.j"


class ImportTrafficTests(unittest.TestCase):
    def setUp(self):
        fields = ("ImportSource ImportTarget ImportGood ImportInterval ImportFromFaction ImportToFaction "
                  "ImportExpires ImportLastDispatch ImportDelivered ImportLost ImportShip ImportEscortCaptain ImportEscortKey ImportEscortMiss ImportEscortSamples ImportEscortHull EscortAssignment ShipSelected Ship ShipClass PatrolPort PortRespect "
                  "PoliticalOwner PoliticalPressure PiracyRiskUntil CoastalWar MarketOffer OfferCap PortBerthX PortBerthY")
        self.s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        self.s["WC3PocImportShip"] = defaultdict(lambda: None)
        for k, value in {
            "ImportSource": {1: 1}, "ImportTarget": {1: 9}, "ImportGood": {1: 1},
            "ImportInterval": {1: 7}, "MarketOffer": {17: 5, 145: 1}, "OfferCap": {145: 2},
            "PoliticalOwner": {1: 1, 9: 2}, "PortBerthX": {1: -1000.0, 9: 500.0},
        }.items():
            self.s["WC3Poc"+k].update(value)
        self.present, self.x, self.order, self.removes = False, -1000.0, True, 0
        self.escort_x=-1000.0
        self.paid=[]
        self.s["WC3PocShip"][1]="escort"
        self.s["WC3PocShipClass"][1]=2
        self.s["WC3PocShipSelected"][0]=1
        self.s["WC3PocImportCount"]=1
        self.s.update(
            WC3PocCouncilRounds=7, Player=int, PLAYER_NEUTRAL_PASSIVE=15, PATHING_TYPE_FLOATABILITY=0,
            GetUnitTypeId=lambda u: 1 if self.present or u == "escort" else 0, GetOwningPlayer=lambda u: 0 if u == "escort" else 15,
            GetWidgetLife=lambda _: 100.0, IsUnitHidden=lambda _: False, IsUnitLoaded=lambda _: False,
            IsTerrainPathable=lambda *_: False, CreateUnit=self.create, RemoveUnit=self.remove,
            IssuePointOrder=lambda *_: self.order, SetUnitAcquireRange=lambda *_: None,
            BlzSetUnitName=lambda *_: None, GetUnitX=lambda u: self.escort_x if u == "escort" else self.x,
            GetUnitY=lambda _: 0, GetUnitCurrentOrder=lambda _: 0,
            WC3Poc_StoryCost=lambda *args: self.paid.append(args),
            WC3Poc_Say=lambda *_: None, WC3Poc_FindPortMatching=lambda p,u,n: n if p==0 else 0,
            WC3Poc_PoliticalTradeOpen=lambda *_: True,
        )
        run_functions(self.s, [(SRC, "WC3Poc_" + n) for n in
                               ("ImportOpen", "ImportLive", "ImportClose", "ImportSail", "ImportStep", "ImportEscortEnd", "ImportEscortNear", "ImportEscortValid", "ImportEscortJoin", "ImportEscortStep", "ImportEscortSettle")])
        self.step = self.s["WC3Poc_ImportStep"]
        self.sail = self.s["WC3Poc_ImportSail"]

    def create(self, *_):
        self.present = True
        return "convoy"

    def remove(self, *_):
        self.present = False
        self.removes += 1

    def test_only_exact_arriving_ship_adds_the_reserved_lot_and_never_twice(self):
        s = self.s
        self.assertTrue(self.sail(1))
        self.assertEqual((s["WC3PocMarketOffer"][17], s["WC3PocMarketOffer"][145]), (4, 1))
        self.step(1)
        self.assertEqual(s["WC3PocMarketOffer"][145], 1)
        self.x = 500.0
        s["WC3PocMarketOffer"][145] = 2
        self.step(1)  # Destination filled before arrival; ship waits.
        self.assertEqual(s["WC3PocImportDelivered"][1], 0)
        s["WC3PocMarketOffer"][145] = 1
        self.step(1)
        self.step(1)
        self.assertEqual(s["WC3PocMarketOffer"][145], 2)
        self.assertEqual((s["WC3PocImportDelivered"][1], self.removes), (1, 1))

    def test_embargo_border_change_or_failed_launch_never_creates_stock(self):
        s = self.s
        self.order = False
        self.assertFalse(self.sail(1))
        self.assertEqual(s["WC3PocMarketOffer"][17], 5)
        self.order = True
        self.assertTrue(self.sail(1))
        s["WC3PocPoliticalOwner"][9] = 3
        self.x = 500.0
        self.step(1)
        self.step(1)
        self.assertEqual(s["WC3PocMarketOffer"][145], 1)
        self.assertEqual((s["WC3PocImportLost"][1], s["WC3PocImportDelivered"][1]), (1, 0))

    def test_severe_risk_delays_departure_without_confiscating_a_lot(self):
        risk = self.s["WC3PocPiracyRiskUntil"]
        risk[9] = 13
        self.assertFalse(self.sail(1))
        self.assertEqual(self.s["WC3PocMarketOffer"][17], 5)
        self.s["WC3PocCouncilRounds"] = 8
        self.assertTrue(self.sail(1))
        risk[9] = 18  # A new raid does not erase cargo already on the water.
        self.x = 500.0
        self.step(1)
        self.assertEqual(self.s["WC3PocImportDelivered"][1], 1)
        self.assertEqual(self.s["WC3PocMarketOffer"][145], 2)

    def test_route_catalog_only_exports_a_real_surplus(self):
        market = json.loads((HERE / "scenario/markets.json").read_text())
        rows = json.loads((HERE / "scenario/imports.json").read_text())
        self.assertIn(b"WC3PocImportCount = 6", compile_imports(rows, SRC.read_bytes(), market))
        rows[0]["good"] = 2
        with self.assertRaises(ValueError):
            compile_imports(rows, SRC.read_bytes(), market)

    def test_escort_paid_exactly_once_after_real_unload_only(self):
        g=self.s
        join=g["WC3Poc_ImportEscortJoin"]
        self.assertFalse(join(0,0,1))
        self.assertTrue(self.sail(1))
        self.assertTrue(join(0,0,1))
        self.assertFalse(join(0,0,1))
        self.step(1)
        self.assertFalse(self.paid)
        self.x=self.escort_x=500.0
        self.step(1)
        self.step(1)
        self.assertEqual(self.paid,[(0,-36,0)])
        self.assertEqual(g["WC3PocPortRespect"][9],2)
        self.assertEqual(g["WC3PocMarketOffer"][145],2)
        self.assertEqual(g["WC3PocEscortAssignment"][0],0)

    def test_lost_escort_and_missed_route_no_payout_but_valid_cargo_arrives(self):
        for failure in ("distance","replaced"):
            with self.subTest(failure=failure):
                self.setUp()
                g=self.s
                self.assertTrue(self.sail(1))
                self.assertTrue(g["WC3Poc_ImportEscortJoin"](0,0,1))
                if failure == "distance":
                    self.escort_x=-3000.0
                else:
                    g["WC3PocShip"][1]="substitute"
                for _ in range(3):
                    self.step(1)
                self.assertEqual(g["WC3PocEscortAssignment"][0],0)
                self.x=self.escort_x=500
                self.step(1)
                self.assertEqual(g["WC3PocMarketOffer"][145],2)
                self.assertEqual(self.paid,[])
