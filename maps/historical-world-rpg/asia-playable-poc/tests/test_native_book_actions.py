from collections import defaultdict
from pathlib import Path
import unittest
import test_merchant_runtime as merchant
from jass_subset import run_functions
from native_talk_fixture import SERVICE_LABELS

ROOT=Path(__file__).resolve().parents[1];SRC=ROOT/"src"

class NativeBookTests(unittest.TestCase):
    def setUp(self):
        self.f=merchant.MerchantRuntimeTests();self.f.setUp();self.g=self.f.s;self.source=SRC/"world_native_contacts.j"
        self.port=1;self.closed=set();self.available=True;self.window=12
        g=self.g
        g.update(WC3PocWorldPort={1:1,2:2},WC3PocWorldRole={1:2,2:2},WC3PocWorldWharf=2,
                 WC3PocWorldSite={1:"origin",2:"destination"},WC3PocWorldBoundSite={0:1},
                 WC3PocWorldBoundActor={0:"ship"},WC3PocNativeMarketMode=defaultdict(int),
                 WC3PocNativeBookHull=defaultdict(lambda:None),WC3PocUiPage=defaultdict(lambda:None),
                 WC3Poc_WorldActorAllowed=lambda p,s,u:p==0 and u=="ship" and self.port==s,
                 WC3Poc_UsesBerth=lambda u:u in ("ship","wrong"),WC3Poc_LocalPort=lambda p:self.port,
                 WC3PocDispatchCount=1,WC3Poc_VeteranFreight=lambda *_:None,WC3Poc_MarketPort=lambda _:self.port,
                 WC3Poc_DispatchOffer=lambda n:self.available,WC3Poc_DispatchWindow=lambda *_:self.window,
                 WC3Poc_FindPortMatching=lambda p,u,port:port if u=="ship" and self.port==port else 0,
                 WC3Poc_PoliticalTradeOpen=lambda p,port:port not in self.closed,GetUnitName=str,
                 WC3PocLegacyHangzhouOpened=defaultdict(bool),IsPlayerEnemy=lambda *_:False,Player=int)
        for k,initial in dict(DispatchTitle={1:"Bonded silk"},DispatchTo={1:2},DispatchFrom={1:1},
                              DispatchCarrier={},DispatchClosed={},DispatchDeadline={},DispatchPay={1:48},
                              PortName={1:"Origin",2:"Destination"},BranchStudyDone={},BranchStudyName={1:"Institute"},
                              NativeBookSite={},NativeBookOrder={},NativeBookWindow={},NativeBookPay={},NativeBookRecurring={}).items():
            g["WC3Poc"+k]=defaultdict(int,initial)
        g["WC3PocDispatchGood"][1]=4;g["WC3PocDispatchLots"][1]=2;g["WC3PocGoodName"][4]="Sailcloth"
        g["WC3PocCarrier"][0]="ship";g["WC3PocCargoUsed"][0]=2;g["WC3PocCargo"][4]=2
        g["WC3PocOfferCap"][36]=3;g["WC3Poc_LotAdd"](0,4,8,1);g["WC3Poc_LotAdd"](0,4,9,1)
        run_functions(g,[(SRC/"dispatch.j","WC3Poc_Dispatch"+n) for n in ("Terms","Renewable","Book","Close")]+
                      [(self.source,"WC3Poc_NativeBook"+n) for n in ("Number","Token","Clear","Ready","Maintain","Action")])
        self.click=g["WC3Poc_NativeBookAction"];self.tick=g["WC3Poc_NativeBookMaintain"]

    def test_real_bonded_booking_exact_ship_without_preview_debit(self):
        self.assertTrue(self.click(0,0,1,"ship",1))
        self.assertEqual(self.f.cash,100)
        self.assertEqual(self.g["WC3PocDispatchActive"][0],0)
        self.assertTrue(self.click(0,0,1,"ship",1))
        self.assertEqual(self.f.cash,90)
        self.assertEqual(self.g["WC3PocDispatchActive"][0],1)
        self.assertEqual(self.g["WC3PocDispatchCarrier"][0],"ship")
        self.assertEqual(self.g["WC3PocDispatchDeadline"][0],12)
        self.assertFalse(self.click(0,0,1,"ship",1))
        self.assertEqual(self.f.cash,90)

    def test_changed_terms_requires_new_quote(self):
        self.click(0,0,1,"ship",1)
        self.window=14
        self.assertTrue(self.click(0,0,1,"ship",1))
        self.assertEqual(self.f.cash,100)
        self.assertTrue(self.click(0,0,1,"ship",1))
        self.assertEqual(self.g["WC3PocDispatchDeadline"][0],14)
    def test_wrong_ship_port_closed_destination_rotation_and_prereq(self):
        self.assertFalse(self.click(0,0,1,"wrong",1))
        self.assertFalse(self.click(0,0,2,"ship",1))
        self.click(0,0,1,"ship",1)
        self.closed.add(2);self.assertFalse(self.click(0,0,1,"ship",1));self.closed.clear()
        self.available=False;self.assertFalse(self.click(0,0,1,"ship",1));self.available=True
        self.g["WC3PocDispatchStudy"][1]=1
        self.assertFalse(self.click(0,0,1,"ship",1))
        self.assertEqual(self.f.cash,100)
        self.g["WC3PocBranchStudyDone"][1]=True
        self.assertTrue(self.click(0,0,1,"ship",1))
        self.assertEqual(self.f.cash,100)
    def test_recurring_booking_uses_existing_earned_line_and_cooldown(self):
        g=self.g;g["WC3PocDispatchClosed"][1]=True;g["WC3PocDispatchFulfilled"][1]=True
        g["WC3PocResearchStage"][0]=1;g["WC3PocPortRespect"][1]=8;g["WC3PocDispatchRenewAfter"][1]=6
        self.assertFalse(self.click(0,0,1,"ship",1))
        g["WC3PocCouncilRounds"]=6
        self.assertTrue(self.click(0,0,1,"ship",1))
        self.assertTrue(g["WC3PocNativeBookRecurring"][0])
        self.assertTrue(self.click(0,0,1,"ship",1))
        self.assertEqual(self.f.cash,90)
        self.assertTrue(g["WC3PocDispatchRenewing"][0])
        self.assertEqual(g["WC3PocDispatchRenewAfter"][1],24)
    def test_illicit_and_insufficient_cargo_and_gold(self):
        self.g["WC3PocLotIllicit"][self.g["WC3Poc_LotBase"](0,4)]=True
        self.assertFalse(self.click(0,0,1,"ship",1))
        self.g["WC3PocLotIllicit"][self.g["WC3Poc_LotBase"](0,4)]=False
        self.g["WC3PocCargo"][4]=1
        self.assertFalse(self.click(0,0,1,"ship",1))
        self.g["WC3PocCargo"][4]=2
        self.assertTrue(self.click(0,0,1,"ship",1));self.f.cash=0
        self.assertFalse(self.click(0,0,1,"ship",1))
        self.assertEqual(self.g["WC3PocDispatchActive"][0],0)
    def test_stock_all_28_exact_contracts_max_four_before_delivery_return(self):
        g=self.g;stock=[]
        ports=(1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,4,8,7,11,4,7)
        g["WC3PocDispatchCount"]=28;g["WC3PocDispatchFrom"]=dict(enumerate(ports,1))
        g["AddItemToStock"]=lambda site,raw,a,b:stock.append(raw)
        run_functions(g,[(self.source,"WC3Poc_NativeBookStock")])
        all_tokens=set()
        for p in range(1,12):
            stock.clear();g["WC3Poc_NativeBookStock"]("wharf",p)
            self.assertLessEqual(len(stock),4)
            for raw in stock:
                n=g["WC3Poc_NativeBookNumber"](raw)
                self.assertEqual(ports[n-1],p)
                self.assertIn(raw.encode(),SERVICE_LABELS)
                all_tokens.add(raw)
        self.assertEqual(len(all_tokens),28)
