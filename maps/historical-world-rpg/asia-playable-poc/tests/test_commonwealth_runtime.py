from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/commonwealth.j"


class CommonwealthTests(unittest.TestCase):
    def setUp(self):
        self.s = {f"WC3Poc{k}": defaultdict(int, d) for k, d in {
            "FreePort": {0: 4}, "FreeFormerFaction": {4: 1}, "PoliticalOwner": {},
            "Steward": {4: 1}, "Allegiance": {}, "Commonwealth": {}, "CommonwealthTreasury": {},
            "CommonwealthReliefRound": {}, "PirateBanUntil": {}, "CivicLevel": {4: 3}, "PortRespect": {4: 16},
            "OfferCap": {65: 5}, "MarketOffer": {65: 2},
        }.items()}
        self.charges = []
        self.s.update(WC3PocCouncilRounds=10, WC3Poc_Say=lambda *_: None,
                      I2S=str, IMaxBJ=max, IMinBJ=min, WC3Poc_PoliticalTradeOpen=lambda *_: True,
                      WC3Poc_StoryCost=lambda *args: self.charges.append(args) or True)
        run_functions(self.s, [(SRC, f"WC3Poc_Commonwealth{name}") for name in
                              ("Capital", "Close", "Found", "Levy", "Relief")])
        self.found = self.s["WC3Poc_CommonwealthFound"]
        self.levy = self.s["WC3Poc_CommonwealthLevy"]
        self.relief = self.s["WC3Poc_CommonwealthRelief"]
        self.cash = self.s["WC3PocCommonwealthTreasury"]

    def test_found_once_and_only_at_actual_player_capital(self):
        self.found(0, 0, 3)
        self.s["WC3PocCivicLevel"][4] = 2
        self.found(0, 0, 4)
        self.s["WC3PocCivicLevel"][4] = 3
        self.s["WC3PocAllegiance"][0] = 1
        self.found(0, 0, 4)
        self.assertEqual(self.charges, [])
        self.s["WC3PocAllegiance"][0] = 0
        self.found(0, 0, 4)
        self.found(0, 0, 4)
        self.assertEqual(self.charges, [(0, 185, 40)])
        self.assertEqual(self.cash[0], 0)

    def test_levy_conserves_income_and_stops_at_capacity(self):
        self.assertEqual(self.levy(4, 9), 9)
        self.found(0, 0, 4)
        for _ in range(8):
            self.assertEqual(self.levy(4, 9), 7)
        self.assertEqual(self.levy(4, 1), 0)
        self.assertEqual(self.levy(4, 9), 8)
        self.assertEqual(self.cash[0], 18)
        self.assertEqual(self.levy(4, 9), 9)
        self.s["WC3Poc_CommonwealthClose"](0)
        self.assertEqual(self.cash[0], 0)
        self.assertEqual(self.levy(4, 9), 9)

    def test_relief_consumes_public_funds_only_once_per_round(self):
        self.found(0, 0, 4)
        self.relief(0, 0, 4)
        self.assertEqual(self.s["WC3PocMarketOffer"][65], 2)
        self.cash[0] = 12
        self.relief(0, 0, 4)
        self.relief(0, 0, 4)
        self.assertEqual(self.s["WC3PocMarketOffer"][65], 4)
        self.assertEqual(self.cash[0], 6)
        self.s["WC3PocCouncilRounds"] = 11
        self.relief(0, 0, 4)
        self.assertEqual(self.s["WC3PocMarketOffer"][65], 5)
        self.assertEqual(self.cash[0], 3)
        self.assertEqual(self.charges, [(0, 185, 40)])
