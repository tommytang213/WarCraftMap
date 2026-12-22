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
            WC3PocWorldContextActor={}, WC3PocWorldWharf=2, WC3PocWorldYard=3,
            WC3PocWorldCouncil=4, WC3PocWorldSchool=5, WC3PocWorldMuster=6,
            WC3PocCargoUsed={0:1}, WC3PocCarrier={0:"booked hull"},
            WC3Poc_PoliticalTradeOpen=lambda p, port: (p,port)==(0,6) and open_port[0],
            WC3Poc_MarketClosedMessage=lambda p, port:"Local piracy ban",
            WC3Poc_Say=lambda p, message:notices.append((p,message)),
            WC3Poc_WorldActionAdd=lambda i,n,label:actions.append((i,n,label)),
            WC3Poc_UiDialogClear=lambda *_:None, WC3Poc_UiDialogTitle=lambda *_:None,
            WC3Poc_UiDisplay=lambda *_:None, WC3Poc_UsesBerth=lambda _:True,
            WC3Poc_OriginalSponsor=lambda *_:0, WC3Poc_CountryCommendationPort=lambda *_:0,
            WC3Poc_WorldHasSchool=lambda _:False,
            WC3Poc_WorldOriginReady=lambda *_:False,
        )
        run_functions(state, [(SRC,"WC3Poc_WorldSiteView")])
        view = state["WC3Poc_WorldSiteView"]
        view(0,0,1,"booked hull")
        self.assertEqual([n for _,n,_ in actions],[1,2,3,4,14,15,5,0])
        actions.clear()
        open_port[0] = False
        view(0,0,1,"booked hull")
        self.assertEqual([n for _,n,_ in actions],[3,4,14,15,5,0])
        self.assertEqual(notices,[(0,"Local piracy ban")])
        actions.clear()
        view(0,0,1,"other hull")
        self.assertEqual([n for _,n,_ in actions],[5,0])
        self.assertEqual(state["WC3PocCarrier"][0],"booked hull")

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
        g["WC3PocCouncilRounds"]=3
        self.assertFalse(ready(0,0,1,"starter"))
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
            WC3PocWorldContextSite={0:3}, WC3PocWorldBoundSite={0:3},
            WC3PocWorldContextActor={0:"hull"}, WC3PocWorldBoundActor={0:"hull"},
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

    def test_selecting_another_unit_closes_only_the_players_contact_page(self):
        chosen = ["wharf"]
        self.g.update(
            GetTriggerPlayer=lambda:0, GetTriggerUnit=lambda:chosen[0],
            WC3PocWorldSite={3:"wharf"}, WC3Poc_WorldSiteAt=lambda u:3 if u=="wharf" else 0,
            GetOwningPlayer=lambda _:0, WC3Poc_UsesBerth=lambda u:u=="hull",
            WC3PocWorldSelectedShip={}, WC3Poc_StarterSelectionLead=lambda *_:None,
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
