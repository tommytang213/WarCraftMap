from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/world_services.j"


class JournalWorldSeparation(unittest.TestCase):
    def test_selected_vessel_binds_exact_hull_without_borrowing_another_berth(self):
        calls = []
        selected = {0: "schooner"}
        distances = {"schooner":[90000.,80000.],"old junk":[32400.,90000.],"reserve":[1.,80000.]}
        def legacy_dock(p, u, port):
            self.assertEqual((p,u,port),(0,"old junk",1))
            calls.append(("legacy",u,port))
            return True
        env = dict(WC3PocCivicSelectionCount={0:1}, WC3PocCivicWoodActor=selected,
            WC3PocShip=defaultdict(lambda:None,{2:"schooner",3:"reserve"}), WC3PocShipSelected={},
            WC3PocEscortAssignment=defaultdict(int), WC3PocImportEscortCaptain=defaultdict(int), WC3PocImportEscortKey=defaultdict(int), WC3PocImportEscortHull=defaultdict(lambda:None), WC3Poc_ImportEscortValid=lambda n:n==1,
            WC3PocWorldBoundVessel=defaultdict(lambda:None), WC3PocWorldBoundCompany=defaultdict(lambda:None), WC3PocWorldBoundSite=defaultdict(int),
            WC3PocOriginalYard=defaultdict(lambda:None),
            WC3Poc_OriginalYardAccess=lambda *_:self.fail("No original yard appears in this vessel fixture"),
            WC3PocWorldBoundActor=defaultdict(lambda:None), WC3PocWorldPort=defaultdict(int),
            WC3PocWorldSite=defaultdict(lambda:None), WC3PocWorldRole=defaultdict(int),
            WC3PocWorldCouncil=4, WC3PocPortCount=2, GetPlayerId=int, GetOwningPlayer=lambda _:0,
            WC3Poc_PortVisitorValid=lambda u:u in distances, WC3Poc_UsesBerth=lambda u:u in distances,
            WC3Poc_PortDistance=lambda u,n,_sea:distances[u][n-1],
            WC3Poc_OriginalShipAtBerth=lambda _p,u,port:u=="old junk" and port==1,
            WC3Poc_OriginalShipDock=legacy_dock, WC3Poc_DockShow=lambda *args:calls.append(args),
            WC3Poc_FindPort=lambda *_:1, WC3Poc_FindPortMatching=lambda *_:1,
            GetWidgetLife=lambda _:10., GetUnitTypeId=lambda _:1, GetUnitX=lambda _:0., GetUnitY=lambda _:0.,
            Player=int, PLAYER_NEUTRAL_PASSIVE=15, IsUnitHidden=lambda _:False)
        run_functions(env,[(SRC.with_name("ports.j"),"WC3Poc_"+f) for f in ("ExactVesselPort","LocalPort")]
             +[(SRC.with_name("imports.j"),"WC3Poc_ImportOriginalEscortActive")]
             +[(SRC,"WC3Poc_World"+f) for f in ("HelmSlot","HelmOpen")])
        opening=env["WC3Poc_WorldHelmOpen"]
        current=env["WC3Poc_LocalPort"]
        self.assertTrue(opening(0,0,"schooner"))
        self.assertEqual(calls,[(0,0,2,0)])
        self.assertEqual(current(0),0) # Reserve at berth cannot lend its location.
        self.assertFalse(opening(0,0,"reserve"))
        env["WC3PocCivicSelectionCount"][0]=2
        self.assertFalse(opening(0,0,"schooner"))
        env["WC3PocCivicSelectionCount"][0]=1
        selected[0]="old junk"
        self.assertTrue(opening(0,0,"old junk"))
        self.assertEqual(calls[-2:],[("legacy","old junk",1),(0,0,7,0)])
        self.assertEqual(current(0),1)
        selected[0]="reserve"
        self.assertEqual(current(0),0) # Old hull still docked but not selected.
        selected[0]="old junk"
        self.assertEqual(current(0),1)
        distances["old junk"][0]=32401.
        self.assertEqual(current(0),0)
        # At sea a registered exact escort can reopen only its voyage page.
        self.assertFalse(opening(0,0,"old junk"))
        env["WC3PocShip"][7]="old junk"
        env["WC3PocEscortAssignment"][0]=1
        env["WC3PocImportEscortCaptain"][1]=1
        env["WC3PocImportEscortKey"][1]=7
        env["WC3PocImportEscortHull"][1]="old junk"
        count=len(calls)
        self.assertTrue(opening(0,0,"old junk"))
        self.assertEqual(calls[count:],[(0,0,7,3)])
        self.assertFalse(opening(0,0,"reserve"))
        env["WC3PocImportEscortHull"][1]="reserve"
        self.assertFalse(opening(0,0,"old junk"))
        env["WC3PocImportEscortHull"][1]="old junk"
        env["WC3Poc_ImportEscortValid"]=lambda _:False
        self.assertFalse(opening(0,0,"old junk"))

    def test_open_local_view_expires_when_clerk_or_wharf_changes_owner_or_is_hidden(self):
        owners = {"dock clerk":15, "captain":0}
        hidden = set()
        env = dict(WC3PocWorldBoundCompany={0:None},WC3PocWorldBoundVessel={0:None},
                   WC3PocWorldBoundSite={0:2}, WC3PocWorldBoundActor={0:"captain"},
                   WC3PocCivicSelectionCount={0:1},WC3PocCivicWoodActor={0:"dock clerk"},
                   WC3PocWorldPort={2:1}, WC3PocWorldSite={2:"dock clerk"}, WC3PocWorldRole={2:1}, WC3PocWorldCouncil=4,
                   WC3PocWorldLive=True, WC3PocWorldQuest=1, WC3PocQuestNpcPort={0:1}, WC3PocQuestNpcActor={0:"captain"},
                   WC3PocOriginalYard={1:None}, WC3PocQuestNpcUnit={1:"dock clerk"}, WC3PocPortCount=11,
                   GetPlayerId=int, GetOwningPlayer=owners.__getitem__, Player=int, PLAYER_NEUTRAL_PASSIVE=15,
                   GetWidgetLife=lambda _:100., GetUnitTypeId=lambda _:1, IsUnitHidden=hidden.__contains__,
                   GetUnitX=lambda _:0., GetUnitY=lambda _:0., WC3Poc_PortDistance=lambda *_:0.,
                   WC3Poc_UsesBerth=lambda _:False, WC3Poc_PortVisitorValid=lambda _:True,
                   WC3Poc_FindPort=lambda *_:0, WC3Poc_FindPortMatching=lambda p,u,port:port if owners[u]==p else 0,
                   WC3Poc_ExactVesselPort=lambda *_:0, WC3Poc_OriginalYardAccess=lambda *_:False)
        run_functions(env,[(SRC.with_name("ports.j"), "WC3Poc_"+name)
                           for name in ("LocalPort","QuestNpcNear","QuestNpcSessionPort")])
        local, quest = env["WC3Poc_LocalPort"],env["WC3Poc_QuestNpcNear"]
        self.assertEqual(local(0),1)
        self.assertTrue(quest(0,"dock clerk","captain",1))
        session=env["WC3Poc_QuestNpcSessionPort"]
        self.assertEqual(session(0,0),1)
        env["WC3PocCivicWoodActor"][0]="other captain"
        self.assertEqual(local(0),0) # The earlier visitor is still physically near.
        self.assertEqual(session(0,0),0)
        env["WC3PocCivicWoodActor"][0]="captain"
        self.assertEqual(local(0),1)
        self.assertEqual(session(0,0),1)
        env["WC3PocCivicSelectionCount"][0]=2
        self.assertEqual(local(0),0)
        self.assertEqual(session(0,0),0)
        env["WC3PocCivicSelectionCount"][0]=1
        env["WC3PocCivicWoodActor"][0]="dock clerk"
        owners["dock clerk"] = 1
        self.assertEqual(local(0),0)
        self.assertFalse(quest(0,"dock clerk","captain",1))
        owners["dock clerk"] = 15
        hidden.add("dock clerk")
        self.assertEqual(local(0),0)
        self.assertFalse(quest(0,"dock clerk","captain",1))
        hidden.clear()
        self.assertEqual(local(0),1)
        owners["captain"] = 1
        self.assertEqual(local(0),0)
        self.assertFalse(quest(0,"dock clerk","captain",1))

    def test_company_orders_open_only_exact_live_single_selection(self):
        calls=[]
        selection={0:"archers"}
        life={"archers":True, "lancers":True}
        g=dict(WC3PocCompanyUnit=defaultdict(lambda:None,{3:"archers",4:"lancers"}),
               WC3PocCivicSelectionCount={0:1}, WC3PocCivicWoodActor=selection,
               WC3PocWorldBoundSite={0:11}, WC3PocWorldBoundActor={0:"visitor"},
               WC3PocWorldBoundVessel={0:"ship"}, WC3PocWorldBoundCompany={0:None},
               GetOwningPlayer=lambda _:0, WC3Poc_PortVisitorValid=lambda u:life.get(u,False),
               WC3Poc_UsesBerth=lambda _:False,
               WC3Poc_CompanyMenuShow=lambda *args:calls.append(args))
        run_functions(g,[(SRC,"WC3Poc_WorldCompany"+f) for f in ("Slot","Open")])
        actor=g["WC3Poc_WorldCompanyOpen"]
        self.assertFalse(actor(0,0,"lancers"))
        self.assertTrue(actor(0,0,"archers"))
        self.assertEqual(calls,[(0,0,3,0)])
        self.assertEqual(g["WC3PocWorldBoundCompany"][0],"archers")
        self.assertIsNone(g["WC3PocWorldBoundVessel"][0])
        life["archers"]=False
        self.assertFalse(actor(0,0,"archers"))
        g["WC3PocCivicSelectionCount"][0]=2
        selection[0]="lancers"
        self.assertFalse(actor(0,0,"lancers"))
        self.assertEqual(len(calls),1)

    def test_physical_location_owns_relocated_actions(self):
        state = {"owner_near": True, "role": 2, "port": 1, "rank_port": 1, "open": True}
        calls = []
        def capture(name):
            return lambda *args: calls.append((name, *args))
        ports, roles = {1: 1}, {1: 2}
        env = dict(
            WC3PocWorldContextSite={0: 1}, WC3PocWorldContextActor={0: "hero"},
            WC3PocWorldContextYardHull={0:None}, WC3PocWorldContextYardSite={0:0}, WC3PocCivicSelectionCount={0:1},
            WC3PocWorldPort=ports, WC3PocWorldRole=roles, WC3PocWorldWharf=2,
            WC3PocWorldYard=3, WC3PocWorldCouncil=4, WC3PocWorldSchool=5, WC3PocWorldMuster=6, WC3PocCargoUsed={0: 0},
            WC3PocCarrier={0: None}, WC3PocPreferredCarrier={0: None},
            WC3PocCivicSchool=defaultdict(int), WC3PocBranchStudyCount=1,
            WC3PocBranchStudyPort={1: 3},
            WC3Poc_WorldActorAllowed=lambda p, site, actor: state["owner_near"] and p == 0 and actor in ("hero","second hull") and site == 1,
            WC3Poc_LocalPort=lambda _p:state["port"], WC3Poc_OriginalSponsor=lambda _i:7,
            WC3Poc_CountryCommendationPort=lambda *_:state["rank_port"],
            WC3Poc_RecordsShow=capture("commendation"), WC3Poc_LedgerShow=capture("starter"),
            WC3Poc_AccessoryShow=capture("relic"), WC3Poc_ResearchMenuShow=capture("school"),
            WC3Poc_MarketMenuShow=capture("market"), WC3Poc_FreightMenuShow=capture("freight"),
            WC3Poc_WarehouseMenuShow=capture("storage"), WC3Poc_ChartMenuShow=capture("chart"),
            WC3PocExploreScout={0:None}, WC3PocCivicWoodActor={0:"hero"}, WC3PocWorldSite={1:"wharf"},
            WC3Poc_DockShow=capture("dock"), WC3Poc_WorldDockVessel=lambda *_:False, WC3Poc_WorldServiceYardSite=lambda *_:0,
            WC3Poc_UsesBerth=lambda _:False, WC3Poc_CouncilMenuShow=capture("council"),
            WC3Poc_PoliticalTradeOpen=lambda *_:state["open"], WC3Poc_MarketClosedMessage=lambda *_:"closed",
            WC3Poc_Say=capture("notice"),
            WC3Poc_DiplomacyShow=capture("diplomacy"), WC3PocDiplomacyOriginSite={}, WC3PocDiplomacyOriginActor={},
            WC3Poc_OriginalCameraReset=capture("camera"),
            WC3Poc_WorldOriginReady=lambda *_:False, WC3Poc_CrewMenuShow=capture("crew"),
            WC3Poc_CompanyMenuShow=capture("companies"), WC3Poc_FaithMenuShow=capture("faith"),
        )
        run_functions(env, [(SRC, "WC3Poc_WorldHasSchool"), (SRC, "WC3Poc_WorldAction")])
        act = env["WC3Poc_WorldAction"]
        self.assertTrue(act(0, 0, 14))
        self.assertTrue(act(0, 0, 15))
        self.assertEqual([call[0] for call in calls], ["relic", "starter"])
        env.update(WC3PocWorldBoundSite={0:1}, WC3PocWorldBoundActor={0:"hero"})
        env["WC3PocCargoUsed"][0] = 1
        env["WC3PocCarrier"][0] = "distant ship"
        env["WC3PocPreferredCarrier"][0] = "distant ship"
        self.assertTrue(act(0, 0, 6))
        self.assertEqual(calls.pop(), ("camera", 0))
        self.assertTrue(act(0, 0, 5))
        self.assertEqual(calls.pop()[0], "chart")
        self.assertFalse(act(0,0,7))  # No actual yard in this port.
        env["WC3Poc_WorldServiceYardSite"] = lambda p,port,u:9 if (p,port,u)==(0,1,"second hull") else 0
        env["WC3PocWorldContextYardHull"][0]="second hull"
        env["WC3PocWorldContextYardSite"][0]=9
        env["WC3PocCivicWoodActor"][0]="wharf"
        env["WC3Poc_WorldDockVessel"] = lambda *a:calls.append(("yard",*a)) or True
        self.assertTrue(act(0,0,7))
        self.assertEqual(calls.pop(),("yard",0,0,1,"second hull"))
        self.assertEqual(env["WC3PocWorldBoundActor"][0],"second hull")
        self.assertEqual(env["WC3PocCarrier"][0],"distant ship")
        env["WC3PocWorldBoundActor"][0]="hero"
        env["WC3PocCivicWoodActor"][0]="hero"
        env["WC3Poc_WorldServiceYardSite"] = lambda *_:0

        self.assertFalse(act(0, 0, 1))
        self.assertFalse(act(0, 0, 3))
        self.assertEqual(env["WC3PocPreferredCarrier"][0], "distant ship")
        env["WC3Poc_WorldOriginReady"] = lambda p,i,site,actor: (p,i,site,actor)==(0,0,1,"hero")
        self.assertTrue(act(0,0,13))
        self.assertEqual(calls.pop(),("diplomacy",0,0,62))
        self.assertEqual(env["WC3PocPreferredCarrier"][0],"distant ship")
        env["WC3PocWorldBoundActor"][0]="old traveler"
        self.assertFalse(act(0,0,13))
        env["WC3PocWorldBoundActor"][0]="hero"

        env["WC3PocCargoUsed"][0] = 0
        state["open"] = False
        self.assertFalse(act(0, 0, 2))
        self.assertEqual(calls.pop(), ("notice", 0, "closed"))
        self.assertEqual(env["WC3PocPreferredCarrier"][0], "distant ship")
        self.assertTrue(act(0, 0, 3))
        self.assertEqual(calls.pop()[0], "freight")
        state["open"] = True
        state["owner_near"] = False
        self.assertFalse(act(0, 0, 15))
        state["owner_near"] = True
        self.assertFalse(act(1, 0, 15))
        roles[1] = 4
        self.assertTrue(act(0,0,10))
        self.assertEqual(calls.pop(), ("diplomacy",0,0,63))
        self.assertEqual(env["WC3PocDiplomacyOriginSite"][0],1)
        self.assertEqual(env["WC3PocDiplomacyOriginActor"][0],"hero")
        self.assertTrue(act(0,0,13))
        self.assertEqual(calls.pop(),("school",0,0,-10)) # Actual dialog host, not inner renderer.
        state["owner_near"] = False
        self.assertFalse(act(0,0,10))
        state["owner_near"] = True
        self.assertFalse(act(0, 0, 12))
        self.assertTrue(act(0, 0, 14))
        ports[1] = state["port"] = 3
        self.assertFalse(act(0, 0, 14))
        self.assertFalse(act(0, 0, 12))  # Council no longer hosts research.
        roles[1] = 5
        state["port"] = 2  # Open prompt no longer corresponds to the visitor's port.
        self.assertFalse(act(0, 0, 12))
        state["port"] = 3
        env["WC3PocBranchStudyPort"][1] = 2  # No institution remains at the contact.
        self.assertFalse(act(0, 0, 12))
        env["WC3PocBranchStudyPort"][1] = 3
        self.assertTrue(act(0, 0, 12))
        self.assertEqual(calls[-1], ("school", 0, 0, 0))
        self.assertFalse(act(0, 0, 10))
        roles[1] = 6
        self.assertTrue(act(0, 0, 10))
        self.assertTrue(act(0, 0, 11))
        self.assertEqual(calls[-1],("companies",0,0,0,1))
        self.assertEqual([call[0] for call in calls], ["relic", "starter", "commendation", "school", "crew", "companies"])
        roles[1], ports[1] = 3, 6
        env["WC3PocSurveyCourse"] = {0:1}
        self.assertFalse(act(0,0,15))  # Wrong local port even with a quoted yard.
        state["port"] = 6
        self.assertTrue(act(0,0,15))
        self.assertEqual(calls[-1], ("dock",0,0,0,6))
        env["WC3PocSurveyCourse"][0] = 0
        self.assertFalse(act(0,0,15))

    def test_quest_contact_prefers_a_real_hero_but_never_swaps_an_active_story_traveler(self):
        heroes={"far captain","near captain"}
        allowed={"company","far captain","near captain","ship"}
        visitor_distance={"company":5.,"far captain":40.,"near captain":25.,"ship":3.}
        units=["company","near captain","far captain","ship"]
        g=dict(GetPlayerId=int, WC3PocStoryTraveler={0:None}, WC3PocCurrentBranch={0:0},
               WC3PocStoryDestination={2:1}, WC3PocCarrier={0:"ship"}, WC3PocCargoUsed={0:1},
               WC3PocWorldPort={1:1,2:1,3:1}, WC3PocWorldRole={1:1,2:2,3:7},
               WC3PocWorldSite={1:"contact",2:"contact",3:"contact"},
               GetUnitX=lambda u:visitor_distance.get(u,0.0), GetUnitY=lambda u:0.0,
               WC3PocWorldSelectedHero={0:"far captain"}, WC3PocWorldSelectedShip={0:"ship"},
               WC3PocWorldQuest=1, WC3PocWorldWharf=2, WC3PocWorldYard=3, WC3PocWorldOutfitter=7, UNIT_TYPE_HERO=1,
               IsUnitType=lambda u,_:u in heroes,
               WC3Poc_WorldActorAllowed=lambda p,s,u:u in allowed,
               CreateGroup=list, GroupEnumUnitsOfPlayer=lambda grp,p,f:grp.extend(units),
               FirstOfGroup=lambda group:group[0] if group else None,
               GroupRemoveUnit=lambda group,u:group.remove(u), DestroyGroup=lambda _:None,
               WC3Poc_UsesBerth=lambda u:u=="ship", WC3Poc_PortDistance=lambda u,p,b:visitor_distance[u],
               GetHandleId=units.index)
        run_functions(g,[(SRC,"WC3Poc_World"+f) for f in ("BestActor","SelectActor")])
        choose=g["WC3Poc_WorldSelectActor"]
        self.assertEqual(choose(0,1),"far captain")
        self.assertEqual(choose(0,3),"far captain")
        allowed.difference_update(heroes)
        self.assertIsNone(choose(0,3))
        allowed.update(heroes)
        allowed.remove("far captain")
        self.assertEqual(choose(0,1),"near captain")
        g["WC3PocCurrentBranch"][0]=2
        g["WC3PocStoryTraveler"][0]="company"
        self.assertEqual(choose(0,1),"company")
        allowed.remove("company")
        self.assertEqual(choose(0,1),"near captain")  # Visiting need not settle the booked quest.
        self.assertEqual(choose(0,2),"ship")
        # Selecting a second eligible hull cannot steal the existing cargo route.
        units.append("reserve hull")
        allowed.add("reserve hull")
        visitor_distance["reserve hull"] = 2.
        g["WC3PocWorldSelectedShip"][0] = "reserve hull"
        self.assertEqual(choose(0,2),"ship")
        # An original yard instead uses the eligible selected hull.
        g["WC3PocWorldPort"][4] = 1
        g["WC3PocWorldRole"][4] = g["WC3PocWorldYard"]
        self.assertEqual(choose(0,4),"reserve hull")
        allowed.remove("reserve hull")
        allowed.remove("ship")  # Cargo elsewhere must not prevent speaking to a local chart desk.
        self.assertEqual(choose(0,2),"near captain")

    def test_world_action_panels_dismiss_to_map_without_reopening_central_journal(self):
        import re
        panel=SRC.with_name("panel.j").read_text()
        for name in ("MarketMenuClick","StoryMenuAction","WarehouseMenuAction","DockAction",
                     "GrowthAction","CompanyMenuAction","ResearchMenuAction","CouncilMenuAction",
                     "DiplomacyAction","ChartMenuAction","CrewMenuAction","AccessoryAction","LedgerAction"):
            with self.subTest(action=name):
                script=re.search(r"(?ms)^function WC3Poc_"+name+r" takes .*?^endfunction",panel)[0]
                self.assertNotIn("WC3PocHarborPanel[i], true",script)
        for name in ("StoryMenuBoard","MarketMenuShow","DockShow","ResearchMenuShow"):
            self.assertIn('"Back to the map"',re.search(r"(?ms)^function WC3Poc_"+name+r" takes .*?^endfunction",panel)[0])
        records=re.search(r"(?ms)^function WC3Poc_RecordsAction takes .*?^endfunction",panel)[0]
        self.assertIn("WC3PocHarborPanel[i], true",records)

    def test_contextual_prompt_cannot_open_the_newly_selected_contact_using_the_old_label(self):
        captions, opens, expiry = [], [], []
        fields = ("CivicSelectionCount CivicWoodActor WorldPromptActor "
                  "WorldName WorldRole WorldPromptKind WorldSelectedHero WorldPromptBankVisitor WorldSelectedMarketVisitor WorldPromptMarketVisitor")
        g = {f"WC3Poc{k}": defaultdict(lambda: None) for k in fields.split()}
        g["WC3PocCivicSelectionCount"][0] = 1
        g["WC3PocCivicWoodActor"][0] = "wharf"
        g["WC3PocWorldName"].update({1: "Wharf", 2: "Council"})
        site = {None: 0, "wharf": 1, "council": 2, "other": 0, "captain":0, "bank":0, "market":0}
        journal, clue, bank, market = [], [0], [], []
        bank_ready = {("captain","bank"), ("second captain", "bank")}
        market_ready = {("ship","market"), ("captain","market")}
        living = {"captain"}
        g.update(
            Player=int, GetLocalPlayer=lambda: 0, GetTriggerPlayer=lambda: 0,
            GetPlayerId=int, WC3PocWorldPrompt="frame", WC3PocWorldLive=True, WC3PocBootComplete=True,
            BlzGetTriggerFrame=lambda: "frame", WC3PocWorldOutfitter=3,
            BlzFrameSetText=lambda _, label: captions.append(label),
            BlzFrameSetVisible=lambda *_: None, WC3Poc_WorldSiteAt=site.__getitem__,
            WC3Poc_WorldMaintainContext=lambda p,i: expiry.append(i), WC3Poc_BagVendorMaintain=lambda *_:None,
            WC3Poc_WorldSelectActor=lambda *_: "visitor",
            WC3PocWorldMarketInspect=True,
            WC3Poc_LegacyMarketReady=lambda p,u,m: p==0 and (u,m) in market_ready,
            WC3Poc_InspectLegacyMarket=lambda p,u,m: market.append((p,u,m)) if (u,m) in market_ready else False,
            WC3Poc_OriginalBankReady=lambda p,u,b: p==0 and (u,b) in bank_ready,
            WC3Poc_InspectOriginalBank=lambda p,u,b: bank.append((p,u,b)) if (u,b) in bank_ready else False,
            WC3Poc_WorldOpen=lambda *a: not opens.append(a),
            WC3Poc_OldClueForHero=lambda p,i,u:clue[0] if u=="captain" else 0,
            WC3Poc_CrewAlive=lambda u,p: u in living and p==0, WC3PocInvViewVisible=defaultdict(bool),
            IsUnitType=lambda u,t:u=="captain", UNIT_TYPE_HERO=1,
            IsUnitHidden=lambda _:False, IsUnitLoaded=lambda _:False, IsUnitIllusion=lambda _:False,
            WC3Poc_RecordsShow=lambda *a:journal.append(a),
            WC3Poc_WorldHelmSlot=lambda *_: 0, WC3Poc_WorldHullReadReady=lambda *_: False, WC3Poc_WorldHullReport=lambda *_: False, WC3Poc_WorldCompanySlot=lambda *_: 0,
            WC3Poc_Say=lambda *_: None, WC3Poc_OldClueShow=lambda *_: None,
            WC3Poc_WorldHelmOpen=lambda *_: False, WC3Poc_WorldCompanyOpen=lambda *_: None,
        )
        run_functions(g, [(SRC, "WC3Poc_WorldJournalReady"),(SRC, "WC3Poc_WorldUpdatePrompt"), (SRC, "WC3Poc_WorldPromptClick")])
        prompt, click = g["WC3Poc_WorldUpdatePrompt"], g["WC3Poc_WorldPromptClick"]
        prompt()
        self.assertEqual(captions, ["Wharf"])
        self.assertEqual(expiry,list(range(12)))
        g["WC3PocWorldPrompt"]=None
        expiry.clear()
        prompt()
        self.assertEqual(expiry,list(range(12)))
        self.assertEqual(captions,["Wharf"])
        self.assertIsNone(g["WC3PocWorldPromptActor"][0])
        g["WC3PocWorldPrompt"]="frame"
        g["WC3PocCivicWoodActor"][0] = "council"
        click()
        self.assertEqual(opens, [])
        prompt()
        self.assertEqual(captions, ["Wharf", "Council"])
        click()
        self.assertEqual(opens, [(0, 2, "visitor")])
        g["WC3PocCivicWoodActor"][0] = "other"
        prompt()
        self.assertIsNone(g["WC3PocWorldPromptActor"][0])
        g["WC3PocCivicWoodActor"][0] = "wharf"
        click()
        self.assertEqual(opens, [(0, 2, "visitor")])

        g["WC3PocCivicWoodActor"][0] = "bank"
        g["WC3PocWorldSelectedHero"][0] = "captain"
        prompt()
        self.assertEqual(captions[-1], "銀行結單" if '"銀行結單"' in SRC.read_text() else "Bank statement")
        self.assertEqual(bank, [])
        g["WC3PocWorldSelectedHero"][0] = "second captain"
        click()
        self.assertEqual(bank, [])  # Stale visitor cannot rebind.
        g["WC3PocWorldSelectedHero"][0] = "captain"
        click()
        self.assertEqual(bank, [(0,"captain","bank")])
        bank_ready.clear()
        click()
        self.assertEqual(len(bank),1)
        prompt()
        self.assertIsNone(g["WC3PocWorldPromptBankVisitor"][0])
        g["WC3PocCivicWoodActor"][0] = "market"
        g["WC3PocWorldSelectedMarketVisitor"][0] = "ship"
        prompt()
        self.assertEqual(captions[-1], "市集貨物報價" if '"市集貨物報價"' in SRC.read_text() else "Market quote")
        self.assertEqual(market, [])
        g["WC3PocWorldSelectedMarketVisitor"][0] = "captain"
        click()
        self.assertEqual(market, [])  # Stale visitor cannot rebind.
        g["WC3PocWorldSelectedMarketVisitor"][0] = "ship"
        click()
        self.assertEqual(market, [(0,"ship","market")])
        market_ready.clear()
        click()
        self.assertEqual(len(market),1)
        prompt()
        self.assertIsNone(g["WC3PocWorldPromptMarketVisitor"][0])
        g["WC3PocCivicWoodActor"][0] = "captain"
        prompt()
        self.assertEqual(captions[-1], "船長日誌" if '"船長日誌"' in SRC.read_text() else "Captain's journal")
        self.assertEqual(journal, [])  # Selection never opens a panel.
        clue[0] = 2  # Same actor, now a clue. Old journal button cannot hijack it.
        click()
        self.assertEqual(journal, [])
        prompt()
        self.assertEqual(captions[-1], "在此回答" if '"在此回答"' in SRC.read_text() else "Reply here")
        clue[0] = 0
        click()
        self.assertEqual(journal, [])  # Stale reply cannot open journal instead.
        prompt()
        g["WC3PocInvViewVisible"][0] = True
        click()
        self.assertEqual(journal, [])
        g["WC3PocInvViewVisible"][0] = False
        click()
        self.assertEqual(journal, [(0,0,0,1)])
        living.clear()
        click()
        self.assertEqual(len(journal),1)
        g["WC3PocCivicWoodActor"][0] = "wharf"

        # Simulate a peer with its own local caption. Both actors must be
        # snapped independently of which player this client renders.
        g["WC3PocCivicSelectionCount"][1] = 1
        g["WC3PocCivicWoodActor"][1] = "council"
        g["GetLocalPlayer"] = lambda: 1
        prompt()
        self.assertEqual(captions[-1], "Council")
        self.assertEqual([g["WC3PocWorldPromptActor"][i] for i in (0, 1)],
                         ["wharf", "council"])
        g["GetTriggerPlayer"] = lambda: 1
        g["BlzGetTriggerFrame"] = lambda: "different frame"
        click()
        self.assertEqual(opens, [(0, 2, "visitor")])
        g["BlzGetTriggerFrame"] = lambda: "frame"
        g["WC3PocCivicSelectionCount"][1] = 2
        click()
        self.assertEqual(opens, [(0, 2, "visitor")])
        g["WC3PocCivicSelectionCount"][1] = 1
        prompt()
        click()
        self.assertEqual(opens, [(0, 2, "visitor"), (1, 2, "visitor")])
        reports=[]
        g["GetTriggerPlayer"]=lambda:0
        g["GetLocalPlayer"]=lambda:0
        g["WC3PocCivicWoodActor"][0]="other"
        g["WC3Poc_WorldHullReadReady"]=lambda p,i,u: p==i==0 and u=="other"
        g["WC3Poc_WorldHullReport"]=lambda *a: bool(reports.append(a))
        prompt()
        self.assertEqual(g["WC3PocWorldPromptActor"][0],"other")
        g["WC3PocCivicWoodActor"][0]="wharf"
        click()
        self.assertEqual(reports,[])
        g["WC3PocCivicWoodActor"][0]="other"
        prompt()
        click()
        self.assertEqual(reports,[(0,0,"other")])
        self.assertEqual(opens,[(0,2,"visitor"),(1,2,"visitor")])
