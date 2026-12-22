from pathlib import Path
import unittest

from jass_subset import run_functions
from original_start_ships import CAPTAINS, ORIGINS, bind_starter_hulls

ROOT = Path(__file__).resolve().parents[1]


class StarterShipIntegration(unittest.TestCase):
    def test_all_origins_retain_the_inherited_create_and_get_an_exact_hull_handle(self):
        source = b"".join(
            b"function Trig_HERO%sActions takes nothing returns nothing\n" % tag +
            b"call SetUnitPositionLoc(gg_unit_%s,udg_dian%d)\n" % (CAPTAINS[i], point) +
            b"call CreateNUnitsAtLoc(1,'%s',Player(%d),udg_dian%d,bj_UNIT_FACING)\n" % (raw, i, point) +
            b"call SetPlayerTaxRateBJ(30,PLAYER_STATE_RESOURCE_GOLD,Player(2),Player(10))\nendfunction\n"
            for i, (tag, raw, point) in enumerate(ORIGINS)
        )
        bound = bind_starter_hulls(source)
        for i in range(len(ORIGINS)):
            self.assertIn(b"set WC3PocStarterHull[%d]=GetLastCreatedUnit()\n" % i +
                          b"call UnitAddAbility(WC3PocStarterHull[%d],'ZQ02')\n" % i, bound)
            self.assertIn(b"set WC3PocStarterCaptain[%d]=gg_unit_%s" % (i, CAPTAINS[i]), bound)
        self.assertEqual(bound.count(b"SetUnitPositionLoc"), 6)
        with self.assertRaisesRegex(ValueError, "captain relocation changed"):
            bind_starter_hulls(source.replace(b"SetUnitPositionLoc", b"SetUnitPositionWrong", 1))
        self.assertEqual(bound.count(b"CreateNUnitsAtLoc"), 6)
        self.assertEqual(bound.count(b"SetPlayerTaxRateBJ"), 6)
        with self.assertRaisesRegex(ValueError, "placement changed"):
            bind_starter_hulls(source.replace(b"Player(2),udg_dian9",b"Player(2),udg_dian8",1))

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
        packed = getattr(self, "packed_locale", False)
        self.assertIn("starter | 船身狀況 73/100" if packed else "starter | Hull condition 73/100", messages)
        self.assertIn("2: original quest cargo",messages)
        self.assertIn("船上原有貨品佔用貨艙格數：1" if packed else "Original goods aboard reserve freight space: 1", messages)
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

    def test_first_ashore_hint_uses_real_contact_and_no_quest_mutation(self):
        from collections import defaultdict
        marks, notes = [], []
        state = {"port": 0, "contact": None, "owner": 0}
        seen, branch = defaultdict(bool), defaultdict(int)
        env = dict(GetPlayerId=int, WC3PocStarterCaptainLeadSeen=seen, WC3PocWorldLive=True, WC3PocBootComplete=True,
                   Player=int, WC3PocCurrentBranch=branch,
                   WC3PocStarterCaptain=defaultdict(lambda:None,{0:"captain",1:"unselected"}),
                   WC3PocWorldSelectedHero=defaultdict(lambda:None,{0:"captain"}),
                   GetOwningPlayer=lambda u:state["owner"], WC3Poc_PortVisitorValid=bool,
                   WC3Poc_FindPort=lambda p,u:state["port"], WC3PocQuestNpcUnit={1:"contact"},
                   WC3Poc_WorldSiteAt=lambda u:2 if u == state["contact"] else 0,
                   WC3PocWorldRole={2:1}, WC3PocWorldQuest=1, WC3PocWorldPort={2:1},
                   GetUnitX=lambda u:3, GetUnitY=lambda u:4, WC3PocPortName={1:"Guangzhou"},
                   WC3PocWorldName={2:"Harbor clerk"}, PingMinimapForPlayer=lambda *a:marks.append(a),
                   WC3Poc_Say=lambda p,s:notes.append(s))
        run_functions(env, [(ROOT/"src/world_services.j","WC3Poc_"+name)
                            for name in ("StarterCaptainLead","StarterArrivalTick")])
        hint = env["WC3Poc_StarterCaptainLead"]
        hint(0,0,"captain")
        state.update(port=1)
        hint(0,0,"captain")
        state.update(contact="contact")
        hint(0,0,"other captain")
        branch[0] = 7
        hint(0,0,"captain")
        self.assertEqual(branch[0],7)
        self.assertEqual(marks,[])
        self.assertFalse(seen[0])
        branch[0] = 0
        tick = env["WC3Poc_StarterArrivalTick"]
        env["WC3PocWorldLive"] = False
        tick()
        self.assertEqual(marks,[])
        env["WC3PocWorldLive"] = True
        tick()
        tick()
        self.assertFalse(seen[1])
        self.assertEqual(marks,[(0,3,4,5.)])
        self.assertEqual(branch[0],0)
        self.assertIn("Guangzhou | Harbor clerk",notes[0])

    def test_packed_captain_audit_rejects_a_copy_and_a_binding_before_arrival(self):
        from verify_private_candidate import verify_starter_captain_arrival
        exact = b"call SetUnitPositionLoc(gg_unit_H00U_0015,udg_dian2)\n"
        bind = b"set WC3PocStarterCaptain[0]=gg_unit_H00U_0015\n"
        args = (0, 2, b"H00U_0015")
        verify_starter_captain_arrival(exact + bind, *args)
        for invalid in (bind + exact, exact + bind + bind,
                        exact + bind.replace(b"H00U_0015", b"H00U_0166")):
            with self.assertRaisesRegex(ValueError, "relocated original captain"):
                verify_starter_captain_arrival(invalid, *args)
