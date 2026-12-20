from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "naval.j"


class NavalScreenTests(unittest.TestCase):
    def test_active_defender_can_disperse_exact_flotilla_once(self):
        fields = ("Allegiance PoliticalOwner CoastalWar FactionCampaignGoal "
                  "CampaignChallenger PoliticalPressure PortRespect FactionSeaService")
        s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        for field, values in {
            "Allegiance": {0: 1, 1: 1},
            "PoliticalOwner": {3: 1}, "CoastalWar": {1: 2, 2: 1},
            "FactionCampaignGoal": {2: 3}, "CampaignChallenger": {2: 1},
            "PoliticalPressure": {3: 6},
        }.items():
            s[f"WC3Poc{field}"].update(values)
        fleets = {2: 1}
        s.update(IMaxBJ=max, WC3Poc_FlotillaBonus=lambda f, p: fleets.get(f, 0),
                 WC3Poc_FlotillaClear=lambda f: fleets.pop(f),
                 WC3Poc_FindPortMatching=lambda p, u, n: n if u == "local" else 0)
        run_functions(s, [(SRC, "WC3Poc_ScreenValid"), (SRC, "WC3Poc_ScreenResolve")])
        screen = s["WC3Poc_ScreenResolve"]
        self.assertFalse(screen(1, 1, 2, 3, "local"))
        self.assertFalse(screen(0, 0, 2, 3, "remote"))
        s["WC3PocCoastalWar"][2] = 0
        self.assertFalse(screen(0, 0, 2, 3, "local"))
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 6)
        s["WC3PocCoastalWar"][2] = 1
        self.assertTrue(screen(0, 0, 2, 3, "local"))
        self.assertFalse(screen(0, 0, 2, 3, "local"))
        self.assertEqual(s["WC3PocPoliticalPressure"][3], 4)
        self.assertEqual(s["WC3PocPortRespect"][3], 2)
        self.assertEqual(dict(s["WC3PocFactionSeaService"]), {1: 1})

    def test_guard_must_win_its_own_local_live_encounter_and_only_once(self):
        fields = ("Allegiance PoliticalOwner CoastalWar FactionCampaignGoal CampaignChallenger "
                  "FactionSeaService FactionSeaWinRecorded PatrolRaider Ship PortRoadsteadX PortRoadsteadY")
        s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        for field, values in {
            "Allegiance": {0: 1}, "PoliticalOwner": {3: 1}, "CoastalWar": {1: 2, 2: 1},
            "FactionCampaignGoal": {2: 3}, "CampaignChallenger": {2: 1},
            "PatrolRaider": {0: "guard"}, "Ship": {1: "escort"}, "PortRoadsteadX": {3: 1000},
        }.items():
            s[f"WC3Poc{field}"].update(values)
        pos = {"guard": 1700}
        owner = {"escort": 0, "guard": 15}
        s.update(Player=int, PLAYER_NEUTRAL_AGGRESSIVE=15, GetOwningPlayer=owner.get,
                 WC3Poc_FlotillaBonus=lambda *_: 1,
                 GetUnitX=pos.get, GetUnitY=lambda _: 0)
        run_functions(s, [(SRC, name) for name in ("WC3Poc_ScreenValid", "WC3Poc_FlotillaGuardWin")])
        win = s["WC3Poc_FlotillaGuardWin"]
        win(0, 2, 3, 1, "other")          # Wrong enemy.
        win(0, 2, 3, 1, "guard")          # Too far from roadstead.
        pos["guard"] = 1600
        s["WC3PocCoastalWar"][2] = 0
        win(0, 2, 3, 1, "guard")          # Annexed/lapsed campaign.
        s["WC3PocCoastalWar"][2] = 1
        owner["escort"] = 4
        win(0, 2, 3, 1, "guard")          # Captured or transferred escort.
        self.assertEqual(s["WC3PocFactionSeaService"][2], 0)
        owner["escort"] = 0
        win(0, 2, 3, 1, "guard")
        win(0, 2, 3, 1, "guard")
        self.assertEqual(s["WC3PocFactionSeaService"][2], 1)
        self.assertEqual(s["WC3PocFactionSeaService"][1], 0)

    def test_only_exact_sortie_ends_on_owner_change_and_cannot_revive(self):
        active = defaultdict(int,{0:3,1:7})
        owners = {"first":0,"second":0,"foreign":1}
        unit=["second"]
        ended=[]
        def end(i):
            active[i]=0
            ended.append(i)
        g=dict(Player=int, GetTriggerUnit=lambda:unit[0], GetOwningPlayer=owners.__getitem__,
               WC3PocPatrolPort=active, WC3PocPatrolShip={0:1,1:9},
               WC3PocShip={1:"first",2:"second",9:"foreign"}, WC3Poc_EndPatrol=end,
               WC3Poc_Say=lambda *args:None)
        run_functions(g,[(SRC,"WC3Poc_PatrolOwnerChanged")])
        transfer=g["WC3Poc_PatrolOwnerChanged"]
        owners["second"]=1; transfer()
        unit[0]="first"; owners["first"]=1; transfer()
        owners["first"]=0; transfer()
        self.assertEqual((ended,active[0],active[1]),([0],0,7))
