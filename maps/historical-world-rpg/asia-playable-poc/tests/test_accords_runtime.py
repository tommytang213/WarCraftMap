from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class AccordRuntimeTests(unittest.TestCase):
    def setUp(self):
        fields = (
            "AccordEnd Allegiance PoliticalOwner FactionSeat CoastalWar PortRespect FactionWarChest "
            "FactionCampaignGoal FactionExhaustion FactionSeaWinRecorded CoastalBulletin PortName FactionName"
        )
        self.s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        for field, vals in {
            "Allegiance": {0: 1, 1: 2, 2: 0}, "PoliticalOwner": {1: 1, 2: 2, 3: 2},
            "FactionSeat": {1: 1, 2: 2}, "PortRespect": {1: 8, 2: 6, 33: 6, 34: 8},
            "FactionWarChest": {1: 18, 2: 18}, "PortName": {3: "South"}, "FactionName": {1: "A", 2: "B"},
        }.items():
            self.s[f"WC3Poc{field}"].update(vals)
        self.payments, self.open = [], True
        self.s.update(IMinBJ=min, IMaxBJ=max, WC3PocCouncilRounds=6,
                      WC3Poc_StoryCost=self.pay, WC3Poc_PoliticalTradeOpen=lambda *_: self.open,
                      WC3Poc_ChooseWarGoal=lambda f, r: 3,
                      WC3PocMarchCount=defaultdict(int), WC3Poc_MarchKey=lambda f, port: (f - 1) * 32 + port,
                      WC3Poc_FlotillaDispatch=lambda *_: None, WC3Poc_WorldAnnounce=lambda *_: None)
        routines = {"accord_keys": ("AccordPair", "AccordKey"),
                    "accords": ("AccordLeft", "AccordTerm", "AccordSign", "AccordTariff", "AccordTradeEnd"),
                    "politics": ("FactionWar",)}
        self.s["WC3PocWarSequence"] = 0
        self.s["WC3PocWarEpisode"] = defaultdict(int)
        self.s["WC3Poc_CoastTariff"]=lambda *_:0
        run_functions(self.s, [(SRC / (file + ".j"), "WC3Poc_" + n)
                               for file, names in routines.items() for n in names])
        self.sign = self.s["WC3Poc_AccordSign"]
        self.tariff = self.s["WC3Poc_AccordTariff"]
        self.war = self.s["WC3Poc_FactionWar"]

    def pay(self, p, gold, lumber):
        self.payments.append((p, gold, lumber))
        return True

    def test_trade_accord_is_reciprocal_and_war_voids_only_that_pair(self):
        self.assertFalse(self.sign(0, 0, 3, 1))
        self.assertFalse(self.sign(2, 2, 2, 1))
        self.open = False
        self.assertFalse(self.sign(0, 0, 2, 1))
        self.open = True
        self.assertTrue(self.sign(0, 0, 2, 1))
        self.assertFalse(self.sign(1, 1, 1, 1))
        self.assertEqual(self.payments, [(0, 70, 10)])
        self.assertEqual((self.tariff(0, 3), self.tariff(1, 1), self.tariff(2, 3)), (1, 1, 0))
        self.war(1, 2)
        self.assertEqual(self.s["WC3PocCoastalWar"][1], 2)
        self.assertEqual(self.s["WC3Poc_AccordLeft"](1, 2, 1), 0)
        self.assertEqual(self.tariff(0, 3), 0)

    def test_nonaggression_gates_actual_war_until_exact_expiry(self):
        s = self.s
        self.assertTrue(self.sign(0, 0, 2, 1))
        self.assertTrue(self.sign(0, 0, 2, 2))
        self.assertEqual(self.payments, [(0, 70, 10), (0, 85, 12)])
        self.war(1, 2)
        self.war(2, 1)
        self.assertEqual(s["WC3PocCoastalWar"][1], 0)
        self.assertEqual(s["WC3Poc_AccordLeft"](2, 1, 2), 14)
        s["WC3PocCouncilRounds"] = 18  # Trade expires independently.
        self.assertEqual(self.tariff(0, 2), 0)
        self.war(1, 2)
        self.assertEqual(s["WC3PocCoastalWar"][1], 0)
        s["WC3PocCouncilRounds"] = 20
        self.war(1, 2)
        self.assertEqual(s["WC3PocCoastalWar"][1], 2)

    def test_renewal_keeps_remaining_time_but_cannot_stack_or_renew_during_war(self):
        s = self.s
        term, left = s["WC3Poc_AccordTerm"], s["WC3Poc_AccordLeft"]
        self.assertFalse(term(0, 0, 2, 1, True))
        self.assertTrue(self.sign(0, 0, 2, 1))
        self.assertTrue(self.sign(0, 0, 2, 2))
        s["WC3PocCouncilRounds"] = 14
        self.assertFalse(term(0, 0, 2, 1, True))
        s["WC3PocCouncilRounds"] = 15
        self.open = False
        self.assertFalse(term(0, 0, 2, 1, True))
        self.open = True
        s["WC3PocCoastalWar"][2] = 3
        self.assertFalse(term(0, 0, 2, 1, True))
        s["WC3PocCoastalWar"][2] = 0
        self.assertTrue(term(0, 0, 2, 1, True))
        self.assertEqual((left(2, 1, 1), left(2, 1, 2)), (15, 5))
        self.assertFalse(term(1, 1, 1, 1, True))
        self.assertEqual(self.payments, [(0, 70, 10), (0, 85, 12), (0, 70, 10)])
        s["WC3PocCouncilRounds"] = 20
        self.assertFalse(term(0, 0, 2, 2, True))  # Expired is a new signature.
        self.assertEqual(self.tariff(0, 3), 1)
        self.war(1, 2)
        self.assertEqual(self.tariff(0, 3), 0)

    def test_all_faction_pairs_have_distinct_reciprocal_treaty_slots(self):
        key=self.s["WC3Poc_AccordKey"]
        slots=set()
        for a in range(1,16):
            for b in range(a+1,16):
                for clause in (1,2):
                    value=key(a,b,clause)
                    self.assertNotIn(value,slots)
                    self.assertEqual(value,key(b,a,clause))
                    slots.add(value)
        self.assertEqual(len(slots),210)
        self.s["WC3PocAccordEnd"][key(1,11,1)]=29
        self.assertEqual(self.s["WC3Poc_AccordLeft"](2,3,1),0)
        self.s["WC3Poc_AccordTradeEnd"](2,3)
        self.assertEqual(self.s["WC3Poc_AccordLeft"](1,11,1),23)
