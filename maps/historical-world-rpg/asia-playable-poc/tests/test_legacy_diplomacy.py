from collections import defaultdict
from pathlib import Path
import unittest

from build import record_original_diplomacy
from jass_subset import run_functions

SOURCE = Path(__file__).resolve().parents[1] / "src/trade_access.j"
PEACE = b"call SetPlayerAllianceStateBJ(GetTriggerPlayer(),ConvertedPlayer(bj_forLoopAIndex),bj_ALLIANCE_ALLIED_VISION)"
WAR = (b"call SetPlayerAllianceStateBJ(GetTriggerPlayer(),ConvertedPlayer(bj_forLoopAIndex),bj_ALLIANCE_UNALLIED)\n"
       b"call SetPlayerAllianceStateBJ(ConvertedPlayer(bj_forLoopAIndex),GetTriggerPlayer(),bj_ALLIANCE_UNALLIED)")


class LegacyDiplomacyTests(unittest.TestCase):
    def test_injected_observation_follows_both_unchanged_native_actions(self):
        original = b"".join(b"function Trig_WaiJiao" + str(i).encode() + b"Actions takes nothing returns nothing\n"
                            + PEACE + b"\n" + WAR + b"\nendfunction\n" for i in (4,5))
        patched = record_original_diplomacy(original)
        self.assertEqual(patched.count(WAR + b"\nset WC3PocOriginalDeclaredWar["),2)
        self.assertEqual(patched.count(PEACE + b"\nif not IsPlayerEnemy("),2)
        self.assertEqual(patched.count(b"] = true"),4)
        with self.assertRaises(ValueError):
            record_original_diplomacy(patched)
        with self.assertRaises(ValueError):
            record_original_diplomacy(original.replace(WAR, b"", 1))

    def test_declared_hostility_follows_actual_residence_and_does_not_replace_embargo(self):
        owners = {1:7,5:None,8:11}
        enemies = {(0,7),(7,0),(0,11)}
        state = dict(WC3Poc_OriginalSovereign=owners.get, GetPlayerId=int,
                     IsPlayerEnemy=lambda p,q:(p,q) in enemies, WC3PocOriginalDeclaredWar=defaultdict(bool),
                     WC3PocAllegiance=defaultdict(int), WC3PocPoliticalOwner={1:2,5:2,8:2},
                     WC3PocPirateBanUntil=defaultdict(int), WC3PocCoastalWar=defaultdict(int),
                     WC3PocCouncilRounds=20,I2S=str)
        names = ("WC3Poc_OriginalTradeRestricted","WC3Poc_PoliticalTradeOpen","WC3Poc_TradeRestriction","WC3Poc_MarketClosedMessage")
        run_functions(state, [(SOURCE,n) for n in names])
        trade=state[names[1]]
        reason=state[names[3]]
        self.assertTrue(trade(0,1))  # Default enemies are not a declaration.
        state["WC3PocOriginalDeclaredWar"][7]=True
        self.assertFalse(trade(0,1))
        self.assertIn("original city owner",reason(0,1))
        state["WC3PocPirateBanUntil"][1]=22
        self.assertIn("Council rounds remaining: 2",reason(0,1))
        state["WC3PocPirateBanUntil"][1]=20
        self.assertIn("original city owner",reason(0,1))
        self.assertTrue(trade(0,5))
        self.assertTrue(trade(0,8))
        enemies.remove((0,7))  # One-sided offer does not reopen the port.
        self.assertFalse(trade(0,1))
        enemies.remove((7,0))
        self.assertTrue(trade(0,1))
        state["WC3PocOriginalDeclaredWar"][11]=True
        owners[1]=11
        self.assertFalse(trade(0,1))  # Actual title transfer, not customs.
        owners[5]=27
        enemies.add((0,27))
        state["WC3PocOriginalDeclaredWar"][27]=True
        self.assertTrue(trade(0,5))  # A neutral slot cannot alias a mapped pair.
        enemies.clear()
        state["WC3PocAllegiance"][0]=1
        state["WC3PocCoastalWar"][1]=2
        self.assertFalse(trade(0,1))
        self.assertIn("local trade authority",reason(0,1))
