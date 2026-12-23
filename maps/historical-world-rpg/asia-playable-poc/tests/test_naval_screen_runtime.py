from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "naval.j"


class NavalScreenTests(unittest.TestCase):
    def test_lost_patrol_slot_cannot_be_reused_until_its_encounter_ends(self):
        # A hull removed without a death event (or already dead before a
        # delayed cleanup callback) remains the exact assignment until timer
        # cleanup. A new hull must never inherit the encounter.
        fields=("PatrolPort PatrolShip PatrolCampaign PatrolRaid PatrolPublicWatch "
                "PatrolRaider PrizeLastHit PrizeObservedTarget PrizePreviewTarget "
                "PrizePreviewShip PrizePreviewCarrier PrizePreviewAction PatrolSeconds "
                "PatrolAuthority CampaignChallenger Ship")
        g={f"WC3Poc{k}":defaultdict(int) for k in fields.split()}
        for k,v in {"PatrolPort":{0:3,1:7},"PatrolShip":{0:1,1:9},
                    "PatrolCampaign":{0:2},"PatrolRaider":{0:"guard",1:"other guard"},
                    "PatrolSeconds":{0:20,1:20},"CampaignChallenger":{2:1},
                    "Ship":{1:"lost",2:None,9:"other ship"}}.items():
            g["WC3Poc"+k].update(v)
        life={"lost":0,"guard":10,"other guard":10,"other ship":10}
        alive={"lost":1,"guard":1,"other guard":1,"other ship":1}
        owner={"lost":0,"guard":15,"other guard":15,"other ship":1}
        removed=[]
        g.update(WC3PocBootComplete=True, GetPlayerId=int, Player=int,GetWidgetLife=lambda u:life[u],
                 GetUnitTypeId=lambda u:alive.get(u,0),
                 GetOwningPlayer=owner.get,RemoveUnit=removed.append,
                 WC3Poc_ScreenValid=lambda *_:True, WC3Poc_OriginalWarship=lambda _:True,
                 WC3Poc_Say=lambda *_:None)
        run_functions(g,[(SRC,n) for n in ("WC3Poc_FindFreeShip","WC3Poc_EndPatrol","WC3Poc_ShipTimer")])
        free=g["WC3Poc_FindFreeShip"];tick=g["WC3Poc_ShipTimer"]
        self.assertEqual(free(0),2)
        tick()
        self.assertEqual(g["WC3PocPatrolPort"][0],0)
        self.assertEqual(g["WC3PocCampaignChallenger"][2],0)
        self.assertEqual(removed,["guard"])
        self.assertEqual(g["WC3PocPatrolPort"][1],7)
        self.assertEqual(free(0),1)
        # Removed handle with zero unit type is also reserved pending cleanup.
        g["WC3PocPatrolPort"][0]=3;g["WC3PocPatrolShip"][0]=1
        g["WC3PocPatrolRaider"][0]=None;g["WC3PocPatrolSeconds"][0]=20
        alive["lost"]=0
        self.assertEqual(free(0),2)
        tick()
        self.assertEqual(free(0),1)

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
        s.update(IMaxBJ=max, GetOwningPlayer=lambda _:0, WC3Poc_FlotillaBonus=lambda f, p: fleets.get(f, 0),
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

    def test_original_screen_uses_a_specific_armed_hull_not_a_starter_or_stale_quote(self):
        primary = {"guardship":"h01S", "merchant":"h01T", "starting hull":"h003"}
        current = {"at_berth":True,"active":True}
        fields = ("Allegiance CoastalWar PatrolPort EscortAssignment CampaignChallenger Ship")
        env = {f"WC3Poc{k}":defaultdict(int) for k in fields.split()}
        env["WC3PocAllegiance"][0]=1
        env["WC3PocCoastalWar"][1]=2
        env["WC3PocShip"][7]="guardship"
        env.update(GetUnitTypeId=primary.get,
                   WC3Poc_OriginalShipAtBerth=lambda p,hull,port: p==0 and port==3 and current["at_berth"],
                   WC3Poc_ScreenValid=lambda i,a,port: current["active"] and (i,a,port)==(0,2,3))
        run_functions(env,[(SRC,"WC3Poc_"+n) for n in ("OriginalWarship","OriginalScreenReady")])
        ready=env["WC3Poc_OriginalScreenReady"]
        self.assertTrue(ready(0,0,"guardship",3))
        self.assertFalse(ready(0,0,"guardship",4))
        self.assertFalse(ready(0,0,"merchant",3))
        for wrong in ("merchant","starting hull"):
            env["WC3PocShip"][7]=wrong
            self.assertFalse(ready(0,0,wrong,3))
        env["WC3PocShip"][7]="guardship"
        for gate,key in (("PatrolPort",0),("EscortAssignment",0),("CampaignChallenger",2)):
            env["WC3Poc"+gate][key]=1
            self.assertFalse(ready(0,0,"guardship",3))
            env["WC3Poc"+gate][key]=0
        current["active"]=False
        self.assertFalse(ready(0,0,"guardship",3))

    def test_native_slot_is_reserved_for_its_own_sortie_not_another_convoy(self):
        env = dict(WC3PocShip={7:"native",1:"new"}, WC3PocEscortAssignment={0:1},
                   WC3PocPatrolPort={0:3}, WC3PocPatrolShip={0:7},
                   WC3PocImportEscortHull={1:"native"}, WC3PocImportEscortKey={1:1})
        run_functions(env, [(SRC.with_name("ship_assignment.j"),"WC3Poc_ShipAssigned")])
        assigned=env["WC3Poc_ShipAssigned"]
        self.assertTrue(assigned(0,7,"native"))
        self.assertFalse(assigned(0,7,"different native"))
        self.assertFalse(assigned(0,1,"new"))
        env["WC3PocPatrolPort"][0]=0
        self.assertFalse(assigned(0,7,"native"))
        env["WC3PocImportEscortKey"][1]=7
        self.assertTrue(assigned(0,7,"native"))
        env["WC3PocImportEscortHull"][1]="different"
        self.assertFalse(assigned(0,7,"native"))

    def test_native_screen_settles_only_for_exact_armed_hull_without_commissioned_xp(self):
        fields = ("PatrolShip PatrolPort PatrolRaider Ship PatrolRaid PatrolPublicWatch "
                  "PatrolCampaign PatrolCleared PortRespect PatrolAuthority Privateer")
        env = {f"WC3Poc{k}":defaultdict(int) for k in fields.split()}
        env["WC3PocShip"][7]="native"
        call = {"killer":"different","armed":True}
        wins, ends, xp = [], [], []
        def end(i):
            ends.append(i)
            env["WC3PocPatrolPort"][i]=0
        env.update(Player=int, GetTriggerUnit=lambda:"enemy guard", GetKillingUnit=lambda:call["killer"],
                   GetOwningPlayer=lambda _:0, WC3Poc_RaidEligible=lambda *_:False,
                   WC3Poc_PiracyRecord=lambda *_:None, WC3Poc_Say=lambda *_:None,
                   WC3Poc_FindPortMatching=lambda *a:a[-1], WC3Poc_ActivePatrolAuthority=lambda *_:0,
                   WC3Poc_PublicWatchReady=lambda *_:False, WC3Poc_PiracySuppress=lambda *_:False,
                   WC3Poc_OriginalWarship=lambda u:call["armed"] and u=="native",
                   WC3Poc_ScreenResolve=lambda *args: not wins.append(args),
                   WC3Poc_DoctrineSeaAward=lambda *args:xp.append(args),
                   WC3Poc_StoryCost=lambda *_:True, WC3Poc_EndPatrol=end, WC3Poc_FlotillaGuardWin=lambda *_:None)
        run_functions(env, [(SRC,"WC3Poc_ShipDeath")])
        for killer,armed in (("different",True),("native",False),("native",True)):
            call.update(killer=killer,armed=armed)
            env["WC3PocPatrolPort"][0]=3
            env["WC3PocPatrolShip"][0]=7
            env["WC3PocPatrolRaider"][0]="enemy guard"
            env["WC3PocPatrolCampaign"][0]=2
            env["WC3Poc_ShipDeath"]()
        self.assertEqual(wins,[(0,0,2,3,"native")])
        self.assertEqual(xp,[])
        self.assertEqual(ends,[0,0,0])

    def test_original_and_commissioned_hulls_share_one_real_campaign_settlement(self):
        for winning_key in (7, 1):
            with self.subTest(winning_key=winning_key):
                fields = ("PatrolShip PatrolPort PatrolRaider Ship PatrolRaid PatrolPublicWatch "
                          "PatrolCampaign PatrolCleared PortRespect PatrolAuthority Privateer "
                          "Allegiance PoliticalOwner CoastalWar FactionCampaignGoal "
                          "CampaignChallenger PoliticalPressure FactionSeaService")
                env = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
                for field, values in {
                    "Ship": {7: "original", 1: "commissioned", 9: "other captain"},
                    "Allegiance": {0: 1, 1: 1}, "PoliticalOwner": {3: 1},
                    "CoastalWar": {1: 2, 2: 1}, "FactionCampaignGoal": {2: 3},
                    "PoliticalPressure": {3: 6},
                }.items():
                    env[f"WC3Poc{field}"].update(values)
                flotilla = {2: 3}
                xp = []
                event = {"killer": "other captain"}
                owners = {"original": 0, "commissioned": 0, "other captain": 1}
                def end(i):
                    env["WC3PocPatrolPort"][i] = 0
                    env["WC3PocCampaignChallenger"][2] = 0
                def assign():
                    env["WC3PocPatrolShip"][0] = winning_key
                    env["WC3PocPatrolPort"][0] = 3
                    env["WC3PocPatrolRaider"][0] = "guard"
                    env["WC3PocPatrolCampaign"][0] = 2
                    env["WC3PocCampaignChallenger"][2] = 1
                env.update(
                    Player=int, IMaxBJ=max, GetTriggerUnit=lambda: "guard",
                    GetKillingUnit=lambda: event["killer"], GetOwningPlayer=owners.get,
                    GetUnitTypeId=lambda u: "h01S" if u == "original" else "custom",
                    WC3Poc_FlotillaBonus=lambda f, p: int(flotilla.get(f) == p),
                    WC3Poc_FlotillaClear=flotilla.pop, WC3Poc_FindPortMatching=lambda *a: 3,
                    WC3Poc_DoctrineSeaAward=lambda *a: xp.append(a),
                    WC3Poc_EndPatrol=end, WC3Poc_Say=lambda *_: None,
                    WC3Poc_RaidEligible=lambda *_: False, WC3Poc_PiracyRecord=lambda *_: None,
                    WC3Poc_ActivePatrolAuthority=lambda *_: 0, WC3Poc_PublicWatchReady=lambda *_: False,
                    WC3Poc_PiracySuppress=lambda *_: False, WC3Poc_StoryCost=lambda *_: True,
                    WC3Poc_FlotillaGuardWin=lambda *_: None,
                )
                run_functions(env, [(SRC, "WC3Poc_" + n) for n in
                    ("ScreenValid", "OriginalWarship", "ScreenResolve", "ShipDeath")])
                death = env["WC3Poc_ShipDeath"]
                assign()
                death()
                self.assertEqual(flotilla, {2: 3})
                self.assertEqual(env["WC3PocPoliticalPressure"][3], 6)
                self.assertEqual(env["WC3PocPortRespect"][3], 0)
                assign()
                event["killer"] = env["WC3PocShip"][winning_key]
                death()
                self.assertEqual(flotilla, {})
                self.assertEqual(env["WC3PocPoliticalPressure"][3], 4)
                self.assertEqual(env["WC3PocPortRespect"][3], 2)
                self.assertEqual(env["WC3PocFactionSeaService"][1], 1)
                assign()  # Replay even with a fabricated stale encounter pointer.
                death()
                self.assertEqual(env["WC3PocPortRespect"][3], 2)
                self.assertEqual(env["WC3PocFactionSeaService"][1], 1)
                self.assertEqual(xp, [(0, 1)] if winning_key == 1 else [])
