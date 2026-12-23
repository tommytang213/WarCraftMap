from collections import defaultdict
from pathlib import Path
import unittest
import test_story_integration as stories
from jass_subset import run_functions

ROOT=Path(__file__).resolve().parents[1];SRC=ROOT/"src"

class NativeQuestTests(unittest.TestCase):
    def setUp(self):
        self.f=stories.StoryIntegrationTests();self.f.setUp();self.g=self.f.s
        self.n=self.f.n;self.route=[];self.present=True
        g=self.g
        self.f.owners.update({f"npc{p}":15 for p in range(1,12)})
        self.f.positions.update({f"npc{p}":p for p in range(1,12)})
        self.site={p:f"npc{p}" for p in range(1,12)}
        g.update(WC3PocWorldLive=True,WC3PocQuestNpcReady=True,WC3PocPortCount=11,WC3PocStoryCount=263,
            WC3PocBackground=defaultdict(int),WC3PocPortRespect=defaultdict(int),WC3PocCouncilRounds=100,
            WC3PocQuestNpcUnit=self.site,WC3PocQuestNpcPort=defaultdict(int),
            WC3PocWorldPort={p:p for p in range(1,12)},WC3PocWorldSite=self.site,
            WC3PocWorldRole={p:1 for p in range(1,12)},WC3PocWorldQuest=1,WC3PocWorldYard=3,WC3PocWorldCouncil=4,WC3PocWorldOutfitter=7,
            WC3PocOriginalYard=defaultdict(lambda:None),WC3Poc_OriginalYardAccess=lambda *_:False,
            WC3PocWorldBoundSite={0:3,1:3},WC3PocWorldBoundActor={0:"p0b",1:"p1a"},
            WC3PocCivicSelectionCount={0:1,1:1},WC3PocCivicWoodActor={0:"npc3",1:"npc3"},WC3PocUiPage=defaultdict(lambda:None),
            PLAYER_NEUTRAL_PASSIVE=15,IsUnitHidden=lambda _:False,WC3Poc_UsesBerth=lambda u:u=="p0b",
            WC3Poc_PortVisitorValid=lambda u:u in ("p0a","p0b","p1a"),IsUnitType=lambda *_:False,UNIT_TYPE_HERO="hero",
            WC3Poc_WorldSiteAt=lambda u:next((p for p,name in self.site.items() if name==u),0),
            GetUnitX=lambda u:self.f.positions[u]*1800+(600 if u=="p0b" else 0),GetUnitY=lambda _:0,
            WC3Poc_PortDistance=lambda u,port,naval:0 if self.f.positions.get(u)==port else 10**6,
            WC3Poc_StoryDestinationReady=lambda _:self.present,
            WC3Poc_StoryLocalFollowup=lambda *_:False,WC3Poc_RoutePing=lambda p,port,label,traveler:self.route.append((p,port,traveler)),
            WC3PocCrewUnit=defaultdict(lambda:None),WC3PocNativeQuestActor=defaultdict(lambda:None),
            WC3PocNativeQuestTraveler=defaultdict(lambda:None))
        for f in ("Site","Story","Branch","Action","Gold","Wood"):g["WC3PocNativeQuest"+f]=defaultdict(int)
        g["WC3PocCurrentStory"].update({0:self.n,1:self.n})
        run_functions(g,[(SRC/"ports.j","WC3Poc_QuestNpc"+n) for n in ("Near","SessionPort")]+
                     [(SRC/"politics.j","WC3Poc_ChooseOrigin"),(SRC/"world_services.j","WC3Poc_WorldActorAllowed"),
                      (SRC/"ports.j","WC3Poc_StoryCompletionCue"),(SRC/"routes.j","WC3Poc_RouteStory")]+
                     [(SRC/"world_native_contacts.j","WC3Poc_NativeQuest"+n) for n in ("Number","Ready","Clear","Maintain","Action")])
        self.click=lambda action,p=0,site=3,actor="p0b":g["WC3Poc_NativeQuestAction"](p,p,site,actor,action)

    def test_late_background_is_native_once_only_and_exact_hero(self):
        g=self.g
        self.assertFalse(self.click(6))  # vessel is not the player's captain
        self.assertEqual(g["WC3PocBackground"][0],0)
        self.move(3,"p0a")
        g["IsUnitType"]=lambda u,t:u=="p0a" and t=="hero"
        self.assertTrue(self.click(7,actor="p0a"))
        self.assertEqual(g["WC3PocBackground"][0],2)
        self.assertEqual(self.f.costs,[(0,-18,-15)])
        self.assertEqual(g["WC3PocPortRespect"][6],2)
        self.assertFalse(self.click(8,actor="p0a"))
        self.assertEqual(self.f.costs,[(0,-18,-15)])
        self.assertEqual(g["WC3PocBackground"][0],2)

    def choose(self,side=1):
        a=4+side
        self.assertTrue(self.click(a));self.assertTrue(self.click(a))
        return self.n*2+side

    def move(self,port,actor="p0b",p=0):
        self.f.positions[actor]=port;self.g["WC3PocWorldBoundSite"][p]=port
        self.g["WC3PocWorldBoundActor"][p]=actor
        self.g["WC3PocCivicWoodActor"][p]=self.site[port]

    def test_native_branch_quote_and_real_exact_boat_commit_route(self):
        g=self.g;b=self.n*2+1
        self.assertTrue(self.click(5));self.assertEqual(self.f.costs,[])
        g["WC3PocStoryCostGold"][b]+=1
        self.assertTrue(self.click(5));self.assertEqual(self.f.costs,[])
        self.assertTrue(self.click(5))
        self.assertEqual(g["WC3PocStoryTraveler"][0],"p0b")
        self.assertEqual(self.f.costs,[(0,g["WC3PocStoryCostGold"][b],g["WC3PocStoryCostLumber"][b])])
        self.assertEqual(self.route,[(0,g["WC3PocStoryDestination"][b],"p0b")])
        self.assertFalse(self.click(4))

    def test_direct_finish_at_exact_destination_with_original_boat_only_and_no_duplicate(self):
        g=self.g;b=self.choose();port=g["WC3PocStoryDestination"][b]
        self.move(port,"p0a")
        self.assertFalse(self.click(1,site=port,actor="p0a"));self.assertEqual(len(self.f.costs),1)
        self.move(port)
        self.assertTrue(self.click(1,site=port));self.assertFalse(self.click(1,site=port))
        self.assertEqual(g["WC3PocStoryResult"][g["WC3Poc_StoryResultIndex"](0,self.n)],b)
        self.assertEqual(self.f.costs[-1],(0,-g["WC3PocStoryRewardGold"][b],-g["WC3PocStoryRewardLumber"][b]))
        self.assertEqual(len(self.f.costs),2)

    def test_direct_route_is_read_only_and_names_exact_traveler(self):
        b=self.choose();self.route.clear()
        self.assertTrue(self.click(3))
        self.assertEqual(self.route,[(0,self.g["WC3PocStoryDestination"][b],"p0b")])
        self.assertEqual(len(self.f.costs),1)

    def test_abandon_two_click_same_story_and_local_contact(self):
        g=self.g;b=self.choose();prior=g["WC3PocPortRespect"][3]
        self.assertTrue(self.click(2));self.assertEqual(g["WC3PocCurrentBranch"][0],b)
        self.assertTrue(self.click(2))
        self.assertEqual(g["WC3PocStoryResult"][g["WC3Poc_StoryResultIndex"](0,self.n)],-1)
        self.assertEqual(g["WC3PocPortRespect"][3],prior-1)
        self.assertEqual(len(self.f.costs),1)
        self.assertFalse(self.click(2))

    def test_changed_traveler_or_quote_choice_does_not_charge(self):
        self.assertTrue(self.click(4))
        self.move(3,"p0a")
        self.assertTrue(self.click(5,actor="p0a"))
        self.assertEqual(self.f.costs,[])
        self.assertTrue(self.click(5,actor="p0a"))
        self.assertEqual(self.g["WC3PocStoryTraveler"][0],"p0a")

    def test_pending_quote_site_or_destination_changes_cancel(self):
        self.assertTrue(self.click(5));self.present=False
        self.assertFalse(self.click(5));self.present=True;self.assertTrue(self.click(5))
        self.move(4);self.g["WC3Poc_NativeQuestMaintain"](0,0)
        self.move(3);self.assertTrue(self.click(5));self.assertEqual(self.f.costs,[])
        self.assertTrue(self.click(5));self.assertEqual(len(self.f.costs),1)

    def test_player_quotes_independent(self):
        self.assertTrue(self.click(5));self.assertTrue(self.click(4,p=1,actor="p1a"))
        self.assertTrue(self.click(5));self.assertEqual(self.g["WC3PocStoryTraveler"][0],"p0b")
        self.assertTrue(self.click(4,p=1,actor="p1a"));self.assertEqual(self.g["WC3PocStoryTraveler"][1],"p1a")

    def test_wrong_npc_valid_actor_does_not_change_session(self):
        self.assertFalse(self.click(5,site=4))
        self.assertEqual(self.g["WC3PocQuestNpcPort"][0],0)
        self.assertEqual(self.f.costs,[])
