"""Exercise the five optional starter contracts against the authored JASS."""
from collections import defaultdict
import json
from math import sqrt
from pathlib import Path
import unittest

from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1]


class StarterContractRuntime(unittest.TestCase):
    def setUp(self):
        self.g = g = {f"WC3Poc{k}": defaultdict(int) for k in (
            "Done Active Distance Turned Ready Kills LumberBefore OriginX OriginY LastX LastY "
            "Target GoldPay LumberPay Title Brief Bonus License LedgerVersion"
        ).split()}
        g["WC3PocVessel"] = defaultdict(lambda: None)
        self.resources = defaultdict(int)
        self.pos = {"captain": (0, 0)}
        self.owner = 0
        self.victim = "enemy"
        self.chat = ""
        for record in json.loads((ROOT / "scenario/contracts.json").read_text())["contracts"]:
            for field, suffix in (("target", "Target"), ("gold", "GoldPay"), ("lumber", "LumberPay"),
                                  ("title", "Title"), ("brief", "Brief")):
                g["WC3Poc" + suffix][record["id"]] = record[field]
        g.update(Player=int, GetPlayerId=int, I2R=float, I2S=str, R2I=int,
                 ModuloInteger=lambda a, b: int(a) % b, SquareRoot=sqrt,
                 GetUnitTypeId=lambda u: int(u is not None),
                 GetWidgetLife=lambda _: 100, GetOwningPlayer=lambda _: self.owner,
                 GetUnitX=lambda u: self.pos[u][0], GetUnitY=lambda u: self.pos[u][1],
                 GetUnitName=str, WC3Poc_Say=lambda *_: None,
                 WC3Poc_Hero=lambda p: "captain" if p == 0 else None,
                 PLAYER_STATE_RESOURCE_GOLD=1, PLAYER_STATE_RESOURCE_LUMBER=2,
                 GetPlayerState=lambda p, state: self.resources[p, state],
                 SetPlayerState=lambda p, state, n: self.resources.__setitem__((p, state), n),
                 GetKillingUnit=lambda: "captain", GetTriggerUnit=lambda: self.victim,
                 IsUnitEnemy=lambda victim, _: victim != "ally",
                 IsUnitType=lambda victim, _: victim == "structure", UNIT_TYPE_STRUCTURE=1,
                 IsUnitIllusion=lambda victim: victim == "illusion",
                 GetTriggerPlayer=lambda: 0, GetEventPlayerChatString=lambda: self.chat)
        funcs = "Completed Reset Help Take State Claim Remaining Charter LedgerCancel Chat Kill Tick"
        run_functions(g, [(ROOT / "src/gameplay.j", "WC3Poc_" + name) for name in funcs.split()])

    def command(self, value):
        self.chat = value
        self.g["WC3Poc_Chat"]()

    def walk(self, *points):
        for x in points:
            self.pos["captain"] = (x, 0)
            self.g["WC3Poc_Tick"]()

    def test_round_trip_requires_a_walked_outbound_and_return_even_after_a_jump(self):
        self.command("-hc4")
        self.walk(500, 0, 500, 2000, 2000)
        self.assertFalse(self.g["WC3PocTurned"][0])
        self.walk(1500, 1000, 500, 0)
        self.command("-hc cancel")
        self.command("-hc4")
        self.walk(500, 1000, 1500, 1000, 1500, 1550, 0, 0)
        self.command("-hc claim")
        self.assertEqual(self.resources[0, 1], 0)
        self.walk(500, 1000, 1500, 1000, 500, 0)
        self.command("-hc claim")
        self.command("-hc claim")
        self.assertEqual((self.resources[0, 1], self.resources[0, 2]), (52, 12))

    def test_travel_teleport_and_lost_captain_pay_nothing_but_retry_can_pay_once(self):
        self.command("-hc1")
        self.walk(5000, 5000)
        self.command("-hc claim")
        self.assertEqual(self.resources[0, 1], 0)
        self.walk(5500, 6000, 6500, 7000, 7500)
        self.owner = 1
        self.command("-hc claim")
        self.assertEqual(self.g["WC3PocActive"][0], 0)
        self.assertEqual(self.resources[0, 1], 0)
        self.owner = 0
        self.command("-hc1")
        self.walk(7000, 6500, 6000, 5500, 5000)
        self.command("-hc claim")
        self.command("-hc1")
        self.command("-hc claim")
        self.assertEqual((self.resources[0, 1], self.resources[0, 2]), (38, 6))

    def test_hostile_kills_filter_structures_illusions_and_other_players(self):
        self.command("-hc2")
        for victim in ("ally", "structure", "illusion", "enemy"):
            self.victim = victim
            self.g["WC3Poc_Kill"]()
        self.owner = 1
        self.g["WC3Poc_Kill"]()
        self.assertEqual(self.g["WC3PocKills"][0], 1)
        self.command("-hc claim")
        self.assertEqual(self.resources[0, 1], 0)
        self.owner = 0
        for _ in range(3):
            self.g["WC3Poc_Kill"]()
        self.assertEqual(self.g["WC3PocKills"][0], 3)
        self.command("-hc claim")
        self.assertEqual((self.resources[0, 1], self.resources[0, 2]), (46, 10))

    def test_repair_consumes_material_once_and_reserve_checks_current_net_stock(self):
        self.resources[0, 2] = 19
        self.command("-hc3")
        self.command("-hc claim")
        self.assertEqual((self.resources[0, 1], self.resources[0, 2]), (0, 19))
        self.resources[0, 2] += 1
        self.command("-hc claim")
        self.command("-hc claim")
        self.assertEqual((self.resources[0, 1], self.resources[0, 2]), (58, 0))
        self.resources[0, 2] = 90
        self.command("-hc5")
        self.resources[0, 2] = 114
        self.command("-hc claim")
        self.assertEqual(self.resources[0, 1], 58)
        self.resources[0, 2] = 115
        self.command("-hc claim")
        self.assertEqual((self.resources[0, 1], self.resources[0, 2]), (94, 122))
