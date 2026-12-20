from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/panel.j"


class PanelTests(unittest.TestCase):
    def test_opens_exact_player_panel_and_dispatches_owned_choices_only(self):
        clicks, shows, pages = [], [], []
        active = {"player": 0, "dialog": "p0", "button": "fleet"}
        s = dict(WC3PocHarborPanel=defaultdict(lambda: None, {0: "p0", 1: "p1"}),
                 WC3PocMarketMenu={0:"m0",1:"m1"}, WC3PocStoryMenu={0:"s0",1:"s1"},
                 WC3Poc_StoryMenuClick=lambda *args:pages.append(("story click",*args)),
                 WC3Poc_StoryMenuBoard=lambda p,i,page:pages.append(("stories",p,i)),
                 WC3Poc_MarketMenuClick=lambda *args:pages.append(("market click",*args)),
                 WC3Poc_MarketMenuShow=lambda *args:pages.append(("market open",*args)),
                 WC3PocLogbookDetails=defaultdict(lambda:None,{0:"d0",1:"d1"}),
                 WC3PocHarborPanelOption=defaultdict(lambda: None, {1: "fleet", 4: "next", 5: "close", 6: "stories", 7: "freight", 8: "details", 9: "finance", 10: "history", 11: "journal", 12: "back", 14: "inventory", 15: "chart", 26: "their ports"}),
                 GetPlayerId=lambda p: p, GetTriggerPlayer=lambda: active["player"],
                 GetClickedDialog=lambda: active["dialog"], GetClickedButton=lambda: active["button"],
                 DialogDisplay=lambda *args: shows.append(args),
                 WC3Poc_Logbook=lambda *args: pages.append(args),
                 WC3Poc_FinanceStatement=lambda *args:pages.append(("finance",*args)),
                 WC3Poc_HistoryPage=lambda *args:pages.append(("history",*args)),
                 WC3Poc_PortJournal=lambda *args:pages.append(("journal",*args)),
                 WC3Poc_PortBoard=lambda *args: pages.append(("stories", *args)),
                 WC3Poc_DispatchBoard=lambda *args: pages.append(("freight", *args)),
                 WC3Poc_PanelInventory=lambda *args:pages.append(("inventory",*args)), WC3Poc_PanelChartHere=lambda *args:pages.append(("chart",*args)),
                 WC3Poc_LocalPort=lambda p: 3, WC3Poc_NextAction=lambda *args: pages.append(("next", *args)))
        run_functions(s, [(SRC, "WC3Poc_Panel" + name) for name in ("Mode", "Open", "Click")])
        s["WC3Poc_PanelOpen"]()
        self.assertEqual(shows, [(0, "p0", True)])
        s["WC3Poc_PanelClick"]()
        self.assertEqual(pages, [(0, 1)])
        self.assertEqual(shows[-1], (0, "p0", False))
        for case in ({"player": 0, "dialog": "p1", "button": "their ports"},
                     {"player": 0, "dialog": "p0", "button": "their ports"},
                     {"player": 0, "dialog": "p0", "button": "close"},
                     {"player": 0, "dialog": "p0", "button": None}):
            active.update(case)
            s["WC3Poc_PanelClick"]()
        self.assertEqual(pages, [(0, 1)])
        self.assertEqual(shows.count((0, "p0", False)), 2)
        active.update(dialog="p0", player=0, button="next")
        s["WC3Poc_PanelClick"]()
        self.assertEqual(pages[-1], ("next", 0, 3))

        for tab in ("stories", "freight"):
            active.update(button=tab)
            s["WC3Poc_PanelClick"]()
            self.assertEqual(pages[-1], (tab, 0, 0))

        active.update(dialog="p0", button="details")
        s["WC3Poc_PanelClick"]()
        self.assertEqual(shows[-2:],[(0,"p0",False),(0,"d0",True)])
        for dialog, button in (("p0","finance"),("d1","finance"),("d0","fleet")):
            last = len(shows),len(pages)
            active.update(dialog=dialog,button=button)
            s["WC3Poc_PanelClick"]()
            self.assertEqual((len(shows),len(pages)),last)
        for button, expected in (("finance",("finance",0)),("history",("history",0,1)),("journal",("journal",0,0,1))):
            active.update(dialog="d0",button=button)
            s["WC3Poc_PanelClick"]()
            self.assertEqual(pages[-1],expected)
            self.assertEqual(shows[-1],(0,"d0",False))
        active.update(dialog="d0",button="back")
        s["WC3Poc_PanelClick"]()
        self.assertEqual(shows[-2:],[(0,"d0",False),(0,"p0",True)])

        for tab in ("inventory","chart"):
            active.update(dialog="p0",button=tab)
            s["WC3Poc_PanelClick"]()
            self.assertEqual(pages[-1],(tab,0,0))
        last=len(pages)
        active.update(dialog="p0",button="journal")
        s["WC3Poc_PanelClick"]()
        self.assertEqual(len(pages),last)

    def test_freight_preview_never_mutates_carrier_or_stock(self):
        s = dict(GetPlayerId=int, GetUnitTypeId=lambda u: 1,
                 GetWidgetLife=lambda u: 80 if u == "valid" else 0,
                 GetOwningPlayer=lambda u: 0,
                 WC3Poc_FindPort=lambda p, u: {"valid": 3, None: 1}[u],
                 WC3PocCargoUsed={0: 4}, WC3PocCarrier={0: "lost"},
                 WC3PocPreferredCarrier={0: "valid"})
        run_functions(s, [(SRC.with_name("market.j"), "WC3Poc_MarketPeekPort")])
        view = s["WC3Poc_MarketPeekPort"]
        self.assertEqual(view(0), 3)
        s["WC3PocPreferredCarrier"][0] = "lost"
        self.assertEqual(view(0), 1)
        self.assertEqual((s["WC3PocCargoUsed"][0], s["WC3PocCarrier"][0], s["WC3PocPreferredCarrier"][0]), (4, "lost", "lost"))
        s["WC3PocCarrier"][0] = "valid"
        self.assertEqual(view(0), 3)

    def test_market_selection_rechecks_carrier_access_and_price(self):
        visitor, port, cost, traffic = ["ship"], [2], [5], [True]
        actual=[]
        g=dict(WC3PocMarketMenuPort={0:2}, WC3PocMarketMenuVisitor={0:"ship"},
               WC3PocCargoUsed={0:1}, WC3PocCarrier={0:"ship"}, WC3PocPortVisitor={0:"ship"},
               WC3PocMarketMenuPrice={0:5,6:3}, ModuloInteger=lambda x,y:x%y, GetPlayerId=int,
               WC3Poc_MarketPeekPort=lambda _:port[0], WC3Poc_PoliticalTradeOpen=lambda *_:traffic[0],
               WC3Poc_BuyPrice=lambda *_:cost[0], WC3Poc_Bid=lambda *_:3, WC3Poc_Say=lambda *_:None,
               WC3Poc_Trade=lambda *args:actual.append(args))
        run_functions(g, [(SRC,"WC3Poc_MarketMenuCommit")])
        commit=g["WC3Poc_MarketMenuCommit"]
        self.assertFalse(commit(1,0,0))
        port[0]=1
        self.assertFalse(commit(0,0,0))
        port[0]=2
        g["WC3PocPortVisitor"][0]="different"
        self.assertFalse(commit(0,0,0))
        g["WC3PocPortVisitor"][0]=visitor[0]
        traffic[0]=False
        self.assertFalse(commit(0,0,0))
        traffic[0]=True
        cost[0]=6
        self.assertFalse(commit(0,0,0))
        self.assertEqual(actual,[])
        cost[0]=5
        self.assertTrue(commit(0,0,0))
        self.assertTrue(commit(0,0,6))
        self.assertEqual(actual,[(0,2,1,True),(0,2,1,False)])

    def test_story_click_keeps_scope_and_requires_explicit_abandon_confirmation(self):
        shown, branch, current, active = {0:20}, {0:41}, {0:20}, {0:41}
        calls=[]
        g=dict(WC3PocStoryMenuShown=shown,WC3PocStoryMenuBranch=branch,
               WC3PocCurrentStory=current,WC3PocCurrentBranch=active,
               WC3PocStoryMenuId={0:0},WC3PocStoryMenuAt={0:2},WC3PocStoryMenuPage={0:1},
               WC3PocHarborPanel={0:"main"}, DialogDisplay=lambda *a:calls.append(("show",*a)),
               WC3Poc_StoryMenuDetail=lambda *a:calls.append(("detail",*a)),
               WC3Poc_StoryMenuBoard=lambda *a:calls.append(("board",*a)),
               WC3Poc_LocalPort=lambda _:2, WC3Poc_StoryIsOffered=lambda *_:True,
               WC3Poc_StoryPreview=lambda *_:True, WC3Poc_RouteStory=lambda *a:calls.append(("pin",*a)),
               WC3Poc_StoryPick=lambda *a:calls.append(("pick",*a)),
               WC3PocCivicSelectionCount={0:1}, WC3PocCivicWoodActor={0:"selected"},
               WC3PocStoryPreferredTraveler={0:"old"},
               WC3Poc_StoryTravelerChoose=lambda *a:calls.append(("traveler",*a)),
               WC3Poc_StoryClose=lambda *a:calls.append(("settle",*a)))
        run_functions(g, [(SRC,"WC3Poc_StoryMenuAction")])
        action=g["WC3Poc_StoryMenuAction"]
        action(0,0,13)
        self.assertEqual(calls.pop(),("pin",0,0))
        active[0]=40
        action(0,0,14)
        self.assertEqual(calls.pop(),("board",0,0,1))
        active[0]=41
        action(0,0,15)
        self.assertEqual(calls.pop(),("detail",0,0,True))
        action(0,0,16)
        self.assertEqual(calls,[("settle",0,0,False),("detail",0,0,False)])
        calls.clear()
        shown[0]=current[0]=20
        branch[0]=active[0]=0
        action(0,0,11)
        action(0,0,6)
        self.assertEqual(calls,[("traveler",0,0,"selected"),("detail",0,0,False),
                                ("pick",0,0,1),("detail",0,0,False)])
