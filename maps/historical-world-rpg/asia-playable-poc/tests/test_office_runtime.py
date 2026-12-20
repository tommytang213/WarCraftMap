from collections import defaultdict
import json
from pathlib import Path
import unittest

from jass_subset import run_functions
from port_catalog import compile_offices

HERE = Path(__file__).resolve().parents[1]


class OfficeTests(unittest.TestCase):
    def setUp(self):
        fields = (
            "OfficeCaptain OfficeCompanion OfficeAtPort OfficeTurnover OfficeSince Steward "
            "Governance CrewUnit CrewTrust OfficeSpecialty MarketOffer OfferCap "
            "CivicLevel CivicGood FreeReserve CivicCredits PoliticalOwner PoliticalPressure PortRepairUntil PortRepairEpisode CivicSavings GranaryReady GranaryStorage GrainCaptain GrainController GrainOffice GrainNext ResearchStage ExchangeSteward ExchangeUntil"
        )
        self.s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        for field, vals in {
            "Steward": {1: 1, 2: 1}, "Governance": {1: 2, 2: 3, 3: 3},
            "CrewUnit": {1: "trade", 2: "engineer", 3: "supplier"}, "CrewTrust": {1: 3, 2: 3, 3: 3},
            "OfficeSpecialty": {1: 1, 2: 2, 3: 3}, "PoliticalOwner": {1: 2},
            "CivicLevel": {1: 2}, "CivicGood": {1: 3},
            "MarketOffer": {17: 3, 19: 5}, "OfferCap": {17: 4, 19: 10},
        }.items():
            self.s[f"WC3Poc{field}"].update(vals)
        self.location = {"trade": 1, "engineer": 1, "supplier": 1}
        self.alive = set(self.location)
        self.gold = 80
        self.open = True
        self.s.update(Player=int, GetPlayerId=int, IMinBJ=min, IMaxBJ=max, WC3Poc_Say=lambda *_: None, WC3PocPortCount=2,
                      WC3PocCouncilRounds=7, WC3PocCrewCount=3,
                      WC3Poc_CrewAlive=lambda u, p: u in self.alive and p == 0,
                      WC3Poc_PoliticalTradeOpen=lambda p, port: self.open,
                      WC3Poc_FindPortMatching=lambda p, u, port: self.location[u] if p == 0 else 0,
                      WC3Poc_StoryCost=self.pay, WC3Poc_CommonwealthLevy=lambda p, credits: credits)
        units = {"sovereignty": ("OfficeVacate",), "civic": ("CivicMinute", "CivicGranaryOpen", "GrainQualifies", "GrainWork", "GrainPolicy", "CivicCanRebuild", "CivicRebuild"),
                 "offices": ("OfficeEffective", "OfficeAppoint", "OfficeOnDuty", "OfficeStock", "OfficeRevenue", "OfficeReserve")}
        self.s["WC3Poc_CivicPublicRepairRound"] = lambda: None
        run_functions(self.s, [(HERE / ("src/" + file + ".j"), "WC3Poc_" + n)
                               for file, names in units.items() for n in names])

    def pay(self, p, gold, lumber):
        if self.gold < gold:
            return False
        self.gold -= gold
        return True

    def test_names_roles_and_catalog_bounds(self):
        doc = json.loads((HERE / "scenario/offices.json").read_text())
        template = b"    // @OFFICE_CATALOG@"
        cooked = compile_offices(doc, template, 11, 4)
        self.assertEqual(cooked.count(b"set WC3PocDeputyName["), 11)
        doc["officials"][-1]["name"] = doc["officials"][0]["name"]
        with self.assertRaises(ValueError):
            compile_offices(doc, template, 11, 4)

    def test_cannot_duplicate_office_or_change_territory_and_losing_office_falls_back(self):
        appoint, effective = self.s["WC3Poc_OfficeAppoint"], self.s["WC3Poc_OfficeEffective"]
        self.assertFalse(appoint(1, 1, 1))
        self.assertTrue(appoint(0, 1, 1))
        self.assertFalse(appoint(0, 1, 1))
        self.location["trade"] = 2
        self.assertFalse(appoint(0, 2, 1))
        self.assertEqual(self.gold, 60)
        self.assertEqual(effective(1), 1)  # Appointment remains; it does not generate an active bonus.
        self.assertEqual(self.s["WC3Poc_OfficeOnDuty"](1), 0)
        self.alive.remove("trade")
        self.assertEqual(effective(1), 0)
        self.s["WC3Poc_OfficeVacate"](1)
        self.assertEqual(self.s["WC3PocOfficeAtPort"][1], 0)
        self.assertEqual(self.s["WC3PocPoliticalOwner"][1], 2)
        self.assertEqual(self.s["WC3PocSteward"][1], 1)
        self.assertEqual(self.s["WC3PocCrewTrust"][1], 3)

    def test_three_roles_change_working_civic_market_and_respect_caps(self):
        appoint, minute = self.s["WC3Poc_OfficeAppoint"], self.s["WC3Poc_CivicMinute"]
        for role, credits, stock, rice in ((1, 7, 7, 3), (2, 6, 8, 3), (3, 4, 7, 4)):
            self.s["WC3PocMarketOffer"].update({17: 3, 19: 5})
            self.s["WC3PocCivicCredits"][1] = 0
            self.assertTrue(appoint(0, 1, role))
            minute()
            self.assertEqual((self.s["WC3PocCivicCredits"][1],
                              self.s["WC3PocMarketOffer"][19], self.s["WC3PocMarketOffer"][17]),
                             (credits, stock, rice))
        minute()
        self.assertEqual(self.s["WC3PocCivicCredits"][1], 10)
        self.assertEqual(self.s["WC3PocMarketOffer"][17], 4)

    def test_travelling_appointee_loses_specialty_without_resetting_the_appointment(self):
        g = self.s
        self.assertTrue(g["WC3Poc_OfficeAppoint"](0, 1, 2))
        minute = g["WC3Poc_CivicMinute"]
        self.location["engineer"] = 2
        minute()
        self.assertEqual(g["WC3PocMarketOffer"][19], 7)  # Routine native production +2.
        self.assertEqual(g["WC3PocOfficeAtPort"][2], 1)
        count = g["WC3PocOfficeTurnover"][1]
        self.location["engineer"] = 1
        g["WC3PocMarketOffer"][19] = 5
        minute()
        self.assertEqual(g["WC3PocMarketOffer"][19], 8)  # Exact appointee restores +1.
        self.assertEqual(g["WC3PocOfficeTurnover"][1], count)
        self.assertEqual(self.gold, 60)

    def test_legacy_capture_through_denied_and_paid_civic_rebuild(self):
        g = self.s
        paid = []
        owner = [7]
        g.update(
            gg_unit_h00T_0359="legacy-guangzhou", gg_unit_h00T_0043="legacy-tainan",
            gg_unit_h00T_0616="legacy-manila", WC3PocOriginalOwner={1: 7},
            GetTriggerUnit=lambda: "legacy-guangzhou", GetOwningPlayer=lambda _: owner[0],
            GetWidgetLife=lambda _: 50.0, GetUnitTypeId=lambda _: "h00T",
        )
        run_functions(g, [(HERE / "src/sovereignty.j", "WC3Poc_" + n)
                          for n in ("OriginalResidence", "OriginalSovereign", "OriginalSeatChanged")])
        self.assertTrue(g["WC3Poc_OfficeAppoint"](0, 1, 2))
        g["WC3PocCivicSavings"][1] = 17
        g["WC3Poc_StoryCost"] = lambda p, gold, lumber: paid.append((p, gold, lumber)) or True
        g["WC3PocOriginalSeatEpoch"]={1:0,2:0,3:0,4:0,5:0,6:0,7:0,8:0,9:0,10:0,11:0}
        capture, minute = g["WC3Poc_OriginalSeatChanged"], g["WC3Poc_CivicMinute"]
        repair = g["WC3Poc_CivicRebuild"]
        owner[0] = 6
        capture()
        self.assertEqual((g["WC3PocOriginalOwner"][1], g["WC3PocPoliticalOwner"][1]), (6, 2))
        self.assertEqual((g["WC3Poc_OfficeOnDuty"](1), g["WC3PocPortRepairUntil"][1]), (0, 11))
        minute()
        self.assertEqual((g["WC3PocMarketOffer"][19], g["WC3PocCivicCredits"][1]), (6, 0))
        self.open = False
        repair(0, 1)
        self.assertEqual(paid, [])
        self.open = True
        g["WC3PocPoliticalPressure"][1] = 5
        repair(0, 1)
        self.assertEqual(paid, [])
        self.assertEqual(g["WC3PocPortRepairUntil"][1], 11)
        g["WC3PocPoliticalPressure"][1] = 4
        repair(0, 1)
        repair(0, 1)
        capture()  # A duplicate notice does not reopen the reconstruction window.
        self.assertEqual(paid, [(0, 35, 8)])
        self.assertEqual(g["WC3PocPortRepairUntil"][1], 7)
        minute()
        self.assertEqual((g["WC3PocMarketOffer"][19], g["WC3PocCivicCredits"][1]), (8, 6))
        self.assertEqual((g["WC3PocCivicSavings"][1], g["WC3PocSteward"][1]), (17, 1))

    def test_present_engineer_cannot_cancel_capture_disruption(self):
        g = self.s
        self.assertTrue(g["WC3Poc_OfficeAppoint"](0, 1, 2))
        g["WC3PocPortRepairUntil"][1] = 8
        minute = g["WC3Poc_CivicMinute"]
        minute()
        self.assertEqual((g["WC3PocMarketOffer"][19], g["WC3PocCivicCredits"][1]), (6,0))
        self.assertEqual(g["WC3Poc_OfficeOnDuty"](1), 2)
        g["WC3PocCouncilRounds"] = 8
        minute()
        self.assertEqual((g["WC3PocMarketOffer"][19], g["WC3PocCivicCredits"][1]), (9,6))

    def test_occupation_disrupts_new_work_not_saved_assets_and_can_be_rebuilt_once(self):
        g = self.s
        g["WC3PocPortRepairUntil"][1] = 11
        g["WC3PocCivicSavings"][1] = 51
        g["WC3PocCivicCredits"][1] = 9
        minute, repair = g["WC3Poc_CivicMinute"], g["WC3Poc_CivicRebuild"]
        minute()
        self.assertEqual((g["WC3PocMarketOffer"][19], g["WC3PocCivicCredits"][1]), (6,9))
        self.assertEqual(g["WC3PocCivicSavings"][1], 51)
        repair(1, 1)
        g["WC3PocPoliticalPressure"][1] = 6
        repair(0, 1)
        self.assertEqual(self.gold, 80)
        g["WC3PocPoliticalPressure"][1] = 0
        repair(0, 1)
        repair(0, 1)
        self.assertEqual(self.gold, 45)
        minute()
        self.assertEqual((g["WC3PocMarketOffer"][19], g["WC3PocCivicCredits"][1]), (8,15))
        self.assertEqual(g["WC3PocCivicLevel"][1], 2)
        self.assertEqual(g["WC3PocCivicSavings"][1], 51)


    def test_full_or_partial_stores_do_not_mint_unrealized_production(self):
        g = self.s
        minute = g["WC3Poc_CivicMinute"]
        calls = []
        g["WC3Poc_CommonwealthLevy"] = lambda port, credits: calls.append((port, credits)) or credits
        g["WC3PocFreeReserve"][1] = True
        g["WC3PocMarketOffer"][19] = 10
        g["WC3PocCivicCredits"][1] = 9
        minute()
        minute()
        self.assertEqual(g["WC3PocCivicCredits"][1],9)
        self.assertEqual(calls,[(1,0),(1,0)])
        g["WC3PocMarketOffer"][19] = 9
        minute()
        self.assertEqual(g["WC3PocMarketOffer"][19],10)
        self.assertEqual(g["WC3PocCivicCredits"][1],12)
        g["WC3PocMarketOffer"][19] = 5
        minute()
        self.assertEqual(g["WC3PocMarketOffer"][19],8)
        self.assertEqual(g["WC3PocCivicCredits"][1],16)
        g["WC3PocMarketOffer"][19] = 5
        g["WC3PocPortRepairUntil"][1] = 10
        minute()
        self.assertEqual(g["WC3PocMarketOffer"][19],6)
        self.assertEqual(g["WC3PocCivicCredits"][1],16)

    def test_paid_grain_order_charges_existing_stock_only_when_usable(self):
        g = self.s
        p, rice, wood = 1, 17, 22
        g["WC3PocCivicGood"][p] = 1
        g["WC3PocGranaryStorage"][p] = 1
        g["WC3PocResearchStage"][0] = 1
        g["WC3PocOfferCap"][rice] = 12
        g["WC3PocCivicCredits"][p] = 6
        g["WC3PocMarketOffer"][wood] = 3
        # Use deputy 1, whose bookkeeper revenue is predictable.
        policy, minute = g["WC3Poc_GrainPolicy"], g["WC3Poc_CivicMinute"]
        self.assertFalse(policy(0,0,p,True))
        self.assertTrue(g["WC3Poc_OfficeAppoint"](0,p,1))
        self.assertFalse(policy(1,1,p,True))
        self.assertFalse(policy(0,0,2,True))  # importing is insufficient
        self.assertTrue(policy(0,0,p,True))
        g["WC3PocMarketOffer"][rice] = 9
        minute()
        self.assertEqual((g["WC3PocMarketOffer"][rice],g["WC3PocMarketOffer"][wood],g["WC3PocGrainNext"][p]), (11,3,0))
        g["WC3PocMarketOffer"][rice] = 3
        before = g["WC3PocCivicCredits"][p]
        minute()
        self.assertEqual((g["WC3PocMarketOffer"][rice],g["WC3PocMarketOffer"][wood],g["WC3PocGrainNext"][p]), (7,2,10))
        self.assertEqual(g["WC3PocCivicCredits"][p], before + 7 - 2)
        self.assertTrue(policy(0,0,p,False))
        self.assertTrue(policy(0,0,p,True))  # toggles cannot reset cooldown
        g["WC3PocMarketOffer"][rice] = 3
        minute()
        self.assertEqual((g["WC3PocMarketOffer"][rice],g["WC3PocMarketOffer"][wood]), (5,2))
        g["WC3PocCouncilRounds"] = 10
        for field, key, blocked in (("MarketOffer",wood,1), ("CivicCredits",p,3), ("PoliticalPressure",p,5),
                                    ("PortRepairUntil",p,11), ("FreeReserve",p,True)):
            row=g["WC3Poc"+field]
            old,row[key]=row[key],blocked
            self.assertEqual(g["WC3Poc_GrainWork"](p,4),0)
            self.assertEqual(g["WC3PocGrainNext"][p],10)
            row[key]=old
        self.open = False
        self.assertEqual(g["WC3Poc_GrainWork"](p,4),0)
        self.open = True
        self.location["trade"] = 2
        self.assertEqual(g["WC3Poc_GrainWork"](p,4),0)
        self.location["trade"] = 1
        g["WC3PocPoliticalOwner"][p]=3
        self.assertEqual(g["WC3Poc_GrainWork"](p,4),0)
        self.assertEqual(g["WC3PocGrainCaptain"][p],0)
        self.assertEqual(g["WC3PocMarketOffer"][wood],2)
        self.assertTrue(policy(0,0,p,True))
        g["WC3Poc_OfficeVacate"](p)
        self.assertEqual(g["WC3PocGrainCaptain"][p],0)
