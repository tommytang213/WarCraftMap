from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class MerchantJunkTests(unittest.TestCase):
    def setUp(self):
        keys = ("Ship ShipClass ShipVariant ShipMerchantFit DispatchActive DispatchCarrier BranchStudyDone PortRespect ResearchStage PortBerthX PortBerthY ShipXP ShipFreight "
                "ShipLaunchDamage ShipLaunchSpeed ShipBraced ShipRigged ShipDrilled ShipSelected SeaDrills PatrolPort PatrolShip EscortAssignment ImportEscortHull OriginalRank SponsorWritSpent")
        self.s = {f"WC3Poc{k}": defaultdict(int) for k in keys.split()}
        self.s["WC3PocPortRespect"][2] = 6
        self.gold, self.lumber, self.near, self.disallow = 500, 60, 2, False
        self.open = True
        self.hp, self.life, self.speed, self.name = 450, 450.0, 300.0, ""
        self.damage = 0
        self.s.update(
            WC3Poc_CoastalHonor=lambda *_:False,
            GetPlayerId=int, Player=int, GetOwningPlayer=lambda u: 0, GetUnitTypeId=lambda u: 1,
            GetWidgetLife=lambda u: self.life, IsUnitLoaded=lambda _:False, IsUnitHidden=lambda _:False, WC3Poc_LocalPort=lambda p: self.near,
            WC3Poc_FindFreeShip=lambda p: 1, WC3Poc_PoliticalTradeOpen=lambda *_: self.open,
            WC3Poc_FindPort=lambda p,u: self.near,
            WC3Poc_OriginalShipAtBerth=lambda *_:True, GetUnitCurrentOrder=lambda _:0,
            LoadInteger=lambda *_:0, GetHandleId=lambda u:u,
            WC3PocRecentCombat={}, WC3PocRecoveryClock=0,
            WC3Poc_FindPortMatching=lambda p,u,port: self.near if self.near==port else 0,
            IsTerrainPathable=lambda *_: self.disallow, PATHING_TYPE_FLOATABILITY=1,
            WC3Poc_StoryCost=self.pay, WC3Poc_Say=lambda *_: None,
            BlzGetUnitMaxHP=lambda _: self.hp, BlzSetUnitMaxHP=lambda u, n: setattr(self, "hp", n),
            SetWidgetLife=lambda u, n: setattr(self, "life", n),
            CreateUnit=lambda *_: "junk", WC3Poc_SkinSpawn=lambda *_:"junk", GetUnitName=lambda u: self.name,
            BlzGetUnitBaseDamage=lambda u, attack: self.damage,
            BlzSetUnitBaseDamage=lambda u, n, attack: setattr(self, "damage", n), udg_Date=[1591, 1, 1],
            GetUnitMoveSpeed=lambda _: self.speed, SetUnitMoveSpeed=lambda u, n: setattr(self, "speed", n),
            BlzSetUnitName=lambda u, name: setattr(self, "name", name),
            BlzGetUnitArmor=lambda *_: 0.0, BlzSetUnitArmor=lambda *_: None,
            BlzGetUnitAttackCooldown=lambda *_: 2.0, BlzSetUnitAttackCooldown=lambda *_: None,
            RMaxBJ=max, IsPlayerAlly=lambda *_: False,

            I2R=float, R2I=int, I2S=str, IMinBJ=min, IMaxBJ=max, RMinBJ=min, WC3PocEscortDamagePerService=1.25,
            udg_KeJiLeiXing={0:123}, GetPlayerTechCount=lambda *_:0,
        )
        names = ("ShipName", "Shipyard", "ShipCommission", "DockWorkGold", "Refit", "InstallDeepHold", "InstallBracing", "InstallRig", "RegisterShip", "VeteranBonus", "ConvoySpeedBonus", "VeteranUpdate", "VeteranFreight")
        self.s["WC3Poc_OriginalShipPhysicalLots"] = lambda *_: 0
        self.s["WC3Poc_OriginalYardRepairDiscount"] = lambda *_: 0
        run_functions(self.s, [(SRC / "service_curve.j", "WC3Poc_EffectiveService"), (SRC / "ship_assignment.j", "WC3Poc_ShipAssigned")])
        run_functions(self.s, [(SRC / "naval.j", "WC3Poc_" + n) for n in names] +
                      [(SRC / "market.j", "WC3Poc_HoldCapacity")] +
                      [(SRC / "country_identity.j", "WC3Poc_OriginalSponsor")] +
                      [(SRC / "country.j", "WC3Poc_" + n) for n in ("SponsorWritKind", "SponsorRefitCost")])

    def pay(self, p, gold, lumber):
        if self.gold < gold or self.lumber < lumber:
            return False
        self.gold -= gold
        self.lumber -= lumber
        return True

    def test_requirements_then_exact_junk_gets_increased_capacity_and_navigation(self):
        s = self.s
        launch = s["WC3Poc_ShipCommission"]
        launch(0, 3)
        self.assertEqual(self.gold, 500)
        s["WC3PocResearchStage"][0] = 2
        self.disallow = True
        launch(0, 3)
        self.assertEqual(self.gold, 500)
        self.disallow = False
        launch(0, 3)
        self.assertEqual((self.gold, self.lumber, self.hp), (210, 25, 570))
        self.assertEqual(self.speed, 240.0)
        self.assertEqual(self.name, "Ocean Merchant Junk 1")
        hold = s["WC3Poc_HoldCapacity"]
        self.assertEqual([hold(0, "junk"), hold(0, "other"), hold(1, "junk")], [16, 12, 12])
        s["WC3Poc_VeteranFreight"](0, "junk")
        self.assertAlmostEqual(self.speed, 247.2)
        self.assertEqual(s["WC3PocSeaDrills"][0], 0)

    def test_restricted_yard_never_commissions_or_repairs_and_sortie_keeps_damage(self):
        g = self.s
        g["WC3PocResearchStage"][0] = 2
        self.open = False
        for hull_class in (1,2,3):
            g["WC3Poc_ShipCommission"](0,hull_class)
        self.assertEqual((self.gold,self.lumber),(500,60))
        self.assertFalse(g["WC3PocShipSelected"][0])
        self.open = True
        g["WC3Poc_ShipCommission"](0,2)
        self.life = 300
        self.open = False
        g["WC3Poc_Refit"](0,4)
        self.assertEqual((self.gold,self.life),(140,300))
        self.open = True
        g["WC3PocPatrolPort"][0] = 2
        g["WC3PocPatrolShip"][0] = 1
        g["WC3Poc_Refit"](0,4)
        self.assertEqual((self.gold,self.life),(140,300))
        g["WC3PocPatrolPort"][0] = 0
        g["WC3Poc_Refit"](0,4)
        self.assertEqual((self.gold,self.life),(124,450.0))

    def test_provision_junk_capacity_is_exact_and_slot_reuse_resets_variant(self):
        s = self.s
        launch = s["WC3Poc_ShipCommission"]
        s["WC3PocResearchStage"][0] = 2
        s["WC3PocPortRespect"][8] = 7
        launch(0, 4)
        self.assertEqual((self.gold, self.lumber), (500, 60))
        self.near = 8
        s["WC3PocPortRespect"][8] = 6
        launch(0, 4)
        self.assertEqual((self.gold, self.lumber), (500, 60))
        s["WC3PocPortRespect"][8] = 7
        launch(0, 4)
        self.assertEqual((self.gold, self.lumber, s["WC3PocShipClass"][1]), (100, 12, 3))
        self.assertEqual(self.name, "Manila Provision Junk 1")
        self.assertEqual(self.speed, 204)
        self.assertEqual(s["WC3Poc_HoldCapacity"](0, "junk"), 22)
        self.assertEqual(s["WC3Poc_HoldCapacity"](0, "other"), 12)
        s["WC3Poc_RegisterShip"](0, 1, "replacement", 3)
        self.assertEqual(s["WC3Poc_HoldCapacity"](0, "replacement"), 16)

    def test_cutter_needs_signal_school_and_uses_escort_progression(self):
        s = self.s
        self.near = 6
        s["WC3PocPortRespect"][6] = 7
        launch = s["WC3Poc_ShipCommission"]
        launch(0, 5)
        self.assertEqual((self.gold, self.lumber), (500, 60))
        s["WC3PocBranchStudyDone"][2] = True
        launch(0, 5)
        self.assertEqual((self.gold, self.lumber, s["WC3PocShipClass"][1]), (90, 11, 2))
        self.assertEqual(self.name, "Ryukyu Signal Cutter 1")
        self.assertEqual((self.hp, self.life), (382, 382))
        self.assertAlmostEqual(s["WC3PocShipLaunchSpeed"][1], 339.0)
        self.assertEqual(s["WC3Poc_HoldCapacity"](0, "junk"), 12)

    def test_late_guardship_pays_for_station_combat_not_convoy_speed_or_cargo(self):
        s = self.s
        self.gold, self.lumber, self.damage = 1000, 120, 22
        self.near = 4
        s["WC3PocPortRespect"][4] = 10
        s["WC3PocResearchStage"][0] = 3
        s["WC3PocBranchStudyDone"][7] = True
        s["WC3PocSeaDrills"][0] = 2
        launch = s["WC3Poc_ShipCommission"]
        for book, key, wrong in (
            ("udg_Date", 0, 1664),
            ("WC3PocPortRespect", 4, 9),
            ("WC3PocResearchStage", 0, 2),
            ("WC3PocBranchStudyDone", 7, False),
            ("WC3PocSeaDrills", 0, 1),
        ):
            s["udg_Date"][0] = 1665
            right = s[book][key]
            s[book][key] = wrong
            launch(0, 6)
            self.assertEqual((self.gold, self.lumber, s["WC3PocShipSelected"][0]), (1000, 120, 0))
            s[book][key] = right
        self.disallow = True
        launch(0, 6)
        self.assertEqual((self.gold, self.lumber), (1000, 120))
        self.disallow = False
        # Reservation or an engine launch failure cannot charge for a hull.
        create = s["CreateUnit"]
        s["CreateUnit"] = lambda *_: None
        launch(0, 6)
        self.assertEqual((self.gold, self.lumber, s["WC3PocShipSelected"][0]), (1000, 120, 0))
        s["CreateUnit"] = create
        launch(0, 6)
        self.assertEqual((self.gold, self.lumber, self.hp), (460, 48, 585))
        self.assertEqual((self.name, s["WC3PocShipClass"][1], s["WC3PocShipVariant"][1]), ("Hangzhou Guardship 1", 2, 6))
        self.assertEqual(s["WC3PocShipLaunchDamage"][1], 30)
        self.assertEqual(s["WC3PocShipLaunchSpeed"][1], 234.0)
        self.assertEqual(s["WC3Poc_HoldCapacity"](0, "junk"), 12)
        s["WC3PocShipXP"][1] = 4
        s["WC3PocShipFreight"][1] = 4
        s["WC3Poc_VeteranUpdate"](1)
        first = self.damage, self.speed
        s["WC3Poc_VeteranUpdate"](1)
        self.assertEqual((self.damage, self.speed), first)
        self.assertLess(self.speed, 300)
        self.assertGreater(self.damage, 30)

    def test_exact_ship_tradeoff_pricing_and_mission_protection(self):
        s = self.s
        self.gold, self.lumber, self.near = 850, 120, 8
        s["WC3PocPortRespect"][8] = 7
        s["WC3PocResearchStage"][0] = 2
        s["WC3Poc_ShipCommission"](0, 4)
        fit = s["WC3Poc_Refit"]
        hold = s["WC3Poc_HoldCapacity"]
        fit(0,5)
        self.assertEqual((self.gold,self.lumber,self.speed),(450,72,204))
        s["WC3PocBranchStudyDone"][5] = True
        s["WC3PocDispatchActive"][0] = 1
        s["WC3PocDispatchCarrier"][0] = "junk"
        fit(0,5)
        self.assertEqual((self.gold,self.lumber),(450,72))
        s["WC3PocDispatchActive"][0]=0
        fit(0,5)
        self.assertEqual((self.gold,self.lumber,self.speed),(345,55,180))
        self.assertEqual((hold(0,"junk"),hold(0,"other")),(25,12))
        s["WC3PocBranchStudyDone"][2] = True
        s["WC3Poc_VeteranFreight"](0,"junk")
        fit(0,6)
        self.assertEqual((self.gold,self.lumber),(345,55))
        self.assertAlmostEqual(self.speed,204*1.03-24)

        self.speed=240
        s["WC3Poc_RegisterShip"](0,2,"other",3)
        self.assertEqual((hold(0,"junk"),hold(0,"other")),(25,16))
        fit(0,6)
        self.assertEqual((self.gold,self.lumber),(345,55))
        s["WC3Poc_VeteranFreight"](0,"other")
        fit(0,6)
        self.assertEqual((self.gold,self.lumber),(253,41))
        self.assertAlmostEqual(self.speed,240*1.03+28)
        self.assertEqual((hold(0,"junk"),hold(0,"other")),(25,16))
        s["WC3Poc_RegisterShip"](0,1,"new",3)
        self.assertEqual(hold(0,"new"),16)
