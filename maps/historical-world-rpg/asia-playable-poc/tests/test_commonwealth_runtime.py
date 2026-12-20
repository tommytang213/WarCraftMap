from collections import defaultdict
import json
from port_catalog import compile_polity_forms
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/commonwealth.j"


class CommonwealthTests(unittest.TestCase):
    def setUp(self):
        self.s = {f"WC3Poc{k}": defaultdict(int, d) for k, d in {
            "FreePort": {0: 4}, "FreeFormerFaction": {4: 1}, "PoliticalOwner": {},
            "Steward": {4: 1}, "Allegiance": {}, "Commonwealth": {}, "CommonwealthTreasury": {}, "FaithCivicGrant": {}, "SchoolFundDonor": {},
            "CommonwealthAutoRice": {}, "CommonwealthAutoRepair": {}, "CommonwealthReliefRound": {}, "CommonwealthMember": {}, "CommonwealthForm": {}, "PirateCharter": {}, "HavenPort": {}, "PirateInfamy": {}, "PiratePrizeCases": {}, "PiratePrizeProceeds": {},
            "PolityFormName": {1: "Harbor Council",2:"Merchant League",3:"Public Granary Compact"},
            "PolityFormLevy": {1:2,2:1,3:3}, "PolityFormCap": {1:18,2:14,3:24},
            "PolityFormRice": {1:2,2:2,3:3}, "PolityFormRiceCost": {1:3,2:2,3:3},
            "PolityFormRecognitionRounds": {1:12,2:18,3:12}, "PolityFormRepairGold": {1:6,2:8,3:8},
            "FactionSeat": {2: 8}, "RecognitionUntil": {}, "CoastalWar": {}, "PoliticalPressure": {}, "FreeReserve": {},
            "PortName": {3: "Wenzhou", 4: "Hangzhou", 8: "Manila"}, "PirateBanUntil": {}, "CivicLevel": {4: 3}, "PortRespect": {4: 16},
            "OfferCap": {65: 5}, "MarketOffer": {65: 2},
        }.items()}
        self.charges = []
        self.s.update(WC3PocFactionCount=4, WC3PocPolityFormCount=3, WC3PocCouncilRounds=10, WC3Poc_Say=lambda *_: None,
                      I2S=str, Player=int, IMaxBJ=max, IMinBJ=min, WC3Poc_PoliticalTradeOpen=lambda *_: True,
                      WC3Poc_StoryCost=lambda *args: self.charges.append(args) or True)
        self.s["WC3Poc_OfficeVacate"] = lambda *_: None
        self.s["WC3PocPortCount"]=11
        run_functions(self.s, [(SRC, f"WC3Poc_Commonwealth{name}") for name in
                              ("Capital", "Governs", "Federate", "Secede", "Close", "Found", "Amend", "Levy", "Relief", "PortsOpen", "RiceMove", "RiceTransfer", "RiceOrders", "RiceRound")] + [(SRC, "WC3Poc_SchoolFundClear")] + [(SRC, "WC3Poc_"+n) for n in ("RecognitionLeft", "RecognitionTariff", "RecognitionSign")])
        self.found = lambda p,i,port: self.s["WC3Poc_CommonwealthFound"](p,i,port,1,False)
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

    def test_original_trade_closures_gate_founding_federation_and_rice_release(self):
        closed = {4}
        self.s["WC3Poc_PoliticalTradeOpen"] = lambda p, port: port not in closed
        self.found(0, 0, 4)
        self.assertFalse(self.s["WC3PocCommonwealth"][0])
        self.assertEqual(self.charges, [])
        closed.clear()
        self.s["WC3PocPoliticalPressure"][4] = 5
        self.found(0, 0, 4)
        self.assertEqual(self.charges, [])
        self.s["WC3PocPoliticalPressure"][4] = 0
        self.found(0, 0, 4)
        self.cash[0] = 12
        self.s["WC3PocPoliticalOwner"][3] = 2
        self.s["WC3PocSteward"][3] = 1
        self.s["WC3PocCivicLevel"][3] = 2
        self.s["WC3PocPortRespect"][3] = 14
        closed.update({3, 4})
        self.s["WC3Poc_CommonwealthFederate"](0, 0, 3)
        self.relief(0, 0, 4)
        self.assertEqual(self.charges, [(0, 185, 40)])
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 2)
        self.assertEqual((self.cash[0], self.s["WC3PocMarketOffer"][65],
                          self.s["WC3PocCommonwealthReliefRound"][0]), (12, 2, 0))
        closed.clear()
        self.s["WC3Poc_CommonwealthFederate"](0, 0, 3)
        self.relief(0, 0, 4)
        self.assertEqual(self.s["WC3PocCommonwealthMember"][0], 3)
        self.assertEqual((self.cash[0], self.s["WC3PocMarketOffer"][65]), (6, 4))

    def test_closed_port_does_not_transfer_new_credits_to_shared_treasury(self):
        self.found(0, 0, 4)
        self.cash[0] = 4
        self.s["WC3Poc_PoliticalTradeOpen"] = lambda p, port: (p, port) != (0,4)
        self.assertEqual((self.levy(4, 9), self.cash[0]), (9,4))
        self.s["WC3Poc_PoliticalTradeOpen"] = lambda p, port: True
        self.assertEqual((self.levy(4, 9), self.cash[0]), (7,6))

    def test_levy_conserves_income_and_stops_at_capacity(self):
        self.assertEqual(self.levy(4, 9), 9)
        self.found(0, 0, 4)
        for _ in range(8):
            self.assertEqual(self.levy(4, 9), 7)
        self.assertEqual(self.levy(4, 1), 0)
        self.assertEqual(self.levy(4, 9), 8)
        self.assertEqual(self.cash[0], 18)
        self.assertEqual(self.levy(4, 9), 9)
        self.s["WC3PocFaithCivicGrant"][0] = True
        self.s["WC3Poc_CommonwealthClose"](0)
        self.assertFalse(self.s["WC3PocFaithCivicGrant"][0])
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

    def test_recognition_reciprocal_only_for_exact_parties_and_while_live(self):
        g = self.s
        g["WC3PocPoliticalOwner"].update({8:2, 9:2, 5:3})
        g["WC3PocAllegiance"][1] = 2
        g["WC3PocAllegiance"][2] = 3
        g["WC3PocPortRespect"][8] = 8
        sign, tariff = g["WC3Poc_RecognitionSign"], g["WC3Poc_RecognitionTariff"]
        sign(0, 0, 8)
        self.assertEqual(self.charges, [])
        self.found(0, 0, 4)
        sign(0, 0, 9)
        sign(0, 0, 8)
        sign(0, 0, 8)
        self.assertEqual(self.charges, [(0,185,40),(0,28,4)])
        self.assertEqual([tariff(0,9),tariff(1,4),tariff(0,5),tariff(2,4)], [1,1,0,0])
        g["WC3PocCoastalWar"][2] = 3
        self.assertEqual(tariff(0,9),0)
        g["WC3PocCoastalWar"][2] = 0
        self.assertEqual(tariff(0,9),1)
        g["WC3PocCouncilRounds"] = 22
        self.assertEqual(tariff(1,4),0)
        sign(0, 0, 8)
        g["WC3Poc_CommonwealthClose"](0)
        self.found(0, 0, 4)
        self.assertEqual(tariff(0,9),0)

    def test_form_catalog_and_shared_charter_economic_choices(self):
        doc=json.loads((SRC.parents[1]/"scenario/polity-forms.json").read_text())
        self.assertIn(b"WC3PocPolityFormCap[3] = 24",compile_polity_forms(doc,SRC.read_bytes()))
        for invalid in (dict(cap=8), dict(recognitionRounds=25), dict(recognitionRounds=True), dict(tradeRevenue=2), dict(repairGold=5)):
            with self.assertRaises(ValueError):
                compile_polity_forms([*doc[:2],dict(doc[-1],**invalid)],SRC.read_bytes())
        self.assertIn(b"WC3PocPolityFormRecognitionRounds[2] = 18",compile_polity_forms(doc,SRC.read_bytes()))
        for form,outcome in ((1,(7,2,6)),(2,(8,2,4)),(3,(6,3,9))):
            with self.subTest(form=form):
                self.setUp()
                g=self.s
                f=g["WC3Poc_CommonwealthFound"]
                f(0,0,4,0,False)
                self.assertEqual(self.charges,[])
                f(0,0,4,form,False)
                f(0,0,4,1,False)
                self.assertEqual(self.charges,[(0,185,40)])
                self.assertEqual(g["WC3PocCommonwealthForm"][0],form)
                self.assertEqual(self.levy(4,9),outcome[0])
                self.cash[0]=12
                self.relief(0,0,4)
                self.assertEqual(g["WC3PocMarketOffer"][65],2+outcome[1])
                self.assertEqual(self.cash[0],12-outcome[2])

    def test_pirate_charter_reuses_governance_but_needs_real_prizes_and_extra_recognition(self):
        g=self.s
        f=g["WC3Poc_CommonwealthFound"]
        g["WC3PocPortRespect"][4]=14
        g["WC3PocHavenPort"][0]=7
        g["WC3PocPirateInfamy"][0]=7
        g["WC3PocPiratePrizeCases"][0]=2
        g["WC3PocPiratePrizeProceeds"][0]=44
        f(0,0,4,2,True)
        self.found(0,0,4)
        self.assertEqual(self.charges,[])
        g["WC3PocPiratePrizeProceeds"][0]=45
        f(0,0,4,2,True)
        self.assertTrue(g["WC3PocPirateCharter"][0])
        self.assertTrue(g["WC3Poc_CommonwealthGoverns"](0,4))
        self.assertEqual(g["WC3PocCommonwealthForm"][0],2)
        g["WC3PocPoliticalOwner"][8]=2
        g["WC3PocPortRespect"][8]=11
        g["WC3Poc_RecognitionSign"](0,0,8)
        self.assertEqual(len(self.charges),1)
        g["WC3PocPortRespect"][8]=12
        g["WC3Poc_RecognitionSign"](0,0,8)
        self.assertEqual(len(self.charges),2)

    def test_rice_transfer_conserves_actual_stock_and_shares_the_relief_window(self):
        s=self.s
        self.found(0,0,4)
        s["WC3PocCommonwealthMember"][0]=3
        s["WC3PocFreeFormerFaction"][3]=2
        s["WC3PocSteward"][3]=1
        s["WC3PocOfferCap"][49]=5
        s["WC3PocMarketOffer"][49]=3
        self.cash[0]=10
        transfer=s["WC3Poc_CommonwealthRiceTransfer"]
        s["WC3PocPoliticalPressure"][3]=5
        transfer(0,0,4)
        self.assertEqual((s["WC3PocMarketOffer"][49],s["WC3PocMarketOffer"][65],self.cash[0]),(3,2,10))
        s["WC3PocPoliticalPressure"][3]=0
        transfer(0,0,4)
        self.assertEqual((s["WC3PocMarketOffer"][49],s["WC3PocMarketOffer"][65],self.cash[0]),(2,3,9))
        transfer(0,0,3)
        self.relief(0,0,4)
        self.assertEqual((s["WC3PocMarketOffer"][49],s["WC3PocMarketOffer"][65],self.cash[0]),(2,3,9))
        s["WC3PocCouncilRounds"]=11
        transfer(0,0,3)
        self.assertEqual((s["WC3PocMarketOffer"][49],s["WC3PocMarketOffer"][65],self.cash[0]),(3,2,8))

    def test_member_standing_rice_orders_run_through_player_command_and_council_tick(self):
        s = self.s
        self.found(0, 0, 4)
        s["WC3PocCommonwealthMember"][0] = 3
        s["WC3PocFreeFormerFaction"][3] = 2
        s["WC3PocSteward"][3] = 1
        s["WC3PocOfferCap"][49] = 5
        s["WC3PocMarketOffer"][49] = 0
        s["WC3PocMarketOffer"][65] = 5
        self.cash[0] = 4
        self.last_command = "-pact granary auto on"
        self.local_port = 3
        s.update(WC3PocFactionCount=0, WC3Poc_TreatyPaymentRound=lambda: None,
                 WC3Poc_ReserveMinute=lambda: None, GetTriggerPlayer=lambda: 0,
                 GetPlayerId=int, GetEventPlayerChatString=lambda: self.last_command,
                 WC3Poc_LocalPort=lambda _: self.local_port,
                 SubString=lambda text,a,b: text[a:b], S2I=int, StringLength=len,
                 ModuloInteger=lambda a,b: a%b)
        def wrong_route(*_):
            self.fail("the granary command or neutral timer took an unrelated politics route")
        for handler in ("PoliticsBoard AccordSign AccordTerm PetitionWar AllianceSign AllianceRenew AllianceWithdraw "
                        "ChooseOrigin FreePortAction JoinCommission ResignCommission FortifyPort PeaceTerms LetterIssue LetterStatus "
                        "FactionPeace CampaignSupply MarchKey FlotillaBonus FrontRound GarrisonStrength "
                        "AlliedRelief WorldAnnounce FactionWar").split():
            s["WC3Poc_" + handler] = wrong_route
        run_functions(s, [(SRC.with_name("politics.j"), "WC3Poc_" + name)
                          for name in ("PoliticsChat", "PoliticalMinute")])
        chat, tick = s["WC3Poc_PoliticsChat"], s["WC3Poc_PoliticalMinute"]
        report = lambda: (s["WC3PocMarketOffer"][49], s["WC3PocMarketOffer"][65], self.cash[0])
        tick()
        chat()
        self.assertFalse(s["WC3PocCommonwealthAutoRice"][0])
        self.local_port = 4
        chat()
        self.assertTrue(s["WC3PocCommonwealthAutoRice"][0])
        self.assertEqual(report(), (0, 5, 4))
        s["WC3PocPoliticalPressure"][3] = 5
        tick()
        self.assertEqual(report(), (0, 5, 4))
        self.assertTrue(s["WC3PocCommonwealthAutoRice"][0])
        s["WC3PocPoliticalPressure"][3] = 0
        closed = {4}
        s["WC3Poc_PoliticalTradeOpen"] = lambda _, port: port not in closed
        tick()
        self.assertEqual(report(), (0, 5, 4))
        closed.clear()
        tick()
        self.assertEqual(report(), (1, 4, 3))  # Preserve the treasury reserve.
        s["WC3Poc_CommonwealthRiceTransfer"](0, 0, 3)
        self.assertEqual(report(), (1, 4, 3))  # Manual shares the same window.
        self.cash[0] = 10
        tick()
        self.assertEqual(report(), (2, 3, 9))  # Supply to 2, not a full market.
        tick()
        self.assertEqual(report(), (2, 3, 9))
        self.last_command = "-pact granary auto off"
        self.local_port = 0  # Can cancel from sea; can't enable there.
        chat()
        s["WC3PocMarketOffer"][49] = 0
        tick()
        self.assertEqual(report(), (0, 3, 9))

    def test_standing_orders_never_inherit_a_released_port(self):
        s = self.s
        self.found(0, 0, 4)
        s["WC3PocCommonwealthMember"][0] = 3
        s["WC3PocFreeFormerFaction"][3] = 2
        s["WC3PocSteward"][3] = 1
        s["WC3PocOfferCap"][49] = 5
        s["WC3PocMarketOffer"][65] = 2  # Even a full treasury can't strip the capital.
        self.cash[0] = 10
        order, tick = s["WC3Poc_CommonwealthRiceOrders"], s["WC3Poc_CommonwealthRiceRound"]
        order(0, 0, 4, True)
        tick()
        self.assertEqual((s["WC3PocMarketOffer"][49], self.cash[0]), (0, 10))
        s["WC3Poc_CommonwealthSecede"](0, 0, 3)
        self.assertFalse(s["WC3PocCommonwealthAutoRice"][0])
        s["WC3PocCommonwealthMember"][0] = 3
        s["WC3PocFreeFormerFaction"][3] = 2
        s["WC3PocPoliticalOwner"][3] = 0
        order(0, 0, 4, True)
        s["WC3PocSteward"][3] = 2
        tick()
        self.assertFalse(s["WC3PocCommonwealthAutoRice"][0])
        self.assertEqual((s["WC3PocMarketOffer"][49], self.cash[0]), (0, 10))

    def test_charter_amendment_preserves_funds_deadlines_and_recognition(self):
        s=self.s
        self.found(0,0,4)
        self.cash[0]=15
        s["WC3PocCommonwealthMember"][0]=3
        s["WC3PocSteward"][3]=1
        s["WC3PocFreeFormerFaction"][3]=2
        s["WC3PocCommonwealthReliefRound"][0]=11
        s["WC3PocRecognitionUntil"][2]=21
        amend=s["WC3Poc_CommonwealthAmend"]
        self.assertFalse(amend(0,0,3,3))
        self.assertFalse(amend(0,0,4,1))
        self.assertFalse(amend(0,0,4,4))
        self.assertFalse(amend(0,0,4,2))  # No dropping gold to fit the new cap.
        s["WC3PocPoliticalPressure"][4]=5
        self.assertFalse(amend(0,0,4,3))
        s["WC3PocPoliticalPressure"][4]=0
        self.assertEqual(len(self.charges),1)
        self.assertTrue(amend(0,0,4,3))
        self.assertEqual(self.charges,[(0,185,40),(0,70,12)])
        self.assertEqual(s["WC3PocCommonwealthMember"][0],3)
        self.assertEqual(s["WC3PocCommonwealthForm"][0],3)
        self.assertEqual(s["WC3PocCommonwealthReliefRound"][0],11)
        self.assertEqual(s["WC3PocRecognitionUntil"][2],21)
        self.relief(0,0,4)
        self.assertEqual(self.cash[0],15)
        self.assertEqual(self.levy(4,9),6)
        self.assertEqual(self.cash[0],18)
        self.assertFalse(amend(0,0,4,3))
        self.assertFalse(s["WC3PocPirateCharter"][0])

    def test_standing_reconstruction_reserves_and_authority(self):
        s = self.s
        s["WC3Poc_CommonwealthFound"](0,0,4,2,False)
        s["WC3PocSteward"][3] = 1
        s["WC3PocCommonwealthMember"][0] = 3
        s["WC3PocFreeFormerFaction"][3] = 2
        s["WC3PocCivicLevel"][3] = 2
        s["WC3PocMarketOffer"][54] = 2
        s["WC3PocMarketOffer"][70] = 3
        s["WC3PocPortRepairUntil"] = {3: 13, 4: 13}
        s["WC3PocPortCount"] = 11
        s["GetPlayerId"] = int
        run_functions(s, [(SRC.with_name("civic.j"), "WC3Poc_" + fn) for fn in
                          ("CivicCanRebuild", "CivicPublicRepairCommit",
                           "CivicPublicRepairOrder", "CivicPublicRepairRound")])
        order, tick = s["WC3Poc_CivicPublicRepairOrder"], s["WC3Poc_CivicPublicRepairRound"]
        self.cash[0] = 13
        tick()
        order(0, 0, 3, True)
        self.assertFalse(s["WC3PocCommonwealthAutoRepair"][0])
        order(0, 0, 4, True)
        self.assertTrue(s["WC3PocCommonwealthAutoRepair"][0])
        s["WC3PocPoliticalPressure"][3] = 5
        tick()
        s["WC3PocPoliticalPressure"][3] = 0
        self.cash[0] = 12
        tick()
        self.cash[0] = 13
        s["WC3PocMarketOffer"][54] = 1
        tick()
        s["WC3PocMarketOffer"][54] = 2
        s["WC3PocCouncilRounds"] = 12
        tick()
        self.assertEqual((self.cash[0], s["WC3PocMarketOffer"][54]), (13, 2))
        s["WC3PocCouncilRounds"] = 10
        tick()
        tick()
        self.assertEqual((self.cash[0], s["WC3PocMarketOffer"][54]), (5, 1))
        self.assertEqual(s["WC3PocPortRepairUntil"], {3: 10, 4: 13})
        self.assertEqual(s["WC3PocMarketOffer"][70], 3)
        s["WC3Poc_CommonwealthSecede"](0, 0, 3)
        self.assertFalse(s["WC3PocCommonwealthAutoRepair"][0])
        self.assertEqual(self.charges, [(0, 185, 40)])

    def test_public_repair_spends_shared_funds_and_real_local_timber_once(self):
        s = self.s
        s["WC3Poc_CommonwealthFound"](0,0,4,2,False)
        s["WC3PocSteward"][3] = 1
        s["WC3PocCommonwealthMember"][0] = 3
        s["WC3PocFreeFormerFaction"][3] = 2
        s["WC3PocCivicLevel"][3] = 2
        s["WC3PocMarketOffer"][54] = 1
        s["WC3PocMarketOffer"][70] = 2
        s["WC3PocPortRepairUntil"] = {3:13,4:0}
        s["WC3PocPortCount"] = 11
        s["GetPlayerId"] = int
        run_functions(s,[(SRC.with_name("civic.j"),"WC3Poc_"+fn) for fn in
                        ("CivicCanRebuild","CivicPublicRepairCommit","CivicRebuildPublic")])
        repair = s["WC3Poc_CivicRebuildPublic"]
        self.cash[0] = 7
        self.assertFalse(repair(0,3))
        self.cash[0] = 8
        self.assertFalse(repair(0,4))
        self.assertFalse(repair(1,3))
        s["WC3PocPoliticalPressure"][3] = 5
        self.assertFalse(repair(0,3))
        s["WC3PocPoliticalPressure"][3] = 0
        s["WC3PocMarketOffer"][54] = 0
        self.assertFalse(repair(0,3))
        self.assertEqual(self.cash[0],8)
        s["WC3PocMarketOffer"][54] = 1
        self.assertTrue(repair(0,3))
        self.assertFalse(repair(0,3))
        self.assertEqual(s["WC3PocPortRepairUntil"][3],10)
        self.assertEqual(self.cash[0],0)
        self.assertEqual((s["WC3PocMarketOffer"][54],s["WC3PocMarketOffer"][70]),(0,2))
        self.assertEqual(self.charges,[(0,185,40)])

    def test_merchant_league_recognition_changes_real_quotes_without_rewriting_existing_terms(self):
        s = self.s
        s["WC3PocPoliticalOwner"][8] = 2
        s["WC3PocPortRespect"][8] = 8
        k = 8*16+4
        for field, data in {
            "OfferPrice":{k:12},"OfferCap":{k:5},"MarketOffer":{k:4},"MarketDemand":{},
            "DemandCap":{},"GazetteAskNow":{},"PiracyRiskUntil":{},
        }.items():
            s.setdefault("WC3Poc"+field, defaultdict(int)).update(data)
        s.update(WC3PocMarketGoods=6, WC3Poc_AccordTariff=lambda *_:0)
        run_functions(s, [(SRC.parent/"market.j", "WC3Poc_"+n) for n in
                          ("MarketPressureAtLevels", "MarketPressureAtStock","BuyPriceAtLevels", "BuyPriceAtStock","MarketLotEstimate")])
        quote = lambda:s["WC3Poc_MarketLotEstimate"](0,8,4,3)
        self.found(0,0,4)
        sign, amend = s["WC3Poc_RecognitionSign"],s["WC3Poc_CommonwealthAmend"]
        base = quote()
        sign(0,0,8)
        self.assertEqual(quote(),base-3)
        self.assertEqual(s["WC3PocRecognitionUntil"][2],22)
        self.assertTrue(amend(0,0,4,2))
        sign(0,0,8)
        self.assertEqual(s["WC3PocRecognitionUntil"][2],22)
        s["WC3PocCouncilRounds"] = 22
        self.assertEqual(quote(),base)
        sign(0,0,8)
        self.assertEqual(s["WC3PocRecognitionUntil"][2],40)
        self.assertTrue(amend(0,0,4,1))
        s["WC3PocCouncilRounds"] = 34
        self.assertEqual(quote(),base-3)
        s["WC3PocCoastalWar"][2] = 3
        self.assertEqual(quote(),base)
        s["WC3PocCoastalWar"][2] = 0
        self.assertEqual(quote(),base-3)
        s["WC3PocCouncilRounds"] = 40
        self.assertEqual(quote(),base)
        self.assertEqual(self.charges,[(0,185,40),(0,28,4),(0,70,12),(0,28,4),(0,70,12)])

    def test_council_repair_price_applies_to_manual_and_delegated_repair(self):
        s = self.s
        self.found(0,0,4)
        s["WC3PocSteward"][3] = 1
        s["WC3PocCommonwealthMember"][0] = 3
        s["WC3PocFreeFormerFaction"][3] = 2
        s["WC3PocCivicLevel"][3] = 2
        s["WC3PocMarketOffer"][54] = 3
        s["WC3PocPortRepairUntil"] = {3:13,4:14}
        s["WC3PocPortCount"] = 11
        s["GetPlayerId"] = int
        s["WC3PocMarketOffer"][70] = 2
        run_functions(s, [(SRC.with_name("civic.j"), "WC3Poc_" + fn) for fn in
                          ("CivicCanRebuild","CivicPublicRepairCommit","CivicRebuildPublic",
                           "CivicPublicRepairOrder","CivicPublicRepairRound")])
        repair = s["WC3Poc_CivicRebuildPublic"]
        self.cash[0] = 5
        self.assertFalse(repair(0,4))
        self.cash[0] = 6
        self.assertTrue(repair(0,4))
        self.assertEqual((self.cash[0],s["WC3PocMarketOffer"][70]),(0,1))
        s["WC3Poc_CivicPublicRepairOrder"](0,0,4,True)
        tick = s["WC3Poc_CivicPublicRepairRound"]
        self.cash[0] = 10
        tick()
        self.assertEqual((self.cash[0],s["WC3PocMarketOffer"][54]),(10,3))
        self.cash[0] = 11
        s["WC3PocCommonwealthForm"][0] = 3
        tick()
        self.assertEqual((self.cash[0],s["WC3PocMarketOffer"][54]),(11,3))
        s["WC3PocCommonwealthForm"][0] = 1
        tick()
        self.assertEqual((self.cash[0],s["WC3PocMarketOffer"][54]),(5,2))
        self.assertEqual(s["WC3PocPortRepairUntil"],{3:10,4:10})
