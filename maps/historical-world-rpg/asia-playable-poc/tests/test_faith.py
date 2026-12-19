import json
import unittest
from pathlib import Path

from port_catalog import compile_faith


HERE = Path(__file__).resolve().parents[1]


class FaithCatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "scenario/faith.json").read_text())
        self.ports = json.loads((HERE / "scenario/ports.json").read_text())["ports"]
        self.template = (HERE / "src/faith.j").read_bytes()

    def test_both_networks_have_distinct_hosts_and_help(self):
        out = compile_faith(self.data, self.template, self.ports)
        self.assertEqual(out.count(b"set WC3PocFaithHost["), 6)
        self.assertIn(b"Research gold relief: Buddhist monastic schools (Quanzhou, Ryukyu, Nagasaki).", out)
        self.assertIn(b"Recruit recovery gold relief: Mazu shrine networks (Guangzhou, Tainan, Haojing).", out)

    def test_invalid_or_multiple_affiliations_at_same_host_rejected(self):
        for invalid in (0, 12, True, 2, 5):
            with self.subTest(invalid=invalid):
                self.data["networks"][1]["ports"][0] = invalid
                with self.assertRaises(ValueError):
                    compile_faith(self.data, self.template, self.ports)
