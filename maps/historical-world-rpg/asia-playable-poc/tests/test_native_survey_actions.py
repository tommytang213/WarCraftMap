from collections import defaultdict
from pathlib import Path
import unittest
from jass_subset import run_functions
SRC=Path(__file__).resolve().parents[1]/"src"

class NativeSurveyTests(unittest.TestCase):
    def setUp(self):
        g=self.g={f"WC3Poc{name}":defaultdict(int) for name in "SurveySerial SurveyCourse SurveyKey SurveyHull SurveyOutbound SurveySecond SurveyDone Ship ShipSelected ShipClass ShipVariant ShipFreight BranchStudyDone ExploreCharted".split()}
        for name,vals in {"Ship":{1:"cutter",2:"other"},"ShipClass":{1:2,2:2},"ShipVariant":{1:5,2:5},"BranchStudyDone":{2:True,7:True,10:True},"ExploreCharted":{2:True,5:True,6:True,8:True,11:True}}.items():
            g["WC3Poc"+name].update(vals)
        for n in ("Site","Damage","Gold","Wood"):g["WC3PocNativeRepair"+n]=defaultdict(int)
        g["WC3PocNativeRepairHull"]=defaultdict(lambda:None)
        self.payments=[];self.gold=300;self.closed=set();self.discount=False;self.valid=True
        g.update(WC3PocWorldPort={1:6,2:6},WC3PocNativeMarketMode={1:7,2:6},GetPlayerId=int,GetUnitTypeId=lambda _:1,
                 GetUnitName=str,GetOwningPlayer=lambda _:0,GetWidgetLife=lambda _:100,IsUnitLoaded=lambda _:False,IsUnitHidden=lambda _:False,
                 WC3Poc_ShipAssigned=lambda *_:False,WC3Poc_NativeRepairKey=lambda p,i,s,h: (1 if h=="cutter" else 2) if self.valid else 0,
                 WC3Poc_ExactVesselPort=lambda *_:6,WC3Poc_PoliticalTradeOpen=lambda p,n:n not in self.closed,WC3Poc_CoastalHonor=lambda *_:self.discount,
                 WC3PocPortName={2:"Quanzhou",5:"Tayouan",6:"Ryukyu",8:"Manila",11:"Nagasaki"},
                 WC3PocBranchStudyName={2:"Schools",7:"Relay",10:"Desk"},WC3PocBranchStudyPort={2:6,7:6,10:11},
                 WC3Poc_StoryCost=self.pay,WC3Poc_Say=lambda *_:None,I2S=str,WC3Poc_ShipSelect=self.select)
        run_functions(g,[(SRC/"survey.j","WC3Poc_"+n) for n in ("SurveyStop","SurveyGold","SurveyHullValid","SurveyStart")]+
            [(SRC/"world_native_contacts.j","WC3Poc_Native"+n) for n in ("RepairClear","SurveyStart")])
    def pay(self,p,g,w):
        if self.gold<g:return False
        self.gold-=g;self.payments.append((g,w));return True
    def select(self,p,i,n):
        self.g["WC3PocShipSelected"][i]=n;return True
    def click(self,course=1,site=1,hull="cutter"):
        return self.g["WC3Poc_NativeSurveyStart"](0,0,site,hull,course)
    def test_exact_cutter_and_cost_two_clicks(self):
        self.assertTrue(self.click());self.assertEqual(self.payments,[]);self.assertEqual(self.g["WC3PocShipSelected"][0],0)
        self.assertTrue(self.click());self.assertEqual(self.payments,[(30,4)])
        self.assertEqual(self.g["WC3PocSurveyHull"][0],"cutter")
        self.assertFalse(self.click())
    def test_changed_cost_requotes_and_wrong_office_rejected(self):
        self.assertFalse(self.click(site=2));self.assertTrue(self.click(2));self.discount=True
        self.assertTrue(self.click(2));self.assertEqual(self.payments,[])
        self.assertTrue(self.click(2));self.assertEqual(self.payments,[(40,6)])
    def test_distinct_cutter_and_serial_never_accept_old_quote(self):
        self.assertTrue(self.click());self.assertTrue(self.click(hull="other"));self.assertEqual(self.payments,[])
        self.g["WC3PocSurveySerial"][0]=2
        self.assertTrue(self.click(hull="other"));self.assertEqual(self.payments,[])
        self.assertTrue(self.click(hull="other"));self.assertEqual(self.g["WC3PocSurveyHull"][0],"other")
    def test_circuit_requires_both_earlier_courses_and_quanzhou(self):
        self.assertFalse(self.click(3));self.g["WC3PocSurveyDone"][1]=True;self.g["WC3PocSurveyDone"][2]=True
        self.closed.add(2);self.assertFalse(self.click(3));self.closed.clear()
        self.assertTrue(self.click(3));self.assertTrue(self.click(3));self.assertEqual(self.payments,[(75,10)])
