import copy
import json
import unittest
from pathlib import Path

from port_catalog import compile_civic
HERE = Path(__file__).resolve().parents[1]


class CivicCatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "scenario/civic.json").read_text())
        self.src = (HERE / "src/civic.j").read_bytes()

    def test_every_port_gets_work_and_every_tier_has_school(self):
        result = compile_civic(self.data, self.src, 11, 6)
        self.assertEqual(result.count(b"set WC3PocCivicWorkName["), 11)
        self.assertIn(b"set WC3PocTechRequires[3] = 2", result)
        good = json.loads((HERE / "scenario/markets.json").read_text())
        for civic, market in zip(self.data["ports"], good["ports"]):
            self.assertEqual(civic["port"], market["port"])
            self.assertIn(civic["good"], market["surplus"])

    def test_reject_missing_school_invalid_good_or_bypassed_prerequisite(self):
        missing = copy.deepcopy(self.data)
        for port in missing["ports"]:
            if port["school"] == 3:
                port["school"] = 0
        with self.assertRaises(ValueError):
            compile_civic(missing, self.src, 11, 6)
        invalid = copy.deepcopy(self.data)
        invalid["ports"][0]["good"] = 7
        with self.assertRaises(ValueError):
            compile_civic(invalid, self.src, 11, 6)
        bypass = copy.deepcopy(self.data)
        bypass["research"][2]["requires"] = 0
        with self.assertRaises(ValueError):
            compile_civic(bypass, self.src, 11, 6)
