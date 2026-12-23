from collections import defaultdict
from pathlib import Path
import unittest
import test_school_fund_runtime as original
from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1]

class NativeStudyTests(unittest.TestCase):
    def setUp(self):
        self.f = original.SchoolFundRuntime()
        self.f.setUp()
        self.g=self.f.s
        self.messages=[]
        self.g.update(WC3PocUiPage=defaultdict(lambda:None),
                      WC3Poc_Say=lambda p,msg:self.messages.append(msg),
                      WC3PocCompanyOfferName={4:"Harbor guards"},WC3PocDispatchTitle={1:"Freight"},
                      WC3PocNativeStudyActor=defaultdict(lambda:None))
        for name in ("Site","Choice","Gold","Wood","Stage"):
            self.g["WC3PocNativeStudy"+name]=defaultdict(int)
        self.source=ROOT/"src/world_native_contacts.j"
        run_functions(self.g, [(ROOT/"src/institutions.j","WC3Poc_"+n) for n in ("BranchStudyEffects","BranchStudyStatus","BranchStudyInspect")]+
                      [(self.source,"WC3Poc_NativeStudy"+n) for n in ("Number","Token","Clear","Ready","Maintain","Action")])
        self.click=self.g["WC3Poc_NativeStudyAction"]
        self.tick=self.g["WC3Poc_NativeStudyMaintain"]

    def test_local_branch_research_quote_then_actual_persistent_unlock(self):
        self.assertTrue(self.click(0,0,1,"student0",1))
        self.assertEqual(self.f.payments,[])
        self.assertEqual(self.g["WC3PocNativeStudyGold"][0],99)
        self.assertTrue(self.click(0,0,1,"student0",1))
        self.assertEqual(self.f.payments,[(0,99,18)])
        self.assertTrue(self.g["WC3PocBranchStudyDone"][1])
        self.assertEqual(self.f.pings,[(0,222,0,5.0)])
        self.assertFalse(self.click(0,0,1,"student0",1))
        self.assertEqual(len(self.f.payments),1)

    def test_local_civic_study_uses_original_price_and_stage(self):
        self.assertTrue(self.click(1,1,1,"student1",0))
        self.assertEqual(self.f.payments,[])
        self.assertEqual(self.g["WC3PocNativeStudyGold"][1],85)
        self.assertTrue(self.click(1,1,1,"student1",0))
        self.assertEqual(self.f.payments,[(1,85,12)])
        self.assertEqual(self.g["WC3PocResearchStage"][1],2)
        self.assertFalse(self.click(1,1,1,"student1",0))

    def test_scholarship_change_requires_fresh_quote_and_exact_debit(self):
        self.assertTrue(self.click(0,0,1,"student0",1))
        self.assertTrue(self.g["WC3Poc_SchoolFundOpen"](0,0,1))
        self.assertTrue(self.click(0,0,1,"student0",1))
        self.assertEqual(self.f.payments,[])
        self.assertEqual(self.g["WC3PocNativeStudyGold"][0],90)
        self.assertTrue(self.click(0,0,1,"student0",1))
        self.assertEqual(self.f.payments,[(0,90,18)])
        self.assertEqual(self.g["WC3PocSchoolFundDonor"][1],0)

    def test_local_authority_and_prerequisites_rechecked(self):
        self.click(0,0,1,"student0",1)
        self.f.positions["student0"]=161
        self.assertFalse(self.click(0,0,1,"student0",1))
        self.f.positions["student0"]=10
        self.click(0,0,1,"student0",1)
        self.g["WC3PocResearchStage"][0]=0
        self.assertFalse(self.click(0,0,1,"student0",1))
        self.g["WC3PocResearchStage"][0]=3
        self.click(0,0,1,"student0",1)
        self.f.open_ports.remove(1)
        self.assertFalse(self.click(0,0,1,"student0",1))
        self.assertEqual(self.f.payments,[])

    def test_changed_actor_and_wrong_port_or_player_rejected(self):
        for args in ((1,0,1,"student0",1),(0,0,2,"student0",1),(0,0,1,"student1",1),(0,0,1,"student0",2)):
            self.assertFalse(self.click(*args))
        self.assertEqual(self.f.payments,[])
        self.click(0,0,1,"student0",1)
        self.f.school_live=False
        self.tick(0,0)
        self.assertEqual(self.g["WC3PocNativeStudySite"][0],0)
        self.f.school_live=True
        self.click(0,0,1,"student0",1)
        self.assertEqual(self.f.payments,[])

    def test_local_stock_covers_all_ten_exact_studies_without_global_stock(self):
        stock=[]
        self.g["AddItemToStock"]=lambda shop,raw,a,b: stock.append(raw)
        ports=(1,6,8,4,8,1,6,8,7,11)
        self.g["WC3PocBranchStudyCount"]=10
        self.g["WC3PocBranchStudyPort"]=dict(enumerate(ports,1))
        run_functions(self.g,[(self.source,"WC3Poc_NativeSchoolStock")])
        for port in range(1,12):
            stock.clear()
            self.g["WC3Poc_NativeSchoolStock"]("school",port)
            expected=["ZQSC"] if self.g["WC3PocCivicSchool"][port]>0 else []
            expected += [self.g["WC3Poc_NativeStudyToken"](n) for n,p in enumerate(ports,1) if port==p]
            expected += ["ZQRS"]
            self.assertEqual(stock,expected)
            self.assertLessEqual(len(stock),5)
        for n in range(1,11):
            self.assertEqual(self.g["WC3Poc_NativeStudyNumber"](self.g["WC3Poc_NativeStudyToken"](n)),n)
        self.assertEqual(self.g["WC3Poc_NativeStudyNumber"]("ZQSC"),0)

    def test_actual_selection_event_cancels_study_quote(self):
        self.click(0,0,1,"student0",1)
        self.g.update(WC3PocNativeBagSite=defaultdict(int),WC3PocNativeBagHero=defaultdict(lambda:None),
                      WC3PocNativeRepairSite=defaultdict(int),WC3PocNativeRepairHull=defaultdict(lambda:None),
                      WC3Poc_NativeBagClear=lambda *_:None,WC3Poc_NativeRepairClear=lambda *_:None)
        self.g.update(WC3PocNativeMusterSite=defaultdict(int), WC3PocNativeMusterActor=defaultdict(lambda:None), WC3Poc_NativeMusterClear=lambda *_:None, WC3PocNativeMarketSite=defaultdict(int), WC3PocNativeMarketHull=defaultdict(lambda:None), WC3Poc_NativeMarketClear=lambda *_:None, WC3PocNativeBookSite=defaultdict(int), WC3PocNativeBookHull=defaultdict(lambda:None), WC3Poc_NativeBookClear=lambda *_:None)
        self.g.update(WC3PocNativeCommissionSite=defaultdict(int),WC3PocNativeCommissionActor=defaultdict(lambda:None),WC3Poc_NativeCommissionClear=lambda *_:None,
                      WC3PocNativeQuestSite=defaultdict(int),WC3PocNativeQuestActor=defaultdict(lambda:None),WC3Poc_NativeQuestClear=lambda *_:None,
                      WC3PocNativeCivicSite=defaultdict(int),WC3PocNativeCivicActor=defaultdict(lambda:None),WC3Poc_NativeCivicClear=lambda *_:None)
        run_functions(self.g,[(self.source,"WC3Poc_NativeQuoteSelect")])
        select=self.g["WC3Poc_NativeQuoteSelect"]
        select(0,"school")
        self.assertEqual(self.g["WC3PocNativeStudySite"][0],1)
        select(0,"wharf")
        self.assertEqual(self.g["WC3PocNativeStudySite"][0],0)
        self.assertTrue(self.click(0,0,1,"student0",1))
        self.assertEqual(self.f.payments,[])

    def test_unaffordable_never_marks_study_done(self):
        self.click(0,0,1,"student0",1)
        self.f.can_pay=False
        self.assertFalse(self.click(0,0,1,"student0",1))
        self.assertFalse(self.g["WC3PocBranchStudyDone"][1])
        self.assertEqual(self.f.payments,[])
