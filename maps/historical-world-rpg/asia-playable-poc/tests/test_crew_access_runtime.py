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
