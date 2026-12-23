from collections import defaultdict
from pathlib import Path
import unittest
import test_merchant_runtime as merchant
from jass_subset import run_functions

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"src"

class NativeFreightTests(unittest.TestCase):
    def setUp(self):
        self.f=merchant.MerchantRuntimeTests();self.f.setUp();self.g=self.f.s
        self.source=SRC/"world_native_contacts.j"
        self.port=2;self.closed=set();self.leads=[];self.freight=[]
        g=self.g
        g.update(WC3PocWorldPort={1:1,2:2},WC3PocWorldRole={1:2,2:2},WC3PocWorldWharf=2,
                 WC3PocWorldSite={1:"origin",2:"destination"},WC3PocWorldBoundSite={0:2},
                 WC3PocWorldBoundActor={0:"ship"},WC3PocCivicSelectionCount={0:1},WC3PocCivicWoodActor={0:"destination"},
                 WC3Poc_WorldActorAllowed=lambda p,s,u:p==0 and u=="ship" and self.port==s,
                 WC3Poc_UsesBerth=lambda u:u in ("ship","wrong"),WC3Poc_LocalPort=lambda p:self.port,
                 WC3PocDispatchCount=1,WC3Poc_VeteranFreight=lambda p,u:self.freight.append((p,u)),
                 WC3Poc_FindPortMatching=lambda p,u,port:port if u=="ship" and self.port==port else 0,
                 WC3Poc_PoliticalTradeOpen=lambda p,port:port not in self.closed,
                 WC3PocQuestNpcUnit={2:"clerk"},WC3PocQuestNpcReady=True,
                 WC3Poc_QuestNpcNear=lambda p,npc,hull,port:npc=="clerk" and hull=="ship",
                 PingMinimapForPlayer=lambda *a:self.leads.append(a),GetUnitX=lambda _:10,GetUnitY=lambda _:20,GetUnitName=str)
        for k,initial in dict(DispatchTitle={1:"Bonded silk"},DispatchTo={1:2},DispatchFrom={1:1},
                              DispatchCarrier={0:"ship"},DispatchClosed={},DispatchDeadline={0:12},
                              DispatchPay={1:48},PortName={1:"Origin",2:"Destination"}).items():
            g["WC3Poc"+k]=defaultdict(int,initial)
        g["WC3PocDispatchActive"][0]=1;g["WC3PocDispatchGood"][1]=4;g["WC3PocDispatchLots"][1]=2
        g["WC3PocDispatchOpening"][1]=True;g["WC3PocCarrier"][0]="ship"
        g["WC3PocCargoUsed"][0]=2;g["WC3PocCargo"][4]=2
        g["WC3PocOfferCap"][36]=3
        g["WC3Poc_LotAdd"](0,4,8,1);g["WC3Poc_LotAdd"](0,4,9,1)
        run_functions(g,[(SRC/"dispatch.j","WC3Poc_Dispatch"+n) for n in ("Close","Return")]+
                      [(SRC/"panel.j","WC3Poc_FreightFollowupLead"),(self.source,"WC3Poc_NativeFreightAction")])
        self.click=g["WC3Poc_NativeFreightAction"]
    def test_real_delivery_removes_cargo_and_pays_exactly_once_with_actual_lead(self):
        self.assertTrue(self.click(0,0,2,"ship",True))
        self.assertEqual(self.f.cash,158)
        self.assertEqual(self.g["WC3PocCargoUsed"][0],0)
        self.assertEqual(self.g["WC3PocMarketOffer"][36],2)
        self.assertEqual(self.g["WC3PocPortRespect"][2],2)
        self.assertEqual(self.freight,[(0,"ship")])
        self.assertEqual(self.leads,[(0,10,20,5.0)])
        self.assertFalse(self.click(0,0,2,"ship",True))
        self.assertEqual(self.f.cash,158)
    def test_wrong_customer_location_closed_expired_or_contraband_never_pays(self):
        self.assertFalse(self.click(0,0,2,"wrong",True))
        self.assertFalse(self.click(0,0,1,"ship",True))
        self.closed.add(2);self.assertFalse(self.click(0,0,2,"ship",True));self.closed.clear()
        self.g["WC3PocCouncilRounds"]=12;self.assertFalse(self.click(0,0,2,"ship",True));self.g["WC3PocCouncilRounds"]=0
        self.g["WC3PocLotIllicit"][self.g["WC3Poc_LotBase"](0,4)]=True
        self.assertFalse(self.click(0,0,2,"ship",True))
        self.assertEqual(self.f.cash,100)
        self.assertEqual(self.g["WC3PocDispatchActive"][0],1)
        self.assertEqual(self.g["WC3PocCargoUsed"][0],2)
    def test_closed_destination_return_at_origin_retains_cargo_no_duplicate_refund(self):
        self.port=1;self.g["WC3PocWorldBoundSite"][0]=1
        self.g["WC3PocCivicWoodActor"][0]="origin"
        self.assertFalse(self.click(0,0,1,"ship",False))
        self.closed.add(2)
        self.assertTrue(self.click(0,0,1,"ship",False))
        self.assertEqual(self.f.cash,106)
        self.assertEqual(self.g["WC3PocCargoUsed"][0],2)
        self.assertEqual(self.g["WC3PocCarrier"][0],"ship")
        self.assertFalse(self.click(0,0,1,"ship",False))
        self.assertEqual(self.f.cash,106)
        self.assertEqual(self.leads,[])
    def test_exact_reserved_quantity_and_wrong_player_recheck(self):
        self.assertFalse(self.click(1,0,2,"ship",True))
        self.g["WC3PocCargo"][4]=1
        self.assertFalse(self.click(0,0,2,"ship",True))
        self.g["WC3PocCargo"][4]=2
        self.g["WC3PocWorldBoundActor"][0]="wrong"
        self.assertFalse(self.click(0,0,2,"ship",True))
        self.assertEqual(self.f.cash,100)
    def test_recurring_delivery_no_new_trust_or_opening_lead(self):
        self.g["WC3PocDispatchRenewing"][0]=True
        self.g["WC3PocDispatchFulfilled"][1]=True
        self.assertTrue(self.click(0,0,2,"ship",True))
        self.assertEqual(self.f.cash,150)
        self.assertEqual(self.g["WC3PocPortRespect"][2],0)
        self.assertEqual(self.leads,[])
