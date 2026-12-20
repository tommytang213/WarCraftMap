from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src"


class SchoolFundRuntime(unittest.TestCase):
    def setUp(self):
        self.open_ports = {1, 2}
        self.oversight = {1}
        self.affiliation = {0: 2, 1: 0}
        self.balances = {0: 100, 1: 100}
        self.payments = []
        self.naval = 0
        self.relief = 0
        self.can_pay = True
        g = dict(GetPlayerId=int, Player=int, I2S=str, IMinBJ=min, IMaxBJ=max,
                 udg_KeJiLeiXing={0: 99}, udg_Date=[1650], WC3PocBranchStudyCount=1, GetPlayerTechCount=lambda *_: self.naval,
                 WC3Poc_FaithRelief=lambda p, kind, base: base-self.relief,
                 WC3Poc_CommonwealthGoverns=lambda i,p: i == 0 and p in self.oversight,
                 WC3Poc_PoliticalTradeOpen=lambda i,p: p in self.open_ports,
                 WC3Poc_OfficeOnDuty=lambda p: 1 if p in self.oversight else 0,
                 WC3Poc_Say=lambda *_: None, WC3Poc_StoryCost=self.pay,
                 WC3PocCouncilRounds=20, WC3PocPortCount=2,
                 WC3PocFaith=self.affiliation)
        for name, data in dict(FaithCivicGrant={0: True}, CivicSchool={1:2,2:2},
            OfficeCaptain={1:1,2:1}, OfficeTurnover={1:3,2:4}, PoliticalPressure={},
            PortRepairUntil={}, FaithShare={5:40,6:60}, CommonwealthTreasury={0:20},
            SchoolFundDonor={}, SchoolFundUntil={}, SchoolFundOffice={}, ResearchStage={0:3,1:1}, BranchStudyPort={1:1}, BranchStudyYear={1:1638}, BranchStudyGold={1:99}, BranchStudyLumber={1:18}, BranchStudyStudy={1:2}, BranchStudyTrust={1:7}, BranchStudyName={1:"Works School"}, BranchStudyDone={}, BranchStudyRequires={}, BranchStudyEarlyPremium={1:16}, BranchStudyTrade={},
            TechGold={2:85}, TechLumber={2:12}, TechTrust={2:3}, TechTitle={2:"Pilotage"},
            TechRequires={2:1}, PortRespect={1:8,33:4,34:4}, ResearchMenuPort={0:1},
            FaithMenuAffiliation={0:2}, FaithHost={1:1}, FaithMenuHost={0:1},
            Allegiance={0:0}, FaithMenuFaction={0:0}, FaithMenuSchoolOffice={}).items():
            g["WC3Poc"+name]=defaultdict(int,data)
        for name in ("FaithPersonal","FaithGrant","FaithCivic","FaithHistoryRead","FaithBoard"):
            g["WC3Poc_"+name] = lambda *_: self.fail("unexpected faith action")
        g["ModuloInteger"] = lambda i,n: i%n
        run_functions(g, [(SRC/"commonwealth.j","WC3Poc_SchoolFundClear")] + [(SRC/"institutions.j", "WC3Poc_"+n) for n in (
            "BranchStudyPrice","BranchStudyBlock","BranchStudyLocalPrice","StudyBranch","SchoolFundSite","SchoolFundAvailable","SchoolFundOffer","SchoolFundOpen",
            "SchoolFundCredit")] + [(SRC/"civic.j", "WC3Poc_"+n) for n in (
            "PilotageCredit","CivicStudyPrice","CivicStudyLocalPrice","CivicStudy"
        )] + [(SRC/"panel.j","WC3Poc_FaithMenuAction")])
        self.s=g

    def pay(self, p, gold, wood):
        if not self.can_pay or self.balances[p] < gold:
            return False
        self.payments.append((p,gold,wood))
        self.balances[p]-=gold
        return True

    def test_preview_cancel_stale_office_and_exact_one_time_public_and_private_debits(self):
        g=self.s
        action=g["WC3Poc_FaithMenuAction"]
        self.assertEqual(action(0,0,-10,1,13),-12)
        self.assertEqual(action(0,0,-12,1,15),-10)
        self.assertEqual(g["WC3PocCommonwealthTreasury"][0],20)
        self.assertEqual(action(0,0,-10,1,13),-12)
        g["WC3PocOfficeTurnover"][1]=4
        action(0,0,-12,1,13)
        self.assertEqual(g["WC3PocCommonwealthTreasury"][0],20)
        self.assertEqual(action(0,0,-10,1,13),-12)
        action(0,0,-12,1,13)
        action(0,0,-12,1,13)
        self.assertEqual(g["WC3PocCommonwealthTreasury"][0],11)
        self.assertEqual(g["WC3Poc_CivicStudyLocalPrice"](1,2,2),85)
        self.can_pay=False
        g["WC3Poc_CivicStudy"](1,1)
        self.assertEqual(self.payments,[])
        self.assertTrue(g["WC3Poc_SchoolFundAvailable"](1))
        self.can_pay=True
        g["WC3Poc_CivicStudy"](1,1)
        g["WC3Poc_CivicStudy"](1,1)
        self.assertEqual(self.payments,[(1,76,12)])
        self.assertFalse(g["WC3Poc_SchoolFundAvailable"](1))
        self.assertEqual(self.affiliation,{0:2,1:0})

    def test_better_prior_credit_is_not_stacked_and_lost_or_expired_authority_refuses(self):
        g=self.s
        self.assertFalse(g["WC3Poc_SchoolFundOpen"](1,1,2))
        self.assertTrue(g["WC3Poc_SchoolFundOpen"](0,0,1))
        self.naval=2
        g["WC3Poc_CivicStudy"](1,1)
        self.assertEqual(self.payments,[(1,73,12)])
        self.assertTrue(g["WC3Poc_SchoolFundAvailable"](1))
        self.oversight.clear()
        self.assertEqual(g["WC3Poc_SchoolFundCredit"](1,1),0)
        self.oversight.add(1)
        g["WC3PocCouncilRounds"]=32
        self.assertFalse(g["WC3Poc_SchoolFundAvailable"](1))
        self.assertEqual(g["WC3PocCommonwealthTreasury"][0],11)

    def test_research_tier_three_sovereign_can_fund_and_use_one_specialist_bursary(self):
        g=self.s
        self.assertEqual(g["WC3PocResearchStage"][0],3)
        g["WC3PocPortRespect"][1]=6
        self.assertFalse(g["WC3Poc_SchoolFundOpen"](0,0,1))
        self.assertEqual(g["WC3PocCommonwealthTreasury"][0],20)
        g["WC3PocPortRespect"][1]=8
        self.assertTrue(g["WC3Poc_SchoolFundOpen"](0,0,1))
        self.assertEqual(g["WC3Poc_BranchStudyLocalPrice"](0,1,1650),90)
        self.can_pay=False
        g["WC3Poc_StudyBranch"](0,1,1)
        self.assertEqual(self.payments,[])
        self.assertTrue(g["WC3Poc_SchoolFundAvailable"](1))
        self.can_pay=True
        g["WC3Poc_StudyBranch"](0,1,1)
        self.assertEqual(self.payments,[(0,90,18)])
        self.assertEqual(g["WC3PocCommonwealthTreasury"][0],11)
        self.assertTrue(g["WC3PocBranchStudyDone"][1])
        self.assertFalse(g["WC3Poc_SchoolFundOpen"](0,0,1))
        self.assertFalse(g["WC3Poc_SchoolFundAvailable"](1))
