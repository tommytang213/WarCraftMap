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

    def test_preview_and_abandon_do_not_pay_or_restore_the_slot(self):
        notes, removed = [], []
        cmd = ["-watch preview 1"]
        ns = dict(GetTriggerPlayer=lambda: 0, GetPlayerId=int, GetEventPlayerChatString=lambda: cmd[0],
                  IMaxBJ=max, I2S=str, WC3Poc_Say=lambda p,m: notes.append((p,m)),
                  WC3Poc_WatchStart=lambda *_: self.fail("must not start"),
                  WC3Poc_CrewAlive=lambda u,p: u == "owned" and p == 0,
                  WC3Poc_FindPort=lambda *_: 2, WC3Poc_PoliticalTradeOpen=lambda *_: True,
                  WC3PocCompanyUnit={1: "owned"}, WC3PocCompanyRations={1: 0},
                  WC3PocWatchAttempts={2: 1}, WC3PocWatchPaid={2: False},
                  WC3PocWatchPort={0: 2}, WC3PocWatchSeconds={0: 45},
                  WC3PocWatchCaptain={0: "owned"}, WC3PocWatchThreat={0: "exact threat"},
                  GetWidgetLife=lambda _: 45.0, RemoveUnit=removed.append)
        run_functions(ns, [(SRC, "WC3Poc_Watch" + name) for name in
            ("Title", "Time", "Gold", "Trust", "End", "Preview", "Chat")])
        ns["WC3Poc_WatchChat"]()
        self.assertIn((0, "Attempts remaining here: 2. No attempt started."), notes)
        self.assertIn((0, "Your company needs rations before it can accept."), notes)
        self.assertEqual(ns["WC3PocWatchSeconds"][0], 45)
        cmd[0] = "-watch abandon"
        ns["WC3Poc_WatchChat"]()
        ns["WC3Poc_WatchChat"]()
        self.assertEqual(removed, ["exact threat"])
        self.assertEqual(ns["WC3PocWatchPort"][0], 0)
        self.assertEqual(ns["WC3PocWatchAttempts"], {2: 1})
        self.assertEqual(ns["WC3PocWatchPaid"], {2: False})
