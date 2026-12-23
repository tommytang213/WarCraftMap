from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class CrewAccessRuntimeTests(unittest.TestCase):
    def test_recruitment_and_wardrobe_use_real_port_access_and_preserve_other_stats(self):
        fields = (
            "CrewPort CrewUnit CrewRespect PortRespect CrewGold CrewLumber CrewType CrewLandX CrewLandY "
            "CrewName PortName CrewCoat CrewKit CrewGearOwned EquipmentGold EquipmentLumber EquipmentPiece "
            "EquipmentPair OriginalDeclaredWar Allegiance PoliticalOwner PirateBanUntil CoastalWar"
        )
        s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        data = {"CrewPort": {1:1}, "CrewUnit": {1:None}, "CrewRespect": {1:3}, "PortRespect": {1:3},
                "CrewGold": {1:60}, "CrewLumber": {1:10}, "CrewName": {1:"Capt."}, "PortName": {1:"Home"},
                "EquipmentPiece": {1:3, 2:4}, "EquipmentPair": {1:4, 2:5},
                "EquipmentGold": {1:20, 2:30}, "EquipmentLumber": {1:2, 2:3},
                "OriginalDeclaredWar": {1:True}, "Allegiance": {0:1}, "PoliticalOwner": {1:2}}
        for field, values in data.items():
            s[f"WC3Poc{field}"].update(values)
        costs, spawns, notices = [], [], []
        # Includes pre-existing allocations/accessory bonuses, not just new set gear.
        str_agi = {"str": 19, "agi": 12}
        enemies = {(0,1), (1,0)}

        def create(*args):
            spawns.append(args)
            return "companion"

        def charge(*args):
            costs.append(args)
            return True

        s.update(
            GetPlayerId=int, GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:100,
            IsUnitType=lambda _, kind: kind == 2, UNIT_TYPE_DEAD=1, UNIT_TYPE_HERO=2,
            I2S=str, GetHeroLevel=lambda _:3, WC3PocCrewMinLevel=2, WC3PocCouncilRounds=20,
            WC3Poc_FindPortMatching=lambda p, u, port:port, WC3Poc_StoryCost=charge,
            WC3PocWorldLive=False, WC3PocWorldBoundSite={0:0}, WC3PocWorldBoundActor={0:None},
            WC3Poc_LocalPort=lambda _:1,
            CreateUnit=create, RemoveUnit=lambda _:self.fail("unexpected removal"),
            BlzSetHeroProperName=lambda *_:None, WC3Poc_Say=lambda _, msg:notices.append(msg),
            WC3Poc_OriginalSovereign=lambda _:1, IsPlayerEnemy=lambda a,b:(a,b) in enemies,
            GetHeroStr=lambda *_:str_agi["str"], GetHeroAgi=lambda *_:str_agi["agi"],
            SetHeroStr=lambda _, value, __: str_agi.update(str=value),
            SetHeroAgi=lambda _, value, __: str_agi.update(agi=value),
        )
        run_functions(s, [(SRC / "trade_access.j", "WC3Poc_" + name) for name in (
            "OriginalTradeRestricted", "TradeRestriction", "PoliticalTradeOpen", "MarketClosedMessage")]
            + [(SRC / "crew.j", "WC3Poc_" + name) for name in (
                "CrewAlive", "CrewRecruit", "GearKey", "GearStat", "CrewEquip")])
        recruit, equip = s["WC3Poc_CrewRecruit"], s["WC3Poc_CrewEquip"]

        recruit(0, 1, 1)
        self.assertIn("original city owner", notices[-1])
        enemies.remove((0,1))
        recruit(0, 1, 1)
        self.assertFalse(spawns)
        self.assertFalse(costs)
        enemies.clear()
        recruit(0, 1, 1)
        recruit(0, 1, 1)
        self.assertEqual(len(spawns), 1)
        self.assertEqual(costs, [(0,60,10)])

        s["WC3PocCoastalWar"][1] = 2
        equip(0, 1, 1, 1, True)
        self.assertIn("local trade authority", notices[-1])
        s["WC3PocCoastalWar"][1] = 0
        s["WC3PocPirateBanUntil"][1] = 21
        equip(0, 1, 1, 1, True)
        self.assertIn("piracy ban", notices[-1])
        self.assertEqual(costs, [(0,60,10)])
        self.assertEqual((s["WC3PocCrewCoat"][1], str_agi), (0, {"str":19,"agi":12}))
        s["WC3PocPirateBanUntil"][1] = 20
        equip(0, 1, 1, 1, True)
        equip(0, 1, 1, 1, False)
        self.assertEqual(str_agi, {"str":29,"agi":12})
        equip(0, 1, 1, 2, True)
        self.assertEqual(str_agi, {"str":22,"agi":16})
        equip(0, 1, 1, 1, True)
        self.assertEqual(str_agi, {"str":29,"agi":12})
        self.assertEqual(costs, [(0,60,10), (0,20,2), (0,20,2), (0,30,3)])
        # Same shared function is reachable from the legacy command alias.
        # A remote bystander at home cannot authorize recruitment in WorldGear.
        s["WC3PocCrewUnit"][1]=None
        s.update(WC3PocWorldLive=True,WC3PocWorldMuster=6,WC3PocWorldRole={3:6,4:6},
                 WC3PocWorldPort={3:1,4:2},WC3PocWorldBoundSite={0:4},
                 WC3PocWorldBoundActor={0:"traveler"})
        current=[2]
        s["WC3Poc_LocalPort"]=lambda _:current[0]
        count=len(costs),len(spawns)
        recruit(0,1,1)
        s["WC3PocWorldBoundSite"][0]=3
        current[0]=0
        recruit(0,1,1)
        self.assertEqual((len(costs),len(spawns)),count)
        current[0]=1
        recruit(0,1,1)
        recruit(0,1,1)
        self.assertEqual((len(costs),len(spawns)),(count[0]+1,count[1]+1))
        self.assertEqual(costs[-1],(0,60,10))

    def test_world_recruitment_alias_uses_actual_muster(self):
        costs, spawns = [], []
        port = [2]
        s = dict(WC3PocCrewPort={1:1},WC3PocCrewUnit={1:None},
                 WC3PocWorldLive=True,WC3PocWorldBoundSite={0:4},
                 WC3PocWorldRole={3:6,4:6},WC3PocWorldMuster=6,WC3PocWorldPort={3:1,4:2},
                 WC3PocWorldBoundActor={0:"traveler"},WC3Poc_LocalPort=lambda _:port[0],
                 WC3PocCrewRespect={1:1},WC3PocPortRespect={1:3},WC3PocCrewGold={1:60},
                 WC3PocCrewLumber={1:10},WC3PocCrewType={1:1},WC3PocCrewLandX={1:0.},
                 WC3PocCrewLandY={1:0.},WC3PocCrewName={1:"Captain"},WC3PocPortName={1:"Home"},
                 GetPlayerId=int,I2S=str,WC3Poc_Say=lambda *_:None,
                 WC3Poc_FindPortMatching=lambda p,u,home:home, # Remote bystander exists.
                 WC3Poc_PoliticalTradeOpen=lambda *_:True,WC3Poc_MarketClosedMessage=lambda *_:"closed",
                 WC3Poc_StoryCost=lambda *a:costs.append(a) or True,
                 CreateUnit=lambda *a:spawns.append(a) or "captain",
                 WC3Poc_SkinSpawn=lambda *a:spawns.append(a) or "captain",
                 IsUnitType=lambda *_:True,UNIT_TYPE_HERO=1,RemoveUnit=lambda *_:None,
                 BlzSetHeroProperName=lambda *_:None)
        run_functions(s,[(SRC/"crew.j","WC3Poc_CrewRecruit")])
        recruit=s["WC3Poc_CrewRecruit"]
        recruit(0,1,1)
        s["WC3PocWorldBoundSite"][0]=3
        port[0]=0
        recruit(0,1,1)
        self.assertEqual(costs,[])
        self.assertEqual(spawns,[])
        port[0]=1
        recruit(0,1,1)
        recruit(0,1,1)
        self.assertEqual(costs,[(0,60,10)])
        self.assertEqual(len(spawns),1)
