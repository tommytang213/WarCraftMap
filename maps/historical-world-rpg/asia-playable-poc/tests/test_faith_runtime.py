"""Exercise the production affiliation and influence JASS with fake game natives."""
from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SOURCE = Path(__file__).resolve().parents[1] / "src/faith.j"


class FaithRuntimeTests(unittest.TestCase):
    def setUp(self):
        fields = (
            "Faith FaithSupport FaithHost FaithShare FaithName FaithCap FaithReliefProfile FaithPatron "
            "FaithChangedAt FaithChanges FaithHistory CivicLevel PoliticalPressure PoliticalOwner "
            "FactionSeat FactionName CoastalWar Allegiance PortRespect FaithCivicGrant SchoolFundDonor FreePort FreeFormerFaction Steward Commonwealth CommonwealthTreasury CommonwealthMember"
        )
        self.s = {f"WC3Poc{field}": defaultdict(int) for field in fields.split()}
        for field, vals in {
            "FaithHost": {1: 1, 2: 2}, "FaithCap": {1: 11, 2: 12},
            "FaithReliefProfile": {1: 1, 2: 2},
            "FaithShare": {5: 55, 6: 40, 9: 20, 10: 50},
            "FaithName": {0: "None", 1: "Schools", 2: "Shrines"},
            "PoliticalOwner": {1: 1, 2: 2}, "FactionSeat": {1: 1, 2: 2},
            "FactionName": {1: "First", 2: "Second"}, "Allegiance": {0: 1},
            "PortRespect": {1: 15, 2: 5, 33: 12},
        }.items():
            self.s[f"WC3Poc{field}"].update(vals)
        self.gold, self.port, self.cmd, self.access = 20, 1, "-faith", True
        self.s.update(GetPlayerId=int, GetTriggerPlayer=lambda: 0, GetEventPlayerChatString=lambda: self.cmd,
                      WC3Poc_LocalPort=lambda p: self.port, I2S=str, IMaxBJ=max, IMinBJ=min,
                      ModuloInteger=lambda a, b: a % b, WC3PocCouncilRounds=4,
                      WC3PocPortCount=2, WC3PocFactionCount=2, WC3Poc_StoryCost=self.pay,
                      WC3Poc_PoliticalTradeOpen=lambda p, port: self.access, WC3Poc_Say=lambda *_: None)
        run_functions(self.s, [(SOURCE.with_name("commonwealth.j"), "WC3Poc_SchoolFundClear")] + [(SOURCE, "WC3Poc_" + n) for n in (
            "FaithInfluence", "FaithPercent", "FaithRelief", "FaithChange", "FaithSponsor", "FaithCivic", "FaithBoard", "FaithHistoryRead", "FaithPersonal", "FaithGrant", "FaithChat"
        )] + [(SOURCE.with_name("commonwealth.j"), "WC3Poc_Commonwealth" + n)
              for n in ("Capital", "Governs")])

    def pay(self, p, gold, lumber):
        if gold > self.gold:
            return False
        self.gold -= gold
        return True

    def chat(self, suffix):
        self.cmd = "-faith " + suffix
        self.s["WC3Poc_FaithChat"]()

    def test_two_networks_remain_distinct_and_influence_reacts(self):
        influence = self.s["WC3Poc_FaithInfluence"]
        self.assertEqual((influence(1), influence(2)), (93, 108))
        self.s["WC3PocCivicLevel"][1] = 2
        self.assertEqual(influence(1), 107)
        self.s["WC3PocPoliticalPressure"][1] = 5
        self.assertEqual(influence(1), 91)
        self.assertEqual(influence(2), 108)

    def test_ineligible_or_duplicate_grant_cannot_bill_and_does_not_convert(self):
        sponsor = self.s["WC3Poc_FaithSponsor"]
        self.assertFalse(sponsor(0, 0, 1, 1, True))
        self.gold = 90
        self.assertFalse(sponsor(0, 0, 2, 1, True))
        self.s["WC3PocCoastalWar"][1] = 2
        self.assertFalse(sponsor(0, 0, 1, 1, True))
        self.s["WC3PocCoastalWar"][1] = 0
        self.assertTrue(sponsor(0, 0, 1, 1, True))
        self.assertFalse(sponsor(0, 0, 1, 1, True))
        self.assertTrue(sponsor(0, 0, 1, 2, True))
        self.assertEqual(self.gold, 0)
        self.assertEqual(self.s["WC3PocFaith"][0], 0)
        self.assertEqual(self.s["WC3Poc_FaithInfluence"](1), 148)
        self.assertEqual(self.s["WC3Poc_FaithInfluence"](2), 163)

    def test_withdrawal_changes_only_its_own_faction_grant_without_refunds(self):
        s = self.s
        self.gold = 90
        self.access = False
        self.chat("sponsor 1")
        self.assertEqual(self.gold, 90)
        self.access = True
        self.chat("sponsor 1")
        self.chat("sponsor 2")
        s["WC3PocFaith"][0] = 1
        s["WC3PocFaithSupport"][0] = 2
        s["WC3PocFaithPatron"][9] = True
        self.access = False
        self.chat("withdraw 1")
        self.assertTrue(s["WC3PocFaithPatron"][5])
        self.access = True
        self.chat("withdraw 1")
        self.chat("withdraw 1")
        self.assertFalse(s["WC3PocFaithPatron"][5])
        self.assertTrue(s["WC3PocFaithPatron"][6])
        self.assertTrue(s["WC3PocFaithPatron"][9])
        self.assertEqual(self.gold, 0)
        self.assertEqual((s["WC3PocFaith"][0], s["WC3PocFaithSupport"][0]), (1, 2))
        self.assertEqual(s["WC3Poc_FaithInfluence"](1), 148)
        self.assertEqual(s["WC3Poc_FaithInfluence"](2), 163)

    def test_conversion_gates_cost_reputation_and_records_same_transition_once(self):
        self.chat("join")
        self.assertEqual((self.gold, self.s["WC3PocFaith"][0]), (10, 1))
        self.chat("support")
        self.assertEqual((self.gold, self.s["WC3PocFaithSupport"][0]), (5, 1))
        self.port = 2
        self.chat("switch")
        self.s["WC3PocCouncilRounds"] = 7
        self.chat("switch")
        self.assertEqual(self.s["WC3PocFaithChanges"][0], 1)
        self.assertEqual(self.s["WC3PocPortRespect"][2], 5)
        self.gold = 20
        self.chat("switch")
        self.chat("switch")
        self.assertEqual((self.gold, self.s["WC3PocFaith"][0], self.s["WC3PocFaithSupport"][0]), (10, 2, 0))
        self.assertEqual(self.s["WC3PocPortRespect"][2], 4)
        hist = self.s["WC3PocFaithHistory"]
        self.assertEqual([hist[k] for k in range(8, 15)], [2, 7, 1, 2, 2, 10, 1])

    def test_two_axes_and_hard_relief_cap_apply_only_to_configured_profile(self):
        percent, relief = self.s["WC3Poc_FaithPercent"], self.s["WC3Poc_FaithRelief"]
        self.s["WC3PocFaith"][0] = 1
        self.assertEqual(percent(0, 1), 0)
        self.s["WC3PocFaithSupport"][0] = 1
        self.assertEqual(percent(0, 1), 5)
        self.s["WC3PocFaithSupport"][0] = 2
        self.assertEqual(percent(0, 1), 7)
        self.s["WC3PocFaithShare"][5] = 9000  # Synthetic high-influence fixture for the cap only.
        self.assertEqual(percent(0, 1), 11)
        self.assertEqual(relief(0, 1, 200), 178)
        self.assertEqual(relief(0, 2, 200), 200)
        self.assertEqual(relief(0, 1, 1), 1)

    def test_public_grant_backs_both_networks_without_changing_personal_faith(self):
        s = self.s
        policy = s["WC3Poc_FaithCivic"]
        influence = s["WC3Poc_FaithInfluence"]
        s["WC3PocCommonwealthTreasury"][0] = 18
        old = influence(1), influence(2)
        self.assertFalse(policy(0, 0, 1, True))
        s["WC3PocFreePort"][0] = 1
        s["WC3PocFreeFormerFaction"][1] = 1
        s["WC3PocPoliticalOwner"][1] = 0
        s["WC3PocSteward"][1] = 1
        s["WC3PocAllegiance"][0] = 0
        s["WC3PocCommonwealth"][0] = True
        s["WC3PocFaith"][0] = 2
        self.assertFalse(policy(0, 0, 2, True))
        self.assertTrue(policy(0, 0, 1, True))
        self.assertFalse(policy(0, 0, 1, True))
        self.assertEqual((influence(1), influence(2)), (old[0] + 24, old[1] + 20))
        self.assertEqual((self.gold, s["WC3PocCommonwealthTreasury"][0], s["WC3PocFaith"][0]), (20, 9, 2))
        s["WC3PocPoliticalPressure"][1] = 5
        self.assertEqual((influence(1), influence(2)), (old[0] - 16, old[1]))
        s["WC3PocPoliticalPressure"][1] = 0
        s["WC3PocCommonwealth"][0] = False
        self.assertEqual((influence(1), influence(2)), old)
        s["WC3PocCommonwealth"][0] = True
        self.assertTrue(policy(0, 0, 1, False))
        self.assertEqual((influence(1), influence(2)), old)
        self.assertEqual(s["WC3PocCommonwealthTreasury"][0], 9)
