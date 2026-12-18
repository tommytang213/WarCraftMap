import copy
import json
import unittest
from pathlib import Path

from port_catalog import compile_crews

HERE = Path(__file__).resolve().parents[1]


class RecruitCatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "scenario/crew.json").read_text())
        self.ports = json.loads((HERE / "scenario/ports.json").read_text())["ports"]
        self.src = (HERE / "src/crew.j").read_bytes()

    def test_build_generates_recruit_spawns_and_equipment_effects(self):
        rendered = compile_crews(self.data, self.src, self.ports)
        self.assertIn(b"set WC3PocCrewCount = 4", rendered)
        self.assertEqual(rendered.count(b"set WC3PocCrewLandX["), 4)
        self.assertIn(b'set WC3PocEquipmentPair[2] = 3', rendered)
        self.assertNotIn(b"@CREW_CATALOG@", rendered)

    def test_reject_changed_type_and_spawn_outside_harbor(self):
        for field, value in (("unit", "xxxx"), ("landX", 0)):
            altered = copy.deepcopy(self.data)
            altered["recruits"][0][field] = value
            with self.assertRaises(ValueError):
                compile_crews(altered, self.src, self.ports)
