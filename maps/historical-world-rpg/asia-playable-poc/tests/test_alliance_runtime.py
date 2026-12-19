from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src/alliances.j"


class AllianceTests(unittest.TestCase):
    def setUp(self):
        stocks = {
            "FactionAlly": {}, "FactionAllyUntil": {}, "FactionAidSpent": {},
            "Allegiance": {0: 1}, "PoliticalOwner": {1: 1, 2: 2, 3: 3, 4: 1},
            "FactionSeat": {1: 1, 2: 2, 3: 3}, "PortRespect": {1: 8, 2: 8, 3: 5},
            "FactionRival": {1: 2, 2: 1}, "CoastalWar": {}, "FactionCampaignGoal": {},
            "FactionWarChest": {3: 12}, "MarketOffer": {49: 8},
        }
        self.s = {f"WC3Poc{k}": defaultdict(int, v) for k, v in stocks.items()}
        self.charges = []
        self.closed = set()
        self.s.update(WC3PocCouncilRounds=7, IMinBJ=min, WC3Poc_PoliticalTradeOpen=lambda p,port:port not in self.closed, WC3Poc_Say=lambda *_: None,
                      WC3Poc_StoryCost=lambda *args: self.charges.append(args) or True)
        funcs = ("AllyOf", "AllianceClear", "AllianceSign", "AlliedRelief", "AllianceWithdraw", "AllianceRenew")
        run_functions(self.s, [(SRC, f"WC3Poc_{f}") for f in funcs])
        self.sign = self.s["WC3Poc_AllianceSign"]
        self.relief = self.s["WC3Poc_AlliedRelief"]
        self.ally = self.s["WC3Poc_AllyOf"]

    def start_war(self):
        self.s["WC3PocCoastalWar"].update({1: 2, 2: 1})
        self.s["WC3PocFactionCampaignGoal"][2] = 4

    def test_double_signature_rivalry_and_absent_trust_do_not_charge(self):
        self.sign(0, 0, 2)
        self.s["WC3PocPortRespect"][3] = 4
        self.sign(0, 0, 3)
        self.assertEqual(self.charges, [])
        self.s["WC3PocPortRespect"][3] = 5
        self.sign(0, 0, 3)
        self.sign(0, 0, 3)
        self.assertEqual(self.charges, [(0, 105, 15)])
        self.assertEqual((self.ally(1), self.ally(3)), (3, 1))
        self.s["WC3PocCouncilRounds"] = 23
        self.assertEqual((self.ally(1), self.ally(3)), (0, 0))
        self.sign(0, 0, 3)
        self.assertEqual(len(self.charges), 2)

    def test_relief_is_bounded_exact_and_pulls_real_stock(self):
        self.sign(0, 0, 3)
        self.start_war()
        self.assertEqual(self.relief(1, 2, 1, 3), 0)
        self.assertEqual(self.relief(1, 2, 4, 0), 0)
        for _ in range(4):
            self.assertEqual(self.relief(1, 2, 4, 3), 1)
        self.assertEqual(self.relief(1, 2, 4, 3), 0)
        self.assertEqual(self.s["WC3PocFactionWarChest"][3], 8)
        self.assertEqual(self.s["WC3PocMarketOffer"][49], 4)

    def test_no_relief_without_treasury_rice_or_neutral_partner(self):
        self.sign(0, 0, 3)
        self.start_war()
        self.s["WC3PocFactionWarChest"][3] = 4
        self.assertEqual(self.relief(1, 2, 4, 3), 0)
        self.s["WC3PocFactionWarChest"][3] = 9
        self.s["WC3PocMarketOffer"][49] = 0
        self.assertEqual(self.relief(1, 2, 4, 3), 0)
        self.s["WC3PocMarketOffer"][49] = 2
        self.s["WC3PocCoastalWar"][3] = 4
        self.assertEqual(self.relief(1, 2, 4, 3), 0)
        self.assertEqual(self.s["WC3PocFactionAidSpent"][3], 0)

    def test_neither_closed_seat_can_be_used_for_an_alliance(self):
        self.closed={1}
        self.sign(0,0,3)
        self.closed={3}
        self.sign(0,0,3)
        self.assertEqual(self.charges,[])
        self.assertEqual(self.ally(1),0)
        self.closed.clear()
        self.sign(0,0,3)
        self.assertEqual(len(self.charges),1)

    def test_withdrawal_requires_an_open_home_seat_and_neither_partner_at_war(self):
        self.sign(0,0,3)
        end = self.s["WC3Poc_AllianceWithdraw"]
        self.s["WC3PocFactionAidSpent"][3] = 2
        self.s["WC3PocAccordEnd"] = {4:25, 7:26}
        self.s["WC3PocFactionPeaceUntil"] = {1:14, 3:16}
        end(0,0,3)
        self.closed.add(1)
        end(0,0,1)
        self.closed.clear()
        self.s["WC3PocPoliticalOwner"][1] = 2
        end(0,0,1)
        self.s["WC3PocPoliticalOwner"][1] = 1
        self.s["WC3PocPortRespect"][1] = 7
        end(0,0,1)
        self.s["WC3PocPortRespect"][1] = 8
        self.s["WC3PocCoastalWar"][3] = 2
        end(0,0,1)
        self.assertEqual((self.ally(1),self.ally(3)), (3,1))
        self.assertEqual(self.s["WC3PocFactionAidSpent"][3], 2)
        self.s["WC3PocCoastalWar"][3] = 0
        end(0,0,1)
        end(0,0,1)
        self.assertEqual((self.ally(1),self.ally(3)), (0,0))
        self.assertEqual(self.s["WC3PocFactionAidSpent"][3], 0)
        self.assertEqual(self.s["WC3PocAccordEnd"], {4:25, 7:26})
        self.assertEqual(self.s["WC3PocFactionPeaceUntil"], {1:14, 3:16})
        self.assertEqual(self.charges, [(0,105,15)])

    def test_last_four_rounds_extension_preserves_relief_and_needs_both_seats(self):
        self.sign(0,0,3)
        renew = self.s["WC3Poc_AllianceRenew"]
        self.s["WC3PocFactionAidSpent"].update({1: 1, 3: 4})
        self.assertFalse(renew(0,0,1))
        self.s["WC3PocCouncilRounds"] = 19
        self.assertFalse(renew(0,0,3))
        self.closed.add(3)
        self.assertFalse(renew(0,0,1))
        self.closed.clear()
        self.s["WC3PocCoastalWar"][3] = 2
        self.assertFalse(renew(0,0,1))
        self.s["WC3PocCoastalWar"][3] = 0
        self.assertTrue(renew(0,0,1))
        self.assertFalse(renew(0,0,1))
        self.assertEqual((self.ally(1),self.ally(3)), (3,1))
        self.assertEqual([self.s["WC3PocFactionAllyUntil"][i] for i in (1,3)], [35,35])
        self.assertEqual([self.s["WC3PocFactionAidSpent"][i] for i in (1,3)], [1,4])
        self.assertEqual(self.charges, [(0,105,15), (0,65,10)])
        self.s["WC3PocCouncilRounds"] = 35
        self.assertFalse(renew(0,0,1))
