from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src" / "politics.j"


class PoliticsRuntimeTests(unittest.TestCase):
    def setup_war(self, defense=0, funds=12):
        fields = (
            "Allegiance PoliticalOwner CoastalWar FactionSeat FactionPower PoliticalDefense MarchCount FreePort FactionTitle "
            "FactionWarChest FactionCampaignGoal FactionExhaustion FrontStage FrontLandingX FrontLandingY FrontPostX FrontPostY CoastalBulletin "
            "PortName FactionName CoastalTruce PoliticalPressure PiracyRiskUntil PortRepairUntil PortRepairEpisode OccupationOwner OccupationChoice Privateer FactionRival MarketOffer OfferCap FactionSupplyReserve FactionTributeTo FactionTributeUntil PortRespect PirateBanUntil"
        )
        s = {f"WC3Poc{name}": defaultdict(int) for name in fields.split()}
        s.update(WC3PocPortCount=3, WC3PocFactionCount=2, WC3PocCouncilRounds=3,
                 GetPlayerId=lambda p: p, IMinBJ=min, IMaxBJ=max,
                 ModuloInteger=lambda a, b: a % b, I2S=str, WC3Poc_Say=lambda *_: None,
                 WC3Poc_StoryCost=lambda *_: True)
        notes = []
        s["WC3Poc_WorldAnnounce"] = notes.append
        s["WC3Poc_FlotillaBonus"] = lambda *_: 0
        s["WC3Poc_MarchKey"] = lambda f, port: (f - 1) * 32 + port
        s["WC3Poc_FlotillaDispatch"] = lambda *_: None
        s["WC3Poc_FlotillaClear"] = lambda *_: None
        s["WC3PocFactionLandService"] = defaultdict(int)
        s["WC3PocFactionSeaWinRecorded"] = defaultdict(bool)
        s["WC3Poc_AccordLeft"] = lambda *_: 0
        s["WC3Poc_AccordTradeEnd"] = lambda *_: None
        s["WC3Poc_ReserveMinute"] = lambda: None
        s["WC3PocLocalReserve"] = defaultdict(int)
        s["WC3PocReserveLastWave"] = defaultdict(int)
        s["WC3Poc_FrontRound"] = lambda *_: True
        s["WC3Poc_FrontClear"] = lambda *_: None
        s["WC3Poc_AlliedRelief"] = lambda *_: 0
        garrison = {3: defense}
        s["WC3Poc_GarrisonStrength"] = lambda p, f: garrison.get(p, 0)
        for name, values in {
            "Allegiance": {0: 1, 1: 2},
            "PoliticalOwner": {1: 1, 2: 2, 3: 2},
            "FactionSeat": {1: 1, 2: 2},
            "FactionPower": {1: 6},
            "FactionWarChest": {1: funds},
            "PoliticalDefense": {3: 3},
            "FrontLandingX": {3:64.,4:128.}, "FrontPostX": {3:384.,4:512.},
            "FactionTitle": {1: "Envoy"},
            "PortName": {1: "East Seat", 2: "West Seat", 3: "Peripheral Port"},
            "FactionName": {1: "East", 2: "West"},
            "FactionRival": {1: 2},
            "MarketOffer": {17: 8},
        }.items():
            s[f"WC3Poc{name}"].update(values)
        names = ("TradeRestriction", "PoliticalTradeOpen", "MarketClosedMessage", "JoinCommission", "ChooseWarGoal", "FactionWar",
                 "FactionPeace", "DemobilizeRice", "PetitionWar", "CampaignSupply", "TreatyPaymentRound", "PeaceTerms", "PoliticalMinute", "WarObjective")
        s["WC3Poc_CommonwealthRiceRound"] = lambda: None
        s["WC3Poc_OfficeVacate"] = lambda *_: None
        s["WC3Poc_OriginalTradeRestricted"] = lambda *_: False
        s["WC3PocWarSequence"] = 0
        s["WC3PocWarEpisode"] = defaultdict(int)
        run_functions(s, [(SRC.parent / "trade_access.j" if name in ("TradeRestriction","PoliticalTradeOpen","MarketClosedMessage") else SRC, f"WC3Poc_{name}") for name in names])
        return s, notes, garrison

    def test_autonomous_war_capture_truce_and_trade(self):
        s, notes, _ = self.setup_war()
        tick = s["WC3Poc_PoliticalMinute"]
        trade = s["WC3Poc_PoliticalTradeOpen"]
        tick()
        self.assertEqual(s["WC3PocFactionCampaignGoal"][1], 3)
        self.assertEqual(s["WC3Poc_WarObjective"](1), 3)
        self.assertEqual(s["WC3Poc_WarObjective"](2), 3)
        self.assertEqual(s["WC3Poc_WarObjective"](0), 0)
        self.assertFalse(trade(0, 3))
        self.assertTrue(trade(2, 3))  # Neutral trader.
        s["WC3PocPrivateer"].update({0: 1, 1: 1, 2: 3})
        for pressure in (3, 6):
            tick()
            self.assertEqual(s["WC3PocPoliticalPressure"][3], pressure)
            self.assertEqual(s["WC3PocPoliticalOwner"][3], 2)
        tick()
        self.assertEqual(s["WC3PocPoliticalOwner"][3], 1)
        self.assertEqual(s["WC3PocPiracyRiskUntil"][3], s["WC3PocCouncilRounds"] + 7)
        self.assertEqual(s["WC3PocPoliticalOwner"][2], 2)
        self.assertEqual(s["WC3PocFactionWarChest"][1], 7)
        self.assertEqual(s["WC3PocCoastalWar"][1], 0)
        self.assertEqual(s["WC3PocCoastalWar"][2], 0)
        self.assertEqual(s["WC3Poc_WarObjective"](1), 0)
        self.assertEqual(s["WC3Poc_WarObjective"](2), 0)
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 0)
        self.assertEqual([s["WC3PocPrivateer"][p] for p in range(3)], [0, 0, 3])
        self.assertTrue(trade(1, 3))
        for _ in range(8):
            tick()
        self.assertEqual(s["WC3PocCouncilRounds"], 15)
        self.assertEqual(s["WC3PocCoastalWar"][1], 0)
        self.assertEqual(len(notes), 3)

    def test_naval_pressure_alone_cannot_take_a_port(self):
        s, _, _ = self.setup_war()
        tick = s["WC3Poc_PoliticalMinute"]
        s["WC3Poc_FrontRound"] = lambda *_: False
        tick()
        for _ in range(4):
            tick()
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 9)
        self.assertEqual(s["WC3PocPoliticalOwner"][3], 2)
        s["WC3Poc_FrontRound"] = lambda *_: True
        tick()
        self.assertEqual(s["WC3PocPoliticalOwner"][3], 1)

    def test_garrison_prevents_attack_or_forces_exhaustion(self):
        s, notes, garrison = self.setup_war(defense=3)
        tick = s["WC3Poc_PoliticalMinute"]
        tick()
        self.assertEqual(s["WC3PocCoastalWar"][1], 0)
        self.assertEqual(notes, [])
        garrison[3] = 2
        s["WC3Poc_FactionWar"](1, 2)
        for _ in range(6):
            tick()
        self.assertEqual(s["WC3PocFactionExhaustion"][1], 6)
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 6)
        tick()
        self.assertEqual(s["WC3PocPoliticalOwner"][3], 2)
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 0)
        self.assertTrue(s["WC3Poc_PoliticalTradeOpen"](0, 3))

    def test_campaign_uses_donated_or_market_rice_and_recedes_without_supply(self):
        s, _, _ = self.setup_war()
        tick = s["WC3Poc_PoliticalMinute"]
        tick()
        s["WC3PocFactionSupplyReserve"][1] = 1
        s["WC3PocMarketOffer"][17] = 1
        tick()
        self.assertEqual(s["WC3PocFactionSupplyReserve"][1], 0)
        self.assertEqual(s["WC3PocMarketOffer"][17], 1)
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 3)
        tick()
        self.assertEqual(s["WC3PocMarketOffer"][17], 0)
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 6)
        tick()
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 5)
        self.assertEqual(s["WC3PocPoliticalOwner"][3], 2)


    def test_stationed_flotilla_advances_only_supplied_attacks(self):
        s, _, _ = self.setup_war()
        tick = s["WC3Poc_PoliticalMinute"]
        tick()
        s["WC3Poc_FlotillaBonus"] = lambda f, p: int(f == 1 and p == 3)
        s["WC3PocMarketOffer"][17] = 1
        tick()
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 4)
        tick()
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 3)

    def test_flotilla_bonus_requires_live_correct_unit_at_roadstead_and_clear_removes_it(self):
        flotilla = "packet"
        removed, orders = [], []
        s = {
            "WC3PocFactionCampaignGoal": {1: 3}, "WC3PocCoastalWar": {1: 2, 2: 1},
            "WC3PocPoliticalOwner": {3: 2}, "GetUnitCurrentOrder": lambda u: 0,
            "IssuePointOrder": lambda *order: orders.append(order),
            "WC3PocFactionFlotilla": {1: flotilla}, "WC3PocPortRoadsteadX": {3: 500.0},
            "WC3PocPortRoadsteadY": {3: 100.0}, "PLAYER_NEUTRAL_PASSIVE": 15,
            "Player": lambda p: p, "GetUnitTypeId": lambda u: 1,
            "GetWidgetLife": lambda u: 10, "GetOwningPlayer": lambda u: 15,
            "IsUnitHidden": lambda u: False, "IsUnitLoaded": lambda u: False,
            "GetUnitX": lambda u: 100.0, "GetUnitY": lambda u: 100.0,
            "RemoveUnit": removed.append,
        }
        run_functions(s, [(SRC, "WC3Poc_Flotilla" + name) for name in ("Live", "Bonus", "Clear", "Resume")])
        resume = s["WC3Poc_FlotillaResume"]
        self.assertEqual(s["WC3Poc_FlotillaBonus"](1, 3), 0)
        resume(1)
        self.assertEqual(orders, [(flotilla, "move", 500.0, 100.0)])
        s["GetUnitCurrentOrder"] = lambda u: 851986
        resume(1)
        s["GetUnitCurrentOrder"] = lambda u: 0
        s["WC3PocCoastalWar"][2] = 0
        resume(1)
        s["WC3PocCoastalWar"][2] = 1
        s["GetUnitX"] = lambda u: 400.0
        resume(1)
        self.assertEqual(len(orders), 1)
        self.assertEqual(s["WC3Poc_FlotillaBonus"](1, 3), 1)
        s["GetOwningPlayer"] = lambda u: 0
        self.assertEqual(s["WC3Poc_FlotillaBonus"](1, 3), 0)
        resume(1)
        self.assertEqual(len(orders), 1)
        s["WC3Poc_FlotillaClear"](1)
        self.assertEqual(removed, [])
        s["WC3PocFactionFlotilla"][1] = "campaign-owned"
        s["GetOwningPlayer"] = lambda u: 15
        s["WC3Poc_FlotillaClear"](1)
        s["WC3Poc_FlotillaClear"](1)
        self.assertEqual(removed, ["campaign-owned"])

    def test_closed_seat_denies_new_commission_and_all_paid_peace_terms(self):
        s, _, _ = self.setup_war()
        payments = []
        s["WC3Poc_StoryCost"] = lambda p, g, l: payments.append((p, g, l)) or True
        s["WC3PocAllegiance"][0] = 0
        s["WC3PocPortRespect"][1] = 8
        legacy_closed = {1}
        s["WC3Poc_OriginalTradeRestricted"] = lambda p, port: port in legacy_closed
        join, peace = s["WC3Poc_JoinCommission"], s["WC3Poc_PeaceTerms"]
        join(0, 0, 1)
        legacy_closed.clear()
        s["WC3PocPirateBanUntil"][1] = 4
        join(0, 0, 1)
        self.assertEqual((s["WC3PocAllegiance"][0], payments), (0, []))
        s["WC3PocPirateBanUntil"][1] = 3
        join(0, 0, 1)
        join(0, 0, 1)
        self.assertEqual((s["WC3PocAllegiance"][0], payments), (1, [(0,35,0)]))
        s["WC3PocCoastalWar"].update({1:2, 2:1})
        s["WC3PocFactionCampaignGoal"][2] = 1
        s["WC3PocFactionExhaustion"][2] = 2
        legacy_closed.add(1)
        for term in (1,2,3):
            peace(0, 0, 1, term)
        self.assertEqual(payments, [(0,35,0)])
        self.assertEqual(s["WC3PocCoastalWar"][1], 2)
        self.assertEqual(s["WC3PocFactionTributeTo"][1], 0)
        legacy_closed.clear()
        s["WC3PocPirateBanUntil"][1] = 4
        peace(0, 0, 1, 1)
        self.assertEqual(s["WC3PocCoastalWar"][1], 2)
        s["WC3PocCouncilRounds"] = 4
        peace(0, 0, 1, 1)
        self.assertEqual(s["WC3PocCoastalWar"][1], 0)
        self.assertEqual(payments, [(0,35,0),(0,95,10)])

    def test_peace_options_have_distinct_costs_terms_and_no_duplicate_debit(self):
        for term, expected_cost, duration in ((1, (95, 10), 8), (2, (145, 18), 16), (3, (55, 6), 8)):
            with self.subTest(term=term):
                s, _, _ = self.setup_war()
                payments = []
                s["WC3Poc_StoryCost"] = lambda p, g, l: payments.append((g, l)) or True
                tick = s["WC3Poc_PoliticalMinute"]
                tick()
                tick()
                s["WC3PocPortRespect"][34] = 8
                peace = s["WC3Poc_PeaceTerms"]
                peace(1, 1, 3, term)  # Wrong port.
                if term == 3:
                    peace(1, 1, 2, term)  # Still too early.
                    self.assertFalse(payments)
                tick()
                peace(1, 1, 2, term)
                peace(1, 1, 2, term)
                self.assertEqual(payments, [expected_cost])
                self.assertEqual(s["WC3PocCoastalTruce"][1], s["WC3PocCouncilRounds"] + duration)
                self.assertEqual(s["WC3PocFactionTributeTo"][2], 1 if term == 3 else 0)

    def test_tribute_only_transfers_existing_budget_for_six_rounds(self):
        s, _, _ = self.setup_war()
        s["WC3PocFactionTributeTo"][2] = 1
        s["WC3PocFactionTributeUntil"][2] = 9
        s["WC3PocFactionWarChest"].update({1: 12, 2: 9})
        transfer = s["WC3Poc_TreatyPaymentRound"]
        for round_no in range(4, 11):
            s["WC3PocCouncilRounds"] = round_no
            transfer()
        self.assertEqual(s["WC3PocFactionWarChest"][1], 18)
        self.assertEqual(s["WC3PocFactionWarChest"][2], 3)
        self.assertEqual(s["WC3PocFactionTributeTo"][2], 0)

    def test_local_piracy_ban_expires_and_does_not_follow_the_captain(self):
        s, _, _ = self.setup_war()
        s["WC3PocPirateBanUntil"][2 * 32 + 3] = 12
        s["WC3PocCouncilRounds"] = 11
        trade = s["WC3Poc_PoliticalTradeOpen"]
        self.assertFalse(trade(2, 3))
        self.assertTrue(trade(2, 2))
        self.assertTrue(trade(1, 3))
        s["WC3PocCouncilRounds"] = 12
        self.assertTrue(trade(2, 3))

    def test_envoy_petition_respects_treaties_authority_and_cost(self):
        s, _, garrison = self.setup_war()
        petition = s["WC3Poc_PetitionWar"]
        charges = []
        s["WC3Poc_StoryCost"] = lambda p, gold, lumber: charges.append((p, gold, lumber)) is None
        s["WC3PocPortRespect"][1] = 12
        s["WC3PocCouncilRounds"] = 4
        self.assertFalse(petition(0, 0, 3))
        self.assertFalse(petition(2, 2, 1))
        s["WC3PocCoastalTruce"][2] = 4
        self.assertFalse(petition(0, 0, 1))
        s["WC3PocCoastalTruce"][2] = 0
        s["WC3Poc_AccordLeft"] = lambda *_: 4
        self.assertFalse(petition(0, 0, 1))
        s["WC3Poc_AccordLeft"] = lambda *_: 0
        garrison[3] = 3
        self.assertFalse(petition(0, 0, 1))
        garrison[3] = 0
        s["WC3PocFactionWarChest"][1] = 11
        self.assertFalse(petition(0, 0, 1))
        s["WC3PocFactionWarChest"][1] = 12
        self.assertEqual(charges, [])
        pay = s["WC3Poc_StoryCost"]
        s["WC3Poc_StoryCost"] = lambda *_: False
        self.assertFalse(petition(0, 0, 1))
        self.assertEqual(s["WC3PocCoastalWar"][1], 0)
        s["WC3Poc_StoryCost"] = pay
        self.assertTrue(petition(0, 0, 1))
        self.assertFalse(petition(0, 0, 1))
        self.assertEqual(charges, [(0, 55, 10)])
        self.assertEqual((s["WC3PocCoastalWar"][1], s["WC3PocCoastalWar"][2]), (2, 1))
        self.assertEqual(s["WC3PocFactionCampaignGoal"][1], 3)
        self.assertEqual(s["WC3PocPoliticalOwner"][3], 2)

    def test_equal_target_prefers_road_and_no_flotilla_aid_is_credited(self):
        s, _, _ = self.setup_war()
        s["WC3PocPortCount"] = 4
        s["WC3PocPoliticalOwner"][4] = 2
        s["WC3PocPoliticalDefense"][4] = 3
        s["WC3PocPortName"][4] = "Road port"
        calls = []
        s["WC3Poc_FlotillaDispatch"] = lambda f, port: calls.append(("dispatch", f, port))
        s["WC3Poc_FlotillaBonus"] = lambda f, port: calls.append(("bonus", f, port)) or 1
        choose = s["WC3Poc_ChooseWarGoal"]
        self.assertEqual(choose(1, 2), 3)
        s["WC3PocMarchCount"][4] = 5
        self.assertEqual(choose(1, 2), 4)
        s["WC3PocPoliticalDefense"][4] = 4
        self.assertEqual(choose(1, 2), 3)
        s["WC3PocPoliticalDefense"][4] = 3
        s["WC3Poc_FactionWar"](1, 2)
        self.assertEqual(s["WC3PocFactionCampaignGoal"][1], 4)
        s["WC3Poc_PoliticalMinute"]()
        self.assertEqual(calls, [])
        self.assertEqual(s["WC3PocPoliticalPressure"][4], 3)
        self.assertEqual(s["WC3PocPoliticalOwner"][4], 2)

    def test_truce_returns_only_unused_rice_to_the_original_owning_seat(self):
        s, notes, _ = self.setup_war()
        s["WC3Poc_FactionWar"](1,2)
        s["WC3PocFactionSupplyReserve"].update({1:3,2:2})
        s["WC3PocMarketOffer"].update({17:8,33:1})
        s["WC3PocOfferCap"].update({17:10,33:8})
        s["WC3PocPoliticalOwner"][2] = 3  # No benefit to a new controller.
        self.assertTrue(s["WC3Poc_CampaignSupply"](1))
        self.assertTrue(s["WC3Poc_CampaignSupply"](1))
        self.assertEqual(s["WC3PocMarketOffer"][17],8)
        s["WC3Poc_FactionPeace"](1,2)
        self.assertEqual([s["WC3PocFactionSupplyReserve"][k] for k in (1,2)],[0,0])
        self.assertEqual([s["WC3PocMarketOffer"][k] for k in (17,33)],[9,1])
        s["WC3Poc_FactionPeace"](1,2)
        self.assertEqual(s["WC3PocMarketOffer"][17],9)
        self.assertEqual(sum("returned to market" in note for note in notes),1)

    def test_demobilization_cannot_overfill_or_pay_twice(self):
        s, notes, _ = self.setup_war()
        s["WC3Poc_FactionWar"](1,2)
        s["WC3PocFactionSupplyReserve"].update({1:3,2:2})
        s["WC3PocMarketOffer"].update({17:9,33:7})
        s["WC3PocOfferCap"].update({17:10,33:8})
        before = dict(s["WC3PocFactionWarChest"])
        s["WC3Poc_FactionPeace"](2,1)
        s["WC3Poc_FactionPeace"](1,2)
        self.assertEqual([s["WC3PocFactionSupplyReserve"][k] for k in (1,2)],[0,0])
        self.assertEqual([s["WC3PocMarketOffer"][k] for k in (17,33)],[10,8])
        self.assertEqual(dict(s["WC3PocFactionWarChest"]),before)
        self.assertEqual(sum("returned to market" in note for note in notes),2)

    def test_war_brief_reports_actual_funding_and_live_inland_defenders(self):
        s, _, _ = self.setup_war(funds=12)
        s["WC3Poc_PoliticalMinute"]()
        output, seen = [], []
        s.update(WC3Poc_Say=lambda p,line:output.append((p,line)),
                 WC3Poc_FrontStatus=lambda stage,overland:f"stage {stage}",
                 WC3PocFactionFlotilla=defaultdict(lambda:None),
                 WC3Poc_FrontGarrison=lambda port,owner:(seen.append((port,owner)) or 1))
        run_functions(s,[(SRC,"WC3Poc_DefensiveObjective"),(SRC,"WC3Poc_WarBrief")])
        brief=s["WC3Poc_WarBrief"]
        s["WC3PocFrontStage"][1]=3
        s["WC3PocFactionWarChest"][1]=5
        brief(1,2)
        self.assertEqual(seen,[(3,2)])
        self.assertTrue(any("funds only 2 more rounds" in line for _,line in output))
        self.assertTrue(any("Assign relief with a supplied local company." in line for _,line in output))
        self.assertTrue(any("block the occupation count" in line for _,line in output))
        self.assertFalse(any("column holds the post" in line for _,line in output))
        output.clear()
        s["WC3Poc_FrontGarrison"]=lambda *_:0
        brief(0,1)
        self.assertTrue(any("another supplied, unopposed council round" in line for _,line in output))
        self.assertTrue(any("Assign an assault with a supplied local company." in line for _,line in output))
        self.assertEqual(s["WC3PocFactionWarChest"][1],5)
        self.assertFalse(any("-route defense" in line for _,line in output))
        output.clear()
        s["WC3PocPortCount"] = 4
        s["WC3PocPoliticalOwner"][4] = 1
        s["WC3PocPortName"][4] = "Friendly Port"
        s["WC3PocFactionCampaignGoal"][2] = 4
        s["WC3PocFrontStage"][2] = 2
        brief(0,1)
        self.assertIn((0,"Separate defensive front at Friendly Port: use -route defense for its inland post."),output)

    def test_council_does_not_petition_against_a_port_without_a_front(self):
        s, notices, _ = self.setup_war()
        s["WC3PocPortCount"] = 5
        s["WC3PocPoliticalOwner"][5] = 2
        s["WC3PocPoliticalDefense"][5] = 0  # Cheapest, but no inland post.
        choose = s["WC3Poc_ChooseWarGoal"]
        self.assertEqual(choose(1,2),3)
        s["WC3PocFrontPostX"][3] = s["WC3PocFrontLandingX"][3]
        self.assertEqual(choose(1,2),0)
        s["WC3PocCouncilRounds"] = 4
        s["WC3PocPortRespect"][1] = 12
        calls = []
        s["WC3Poc_StoryCost"] = lambda *args:(calls.append(args) or True)
        self.assertFalse(s["WC3Poc_PetitionWar"](0,0,1))
        self.assertEqual((notices,calls),([],[]))
        s["WC3PocFrontPostX"][3] = 384.
        s["WC3PocPoliticalOwner"][1] = 0
        self.assertEqual(choose(1,2),0)
