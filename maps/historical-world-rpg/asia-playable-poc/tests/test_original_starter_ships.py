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
        env = dict(WC3PocStarterHull={0:"starter"}, GetPlayerId=int, WC3PocCivicWoodActor={0:"starter"}, WC3PocCivicSelectionCount={0:1},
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
        run_functions(env,[(ROOT/"src/world_services.j","WC3Poc_"+n) for n in ("WorldHullReport","WorldHullReadReady","StarterHullAction")])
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
        # Non-starting original hull receives the same read-only exact
        # manifest without using the startup hint or invoking port services.
        state.update(owner=0,docked=False)
        env["WC3PocCivicWoodActor"][0]="newly awarded hull"
        env["WC3PocCarrier"][0]="newly awarded hull"
        ready=env["WC3Poc_WorldHullReadReady"]
        report=env["WC3Poc_WorldHullReport"]
        self.assertTrue(ready(0,0,"newly awarded hull"))
        self.assertFalse(ready(0,0,"starter"))
        self.assertTrue(report(0,0,"newly awarded hull"))
        self.assertEqual(manifests,[0,0])
        self.assertEqual(views,[(0,0,"starter")])
        self.assertIn("newly awarded hull | 船身狀況 73/100" if packed else "newly awarded hull | Hull condition 73/100",messages)
        env["WC3PocCivicSelectionCount"][0]=2
        self.assertFalse(ready(0,0,"newly awarded hull"))
        env["WC3PocCivicSelectionCount"][0]=1
        state["owner"]=1
        self.assertFalse(ready(0,0,"newly awarded hull"))
        self.assertFalse(report(0,0,"newly awarded hull"))
        self.assertEqual(manifests,[0,0])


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

    def test_inherited_start_choice_pins_real_wharf_without_reselection(self):
        from collections import defaultdict
        pings, notes=[],[]
        positions={"ship0":(-4912,3472),"ship1":(-4912,3472),"ship2":(-9424,-17520),"ship3":(0,0)}
        owners={"ship0":0,"ship1":5,"ship2":2,"ship3":3}
        seen=defaultdict(bool)
        state={"live":False,"open":True}
        hulls=defaultdict(lambda:None,{0:"ship0",1:"ship1",2:"ship2",3:"ship3"})
        branch=defaultdict(int,{2:7})
        env=dict(Player=int,GetPlayerId=int,WC3PocBootComplete=True,WC3PocWorldLive=False,
                 WC3PocStarterLeadSeen=seen,WC3PocStarterHull=hulls,WC3PocCurrentBranch=branch,
                 WC3PocStarterCaptainLeadSeen=defaultdict(bool),WC3PocStarterCaptain=defaultdict(lambda:None),
                 WC3PocWorldSelectedHero=defaultdict(lambda:None), WC3Poc_StarterCaptainLead=lambda *_:None,
                 GetOwningPlayer=owners.get,WC3Poc_PortVisitorValid=bool,
                 GetUnitX=lambda u:positions[u][0],GetUnitY=lambda u:positions[u][1],
                 WC3Poc_PoliticalTradeOpen=lambda p,n:state["open"],
                 WC3PocWorldCount=2,WC3PocWorldPort={1:4,2:7},WC3PocWorldWharf=2,
                 WC3PocWorldRole={1:2,2:2},WC3PocWorldSite={1:1,2:2},
                 WC3Poc_WorldSiteAt=lambda u:u if state["live"] else 0,
                 WC3PocPortBerthX={4:1072,7:-9552},WC3PocPortBerthY={4:-2576,7:-17520},
                 WC3PocPortName={4:"Hangzhou",7:"Hue"},WC3PocWorldName={1:"Hangzhou Customs",2:"Hue Customs"},
                 PingMinimapForPlayer=lambda *a:pings.append(a),WC3Poc_Say=lambda *a:notes.append(a))
        run_functions(env,[(ROOT/"src/world_services.j","WC3Poc_"+name)
                           for name in ("StarterSailingLead","StarterSelectionLead","StarterArrivalTick")])
        tick=env["WC3Poc_StarterArrivalTick"]
        tick()
        env["WC3PocWorldLive"]=True
        tick()
        self.assertEqual(pings,[])
        state["live"]=True
        tick();tick()
        self.assertEqual(pings,[(0,1072,-2576,5.)])
        self.assertTrue(seen[0])
        self.assertFalse(seen[1]);self.assertFalse(seen[2]);self.assertFalse(seen[3])
        self.assertEqual(branch[2],7)
        env["WC3Poc_StarterSelectionLead"](0,0,"ship0")
        self.assertEqual(len(pings),1)
        self.assertTrue(notes[0][1].startswith("Hangzhou | Hangzhou Customs"))

    def test_first_ashore_hint_uses_real_contact_and_no_quest_mutation(self):
        from collections import defaultdict
        marks, notes, markers = [], [], []
        state = {"port": 0, "contact": None, "owner": 0}
        seen, branch = defaultdict(bool), defaultdict(int)
        env = dict(GetPlayerId=int, WC3PocStarterCaptainLeadSeen=seen, WC3PocWorldLive=True, WC3PocBootComplete=True,
                   Player=int, WC3PocCurrentBranch=branch,
                   WC3PocStarterLeadSeen=defaultdict(bool), WC3PocStarterHull=defaultdict(lambda:None),
                   WC3Poc_StarterSelectionLead=lambda *_:None,
                   WC3PocStarterCaptain=defaultdict(lambda:None,{0:"captain",1:"unselected"}),
                   WC3PocWorldSelectedHero=defaultdict(lambda:None,{0:"captain"}),
                   GetOwningPlayer=lambda u:state["owner"], WC3Poc_PortVisitorValid=bool,
                   WC3Poc_FindPort=lambda p,u:state["port"], WC3PocQuestNpcUnit={1:"contact"},
                   WC3Poc_WorldSiteAt=lambda u:2 if u == state["contact"] else (3 if u=="outfitter" else 0),
                   WC3PocWorldRole={1:7,2:1,3:7}, WC3PocWorldQuest=1, WC3PocWorldOutfitter=7,
                   WC3PocWorldPort={1:4,2:1,3:1}, WC3PocWorldCount=3, WC3PocWorldSite={1:"remote",2:"contact",3:"outfitter"},
                   WC3Poc_PoliticalTradeOpen=lambda *_:True,
                   GetUnitX=lambda u:3, GetUnitY=lambda u:4, WC3PocPortName={1:"Guangzhou"},
                   CreateTextTag=lambda:"marker", SetTextTagText=lambda *_:None, SetTextTagColor=lambda *_:None,
                   SetTextTagPosUnit=lambda tag,u,height:markers.append((tag,u,height)),
                   SetTextTagPermanent=lambda *_:None, SetTextTagLifespan=lambda *_:None,
                   SetTextTagFadepoint=lambda *_:None, GetLocalPlayer=lambda:0,
                   SetTextTagVisibility=lambda *_:None,
                   WC3PocWorldName={2:"Harbor clerk",3:"Outfitter"}, PingMinimapForPlayer=lambda *a:marks.append(a),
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
        self.assertEqual(marks,[(0,3,4,8.)])
        self.assertEqual(markers,[("marker","contact",80.)])
        self.assertEqual(branch[0],0)
        self.assertIn("Guangzhou | Harbor clerk",notes[0])
        self.assertEqual(len(notes),2)
        self.assertTrue(notes[1].startswith("Outfitter:"))
        self.assertEqual(marks,[(0,3,4,8.)])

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
