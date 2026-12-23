from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path
import re
import unittest

from institution_catalog import compile_institutions
from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src/institutions.j"


class BranchResearchTests(unittest.TestCase):
    def setUp(self):
        self.d = json.loads((ROOT / "scenario/branch-research.json").read_text())
        self.licensed = json.loads((ROOT / "scenario/dispatches.json").read_text())["licensed"]
        self.companies = {r["id"]: r for r in json.loads(
            (ROOT / "scenario/company-roster.json").read_text())["companies"]}

    def test_catalog_rejects_cyclic_or_missing_duplicate_or_dangling_unlock(self):
        for field,value in (("requires",3), ("company",4), ("company",77), ("port",1),
                            ("year",False), ("earlyPremium",0)):
            with self.subTest(field=field,value=value):
                bad = deepcopy(self.d)
                bad["institutions"][2][field] = value
                with self.assertRaises(ValueError):
                    compile_institutions(bad, SRC.read_bytes(), self.companies, self.licensed)

    def test_study_checks_prerequisite_then_charges_exact_early_price_once_and_only_enables_that_player(self):
        script = compile_institutions(self.d, SRC.read_bytes(), self.companies, self.licensed).decode()
        g = {"WC3PocBranchStudyCount":len(self.d["institutions"]), "WC3PocBranchStudyDone":defaultdict(bool),
             "WC3PocResearchStage":defaultdict(int,{0:3,1:3}),
             "WC3PocPortRespect":defaultdict(int,{4:6,6:6,8:8,38:6,40:8})}
        for key,n,val in re.findall(r"set (\w+)\[(\d+)\] = (.*)", script):
            g.setdefault(key,defaultdict(int))[int(n)] = json.loads(val)
        g["WC3PocBranchStudyTrade"] = defaultdict(int, g["WC3PocBranchStudyTrade"])
        wallet, receipts, open_ports = [400,50], [], {1,4,6,8}

        def pay(p,gold,lumber):
            if wallet[0]<gold or wallet[1]<lumber:
                return False
            wallet[0] -= gold
            wallet[1] -= lumber
            receipts.append((p,gold,lumber))
            return True

        g.update(udg_Date=[1613], IMaxBJ=max, GetPlayerId=int, I2S=str, WC3Poc_Say=lambda *_:None,
                 WC3Poc_StoryCost=pay, WC3Poc_PoliticalTradeOpen=lambda p,n:n in open_ports)
        g["WC3Poc_BranchStudyLocalPrice"] = lambda p,n,y:g["WC3Poc_BranchStudyPrice"](n,y)
        g["WC3Poc_SchoolVisitReady"] = lambda *_: True  # Economy model; physical visit checked separately.
        run_functions(g, [(SRC,"WC3Poc_"+n) for n in ("BranchStudyPrice","BranchStudyReady","BranchStudyBlock","StudyBranch")])
        study, ready = g["WC3Poc_StudyBranch"],g["WC3Poc_BranchStudyReady"]
        study(0,8,3)
        study(0,1,2)
        self.assertEqual(receipts,[])
        study(0,6,2)
        study(0,8,3)   # 11 years ahead, not yet available.
        self.assertEqual(receipts,[(0,93,12)])
        g["udg_Date"][0] = 1620
        open_ports.remove(8)
        study(0,8,3)
        open_ports.add(8)
        self.assertEqual(receipts,[(0,93,12)])
        study(0,8,3)
        study(0,8,3)
        self.assertEqual(receipts,[(0,93,12),(0,213,16)])
        self.assertEqual(wallet,[94,22])
        self.assertTrue(ready(0,6))
        self.assertTrue(ready(0,5))
        self.assertFalse(ready(0,4))
        self.assertFalse(ready(1,6))
        self.assertEqual(g["WC3Poc_BranchStudyPrice"](3,1624),125)
        study(0,4,4)
        self.assertEqual(receipts[-1],(0,64,7))
        self.assertTrue(g["WC3PocBranchStudyDone"][4])
        self.assertFalse(g["WC3PocBranchStudyDone"][36])
        self.assertEqual(g["WC3PocBranchStudyTrade"][4],23)
        self.assertEqual(wallet,[30,15])

        # Open two late lanes with separate technology and geography, not a
        # global freight flag. One early request must cover its exact premium.
        wallet[:] = [600, 80]
        open_ports.update((7,11))
        g["WC3PocPortRespect"].update({7:7,11:9})
        g["udg_Date"][0] = 1671
        study(0,7,9)
        self.assertEqual(wallet,[600,80])
        g["udg_Date"][0] = 1679
        study(0,7,9)
        self.assertEqual(receipts[-1],(0,122,10))
        self.assertTrue(g["WC3PocBranchStudyDone"][9])
        self.assertEqual(g["WC3PocBranchStudyTrade"][9],25)
        g["udg_Date"][0] = 1715
        study(0,11,10)
        self.assertFalse(g["WC3PocBranchStudyDone"][10])
        g["WC3PocPortRespect"][6]=8
        study(0,6,7)
        self.assertTrue(g["WC3PocBranchStudyDone"][7])
        study(0,11,10)
        self.assertEqual(receipts[-1],(0,121,17))
        self.assertTrue(g["WC3PocBranchStudyDone"][10])
        self.assertFalse(g["WC3PocBranchStudyDone"][42])

    def test_inspection_previews_actual_use_without_charging_or_granting(self):
        script = compile_institutions(self.d, SRC.read_bytes(), self.companies, self.licensed).decode()
        notes = []
        g = dict(WC3PocBranchStudyCount=len(self.d["institutions"]), WC3PocBranchStudyDone=defaultdict(bool),
                 WC3PocResearchStage=defaultdict(int), WC3PocPortRespect=defaultdict(int),
                 WC3PocCompanyOfferName={k:v["name"] for k,v in self.companies.items()},
                 WC3PocDispatchTitle={r["id"]:r["title"] for r in self.licensed},
                 WC3PocPortName={4:"Hangzhou",6:"Ryukyu",8:"Manila"}, I2S=str, IMaxBJ=max, GetPlayerId=int,
                 WC3Poc_Say=lambda p,msg: notes.append((p,msg)), udg_Date=[1591])
        open_ports={4,6,8}
        g["WC3Poc_PoliticalTradeOpen"]=lambda p,n:n in open_ports
        for key,n,val in re.findall(r"set (\w+)\[(\d+)\] = (.*)",script):
            g.setdefault(key,defaultdict(int))[int(n)]=json.loads(val)
        names=("BranchStudyBlock","BranchStudyStatus","BranchStudyEffects","BranchStudyInspect")
        run_functions(g,[(SRC, "WC3Poc_" + n) for n in names])
        inspect = g["WC3Poc_BranchStudyInspect"]
        inspect(0,7)
        self.assertIn("opens in 1645",notes[0][1])
        self.assertIn("Hangzhou Guardship",notes[-1][1])
        self.assertIn("Hangzhou shipyard",notes[-1][1])
        self.assertNotIn("-ship",notes[-1][1])
        g["udg_Date"][0]=1655
        inspect(0,7)
        self.assertIn("needs civic tier 2",notes[-3][1])
        g["WC3PocResearchStage"][0]=2
        inspect(0,7)
        self.assertIn("needs Coastal Signal Schools",notes[-3][1])
        g["WC3PocBranchStudyDone"][2]=True
        inspect(0,7)
        self.assertIn("local trust short",notes[-3][1])
        g["WC3PocPortRespect"][6]=8
        open_ports.remove(6)
        inspect(0,7)
        self.assertIn("school closed",notes[-3][1])
        open_ports.add(6)
        inspect(0,7)
        self.assertIn("eligible at school",notes[-3][1])
        self.assertFalse(g["WC3PocBranchStudyDone"][7])
        inspect(1,4)
        self.assertIn(self.licensed[0]["title"],notes[-1][1])
        self.assertFalse(g["WC3PocBranchStudyDone"][36])
        self.assertEqual(notes[-1][0],1)

    def test_license_catalog_rejects_wrong_origin_wrong_study_and_orphan(self):
        for field, value in (("origin", 2), ("study", 5)):
            bad = deepcopy(self.licensed)
            bad[0][field] = value
            with self.assertRaises(ValueError):
                compile_institutions(self.d, SRC.read_bytes(), self.companies, bad)
        with self.assertRaises(ValueError):
            compile_institutions(self.d, SRC.read_bytes(), self.companies, self.licensed[1:])
