"""Model registration and identity checks, not native skin rendering."""
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC=Path(__file__).resolve().parents[1]/"src/world_services.j"


class WorldSiteResilience(unittest.TestCase):
    def test_wharf_closure_leaves_bonded_freight_and_local_charts_visible(self):
        from collections import defaultdict

        open_port, actions, notices = [True], [], []
        state = dict(
            WC3PocWorldContextPage={0:"wharf page"}, WC3PocWorldRole={1:2},
            WC3PocWorldPort={1:6}, WC3PocWorldName={1:"Pilot wharf"}, WC3PocPortName={6:"Ryukyu"},
            WC3PocWorldContextAction=defaultdict(lambda:None), WC3PocWorldContextSite={},
            WC3PocWorldContextActor={}, WC3PocWorldContextYardHull={}, WC3PocWorldContextYardSite={},
            WC3PocWorldSelectedShip={0:None}, WC3PocWorldWharf=2, WC3PocWorldYard=3,
            WC3PocWorldCouncil=4, WC3PocWorldSchool=5, WC3PocWorldMuster=6,
            WC3PocCargoUsed={0:1}, WC3PocCarrier={0:"booked hull"},
            WC3Poc_PoliticalTradeOpen=lambda p, port: (p,port)==(0,6) and open_port[0],
            WC3Poc_MarketClosedMessage=lambda p, port:"Local piracy ban",
            WC3Poc_Say=lambda p, message:notices.append((p,message)),
            WC3Poc_WorldActionAdd=lambda i,n,label:actions.append((i,n,label)),
            WC3Poc_UiDialogClear=lambda *_:None, WC3Poc_UiDialogTitle=lambda *_:None,
            WC3Poc_UiDisplay=lambda *_:None, WC3Poc_UsesBerth=lambda _:True,
            WC3Poc_OriginalSponsor=lambda *_:0, WC3Poc_CountryCommendationPort=lambda *_:0,
            WC3Poc_WorldHasSchool=lambda _:False, WC3Poc_WorldServiceYardSite=lambda *_:0,
            WC3Poc_WorldActorAllowed=lambda *_:True, GetUnitName=str,
            WC3Poc_WorldOriginReady=lambda *_:False,
        )
        run_functions(state, [(SRC,"WC3Poc_WorldSiteView")])
        view = state["WC3Poc_WorldSiteView"]
        view(0,0,1,"booked hull")
        self.assertEqual([n for _,n,_ in actions],[1,2,3,4,14,15,5,6,0])
        actions.clear()
        open_port[0] = False
        view(0,0,1,"booked hull")
        self.assertEqual([n for _,n,_ in actions],[3,4,14,15,5,6,0])
        self.assertEqual(notices,[(0,"Local piracy ban")])
        actions.clear()
        view(0,0,1,"other hull")
        self.assertEqual([n for _,n,_ in actions],[5,6,0])
        self.assertEqual(state["WC3PocCarrier"][0],"booked hull")
        actions.clear()
        state["WC3PocWorldSelectedShip"][0]="other hull"
        state["WC3Poc_WorldServiceYardSite"]=lambda p,port,u:7 if u=="other hull" else 0
        view(0,0,1,"booked hull")
        self.assertIn(7,[n for _,n,_ in actions])
        self.assertEqual(state["WC3PocWorldContextYardHull"][0],"other hull")
        self.assertEqual(state["WC3PocWorldContextYardSite"][0],7)
        self.assertEqual(state["WC3PocCarrier"][0],"booked hull")

    def test_wharf_ship_service_requires_a_live_accessible_yard_in_the_same_port(self):
        eligible = {2,4}
        open_ports = {1,2}
        at_berth=[True]
        env = dict(WC3PocWorldCount=4, WC3PocWorldYard=3,
            WC3PocWorldPort={1:1,2:2,3:1,4:1}, WC3PocWorldRole={1:2,2:3,3:4,4:3},
            GetPlayerId=int, GetOwningPlayer=lambda _:0, WC3PocShip=__import__("collections").defaultdict(lambda:None),
            WC3Poc_UsesBerth=lambda u:u=="owned hull", WC3Poc_PoliticalTradeOpen=lambda p,port:port in open_ports,
            WC3Poc_OriginalShipAtBerth=lambda p,u,port:at_berth[0],
            WC3Poc_WorldActorAllowed=lambda p,site,actor:site in eligible and p==0 and actor=="owned hull")
        run_functions(env,[(SRC,"WC3Poc_WorldServiceYardSite")])
        find=env["WC3Poc_WorldServiceYardSite"]
        self.assertEqual(find(0,1,"owned hull"),4)
        self.assertEqual(find(0,2,"owned hull"),2)
        self.assertEqual(find(0,1,"captain"),0)
        self.assertEqual(find(1,1,"owned hull"),0)
        at_berth[0]=False  # outside stricter original repair radius
        self.assertEqual(find(0,1,"owned hull"),0)
        env["WC3PocShip"][1]="owned hull"
        self.assertEqual(find(0,1,"owned hull"),4)
        open_ports.remove(2)
        self.assertEqual(find(0,2,"owned hull"),0)
        eligible.remove(4)
        self.assertEqual(find(0,1,"owned hull"),0)

    def test_origin_offer_requires_the_local_wharf_current_visitor_and_opening_window(self):
        state={"visitor":"starter","actor_owner":0,"valid":True}
        g=dict(WC3PocWorldRole={1:2,2:4},WC3PocWorldWharf=2,
            WC3PocBackground={0:0},WC3PocCouncilRounds=0,GetPlayerId=int,
            WC3Poc_WorldActorAllowed=lambda player,site,actor:
                state["valid"] and actor==state["visitor"] and player==state["actor_owner"])
        run_functions(g,[(SRC,"WC3Poc_WorldOriginReady")])
        ready=g["WC3Poc_WorldOriginReady"]
        self.assertTrue(ready(0,0,1,"starter"))
        self.assertFalse(ready(0,0,2,"starter"))
        self.assertFalse(ready(0,0,1,"substitute"))
        self.assertFalse(ready(1,0,1,"starter"))
        state["valid"]=False
        self.assertFalse(ready(0,0,1,"starter"))
        state["valid"]=True
        g["WC3PocCouncilRounds"]=100
        self.assertTrue(ready(0,0,1,"starter"))
        g["WC3PocCouncilRounds"]=1
        g["WC3PocBackground"][0]=2
        self.assertFalse(ready(0,0,1,"starter"))

    def test_hidden_contact_does_not_allow_rebinding_its_port_or_role(self):
        hidden = {"yard"}
        entries = {}
        owner = {"clerk": 15, "yard": 0}
        state = dict(
            WC3PocPortCount=11, WC3PocWorldCount=0, WC3PocWorldQuest=1, WC3PocWorldOutfitter=7,
            WC3PocWorldYard=3, WC3PocWorldObject=entries, WC3PocWorldSite={}, WC3PocWorldPort={},
            WC3PocWorldRole={}, WC3PocWorldName={}, WC3PocOriginalYard={1:"yard",2:None},
            PLAYER_NEUTRAL_PASSIVE=15, Player=int, GetHandleId=lambda u:u,
            GetOwningPlayer=owner.get, GetUnitTypeId={"clerk":"nvil","yard":"h00Y"}.get,
            GetWidgetLife=lambda _:100., IsUnitHidden=lambda u:u in hidden,
            LoadInteger=lambda table, handle, key:table.get((handle,key),0),
            SaveInteger=lambda table, handle, key, value:table.update({(handle,key):value}),
        )
        run_functions(state, [(SRC, "WC3Poc_World" + name) for name in ("SiteAt","Register")])
        bind, find = (state["WC3Poc_World" + name] for name in ("Register","SiteAt"))
        self.assertEqual(bind("clerk",1,2,"Guangzhou customs"),1)
        hidden.add("clerk")
        self.assertEqual(find("clerk"),0)
        self.assertEqual(bind("clerk",2,1,"wrong quest contact"),0)
        hidden.remove("clerk")
        self.assertEqual(find("clerk"),1)
        owner["clerk"]=0
        self.assertEqual(find("clerk"),0)
        self.assertEqual(bind("clerk",2,3,"fake shipyard"),0)
        # Canonical original yard can bind once while hidden, then become usable.
        self.assertEqual(bind("yard",1,3,"original shipyard"),2)
        self.assertEqual(find("yard"),0)
        self.assertEqual(bind("yard",1,3,"duplicate original shipyard"),0)
        hidden.remove("yard")
        self.assertEqual(find("yard"),2)
        self.assertEqual(state["WC3PocWorldCount"],2)
        self.assertEqual(state["WC3PocWorldPort"],{1:1,2:1})

    def test_local_service_survives_skin_failure_without_substituting_a_port_or_role(self):
        spawned=[]
        removed=[]
        registrations=[]
        state={"custom":"ok","attendant":"ok","register":True}
        types={"custom":"nvil","attendant":"nvil", "wrong-type":"hfoo"}
        skins={"custom":21, "attendant":0, "wrong-type":21}
        def spawn_custom(p,base,x,y,facing,skin):
            spawned.append((p,base,x,y,facing,skin))
            return {"ok":"custom","bad_skin":"custom","wrong":"wrong-type","null":None}[state["custom"]]
        def spawn_default(p,base,x,y,facing):
            spawned.append((p,base,x,y,facing))
            return "attendant" if state["attendant"]=="ok" else None
        def register(u,port,role,label):
            registrations.append((u,port,role,label))
            return len(registrations) if state["register"] else 0
        g=dict(WC3PocWorldSkin={1:0,2:21,3:0}, WC3PocWorldQuest=1, WC3PocWorldNpcSkin={6:21},
               WC3PocWorldFallbackSites=0, WC3PocQuestNpcUnit={}, PLAYER_NEUTRAL_PASSIVE=15, Player=int,
               BlzCreateUnitWithSkin=spawn_custom, CreateUnit=spawn_default, RemoveUnit=removed.append,
               GetUnitTypeId=types.get, BlzGetUnitSkin=skins.get, SetUnitPathing=lambda *_:None,
               SetUnitInvulnerable=lambda *_:None, PauseUnit=lambda *_:None, BlzSetUnitName=lambda *_:None,
               WC3Poc_WorldRegister=register)
        run_functions(g,[(SRC,"WC3Poc_WorldPlace"),(SRC,"WC3Poc_WorldHasSites")])
        place,active=(g["WC3Poc_World"+n] for n in ("Place","HasSites"))
        place(6,1,45.,68.,270.,"island witness")
        self.assertEqual(g["WC3PocQuestNpcUnit"],{6:"custom"})
        self.assertEqual(registrations[-1],("custom",6,1,"island witness"))
        self.assertEqual(g["WC3PocWorldFallbackSites"],0)
        skins["custom"]=20
        state["custom"]="bad_skin"
        place(7,2,44.,69.,90.,"river wharf")
        self.assertEqual(removed,["custom"])
        self.assertEqual(spawned[-1],(15,"nvil",44.,69.,90.))
        self.assertEqual(registrations[-1],("attendant",7,2,"river wharf"))
        self.assertEqual(g["WC3PocWorldFallbackSites"],1)
        self.assertEqual(g["WC3PocQuestNpcUnit"],{6:"custom"})
        state.update(custom="wrong",register=False)
        place(2,2,44.,69.,90.,"porcelain wharf")
        self.assertEqual(removed,["custom","wrong-type","attendant"])
        self.assertEqual(g["WC3PocWorldFallbackSites"],1)
        state.update(custom="null",attendant="null")
        place(1,2,44.,69.,90.,"customs")
        self.assertEqual(len(registrations),3)
        before=len(spawned)
        place(3,3,11.,21.,90.,"unused yard")
        self.assertEqual(len(spawned),before)
        self.assertTrue(active(54,53))
        self.assertTrue(active(54,1))
        self.assertFalse(active(54,0))
        self.assertFalse(active(54,55))


class WorldContextDispatch(unittest.TestCase):
    def setUp(self):
        from collections import defaultdict
        self.actions = []
        self.notices = []
        self.g = dict(
            GetPlayerId=int, WC3PocWorldDispatchPlayer=0, WC3PocWorldDispatchButton="trade",
            WC3PocWorldContextPage={0:"wharf",1:"other"}, WC3PocUiPage={0:"wharf",1:"other"},
            WC3PocHarborPanel={0:"journal",1:"other journal"},WC3PocLogbookDetails={0:"details",1:"other details"},
            WC3PocWorldContextSite={0:3}, WC3PocWorldBoundSite={0:3},
            WC3PocWorldContextActor={0:"hull"}, WC3PocWorldBoundActor={0:"hull"},
            WC3PocWorldSite={3:"wharf"}, WC3PocCivicSelectionCount={0:1,1:1},
            WC3PocCivicWoodActor={0:"wharf",1:"other"}, WC3Poc_WorldActorAllowed=lambda *_:True,
            WC3PocWorldContextAction=defaultdict(lambda:None,{1:"trade",3:"freight",17:"foreign"}),
            WC3Poc_UiDisplay=lambda p,page,_:self.g["WC3PocUiPage"].update({p:None}),
            WC3Poc_Say=lambda p,msg:self.notices.append((p,msg)),
            WC3Poc_WorldAction=lambda *args:self.actions.append(args) or True)
        run_functions(self.g,[(SRC,"WC3Poc_WorldRoute")])

    def click(self, name):
        self.g["WC3PocWorldDispatchButton"] = name
        self.g["WC3Poc_WorldRoute"]()

    def test_one_current_action_consumes_siblings_without_touching_other_player(self):
        self.click("foreign")
        self.assertEqual(self.actions,[])
        self.click("trade")
        self.click("freight")
        self.click("trade")
        self.assertEqual(self.actions,[(0,0,1)])
        self.assertIsNone(self.g["WC3PocWorldContextAction"][3])
        self.assertEqual(self.g["WC3PocWorldContextAction"][17],"foreign")

    def test_closed_or_rebound_context_does_not_dispatch(self):
        self.g["WC3PocUiPage"][0] = "another-page"
        self.click("trade")
        self.assertEqual(self.notices,[])
        self.g["WC3PocUiPage"][0] = "wharf"
        self.g["WC3PocWorldBoundActor"][0] = "replacement"
        self.click("freight")
        self.assertEqual(self.actions,[])
        self.assertEqual(len(self.notices),1)
        self.assertIsNone(self.g["WC3PocUiPage"][0])

    def test_action_rechecks_selection_and_visitor_before_refresh_tick(self):
        for mode in ("deselected", "multiple", "other visitor", "visitor left"):
            with self.subTest(mode=mode):
                self.setUp()
                if mode == "deselected":
                    self.g["WC3PocCivicSelectionCount"][0]=0
                elif mode == "multiple":
                    self.g["WC3PocCivicSelectionCount"][0]=2
                elif mode == "other visitor":
                    self.g["WC3PocCivicWoodActor"][0]="guard"
                else:
                    self.g["WC3Poc_WorldActorAllowed"]=lambda *_:False
                self.click("trade")
                self.assertEqual(self.actions,[])
                self.assertEqual(self.g["WC3PocUiPage"],{0:None,1:"other"})
                self.assertIsNone(self.g["WC3PocWorldContextAction"][3])
                self.assertEqual(self.g["WC3PocWorldContextAction"][17],"foreign")

    def test_selecting_another_unit_closes_only_the_players_contact_page(self):
        chosen = ["wharf"]
        self.g.update(
            GetTriggerPlayer=lambda:0, GetTriggerUnit=lambda:chosen[0],
            WC3PocWorldSite={3:"wharf"}, WC3Poc_WorldSiteAt=lambda u:3 if u=="wharf" else 0,
            WC3PocWorldLive=True, WC3Poc_WorldSelectActor=lambda *_:None, WC3Poc_WorldOpen=lambda *_:False,
            GetOwningPlayer=lambda _:0, WC3Poc_UsesBerth=lambda u:u=="hull",
            WC3PocWorldMarketInspect=False, UnitInventorySize=lambda _:6, WC3PocWorldSelectedMarketVisitor={}, WC3PocWorldSelectedShip={}, WC3Poc_StarterSelectionLead=lambda *_:None,
            WC3PocWorldSelectedHero={}, WC3Poc_StarterCaptainLead=lambda *_:None,
            IsUnitType=lambda *_:False, WC3Poc_PortVisitorValid=lambda _:True, UNIT_TYPE_HERO="hero",
        )
        run_functions(self.g,[(SRC,"WC3Poc_WorldSelect")])
        select = self.g["WC3Poc_WorldSelect"]
        select()
        chosen[0]="hull"
        select()
        self.assertEqual(self.g["WC3PocUiPage"][0],"wharf")
        chosen[0]="guard"
        select()
        self.assertEqual(self.g["WC3PocUiPage"],{0:None,1:"other"})
        self.click("trade")
        self.assertEqual(self.actions,[])
        self.g["WC3PocUiPage"][0]="logbook"
        select()
        self.assertEqual(self.g["WC3PocUiPage"][0],"logbook")
        self.g["WC3PocWorldMarketInspect"]=True
        self.g["WC3PocCivicWoodActor"][0]="guard"
        select()
        self.assertEqual(self.g["WC3PocWorldSelectedMarketVisitor"][0],"guard")
        self.g["WC3PocCivicSelectionCount"][0]=2
        select()
        self.assertIsNone(self.g["WC3PocWorldSelectedMarketVisitor"][0])


    def test_selecting_local_contact_opens_only_its_reachable_view(self):
        selected=["wharf"]
        visitor=["hull"]
        opened=[]
        self.g.update(WC3PocUiPage={0:None,1:"other"},WC3PocWorldLive=True,
            GetTriggerPlayer=lambda:0,GetTriggerUnit=lambda:selected[0],
            WC3Poc_WorldSiteAt=lambda u:3 if u=="wharf" else 0,
            WC3Poc_WorldSelectActor=lambda *a:visitor[0],
            WC3Poc_WorldOpen=lambda p,site,v:opened.append((p,site,v)) or True,
            GetOwningPlayer=lambda _:0,WC3Poc_UsesBerth=lambda _:False,
            IsUnitType=lambda *_:False,UNIT_TYPE_HERO="hero",WC3Poc_PortVisitorValid=lambda _:True,
            WC3PocWorldMarketInspect=False,UnitInventorySize=lambda _:6,WC3PocWorldSelectedMarketVisitor={},WC3PocWorldSelectedShip={},WC3Poc_StarterSelectionLead=lambda *_:None,
            WC3PocWorldSelectedHero={},WC3Poc_StarterCaptainLead=lambda *_:None)
        # The packed paid-bag build also installs the acquired-hull native
        # route. This contact-only fixture must never enter that route.
        def unexpected_hull(*args):
            self.fail("contact selection executed an acquired-hull action")
        self.g["WC3Poc_NativeHullAttach"] = unexpected_hull
        run_functions(self.g,[(SRC,"WC3Poc_WorldSelect")])
        select=self.g["WC3Poc_WorldSelect"]
        # A live site without a nearby visitor, a multi-selection, or a
        # current logbook cannot open a contact view.
        visitor[0]=None
        select()
        visitor[0]="hull"
        self.g["WC3PocCivicSelectionCount"][0]=2
        select()
        self.g["WC3PocCivicSelectionCount"][0]=1
        self.g["WC3PocUiPage"][0]="logbook"
        select()
        self.assertEqual(opened,[])
        self.g["WC3PocUiPage"][0]=None
        self.g["WC3PocWorldLive"]=False
        select()
        self.g["WC3PocWorldLive"]=True
        select()
        self.assertEqual(opened,[(0,3,"hull")])
        self.assertEqual(self.g["WC3PocUiPage"][1],"other")

    def test_context_expires_when_visitor_leaves_or_selection_is_lost(self):
        from collections import defaultdict
        allowed = [True]
        self.g.update(
            WC3PocWorldSite={3:"wharf"}, WC3PocCivicWoodActor={0:"wharf",1:"other"},
            WC3PocCivicSelectionCount={0:1,1:1},
            WC3Poc_WorldActorAllowed=lambda p, site, actor: allowed[0],
        )
        self.g["WC3Poc_LocalServicePageExpired"] = lambda *_: False
        run_functions(self.g,[(SRC,"WC3Poc_WorldMaintainContext")])
        tick=self.g["WC3Poc_WorldMaintainContext"]
        tick(0,0)
        self.assertEqual(self.g["WC3PocUiPage"][0],"wharf")
        self.g["WC3PocCivicWoodActor"][0]="hull"
        tick(0,0)
        self.assertEqual(self.g["WC3PocUiPage"][0],"wharf")
        allowed[0]=False
        tick(0,0)
        self.assertEqual(self.g["WC3PocUiPage"],{0:None,1:"other"})
        self.assertEqual(self.g["WC3PocWorldContextSite"][0],0)
        self.assertIsNone(self.g["WC3PocWorldContextActor"][0])
        self.click("trade")
        self.assertEqual(self.actions,[])
        self.assertEqual(self.g["WC3PocWorldContextAction"][17],"foreign")
        self.g["WC3PocUiPage"][0]="wharf"
        self.g["WC3PocWorldContextSite"][0]=3
        self.g["WC3PocWorldContextActor"][0]="hull"
        allowed[0]=True
        self.g["WC3PocCivicSelectionCount"][0]=0
        tick(0,0)
        self.assertIsNone(self.g["WC3PocUiPage"][0])
        self.g["WC3PocUiPage"][0]="logbook"
        tick(0,0)
        self.assertEqual(self.g["WC3PocUiPage"][0],"logbook")


    def test_local_service_child_pages_close_on_departure_before_dispatch_or_refresh(self):
        panel = SRC if SRC.name == "war3map.j" else SRC.with_name("panel.j")
        port = [2]
        calls = []
        pages = {"market": 2, "warehouse": 2, "council": 4, "research": 5}
        g = self.g
        def local_port(_):
            g["WC3PocPortVisitor"][0] = "lookup scratch"
            return port[0]
        g.update(WC3PocWorldLive=True, WC3PocWorldWharf=2,
                 WC3PocWorldBoundVessel={0:None}, WC3PocWorldBoundCompany={0:None},
                 WC3Poc_DockBoundSlot=lambda *_:0, WC3Poc_CompanyBoundSlot=lambda *_:0,
                 WC3PocWorldCouncil=4, WC3PocWorldSchool=5,
                 WC3PocWorldRole={3: 2}, WC3PocWorldPort={3: 2},
                 WC3PocMarketMenu={0: "market"}, WC3PocWarehouseMenu={0: "warehouse"},
                 WC3PocCouncilMenu={0: "council"}, WC3PocResearchMenu={0: "research"},
                 WC3Poc_LocalPort=local_port, WC3PocPortVisitor={0:"prior actor",1:"foreign actor"},
                 DialogDisplay=lambda p, page, visible: calls.append((p,page,visible)))
        g["WC3Poc_UiDisplay"] = lambda p,page,visible: (calls.append((p,page,visible)), g["WC3PocUiPage"].update({p:None}))
        g.update(WC3PocWorldRouteHook=None, TriggerExecute=lambda *_: self.fail("unexpected context dispatch"),
                 WC3PocBagMenu={0:None}, WC3Poc_BagVendorClick=lambda *_: self.fail("unexpected bag dispatch"),
                 WC3Poc_PanelMode=lambda *_: -1, IMaxBJ=max,
                 WC3Poc_Logbook=lambda *_: self.fail("unexpected logbook"),
                 WC3Poc_RecordsShow=lambda *_: self.fail("unexpected records"),
                 WC3Poc_FinanceStatement=lambda *_: self.fail("unexpected finance"))
        for service in ("Ledger","OldClue","Records","Growth","Prize","Accessory","Crew",
                        "Chart","Diplomacy","Council","Research","Company","Dock",
                        "Warehouse","Freight","Story","Market"):
            g.setdefault("WC3Poc" + service + "Menu", {0: None})
            suffix = "MenuClick" if service in ("Research","Company","Council","Warehouse","Freight","Story","Market","Crew","Prize","Chart") else "Click"
            g["WC3Poc_" + service + suffix] = lambda *args, service=service: calls.append((service,*args))
        run_functions(g,[(panel,"WC3Poc_RewardVisitReady"),(panel,"WC3Poc_LocalServicePageExpired"),(panel,"WC3Poc_PanelRoute"),(SRC,"WC3Poc_WorldMaintainContext")])
        expired = g["WC3Poc_LocalServicePageExpired"]
        for page, role in pages.items():
            with self.subTest(page=page):
                g["WC3PocWorldRole"][3] = role
                port[0] = 2
                g["WC3PocUiPage"][0] = page
                self.assertFalse(expired(0,0,page))
                g["WC3Poc_WorldMaintainContext"](0,0)
                self.assertEqual(g["WC3PocUiPage"][0],page)
                g["WC3Poc_PanelRoute"](0,page,"quoted action")
                self.assertEqual(calls.pop(),(page.capitalize(),0,0,"quoted action"))
                # An exact local visit became invalid, even if another unit
                # is still at the harbor. The synchronous click cannot enter
                # payment/confirmation logic before the maintenance tick.
                port[0] = 0
                g["WC3Poc_PanelRoute"](0,page,"quoted action")
                self.assertEqual(calls.pop(),(0,page,False))
                g["WC3PocUiPage"][0] = page
                g["WC3Poc_WorldMaintainContext"](0,0)
                self.assertIsNone(g["WC3PocUiPage"][0])
                self.assertEqual(calls.pop(),(0,page,False))
                self.assertEqual(g["WC3PocUiPage"][1],"other")
                self.assertEqual(g["WC3PocPortVisitor"],{0:"prior actor",1:"foreign actor"})
        # A physical commendation board/confirmation retains the exact
        # visit, unlike the portable chronicle and journal views.
        g.update(WC3PocRecordsMenu={0:"records"}, WC3PocRecordsView={0:5},
                 WC3PocRewardOriginSite={0:3}, WC3PocRewardOriginActor={0:"actor"},
                 WC3PocWorldBoundActor={0:"actor"}, WC3PocWorldYard=3)
        for role in (3,4):
            g["WC3PocWorldRole"][3]=role
            for view in (5,6):
                g["WC3PocRecordsView"][0]=view
                port[0]=2
                self.assertFalse(expired(0,0,"records"))
                g["WC3PocWorldBoundActor"][0]="replacement"
                self.assertTrue(expired(0,0,"records"))
                g["WC3PocWorldBoundActor"][0]="actor"
                port[0]=0
                g["WC3Poc_PanelRoute"](0,"records","stale reward")
                self.assertEqual(calls.pop(),(0,"records",False))
                g["WC3PocUiPage"][0]="records"
                g["WC3Poc_WorldMaintainContext"](0,0)
                self.assertIsNone(g["WC3PocUiPage"][0])
                self.assertEqual(calls.pop(),(0,"records",False))
        g["WC3PocRecordsView"][0]=1
        self.assertFalse(expired(0,0,"records"))
        self.assertEqual(g["WC3PocPortVisitor"],{0:"prior actor",1:"foreign actor"})
        # Treaty/legacy accession confirmations belong to their original
        # council; starting background confirmations belong to their wharf.
        g.update(WC3PocDiplomacyMenu={0:"diplomacy"}, WC3PocDiplomacyView={0:0},
                 WC3PocDiplomacyVisitSite={0:3}, WC3PocDiplomacyVisitActor={0:"actor"},
                 WC3PocDiplomacyPendingView={0:0})
        for role, view, pending in ((4,0,0),(4,53,2),(4,51,0),(4,61,0),(4,64,0),(2,62,0),(2,53,62)):
            g["WC3PocWorldRole"][3]=role
            g["WC3PocDiplomacyView"][0]=view
            g["WC3PocDiplomacyPendingView"][0]=pending
            port[0]=2
            self.assertFalse(expired(0,0,"diplomacy"))
            g["WC3PocWorldBoundActor"][0]="replacement"
            g["WC3Poc_PanelRoute"](0,"diplomacy","stale political quote")
            self.assertEqual(calls.pop(),(0,"diplomacy",False))
            g["WC3PocWorldBoundActor"][0]="actor"
            port[0]=0
            g["WC3PocUiPage"][0]="diplomacy"
            g["WC3Poc_WorldMaintainContext"](0,0)
            self.assertIsNone(g["WC3PocUiPage"][0])
            self.assertEqual(calls.pop(),(0,"diplomacy",False))
        self.assertEqual(g["WC3PocPortVisitor"],{0:"prior actor",1:"foreign actor"})
        # Freight offer, delivery, and abandonment pages share the exact
        # wharf visit. A different actor/port cannot preserve that quote.
        g.update(WC3PocFreightMenu={0:"freight"}, WC3PocFreightWorldSite={0:3},
                 WC3PocFreightWorldActor={0:"actor"}, WC3PocFreightAt={0:2})
        g["WC3PocWorldRole"][3]=2
        port[0]=2
        self.assertFalse(expired(0,0,"freight"))
        for field,bad,good in (("WC3PocWorldBoundActor","replacement","actor"),
                               ("WC3PocFreightWorldSite",4,3),
                               ("WC3PocFreightAt",1,2)):
            g[field][0]=bad
            g["WC3Poc_PanelRoute"](0,"freight","stale freight quote")
            self.assertEqual(calls.pop(),(0,"freight",False))
            g[field][0]=good
        port[0]=0
        g["WC3PocUiPage"][0]="freight"
        g["WC3Poc_WorldMaintainContext"](0,0)
        self.assertIsNone(g["WC3PocUiPage"][0])
        self.assertEqual(calls.pop(),(0,"freight",False))
        self.assertEqual(g["WC3PocPortVisitor"],{0:"prior actor",1:"foreign actor"})
        # Council faith shares research pages; personal records and the
        # ship's chart are portable. No blanket dismissal or cargo mutations.
        port[0] = 2
        g["WC3PocWorldRole"][3] = 4
        self.assertFalse(expired(0,0,"research"))
        self.assertTrue(expired(0,0,"market"))
        port[0] = 0
        for page in ("logbook","chart",None):
            self.assertFalse(expired(0,0,page))
        g["WC3PocWorldLive"] = False
        self.assertFalse(expired(0,0,"market"))
        self.assertEqual(calls,[])
        # Direct unit controls follow the actual selected hull/company, even
        # when the old actor is still alive. No port lookup at sea.
        g.update(WC3PocWorldLive=True, WC3PocWorldBoundSite={0:0},
                 WC3PocWorldBoundVessel={0:"ship"}, WC3PocWorldBoundCompany={0:None},
                 WC3PocDockMenu={0:"dock"}, WC3PocGrowthMenu={0:"recovery"},
                 WC3PocPrizeMenu={0:"prize"}, WC3PocCompanyMenu={0:"company"},
                 WC3PocCivicSelectionCount={0:1,1:1}, WC3PocCivicWoodActor={0:"ship",1:"foreign"},
                 WC3PocShip={1:None,2:"ship"}, WC3PocCompanyUnit={1:"company"},
                 GetOwningPlayer=lambda u:0 if u in ("ship","company") else 1,
                 WC3Poc_PortVisitorValid=lambda u:u in ("ship","company"),
                 WC3Poc_UsesBerth=lambda u:u=="ship", WC3Poc_CrewAlive=lambda u,p:u=="company" and p==0)
        run_functions(g,[(panel,"WC3Poc_DockBoundSlot"),(panel,"WC3Poc_CompanyBoundSlot")])
        for page,suffix in (("dock","Dock"),("recovery","Growth"),("prize","Prize")):
            g["WC3PocCivicWoodActor"][0]="ship"
            self.assertFalse(expired(0,0,page))
            g["WC3PocCivicWoodActor"][0]="company"
            g["WC3PocUiPage"][0]=page
            g["WC3Poc_PanelRoute"](0,page,"stale hull action")
            self.assertEqual(calls.pop(),(0,page,False))
            g["WC3PocUiPage"][0]=page
            g["WC3Poc_WorldMaintainContext"](0,0)
            self.assertIsNone(g["WC3PocUiPage"][0])
            self.assertEqual(calls.pop(),(0,page,False))
        g["WC3PocWorldBoundVessel"][0]=None
        g["WC3PocWorldBoundCompany"][0]="company"
        self.assertFalse(expired(0,0,"company"))
        g["WC3PocCivicSelectionCount"][0]=2
        g["WC3PocUiPage"][0]="company"
        g["WC3Poc_PanelRoute"](0,"company","stale company action")
        self.assertEqual(calls.pop(),(0,"company",False))
        g["WC3PocUiPage"][0]="company"
        g["WC3Poc_WorldMaintainContext"](0,0)
        self.assertEqual(calls.pop(),(0,"company",False))
        self.assertIsNone(g["WC3PocUiPage"][0])
        self.assertEqual(g["WC3PocUiPage"][1],"other")
        self.assertEqual(g["WC3PocPortVisitor"],{0:"prior actor",1:"foreign actor"})
        self.assertEqual(calls,[])



class WorldActorBoundaries(unittest.TestCase):
    def test_outfitter_and_wharf_apply_different_measured_reach(self):
        site = {1: "outfitter", 2: "wharf", 3: "old yard"}
        port = {1: 1, 2: 1, 3: 1}
        owner = {"hero": 0, "ship": 0, "guard": 0}
        x = {"hero": 160., "guard": 0., "outfitter": 0., "wharf": 0., "old yard": 0.}
        world = {"berth": 180., "inside": 1, "yard_access": False, "active_site": 1}
        g = dict(
            WC3PocWorldPort=port, WC3PocWorldRole={1: 7, 2: 2, 3: 3},
            WC3PocWorldSite=site, WC3PocOriginalYard={1: "old yard"},
            WC3PocWorldYard=3, WC3PocWorldOutfitter=7, WC3PocWorldCouncil=4,
            WC3Poc_WorldSiteAt=lambda u: world["active_site"] if u == site[world["active_site"]] else 0,
            GetOwningPlayer=owner.get, WC3Poc_PortVisitorValid=lambda u: u in owner,
            WC3Poc_FindPortMatching=lambda *_: world["inside"],
            WC3Poc_OriginalYardAccess=lambda *_: world["yard_access"],
            IsUnitType=lambda u, t: u == "hero", UNIT_TYPE_HERO="hero type",
            WC3Poc_UsesBerth=lambda u: u == "ship",
            WC3Poc_PortDistance=lambda *_: world["berth"] ** 2,
            GetUnitX=x.__getitem__, GetUnitY=lambda _: 0.,
        )
        run_functions(g, [(SRC, "WC3Poc_WorldActorAllowed")])
        allow = g["WC3Poc_WorldActorAllowed"]
        self.assertTrue(allow(0, 1, "hero"))
        self.assertFalse(allow(0, 1, "guard"))
        self.assertFalse(allow(0, 1, "ship"))
        self.assertFalse(allow(1, 1, "hero"))
        x["hero"] = 160.01
        self.assertFalse(allow(0, 1, "hero"))
        world.update(active_site=2)
        self.assertTrue(allow(0, 2, "ship"))
        world["berth"] = 180.01
        self.assertFalse(allow(0, 2, "ship"))
        world.update(active_site=3, berth=179.)
        self.assertFalse(allow(0, 3, "ship"))
        world["yard_access"] = True
        self.assertTrue(allow(0, 3, "ship"))
        world["inside"] = 2
        self.assertFalse(allow(0, 3, "ship"))
