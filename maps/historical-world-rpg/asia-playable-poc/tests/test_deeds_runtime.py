from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/deeds.j"


class DeedTests(unittest.TestCase):
    def setUp(self):
        self.messages = []
        self.balance, self.palaces = 4999, 5
        self.s = dict(
            WC3PocDeedDone=defaultdict(bool), WC3PocDeedRound=defaultdict(int),
            WC3PocCouncilRounds=14, GetPlayerId=int, Player=int,
            MAP_CONTROL_USER=0, PLAYER_SLOT_STATE_PLAYING=1, PLAYER_STATE_RESOURCE_LUMBER=2,
            GetPlayerController=lambda p: 0 if p < 3 else 1, GetPlayerSlotState=lambda p: 1,
            GetOwningPlayer=lambda unit: 0, GetTriggerUnit=lambda: "residence",
            GetTriggerPlayer=lambda: 0, IsPlayerAlly=lambda a, b: a == 1 and b == 0,
            YDWECountLivingPlayerUnitsOfTypeIdNull=lambda rawcode, p: self.palaces,
            GetPlayerState=lambda p, resource: self.balance if resource == 2 else 9999,
            WC3Poc_Say=lambda p, msg: self.messages.append((p, msg)), I2S=str,
        )
        run_functions(self.s, [(SRC, "WC3Poc_" + name) for name in
                               ("DeedTitle", "DeedRecord", "DragonDeed", "PalaceDeed", "TreasuryDeed", "DeedChat")])

    def test_palaces_credit_only_ruler_and_ally_once(self):
        event = self.s["WC3Poc_PalaceDeed"]
        event()
        self.assertEqual(self.messages, [])
        self.palaces = 6
        event()
        self.s["WC3PocCouncilRounds"] = 15
        self.palaces = 7
        event()
        self.assertEqual([p for p, _ in self.messages], [0, 1])
        self.assertEqual(self.s["WC3PocDeedRound"][2], 14)
        self.assertFalse(self.s["WC3PocDeedDone"][10])

    def test_wealth_uses_original_gold_threshold_once(self):
        event = self.s["WC3Poc_TreasuryDeed"]
        event()
        self.assertEqual(self.messages, [])
        self.balance = 5000
        event()
        self.balance = 5100
        event()
        self.assertEqual(len(self.messages), 1)
        self.assertEqual(self.balance, 5100)
        self.assertTrue(self.s["WC3PocDeedDone"][3])

    def test_dragon_is_cooperative_and_players_can_read_all_deeds(self):
        self.s["WC3Poc_DragonDeed"]()
        self.s["WC3Poc_DragonDeed"]()
        self.assertEqual([p for p, _ in self.messages], [0, 1, 2])
        self.messages.clear()
        self.s["WC3Poc_DeedChat"]()
        self.assertTrue(all(p == 0 for p, _ in self.messages))
        self.assertEqual(len(self.messages), 3)
        self.assertIn("council round 14", self.messages[0][1])
        self.assertIn("not yet achieved", self.messages[1][1])

    def test_only_legacy_goal_actions_are_rebound(self):
        text = SRC.read_text()
        expected = ("SHENGLITIAOJIAN1", "SHENGLITOAOJIAN2", "SHENGLITOAOJIAN3")
        self.assertEqual(text.count("TriggerClearActions("), len(expected))
        self.assertTrue(all(f"TriggerClearActions(gg_trg_{trigger})" in text for trigger in expected))
        for forbidden in ("CustomVictoryBJ", "CustomDefeatBJ", "PauseGame", "SetPlayerState"):
            self.assertNotIn(forbidden, text)
