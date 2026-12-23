from collections import defaultdict
import json
from pathlib import Path
import re
import unittest

from institution_catalog import compile_institutions
from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class SurveyRuntimeTests(unittest.TestCase):
    def test_paid_exact_cutter_must_complete_both_legs_before_one_service(self):
        state = {f"WC3Poc{name}": defaultdict(int) for name in (
            "SurveySerial SurveyCourse SurveyKey SurveyHull SurveyOutbound SurveySecond SurveyDone Ship ShipSelected "
            "ShipClass ShipVariant ShipFreight BranchStudyDone ExploreCharted"
        ).split()}
        for name, values in {
            "Ship": {1: "cutter", 2: "spare"},
            "ShipSelected": {0: 1}, "ShipClass": {1: 2, 2: 2}, "ShipVariant": {1: 5, 2: 5},
            "BranchStudyDone": {2: True}, "ExploreCharted": {5: True, 6: True, 8: True},
        }.items():
            state["WC3Poc" + name].update(values)
        position = {"cutter": 6, "spare": 5}
        owner = {"cutter": 0, "spare": 0}
        busy, closed = set(), set()
        payments, updates, notices = [], [], []
        cash = [29]

        def pay(p, gold, wood):
            if cash[0] < gold:
                return False
            cash[0] -= gold
            payments.append((p, gold, wood))
            return True

        state.update(
            I2S=str, WC3Poc_CoastalHonor=lambda *_:False,
            GetPlayerId=int, GetUnitTypeId=lambda u: 1 if u in owner else 0,
            GetOwningPlayer=owner.get, GetWidgetLife=lambda _: 100.,
            IsUnitLoaded=lambda _: False, IsUnitHidden=lambda _: False,
            WC3Poc_ShipAssigned=lambda i, key, u: u in busy,
            WC3Poc_ExactVesselPort=lambda p, u: position.get(u, 0),
            WC3Poc_PoliticalTradeOpen=lambda p, port: port not in closed,
            WC3PocPortName={2: "Quanzhou", 5: "Tayouan", 6: "Ryukyu", 8: "Manila", 11: "Nagasaki"},
            WC3PocBranchStudyName={2:"Schools",7:"Relay Office",10:"Survey Desk"},
            WC3PocBranchStudyPort={2:6,7:6,10:11},
            WC3Poc_StoryCost=pay, WC3Poc_Say=lambda _,msg:notices.append(msg),
            WC3Poc_VeteranUpdate=lambda key: updates.append(key),
        )
        run_functions(state, [(SRC / "survey.j", "WC3Poc_" + name) for name in
                              ("SurveyStop", "SurveyNext", "SurveyHullValid", "SurveyCancel", "SurveyGold",
                               "SurveyStart", "SurveyCheck", "SurveyBoard")] +
                      [(SRC / "naval.j", "WC3Poc_ConvoyService")])
        start, check = state["WC3Poc_SurveyStart"], state["WC3Poc_SurveyCheck"]
        self.assertFalse(start(0, 0, 1))
        cash[0] = 100
        self.assertFalse(start(0, 0, 2))
        self.assertEqual(notices[-1],"Fund this institution first: Relay Office | Ryukyu")
        state["WC3PocExploreCharted"][5] = False
        self.assertFalse(start(0,0,1))
        self.assertEqual(notices[-1],"Chart this harbor first: Tayouan")
        self.assertEqual(payments,[])
        state["WC3PocExploreCharted"][5] = True
        self.assertTrue(start(0, 0, 1))
        self.assertFalse(check(0, 0))  # Can't substitute the spare already at Tayouan.
        self.assertEqual(payments, [(0, 30, 4)])
        position["cutter"] = 5
        closed.add(5)
        self.assertFalse(check(0, 0))
        closed.clear()
        self.assertTrue(check(0, 0))
        self.assertFalse(check(0, 0))  # Cannot complete at the same berth.
        self.assertEqual(updates, [])
        position["cutter"] = 6
        owner["cutter"] = 1
        self.assertFalse(check(0, 0))
        owner["cutter"] = 0
        busy.add("cutter")
        self.assertFalse(check(0, 0))
        busy.clear()
        self.assertTrue(check(0, 0))
        self.assertFalse(check(0, 0))
        self.assertFalse(start(0, 0, 1))
        self.assertEqual(state["WC3PocShipFreight"][1], 1)
        self.assertEqual(state["WC3PocShipFreight"][2], 0)
        self.assertEqual(updates, [1])
        state["WC3PocBranchStudyDone"][7] = True
        self.assertTrue(start(0, 0, 2))
        state["WC3Poc_SurveyCancel"](0)
        self.assertFalse(check(0, 0))
        self.assertEqual(updates, [1])
        self.assertEqual(payments, [(0, 30, 4), (0, 50, 6)])

        # Fund the actual institution that authorizes the third circuit.
        # The scenario compiler supplies the same catalog used by the archive.
        catalog=SRC.parent/"scenario"
        inst=json.loads((catalog/"branch-research.json").read_text())
        companies={r["id"]:r for r in json.loads((catalog/"company-roster.json").read_text())["companies"]}
        licensed=json.loads((catalog/"dispatches.json").read_text())["licensed"]
        inst_src=SRC/"institutions.j"
        compiled=compile_institutions(inst,inst_src.read_bytes(),companies,licensed).decode()
        for name,index,value in re.findall(r"set (\w+)\[(\d+)\] = (.*)",compiled):
            state.setdefault(name,defaultdict(int))[int(index)]=json.loads(value)
        state.update(WC3PocBranchStudyCount=len(inst["institutions"]),udg_Date=[1704], IMaxBJ=max,
                     WC3PocResearchStage=defaultdict(int,{0:3,1:3}),
                     WC3PocPortRespect=defaultdict(int,{11:9,43:9}),
                     WC3PocSchoolFundDonor=defaultdict(int),
                     WC3Poc_BranchStudyLocalPrice=lambda p,n,y:state["WC3Poc_BranchStudyPrice"](n,y))
        state["WC3Poc_SchoolVisitReady"] = lambda *_: True  # Economy model; physical visit checked separately.
        run_functions(state,[(inst_src,"WC3Poc_"+n) for n in ("BranchStudyPrice","BranchStudyBlock","StudyBranch")])
        study=state["WC3Poc_StudyBranch"]
        cash[0]=300
        study(0,11,10)
        self.assertFalse(state["WC3PocBranchStudyDone"][10])
        state["udg_Date"][0]=1715
        study(0,6,10)
        self.assertFalse(state["WC3PocBranchStudyDone"][10])
        study(0,11,10)
        study(0,11,10)
        self.assertTrue(state["WC3PocBranchStudyDone"][10])
        self.assertFalse(state["WC3PocBranchStudyDone"][42])
        self.assertEqual(payments,[(0,30,4),(0,50,6),(0,121,17)])
        state["WC3PocExploreCharted"].update({2:True,11:True})
        self.assertFalse(start(0,0,3))
        self.assertIn("Complete the Tayouan and Manila surveys",notices[-1])
        state["WC3PocSurveyDone"][2] = True
        closed.add(2)
        self.assertFalse(start(0,0,3))
        self.assertIn("Quanzhou must be open",notices[-1])
        self.assertEqual(payments,[(0,30,4),(0,50,6),(0,121,17)])
        closed.remove(2)
        self.assertTrue(start(0,0,3))
        next_port=state["WC3Poc_SurveyNext"]
        self.assertEqual(next_port(0),11)
        position["cutter"]=2
        self.assertFalse(check(0,0))
        position["cutter"]=11
        self.assertTrue(check(0,0))
        self.assertEqual(next_port(0),2)
        position["cutter"]=6
        self.assertFalse(check(0,0))
        position["cutter"]=2
        self.assertTrue(check(0,0))
        self.assertEqual(next_port(0),6)
        self.assertEqual(state["WC3PocShipFreight"][1],1)
        position["cutter"]=6
        self.assertTrue(check(0,0))
        self.assertFalse(check(0,0))
        self.assertTrue(state["WC3PocSurveyDone"][3])
        self.assertEqual(state["WC3PocShipFreight"][1],3)
        self.assertEqual(payments[-1],(0,75,10))
