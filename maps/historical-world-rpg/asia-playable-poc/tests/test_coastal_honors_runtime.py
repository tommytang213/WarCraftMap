from collections import defaultdict
from pathlib import Path
import json
import unittest

from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

class CoastalHonorRuntime(unittest.TestCase):
    def setUp(self):
        self.orders = {n["id"]: n for n in json.loads((ROOT/"scenario/dispatches.json").read_text())["dispatches"]}
        self.seats = {n["id"]: n["seat"] for n in json.loads((ROOT/"scenario/politics.json").read_text())["factions"]}
        self.closed = set()
        self.messages = []
        self.s = dict(GetPlayerId=int, I2S=str, IMaxBJ=max, IMinBJ=min,
                      WC3PocFactionSeat=self.seats.copy(), WC3PocPoliticalOwner={p:f for f,p in self.seats.items()},
                      WC3Poc_PoliticalTradeOpen=lambda p,n:(p,n) not in self.closed,
                      WC3PocDispatchTo=defaultdict(int,{n:d["destination"] for n,d in self.orders.items()}),
                      WC3PocDispatchFrom=defaultdict(int,{n:d["origin"] for n,d in self.orders.items()}),
                      WC3PocDispatchGood=defaultdict(int,{n:d["good"] for n,d in self.orders.items()}),
                      WC3PocCoastalService=defaultdict(bool), WC3PocAllegiance=defaultdict(int),
                      WC3Poc_DispatchWindow=lambda *_:12, WC3PocStoryResult=defaultdict(int),
                      WC3Poc_Say=lambda *a:self.messages.append(a))
        self.s["WC3Poc_OriginalYardRepairDiscount"] = lambda *_: 0
        run_functions(self.s, [(SRC/file,"WC3Poc_"+n) for file,names in (
            ("trade_access.j","CoastalServiceOrder CoastalPatron CoastalHonor StampCoastalService"),
            ("dispatch.j","DispatchTerms"),
            ("survey.j","SurveyGold"),
            ("naval.j","DockWorkGold")
        ) for n in names.split()])

    def test_exact_service_requires_current_commission_and_actual_seat(self):
        s=self.s
        for faction, port in self.seats.items():
            n=s["WC3Poc_CoastalServiceOrder"](faction)
            self.assertEqual(self.orders[n]["destination"],port)
            s["WC3PocAllegiance"][0]=faction
            stamp=s["WC3Poc_StampCoastalService"]
            self.assertFalse(s["WC3Poc_CoastalHonor"](0,faction,port))
            stamp(0,n+1,port)
            stamp(0,n,11)
            self.closed.add((0,port))
            stamp(0,n,port)
            self.closed.clear()
            s["WC3PocPoliticalOwner"][port]=0
            stamp(0,n,port)
            s["WC3PocPoliticalOwner"][port]=faction
            self.assertFalse(s["WC3Poc_CoastalHonor"](0,faction,port))
            stamp(0,n,port)
            stamp(0,n,port)
            self.assertTrue(s["WC3Poc_CoastalHonor"](0,faction,port))
            self.assertFalse(s["WC3Poc_CoastalHonor"](1,faction,port))
            s["WC3PocAllegiance"][0]=0
            self.assertFalse(s["WC3Poc_CoastalHonor"](0,faction,port))
        self.assertEqual(len(self.messages),5)

    def test_benefits_quote_differently_by_local_service_not_raw_reputation(self):
        s=self.s
        stamp=s["WC3Poc_StampCoastalService"]
        freight, survey, yard = (s["WC3Poc_"+n] for n in ("DispatchTerms","SurveyGold","DockWorkGold"))
        s["WC3PocAllegiance"].update({0:1, 2:3, 3:4, 4:5})
        for p,f in s["WC3PocAllegiance"].items():
            stamp(p,s["WC3Poc_CoastalServiceOrder"](f),self.seats[f])
        self.assertEqual((freight(0,0,1),freight(0,0,3),freight(1,1,1)),(14,12,12))
        self.assertEqual([survey(2,c) for c in (1,2,3)],[20,40,65])
        self.assertEqual(survey(1,2),50)
        self.assertEqual((yard(3,8,5,0),yard(3,2,5,0)),(93,105))
        self.assertEqual((yard(4,7,4,80), yard(4,8,4,80)),(8,12))
        self.closed.add((4,7))
        self.assertEqual(yard(4,7,4,80),12)

    def test_quanzhou_guarantee_cannot_bypass_live_restrictions_or_stack(self):
        s=self.s
        p,n,site=0,3,2
        s["WC3PocAllegiance"][p]=2
        s["WC3Poc_StampCoastalService"](p,22,site)
        sums=[]
        allied=[True]
        state={"DispatchActive":{p:n},"DispatchDeadline":{p:20},"DispatchCarrier":{p:"named"},
               "Carrier":{p:"named"}, "DispatchLots":{n:4},"Cargo":{2:4},"DispatchClosed":{},
               "DispatchRenewing":{}, "DispatchStudy":{}, "DispatchFulfilled":{p*64+n:True},
               "CountryBondReady":{p:True}, "FujianGuaranteeUsed":{}}
        s.update({"WC3Poc"+name:defaultdict(int, values) for name,values in state.items()})
        s.update(WC3PocCouncilRounds=10, WC3Poc_SponsorAudience=lambda *_:allied[0],
                 WC3Poc_HasIllicitPrefix=lambda *_:False,
                 WC3Poc_FindPortMatching=lambda p,u,port:port if u=="named" else 0,
                 WC3Poc_StoryCost=lambda p,g,w:sums.append(-g) or True)
        run_functions(s, [(SRC/"dispatch.j","WC3Poc_DispatchReturn")])
        action=s["WC3Poc_DispatchReturn"]
        self.assertFalse(action(p,p)) # The destination is still open.
        self.closed.add((p,self.orders[n]["destination"]))
        def reset():
            s["WC3PocDispatchActive"][p]=n
            s["WC3PocDispatchCarrier"][p]="named"
        self.assertTrue(action(p,p)) # Original guarantee takes priority.
        self.assertFalse(s["WC3PocFujianGuaranteeUsed"][p])
        self.assertFalse(s["WC3PocCountryBondReady"][p])
        reset()
        s["WC3PocCarrier"][p]="replacement"
        self.assertFalse(action(p,p))
        s["WC3PocCarrier"][p]="named"
        self.assertTrue(action(p,p))
        self.assertTrue(s["WC3PocFujianGuaranteeUsed"][p])
        self.assertFalse(action(p,p))
        reset()
        self.assertTrue(action(p,p))
        self.assertEqual(sums,[10,10,6])
        self.assertEqual(s["WC3PocCargo"][2],4)

    def test_collected_honor_cannot_pay_after_defection_or_lost_customs_control(self):
        s=self.s
        p, route, origin = 0, 3, 2
        s["WC3PocAllegiance"][p]=2
        s["WC3Poc_StampCoastalService"](p,22,origin)
        self.assertTrue(s["WC3Poc_CoastalHonor"](p,2,origin))
        self.closed.add((p,self.orders[route]["destination"]))
        state={"DispatchActive":{p:route},"DispatchDeadline":{p:20},"DispatchCarrier":{p:"booked"},
               "Carrier":{p:"booked"},"DispatchLots":{route:4},"Cargo":{2:4},"DispatchClosed":{},
               "DispatchRenewing":{},"DispatchStudy":{},"DispatchFulfilled":{},
               "CountryBondReady":{p:True},"FujianGuaranteeUsed":{}}
        s.update({"WC3Poc"+name:defaultdict(int,values) for name,values in state.items()})
        paid=[]
        s.update(WC3PocCouncilRounds=10,WC3Poc_SponsorAudience=lambda *_:False,
                 WC3Poc_HasIllicitPrefix=lambda *_:False,
                 WC3Poc_FindPortMatching=lambda p,hull,port:port if hull=="booked" else 0,
                 WC3Poc_StoryCost=lambda p,g,w:paid.append(-g) or True)
        run_functions(s,[(SRC/"dispatch.j","WC3Poc_DispatchReturn")])
        action=s["WC3Poc_DispatchReturn"]

        def rebook():
            s["WC3PocDispatchActive"][p]=route
            s["WC3PocDispatchCarrier"][p]="booked"

        s["WC3PocAllegiance"][p]=1
        self.assertTrue(action(p,p))
        self.assertEqual(paid,[6])
        self.assertFalse(s["WC3PocFujianGuaranteeUsed"][p])
        self.assertTrue(s["WC3PocCountryBondReady"][p])
        rebook()
        s["WC3PocAllegiance"][p]=2
        s["WC3PocPoliticalOwner"][origin]=1
        self.assertTrue(action(p,p))
        self.assertEqual(paid,[6,6])
        self.assertFalse(s["WC3PocFujianGuaranteeUsed"][p])
        rebook()
        s["WC3PocPoliticalOwner"][origin]=2
        self.closed.add((p,origin))
        self.assertFalse(action(p,p))
        self.assertEqual(paid,[6,6])
        self.closed.remove((p,origin))
        self.assertTrue(action(p,p))
        self.assertFalse(action(p,p))
        self.assertEqual(paid,[6,6,10])
        self.assertTrue(s["WC3PocFujianGuaranteeUsed"][p])
        self.assertTrue(s["WC3PocCountryBondReady"][p])
        self.assertEqual(s["WC3PocCargo"][2],4)
