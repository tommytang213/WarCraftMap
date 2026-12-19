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
                  "ImportExpires ImportLastDispatch ImportDelivered ImportLost ImportShip "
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
        self.s.update(
            WC3PocCouncilRounds=7, Player=int, PLAYER_NEUTRAL_PASSIVE=15, PATHING_TYPE_FLOATABILITY=0,
            GetUnitTypeId=lambda _: 1 if self.present else 0, GetOwningPlayer=lambda _: 15,
            GetWidgetLife=lambda _: 100.0, IsUnitHidden=lambda _: False, IsUnitLoaded=lambda _: False,
            IsTerrainPathable=lambda *_: False, CreateUnit=self.create, RemoveUnit=self.remove,
            IssuePointOrder=lambda *_: self.order, SetUnitAcquireRange=lambda *_: None,
            BlzSetUnitName=lambda *_: None, GetUnitX=lambda _: self.x,
            GetUnitY=lambda _: 0, GetUnitCurrentOrder=lambda _: 0,
        )
        run_functions(self.s, [(SRC, "WC3Poc_" + n) for n in
                               ("ImportOpen", "ImportLive", "ImportClose", "ImportSail", "ImportStep")])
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
