from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "landwatch.j"


class WatchRuntimeTests(unittest.TestCase):
    def test_distinct_port_bounties_and_threat_modifiers(self):
        namespace = {
            "BlzGetUnitMaxHP": lambda u: u["max_hp"],
            "BlzSetUnitMaxHP": lambda u, hp: u.update(max_hp=hp),
            "BlzGetUnitArmor": lambda u: u["armor"],
            "BlzSetUnitArmor": lambda u, arm: u.update(armor=arm),
            "SetWidgetLife": lambda u, hp: u.update(hp=hp),
            "I2R": float,
        }
        operations = ("Title", "Name", "Time", "Gold", "Trust", "Tune")
        run_functions(namespace, [(SRC, "WC3Poc_Watch" + op) for op in operations])
        titles, names = set(), set()
        for port, seconds, gold, trust, extra_hp, extra_armor in (
            (1, 90, 50, 2, 0, 0), (2, 75, 65, 2, 40, 0),
            (6, 45, 75, 3, 0, 1), (8, 110, 95, 3, 80, 2),
        ):
            with self.subTest(port=port):
                titles.add(namespace["WC3Poc_WatchTitle"](port))
                names.add(namespace["WC3Poc_WatchName"](port))
                self.assertEqual(namespace["WC3Poc_WatchTime"](port), seconds)
                self.assertEqual(namespace["WC3Poc_WatchGold"](port), gold)
                self.assertEqual(namespace["WC3Poc_WatchTrust"](port), trust)
                threat = {"max_hp": 100, "hp": 100, "armor": 1}
                namespace["WC3Poc_WatchTune"](threat, port)
                self.assertEqual(threat, dict(max_hp=100 + extra_hp,
                                              hp=100 + extra_hp, armor=1 + extra_armor))
        self.assertEqual(len(titles), 4)
        self.assertEqual(len(names), 4)
        for port in (0, 3, 4, 5, 7, 9, 10, 11):
            self.assertEqual(namespace["WC3Poc_WatchTime"](port), 0)
            self.assertEqual(namespace["WC3Poc_WatchGold"](port), 0)
