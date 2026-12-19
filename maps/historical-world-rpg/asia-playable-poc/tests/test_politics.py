import copy
import json
import unittest
from pathlib import Path

from port_catalog import compile_politics

HERE = Path(__file__).resolve().parents[1]


class PoliticsCatalogTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads((HERE / "scenario/politics.json").read_text())
        self.src = (HERE / "src/politics.j").read_bytes()

    def test_paired_rivalries_and_every_port_has_controller(self):
        result = compile_politics(self.catalog, self.src, 11)
        self.assertIn(b"set WC3PocFactionCount = 5", result)
        for port in range(1, 12):
            self.assertEqual(result.count(f"set WC3PocPoliticalOwner[{port}]".encode()), 1)
        self.assertIn(b"set WC3PocFactionRival[3] = 4", result)

    def test_asymmetric_war_self_war_and_wrong_seat_rejected(self):
        for bad in ({"rival": 0}, {"rival": 1}, {"seat": 2}):
            d = copy.deepcopy(self.catalog)
            d["factions"][0].update(bad)
            with self.assertRaises(ValueError):
                compile_politics(d, self.src, 11)
