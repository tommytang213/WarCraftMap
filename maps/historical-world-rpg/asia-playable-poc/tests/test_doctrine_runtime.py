"""Controller progression in actual JASS with mocked stat and unit natives."""
from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions
from build import compile_doctrine

SRC = Path(__file__).resolve().parents[1] / "src"


class DoctrineRuntimeTests(unittest.TestCase):
    def setUp(self):
        raw = dict(schema=1, guard_armor=500, bow_damage=1250, escort_damage=1250,
                   faction_attack=150, faction_defense=250, faction_guard_damage=1000, faction_flotilla_speed=2500)
        self.raw = raw
        self.s = {f"WC3Poc{k}": defaultdict(int) for k in (
            "CompanyUnit CompanyRations CompanyRole CompanyKit CompanyFieldWork CompanyLaunchArmor CompanyLaunchDamage "
            "LandDrills SeaDrills Ship ShipXP ShipClass ShipFreight ShipLaunchSpeed "
            "ShipLaunchDamage ShipDrilled ShipRigged"
        ).split()}
        self.owner = {"Guard": 0, "Bow": 0, "Other": 1, "One": 0, "Two": 0, "Packet": 0, "Foreign": 1}
        self.armor, self.damage, self.speed = {}, {}, {}
        self.s.update(
            GetPlayerId=int, I2S=str, udg_KeJiLeiXing=defaultdict(int), GetPlayerTechCount=lambda *_:0, GetTriggerUnit=lambda: None, GetUnitTypeId=lambda u:int(u in self.owner), GetOwningPlayer=self.owner.get, GetWidgetLife=lambda _: 100.0,
            I2R=float, R2I=int, IMinBJ=min, IMaxBJ=max, RMinBJ=min,
            WC3PocGuardArmorPerService=0.5, WC3PocBowDamagePerService=1.25,
            WC3PocEscortDamagePerService=1.25,
            BlzSetUnitArmor=lambda u, v: self.armor.update({u: v}),
            BlzSetUnitBaseDamage=lambda u, v, a: self.damage.update({u: v}),
            SetUnitMoveSpeed=lambda u, v: self.speed.update({u: v}),
        )
        for name, data in {
            "CompanyUnit": {1: "Guard", 2: "Bow", 9: "Other"},
            "CompanyRole": {1: 1, 2: 2, 9: 1},
            "CompanyRations": {1: 1, 2: 1, 9: 1}, "CompanyLaunchArmor": {1: 2, 9: 3},
            "CompanyLaunchDamage": {2: 20},
            "Ship": {1: "One", 2: "Two", 3: "Packet", 9: "Foreign"},
            "ShipClass": {1: 2, 2: 2, 3: 1, 9: 2},
            "ShipLaunchDamage": {1: 30, 2: 30, 9: 30},
            "ShipLaunchSpeed": {1: 260.0, 2: 260.0, 3: 250.0, 9: 260.0},
        }.items():
            self.s["WC3Poc" + name].update(data)
        names = {"doctrine": ("DoctrineLandApply", "DoctrineLandAward"),
                 "naval": ("VeteranBonus", "ConvoySpeedBonus", "VeteranUpdate", "DoctrineSeaAward", "ConvoyService", "ShipOwnerChanged")}
        run_functions(self.s, [(SRC / "service_curve.j", "WC3Poc_EffectiveService")])
        run_functions(self.s, [(SRC / (file + ".j"), "WC3Poc_" + name)
                               for file, functions in names.items() for name in functions])

    def test_doctrine_coefficient_catalog_rejects_bool_and_outlier(self):
        template = b"    // @DOCTRINE_COEFFICIENTS@"
        self.assertIn(b"WC3PocFactionAttackPerService = 0.150", compile_doctrine(self.raw, template))
        for value in (True, 0, 5.5, 5001):
            with self.subTest(value=value), self.assertRaises(ValueError):
                compile_doctrine(dict(self.raw, guard_armor=value), template)

    def test_land_growth_continues_beyond_old_cap_and_keeps_exact_base_stats(self):
        for _ in range(9):
            self.s["WC3Poc_DoctrineLandAward"](0)
        self.assertEqual(self.s["WC3PocLandDrills"][0], 9)
        self.assertEqual(self.armor, {"Guard": 6.5})
        self.assertEqual(self.damage, {"Bow": 31})
        self.s["WC3PocCompanyRations"][1] = 0
        self.s["WC3Poc_DoctrineLandApply"](0, 1)
        self.assertEqual(self.armor["Guard"], 2)
        self.s["WC3PocCompanyRations"][1] = 1
        self.s["WC3Poc_DoctrineLandApply"](0, 1)
        self.s["WC3Poc_DoctrineLandApply"](0, 1)
        self.assertEqual(self.armor["Guard"], 6.5)

    def test_naval_growth_is_shared_with_escorts_only_and_veterancy_is_individual(self):
        for _ in range(8):
            self.s["WC3Poc_DoctrineSeaAward"](0, 1)
        self.assertEqual(self.s["WC3PocSeaDrills"][0], 8)
        self.assertEqual(self.s["WC3PocShipXP"][1], 8)
        self.assertEqual(self.s["WC3PocShipXP"][2], 0)
        self.assertEqual(self.damage, {"One": 44, "Two": 40})
        self.assertNotIn("Packet", self.speed)

    def test_owner_change_removes_only_controller_bonus_from_exact_escort(self):
        s = self.s
        s["WC3PocSeaDrills"][0] = 8
        s["WC3PocSeaDrills"][1] = 20
        s["WC3PocShipXP"][1] = 4
        s["WC3PocShipFreight"][1] = 2
        s["WC3PocShipDrilled"][1] = True
        s["WC3PocShipRigged"][1] = True
        target = ["One"]
        s["GetTriggerUnit"] = lambda: target[0]
        s["WC3Poc_VeteranUpdate"](1)
        self.assertEqual(self.damage, {"One": 51})
        speed = self.speed["One"]
        self.owner["One"] = 1
        s["WC3Poc_ShipOwnerChanged"]()
        self.assertEqual(self.damage, {"One": 41})
        self.assertEqual(self.speed["One"], speed)
        self.assertEqual(s["WC3PocShipXP"][1], 4)
        self.assertEqual(s["WC3PocSeaDrills"][1], 20)
        self.owner["One"] = 0
        s["WC3Poc_ShipOwnerChanged"]()
        s["WC3Poc_ShipOwnerChanged"]()
        self.assertEqual(self.damage, {"One": 51})
        target[0] = "LegacyHull"
        self.owner["LegacyHull"] = 1
        s["WC3Poc_ShipOwnerChanged"]()
        self.assertEqual(self.damage, {"One": 51})

    def test_long_campaign_service_tapers_without_erasing_record(self):
        effective = self.s["WC3Poc_EffectiveService"]
        for count in range(13):
            self.assertEqual(effective(count), float(count))
        self.assertAlmostEqual(effective(48), 18.0)
        self.assertGreater(effective(200), effective(48))
        self.assertLess(effective(200), 24.0)
        self.s["WC3PocLandDrills"][0] = 199
        self.s["WC3PocSeaDrills"][0] = 199
        self.s["WC3PocShipXP"][1] = 7
        self.s["WC3Poc_DoctrineLandAward"](0)
        self.s["WC3Poc_DoctrineSeaAward"](0, 1)
        self.assertEqual(self.s["WC3PocLandDrills"][0],200)
        self.assertEqual(self.s["WC3PocSeaDrills"][0],200)
        self.assertAlmostEqual(self.armor["Guard"],2 + effective(200)*0.5)
        self.assertEqual(self.damage["Two"],30 + int(effective(200)*1.25))
        self.assertGreater(self.damage["One"],self.damage["Two"])

    def test_convoy_service_belongs_to_escort_and_never_counts_as_gunnery(self):
        s = self.s
        award = s["WC3Poc_ConvoyService"]
        award(0,1,"Two")
        award(0,3,"Packet")
        award(0,9,"Foreign")
        self.assertEqual(dict(s["WC3PocShipFreight"]),{})
        award(0,1,"One")
        self.assertAlmostEqual(self.speed["One"],265.2)
        self.assertEqual(self.damage["One"],30)
        self.assertNotIn("Two",self.speed)
        for _ in range(7):
            award(0,1,"One")
        self.assertEqual(s["WC3PocShipFreight"][1],8)
        self.assertAlmostEqual(self.speed["One"],280.8)
        self.assertEqual(s["WC3PocSeaDrills"][0],0)
        self.assertEqual(s["WC3PocShipXP"][1],0)
        s["WC3Poc_DoctrineSeaAward"](0,2)
        self.assertAlmostEqual(self.speed["One"],280.8)
        self.assertAlmostEqual(self.speed["Two"],260.0)


    def test_exact_company_kits_require_earned_service_and_rations_without_stacking(self):
        s = self.s
        self.s["WC3PocCompanyLaunchDamage"][1] = 16
        self.s["WC3PocCompanyLaunchArmor"][2] = 1
        self.s["WC3PocCompanyRations"].update({1:5,2:5})
        self.s["WC3PocCompanyFieldWork"][1] = True
        self.s["WC3PocLandDrills"][0] = 2
        charges = []
        access = [True]
        s.update(WC3PocSteward={1:1}, WC3PocPoliticalPressure={1:0}, WC3PocResearchStage={0:2},
                 WC3Poc_FindPort=lambda *_: 1, WC3Poc_PoliticalTradeOpen=lambda *_: access[0],
                 WC3Poc_CrewAlive=lambda u,p:self.owner.get(u)==p, WC3Poc_Say=lambda *_:None,
                 WC3Poc_StoryCost=lambda *args: charges.append(args) or True)
        s["udg_KeJiLeiXing"].update({1:201,3:203})
        s["GetPlayerTechCount"] = lambda p, raw, exact: 2 if (p,raw,exact)==(0,203,True) else 0
        run_functions(s,[(SRC/"company.j","WC3Poc_"+name) for name in ("CompanyFit","CompanyOutfitPrice")])
        equip, apply = s["WC3Poc_CompanyFit"],s["WC3Poc_DoctrineLandApply"]
        self.assertFalse(equip(0,2,2))  # Other company has not served.
        self.assertFalse(equip(0,9,1))  # Foreign company.
        access[0] = False
        self.assertFalse(equip(0,1,1))
        self.assertEqual(charges,[])
        access[0] = True
        self.assertTrue(equip(0,1,1))
        self.assertFalse(equip(0,1,2))
        self.assertEqual((self.armor["Guard"],self.damage["Guard"]),(5,13))
        s["WC3PocCompanyFieldWork"][2] = True
        self.assertTrue(equip(0,2,2))
        self.assertEqual((self.armor["Bow"],self.damage["Bow"]),(0,27))
        self.assertEqual(charges,[(0,65,12),(0,55,12)])
        for _ in range(2): apply(0,2)
        self.assertEqual(self.damage["Bow"],27)
        s["WC3PocCompanyRations"][2] = 0
        apply(0,2)
        self.assertEqual((self.armor["Bow"],self.damage["Bow"]),(1,20))
        s["WC3PocCompanyRations"][2] = 5
        apply(0,2)
        self.assertEqual((self.armor["Bow"],self.damage["Bow"]),(0,27))


class LegacyTraditionViewTests(unittest.TestCase):
    def test_legacy_technology_panel_reads_native_values_for_exact_controller(self):
        shown, tech_reads = [], []
        xp = {5: 125, 6: 20, 7: 78, 8: 3}
        def tech(player, code, specific):
            tech_reads.append((player, code, specific))
            return {100: 2, 101: 0, 103: 1}[code]
        bindings = dict(GetPlayerId=int, I2S=str, udg_KeJiLeiXing={0: 100, 1: 101, 2: 0, 3: 103},
                        udg_JunShiChuangTong5_12=xp,
                        GetPlayerTechCount=tech, WC3Poc_Say=lambda p, msg: shown.append((p, msg)))
        source = Path(__file__).resolve().parents[1] / "src/doctrine.j"
        run_functions(bindings, [(source, "WC3Poc_LegacyTraditionView")])
        bindings["WC3Poc_LegacyTraditionView"](1)
        self.assertEqual(tech_reads, [(1, 100, True), (1, 101, True), (1, 103, True)])
        self.assertEqual(shown[1:], [(1, "Legacy naval: 125 / 2"), (1, "Legacy infantry: 20 / 0"),
                                    (1, "Legacy cavalry: not initialized"), (1, "Legacy ranged: 3 / 1")])
        self.assertEqual(xp, {5: 125, 6: 20, 7: 78, 8: 3})

    def test_outfit_price_reads_matching_original_technology_without_changing_it(self):
        from collections import defaultdict
        from pathlib import Path
        source = Path(__file__).resolve().parents[1] / "src/company.j"
        reads = []
        levels = defaultdict(int, {(0,200):5,(0,201):1,(0,202):3,(1,201):2,(7,201):5})
        def read(p, raw, exact):
            reads.append((p,raw,exact))
            return levels[p,raw]
        state = dict(GetPlayerId=int, I2S=str, udg_KeJiLeiXing={0:200,1:201,2:202,3:0},
                     GetPlayerTechCount=read)
        run_functions(state, [(source, "WC3Poc_CompanyOutfitPrice")])
        price = state["WC3Poc_CompanyOutfitPrice"]
        self.assertEqual([price(0,1),price(0,2),price(0,3),price(1,1),price(7,1),price(0,4)],
                         [65,65,55,55,65,65])
        self.assertEqual(reads, [(0,201,True),(0,202,True),(1,201,True)])
