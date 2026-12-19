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
            "CommonwealthReliefRound": {}, "CommonwealthMember": {},
            "FactionSeat": {2: 8}, "CoastalWar": {}, "PoliticalPressure": {}, "FreeReserve": {},
            "PortName": {3: "Wenzhou", 4: "Hangzhou", 8: "Manila"}, "PirateBanUntil": {}, "CivicLevel": {4: 3}, "PortRespect": {4: 16},
            "OfferCap": {65: 5}, "MarketOffer": {65: 2},
        }.items()}
        self.charges = []
        self.s.update(WC3PocCouncilRounds=10, WC3Poc_Say=lambda *_: None,
                      I2S=str, IMaxBJ=max, IMinBJ=min, WC3Poc_PoliticalTradeOpen=lambda *_: True,
                      WC3Poc_StoryCost=lambda *args: self.charges.append(args) or True)
        self.s["WC3Poc_OfficeVacate"] = lambda *_: None
        run_functions(self.s, [(SRC, f"WC3Poc_Commonwealth{name}") for name in
                              ("Capital", "Governs", "Federate", "Secede", "Close", "Found", "Levy", "Relief")])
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

    def test_two_ports_share_cap_funds_and_relief_cooldown(self):
        self.found(0, 0, 4)
        self.s["WC3PocPoliticalOwner"][3] = 2
        self.s["WC3PocSteward"][3] = 1
        self.s["WC3PocCivicLevel"][3] = 2
        self.s["WC3PocPortRespect"][3] = 14
        self.s["WC3PocCoastalWar"][2] = 1
        self.s["WC3Poc_CommonwealthFederate"](0, 0, 3)
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 2)
        self.s["WC3PocCoastalWar"][2] = 0
        self.s["WC3Poc_CommonwealthFederate"](0, 0, 3)
        self.s["WC3Poc_CommonwealthFederate"](0, 0, 3)
        self.assertEqual(self.charges, [(0, 185, 40), (0, 140, 24)])
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 0)
        self.assertEqual(self.s["WC3PocCommonwealthMember"][0], 3)
        self.s["WC3PocOfferCap"][49] = 6
        self.cash[0] = 11
        self.assertEqual((self.levy(3, 6), self.levy(4, 9)), (4, 7))
        self.relief(0, 0, 3)
        self.relief(0, 0, 4)
        self.assertEqual(self.s["WC3PocMarketOffer"][49], 2)
        self.assertEqual(self.s["WC3PocMarketOffer"][65], 2)
        self.assertEqual(self.cash[0], 9)
        self.s["WC3PocCoastalWar"][2] = 1
        self.s["WC3Poc_CommonwealthSecede"](0, 0, 3)
        self.assertEqual(self.s["WC3PocCommonwealthMember"][0], 3)
        self.s["WC3PocCoastalWar"][2] = 0
        self.s["WC3Poc_CommonwealthSecede"](0, 0, 3)
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 2)
        self.assertEqual(self.s["WC3PocCommonwealthMember"][0], 0)
        self.assertEqual(self.levy(3, 6), 6)
        self.assertEqual(self.cash[0], 9)
