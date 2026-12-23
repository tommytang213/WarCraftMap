from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1] / "src"


class RecordsMenuTests(unittest.TestCase):
    def test_click_later_pages_and_show_only_owned_story_and_chart_records(self):
        calls, buttons, displays = [], [], []
        def add(*args):
            buttons.append(args)
            return len(buttons)
        g = dict(WC3PocRecordsMenu={0:"mine",1:"other"},
                 WC3PocRecordsButton=defaultdict(lambda:None),
                 WC3PocRecordsEntry=defaultdict(int), WC3PocRecordsPage={}, WC3PocRecordsView={},
                 WC3PocRecordsChroniclePage=defaultdict(int), WC3PocRecordsStoryPage=defaultdict(int),
                 WC3PocRewardSponsor={}, WC3PocRewardChoice={}, WC3PocRewardVisit={},
                 WC3PocRewardKey=defaultdict(int), WC3PocRewardHull={},
                 WC3PocRewardOriginSite={}, WC3PocRewardOriginActor={},
                 WC3PocWorldLive=False, WC3PocWorldBoundSite={0:0}, WC3PocWorldBoundActor={0:None},
                 WC3PocWorldSelectedShip={0:None}, WC3Poc_PortVisitorValid=lambda _:True,
                 WC3Poc_UsesBerth=lambda _:True, WC3Poc_FindPortMatching=lambda *_:0,
                 GetOwningPlayer=lambda u:0, GetUnitName=str,
                 WC3PocHarborPanel={0:"logbook",1:"other logbook"},
                 WC3PocHistoryCount=11, WC3PocHistoryOutcome=defaultdict(int,{n:1 for n in range(1,11)}),
                 WC3PocStoryCount=12, WC3PocPortCount=11,
                 WC3PocStoryTitle={n:f"Story {n}" for n in range(1,13)},
                 WC3PocPortName={n:f"Port {n}" for n in range(1,12)},
                 WC3PocStoryResult=defaultdict(int,{n:n*2 for n in range(1,8)} | {256+9:18}),
                 WC3PocExploreCharted=defaultdict(bool,{1:True,6:True,32+8:True}),
                 WC3PocStoryOutcome={14:"Kept the charter"}, WC3PocStoryImpactType=defaultdict(int),
                 WC3Poc_Say=lambda *a:calls.append(("text",*a)),
                 WC3Poc_LocalPort=lambda _:1, DialogSetMessage=lambda *_:None,
                 DialogAddButton=add, DialogClear=lambda *_:None, DialogDisplay=lambda *a: displays.append(a),
                 I2S=str, IMaxBJ=max)
        for name in ("HistoryPage","RouteStartingHarbor","NextAction","StoryMenuBoard",
                     "FreightMenuShow","ChartMenuShow","RoutePing","OriginalCameraReset","OldClueShow","LedgerShow","GazetteRead",
                     "DoctrineRead","LegacyTraditionView","CountryRankRead","DeedRead","RouteInland"):
            g["WC3Poc_"+name] = lambda *args,name=name:calls.append((name,*args))
        sponsor = [10]
        visits = {10: 10, 11: 8, 7: 1}
        rewarded = defaultdict(bool)
        def claim(p, choice):
            calls.append(("claim", p, choice))
            rewarded[p] = True
            return True
        g.update(WC3Poc_OriginalSponsor=lambda _:sponsor[0],
                 WC3Poc_CountryCommendationPort=lambda i, f:visits.get(f,0),
                 WC3PocCountryCommendation=rewarded,
                 WC3PocShipSelected={0:1}, WC3PocShip={1:"Escort A"},
                 WC3Poc_CountryCommendation=claim)
        run_functions(g,[(ROOT/"ports.j","WC3Poc_StoryReceiptText"),(ROOT/"ports.j","WC3Poc_PortRecordedStory")]
                      +[(ROOT/"panel.j","WC3Poc_Records"+name) for name in ("Add","Show","Action","Click")] + [(ROOT/"panel.j","WC3Poc_"+name) for name in ("RewardLabel","RewardVisitReady","RewardMapHullKey")])
        show, click = g["WC3Poc_RecordsShow"], g["WC3Poc_RecordsClick"]
        b = g["WC3PocRecordsButton"]
        show(0,0,0,1)
        click(0,0,b[5])
        self.assertEqual(g["WC3PocRecordsView"][0],1)
        show(0,0,0,1)
        click(0,0,b[6])
        self.assertEqual(g["WC3PocRecordsView"][0],2)
        show(0,0,1,1)
        click(0,0,b[8])
        click(0,0,b[8])
        self.assertEqual(g["WC3PocRecordsChroniclePage"][0],3)
        click(0,0,b[9])
        self.assertEqual(calls[-1],("HistoryPage",0,3))
        show(0,0,2,1)
        click(0,0,b[8])
        self.assertEqual(g["WC3PocRecordsStoryPage"][0],2)
        closed = b[1]
        self.assertIsNone(b[2])
        click(1,1,closed)
        self.assertEqual(len(calls),1)
        click(0,0,closed)
        click(0,0,closed)
        self.assertEqual(calls[1:],[("text",0,"Story 7: Kept the charter")])
        show(0,0,0,1)
        click(0,0,b[2])
        self.assertEqual(calls[-1],("RouteStartingHarbor",0,True))
        show(0,0,0,1)
        click(0,0,b[3])
        pin = b[2]
        g["WC3PocExploreCharted"][6] = False
        click(0,0,pin)
        self.assertEqual(len(calls),3)
        show(0,0,3,1)
        click(0,0,b[1])
        self.assertIn(calls[-1],(("RoutePing",0,1,"Charted harbor",None),("RoutePing",0,1,"海圖港口",None)))

        # The actual click path exposes the original records and both live objectives;
        # a foreign or consumed click cannot invoke any player's action.
        for action, expected in (
            (1, ("GazetteRead", 0)), (2, ("DoctrineRead", 0)),
            (3, ("LegacyTraditionView", 0)), (4, ("CountryRankRead", 0)),
            (5, ("DeedRead", 0)), (6, ("RouteInland", 0, False)),
            (7, ("RouteInland", 0, True)),
        ):
            show(0,0,0,1)
            click(0,0,b[13])
            pressed = b[action]
            count = len(calls)
            click(1,1,pressed)
            self.assertEqual(len(calls),count)
            click(0,0,pressed)
            self.assertEqual(calls[-1],expected)
            click(0,0,pressed)
            self.assertEqual(len(calls),count+1)

        # Choose the Ryukyu bracing, then change the actual object behind the
        # same roster slot. The confirmation may not refit a replacement hull.
        show(0,0,0,1)
        click(0,0,b[13])
        self.assertIsNone(b[8])  # No commendation claim from the journal.
        show(0,0,5,1)  # Enter from a verified in-world council/yard.
        self.assertIn(buttons[-1][1], ("Back to the map", "返回地圖", "回到地圖"))
        click(0,0,b[0])
        self.assertEqual(displays[-1],(0,"mine",False))
        show(0,0,5,1)
        click(0,0,b[3])
        old = b[1]
        click(1,1,old)
        self.assertFalse(rewarded[0])
        g["WC3PocShip"][1] = "Escort B"
        click(0,0,old)
        self.assertFalse(rewarded[0])
        self.assertTrue("offer changed" in calls[-1][-1] or "嘉獎條件已變更" in calls[-1][-1])

        click(0,0,b[3])
        click(0,0,b[2])  # Cancel releases the pending hull without a claim.
        self.assertIsNone(g["WC3PocRewardHull"][0])
        self.assertFalse(rewarded[0])
        click(0,0,b[3])
        yes = b[1]
        click(0,0,yes)
        click(0,0,yes)
        self.assertEqual([a for a in calls if a[0]=="claim"],[("claim",0,2)])
        self.assertIsNone(b[3])  # The board no longer offers a second reward.

        for faction, alternate_ui, expected in ((7,2,1),(11,4,3)):
            sponsor[0] = faction
            rewarded[0] = False
            show(0,0,5,1)
            click(0,0,b[alternate_ui])
            click(0,0,b[1])
            self.assertEqual(calls[-1],("claim",0,expected))

        # Actual local council and yard: use the last map-selected ship,
        # not the unrelated older registry choice. No scratch or key leak.
        sponsor[0] = 10
        rewarded[0] = False
        place = [10]
        g.update(WC3PocWorldLive=True, WC3PocWorldBoundSite={0:3},
                 WC3PocWorldBoundActor={0:"visitor"}, WC3PocWorldRole={3:4,4:3},
                 WC3PocWorldPort={3:10,4:8}, WC3PocWorldCouncil=4, WC3PocWorldYard=3,
                 WC3PocWorldSelectedShip={0:"Escort B"},
                 WC3PocShipSelected={0:5}, WC3PocShip=defaultdict(lambda:None,{1:"Escort B",2:"Escort C",5:"Old hull"}),
                 WC3PocPortVisitor={0:"prior"})
        def local(_):
            g["WC3PocPortVisitor"][0]="local checked"
            return place[0]
        def match(_p,hull,port):
            g["WC3PocPortVisitor"][0]=hull
            return port
        def exact_claim(p,choice):
            calls.append(("map claim",choice,g["WC3PocShipSelected"][0]))
            rewarded[p]=True
            return True
        g.update(WC3Poc_LocalPort=local,WC3Poc_FindPortMatching=match,WC3Poc_CountryCommendation=exact_claim)
        show(0,0,5,1)
        click(0,0,b[3])
        self.assertEqual(g["WC3PocRewardHull"][0],"Escort B")
        self.assertEqual(g["WC3PocShipSelected"][0],5)
        g["WC3PocWorldSelectedShip"][0] = "Escort C"
        click(0,0,b[1])
        self.assertFalse(rewarded[0])
        click(0,0,b[3])
        self.assertEqual(g["WC3PocRewardHull"][0],"Escort C")
        g["WC3PocWorldBoundActor"][0] = "replacement visitor"
        click(0,0,b[1])
        self.assertFalse(rewarded[0])
        show(0,0,5,1)
        click(0,0,b[3])
        click(0,0,b[1])
        self.assertEqual(calls[-1],("map claim",2,2))
        self.assertEqual(g["WC3PocShipSelected"][0],5)
        self.assertEqual(g["WC3PocPortVisitor"][0],"prior")
        sponsor[0]=11
        rewarded[0]=False
        place[0]=8
        g["WC3PocWorldPort"][3]=8
        show(0,0,5,1)
        self.assertIsNotNone(b[1])  # Council bond guarantee only.
        self.assertIsNone(b[4])
        g["WC3PocWorldBoundSite"][0]=4
        g["WC3PocWorldBoundActor"][0]="Escort C"
        show(0,0,5,1)
        self.assertIsNone(b[1])
        self.assertIsNotNone(b[4])  # Manila yard fitting only.
        click(0,0,b[4])
        self.assertEqual(g["WC3PocRewardHull"][0],"Escort C")
        place[0]=0
        click(0,0,b[1])
        self.assertFalse(rewarded[0])
        self.assertEqual(g["WC3PocShipSelected"][0],5)
