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

    def test_every_non_seat_has_an_independent_landing_and_post(self):
        result = compile_politics(self.catalog, self.src, 11)
        for i in (3, 4, 5, 9, 10, 11):
            self.assertIn(f"set WC3PocFrontLandingX[{i}]".encode(), result)
            self.assertIn(f"set WC3PocFrontPostY[{i}]".encode(), result)
        for i in (1, 2, 6, 7, 8):
            self.assertNotIn(f"set WC3PocFrontPostY[{i}]".encode(), result)
        for entry, change in ((0, {"front": [0, 0, 200, 0]}), (2, {"front": [0, 0, 0, 0]})):
            d = copy.deepcopy(self.catalog)
            d["ports"][entry].update(change)
            with self.assertRaises(ValueError):
                compile_politics(d, self.src, 11)

    def test_land_front_route_rejects_diagonal_or_long_detour(self):
        from verify_private_candidate import land_front_reachable
        self.assertFalse(land_front_reachable((0, 0), (1, 1), lambda x, y: x == y))
        self.assertTrue(land_front_reachable((0, 0), (6, 0), lambda x, y: y == 0))
        self.assertFalse(land_front_reachable((0, 0), (16, 0), lambda x, y: y == 0))
