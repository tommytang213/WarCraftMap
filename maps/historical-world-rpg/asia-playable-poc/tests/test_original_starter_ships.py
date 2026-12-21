from pathlib import Path
import unittest

from jass_subset import run_functions
from original_start_ships import ORIGINS, bind_starter_hulls

ROOT = Path(__file__).resolve().parents[1]


class StarterShipIntegration(unittest.TestCase):
    def test_all_origins_retain_the_inherited_create_and_get_an_exact_hull_handle(self):
        source = b"".join(
            b"function Trig_HERO%sActions takes nothing returns nothing\n" % tag +
            b"call CreateNUnitsAtLoc(1,'%s',Player(%d),udg_dian%d,bj_UNIT_FACING)\n" % (raw, i, point) +
            b"call SetPlayerTaxRateBJ(30,PLAYER_STATE_RESOURCE_GOLD,Player(2),Player(10))\nendfunction\n"
            for i, (tag, raw, point) in enumerate(ORIGINS)
        )
        bound = bind_starter_hulls(source)
        for i in range(len(ORIGINS)):
            self.assertIn(b"set WC3PocStarterHull[%d]=GetLastCreatedUnit()\n" % i +
                          b"call UnitAddAbility(WC3PocStarterHull[%d],'ZQ02')\n" % i, bound)
        self.assertEqual(bound.count(b"CreateNUnitsAtLoc"), 6)
        self.assertEqual(bound.count(b"SetPlayerTaxRateBJ"), 6)
        with self.assertRaisesRegex(ValueError, "placement changed"):
            bind_starter_hulls(source.replace(b"udg_dian9",b"udg_dian8",1))

    def test_at_sea_uses_that_hulls_physical_goods_and_exact_freight_then_docks_same_hull(self):
        state = {"owner": 0, "docked": False, "cargo": "other ship", "valid": True}
        views, messages, manifests = [], [], []
        env = dict(WC3PocStarterHull={0:"starter"}, GetPlayerId=int,
            GetOwningPlayer=lambda u:state["owner"], WC3Poc_PortVisitorValid=lambda u:state["valid"],
            WC3Poc_UsesBerth=lambda u:True, IsUnitType=lambda *_:False, UNIT_TYPE_HERO=1,
            WC3Poc_WorldHelmSlot=lambda p,i,u:7 if state["docked"] else 0,
            WC3Poc_WorldHelmOpen=lambda p,i,u:views.append((p,i,u)) or True,
            WC3Poc_Say=lambda p,s:messages.append(s), GetUnitName=str, I2S=str, R2I=int,
            GetWidgetLife=lambda _:73.0, BlzGetUnitMaxHP=lambda _:100,
            UnitInventorySize=lambda _:3, UnitItemInSlot=lambda u,n:"original quest cargo" if n==1 else None,
            GetItemName=str, WC3PocCarrier={0:state["cargo"]}, WC3PocCargoUsed={0:3},
            WC3Poc_Manifest=manifests.append)
        run_functions(env,[(ROOT/"src/world_services.j","WC3Poc_StarterHullAction")])
        use=env["WC3Poc_StarterHullAction"]
        self.assertTrue(use(0,0,"starter"))
        self.assertIn("starter | Hull condition 73/100",messages)
        self.assertIn("2: original quest cargo",messages)
        self.assertEqual(manifests,[])
        self.assertEqual(views,[])
        env["WC3PocCarrier"][0]="starter"
        self.assertTrue(use(0,0,"starter"))
        self.assertEqual(manifests,[0])
        state["docked"]=True
        self.assertTrue(use(0,0,"starter"))
        self.assertEqual(views,[(0,0,"starter")])
        self.assertFalse(use(0,0,"other ship"))
        state["owner"]=1
        self.assertFalse(use(0,0,"starter"))
        self.assertEqual(views,[(0,0,"starter")])
