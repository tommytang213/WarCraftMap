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
            WC3Poc_Manifest=manifests.append, WC3Poc_StarterSailingLead=lambda *_: None,
            WC3Poc_OriginalShipPhysicalLots=lambda _: 1)
        run_functions(env,[(ROOT/"src/world_services.j","WC3Poc_StarterHullAction")])
        use=env["WC3Poc_StarterHullAction"]
        self.assertTrue(use(0,0,"starter"))
        self.assertIn("starter | Hull condition 73/100",messages)
        self.assertIn("2: original quest cargo",messages)
        self.assertIn("Original goods aboard reserve freight space: 1",messages)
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

    def test_first_lead_uses_own_origin_and_a_live_open_wharf(self):
        pings, notes = [], []
        state = dict(x=-4912, y=3472, opened=True, site_live=True)
        env = dict(GetUnitX=lambda u: state["x"], GetUnitY=lambda u: state["y"],
                   WC3Poc_PoliticalTradeOpen=lambda p,n: state["opened"],
                   WC3PocWorldCount=3, WC3PocWorldPort={1:4,2:4,3:7},
                   WC3PocWorldWharf=2, WC3PocWorldRole={1:3,2:2,3:2},
                   WC3PocWorldSite={2:2,3:3},
                   WC3Poc_WorldSiteAt=lambda u: u if state["site_live"] else 0,
                   WC3PocPortBerthX={4:1072,7:-9552}, WC3PocPortBerthY={4:-2576,7:-17520},
                   WC3PocPortName={4:"Hangzhou",7:"Hue"},
                   WC3PocWorldName={2:"Hangzhou Customs",3:"Hue Customs"},
                   PingMinimapForPlayer=lambda *args: pings.append(args),
                   WC3Poc_Say=lambda *args: notes.append(args))
        run_functions(env, [(ROOT/"src/world_services.j","WC3Poc_StarterSailingLead")])
        action=env["WC3Poc_StarterSailingLead"]
        action(2,2,"ship")
        state["opened"]=False
        action(0,0,"ship")
        state.update(opened=True,site_live=False)
        action(0,0,"ship")
        self.assertEqual(pings,[])
        state["site_live"]=True
        for i in (0,1):
            action(i,i,"ship")
        state.update(x=-9424,y=-17520)
        for i in (2,3):
            action(i,i,"ship")
        state.update(x=-13888,y=-11696)
        for i in (4,5):
            action(i,i,"ship")
        state.update(x=0,y=0)
        action(0,0,"ship")
        self.assertEqual(pings,[(i,1072,-2576,5.0) if i<2 else (i,-9552,-17520,5.0) for i in range(6)])
        self.assertTrue(notes[0][1].startswith("Hangzhou | Hangzhou Customs"))
        self.assertTrue(notes[-1][1].startswith("Hue | Hue Customs"))

    def test_only_exact_original_ship_gets_a_first_selection_pin(self):
        from collections import defaultdict
        calls = []
        control = {"ready": False}
        env = dict(GetPlayerId=int, WC3PocStarterLeadSeen=defaultdict(bool),
                   WC3PocWorldLive=True, WC3PocStarterHull={0: "first", 1: "second"},
                   GetOwningPlayer=lambda u: int(u == "second"),
                   WC3Poc_PortVisitorValid=lambda u: bool(u),
                   WC3Poc_StarterSailingLead=lambda p,i,u: calls.append((p,i,u)) or control["ready"])
        run_functions(env, [(ROOT/"src/world_services.j","WC3Poc_StarterSelectionLead")])
        open_hint = env["WC3Poc_StarterSelectionLead"]
        open_hint(0, 1, "second")
        open_hint(0, 0, "another ship")
        self.assertEqual(calls, [])
        open_hint(0, 0, "first")
        self.assertFalse(env["WC3PocStarterLeadSeen"][0])
        control["ready"] = True
        open_hint(0, 0, "first")
        open_hint(0, 0, "first")
        open_hint(1, 1, "second")
        self.assertEqual(calls, [(0,0,"first"), (0,0,"first"), (1,1,"second")])
        self.assertTrue(env["WC3PocStarterLeadSeen"][0])
        self.assertTrue(env["WC3PocStarterLeadSeen"][1])
