from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/company.j"


class LegacySupplyResearch(unittest.TestCase):
    def test_paid_resupply_preserves_exact_rice_and_gold_and_matches_preview(self):
        now = dict(tech=0, open=True, affordable=True)
        spent, speed = [], []
        env = dict(WC3PocCompanyUnit={1:"company"}, WC3PocCompanySpeed={1:250},
                   WC3PocCompanyRations={1:1}, WC3PocMarketOffer={17:10}, GetPlayerId=int,
                   GetPlayerTechCount=lambda p, raw, researched: now["tech"] if (p,raw,researched)==(0,"R008",True) else 0,
                   WC3Poc_CrewAlive=lambda u,p:u=="company" and p==0,
                   WC3Poc_FindPort=lambda *_:1, WC3Poc_PoliticalTradeOpen=lambda *_:now["open"],
                   WC3Poc_StoryCost=lambda *a: now["affordable"] and not spent.append(a),
                   WC3Poc_BuyPrice=lambda *_:21, WC3Poc_Say=lambda *_:None,
                   SetUnitMoveSpeed=lambda *a:speed.append(a), WC3Poc_DoctrineLandApply=lambda *_:None, I2S=str)
        run_functions(env,[(SRC,"WC3Poc_"+n) for n in ("CompanyResupplyGain","CompanyResupplyCaption","CompanyFeed","CompanySupply")])
        supply=env["WC3Poc_CompanySupply"]
        quote=env["WC3Poc_CompanyResupplyGain"]
        self.assertEqual(quote(0,1),5)
        now["tech"]=8
        self.assertEqual((quote(0,1),quote(0,4),quote(0,5),quote(1,1)),(6,6,5,5))
        caption=env["WC3Poc_CompanyResupplyCaption"]
        expected = ("每批米糧可補充口糧：", "（補給強化 +1）") if getattr(self, "packed_locale", False) else ("One rice lot provides: ", " (Supply Strengthening +1)")
        prefix, bonus = expected
        self.assertEqual(caption(0,4),prefix + "6" + bonus)
        self.assertEqual(caption(0,5),prefix + "5")
        self.assertEqual(caption(1,4),prefix + "5")
        now["open"]=False
        supply(0,1)
        now.update(open=True,affordable=False)
        supply(0,1)
        self.assertEqual((spent,env["WC3PocMarketOffer"][17],env["WC3PocCompanyRations"][1]),([],10,1))
        now["affordable"]=True
        supply(0,1)
        supply(0,1)
        self.assertEqual((spent,env["WC3PocMarketOffer"][17],env["WC3PocCompanyRations"][1]),([(0,21,0)],9,7))
        env["WC3PocCompanyRations"][1]=5
        supply(0,1)
        self.assertEqual((env["WC3PocMarketOffer"][17],env["WC3PocCompanyRations"][1]),(8,10))
        env["WC3PocCompanyRations"][1]=0
        supply(0,1)
        self.assertEqual((env["WC3PocCompanyRations"][1],speed),(6,[("company",250)]))
