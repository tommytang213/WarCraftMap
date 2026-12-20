from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1] / "src"


class RecordsMenuTests(unittest.TestCase):
    def test_click_later_pages_and_show_only_owned_story_and_chart_records(self):
        calls, buttons = [], []
        def add(*args):
            buttons.append(args)
            return len(buttons)
        g = dict(WC3PocRecordsMenu={0:"mine",1:"other"},
                 WC3PocRecordsButton=defaultdict(lambda:None),
                 WC3PocRecordsEntry=defaultdict(int), WC3PocRecordsPage={}, WC3PocRecordsView={},
                 WC3PocRecordsChroniclePage={}, WC3PocRecordsStoryPage={},
                 WC3PocHarborPanel={0:"logbook",1:"other logbook"},
                 WC3PocHistoryCount=11, WC3PocHistoryOutcome=defaultdict(int,{n:1 for n in range(1,11)}),
                 WC3PocStoryCount=12, WC3PocPortCount=11,
                 WC3PocStoryTitle={n:f"Story {n}" for n in range(1,13)},
                 WC3PocPortName={n:f"Port {n}" for n in range(1,12)},
                 WC3PocStoryResult=defaultdict(int,{n:n*2 for n in range(1,8)} | {256+9:18}),
                 WC3PocExploreCharted=defaultdict(bool,{1:True,6:True,32+8:True}),
                 WC3PocStoryOutcome={14:"Kept the charter"},
                 WC3Poc_Say=lambda *a:calls.append(("text",*a)),
                 WC3Poc_LocalPort=lambda _:1, DialogSetMessage=lambda *_:None,
                 DialogAddButton=add, DialogClear=lambda *_:None, DialogDisplay=lambda *_:None,
                 I2S=str)
        for name in ("HistoryPage","RouteStartingHarbor","NextAction","StoryMenuBoard",
                     "FreightMenuShow","ChartMenuShow","RoutePing","OriginalCameraReset","OldClueShow","LedgerShow","GazetteRead",
                     "DoctrineRead","LegacyTraditionView","CountryRankRead","DeedRead","RouteInland"):
            g["WC3Poc_"+name] = lambda *args,name=name:calls.append((name,*args))
        run_functions(g,[(ROOT/"ports.j","WC3Poc_PortRecordedStory")]
                      +[(ROOT/"panel.j","WC3Poc_Records"+name) for name in ("Add","Show","Action","Click")])
        show, click = g["WC3Poc_RecordsShow"], g["WC3Poc_RecordsClick"]
        b = g["WC3PocRecordsButton"]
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
        self.assertEqual(calls[-1],("RoutePing",0,1,"Charted harbor",None))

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
