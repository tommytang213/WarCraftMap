from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/panel.j"


class PanelTests(unittest.TestCase):
    def test_opens_exact_player_panel_and_dispatches_owned_choices_only(self):
        clicks, shows, pages = [], [], []
        active = {"player": 0, "dialog": "r-group0", "button": "fleet"}
        s = dict(WC3PocHarborPanel=defaultdict(lambda: None, {0: "p0", 1: "p1"}),
                 WC3PocMarketMenu={0:"m0",1:"m1"}, WC3PocStoryMenu={0:"s0",1:"s1"},
                 WC3PocFreightMenu={0:"f0",1:"f1"},
                 WC3PocWarehouseMenu={0:"w0",1:"w1"},
                 WC3PocDockMenu={0:"h0",1:"h1"},
                 WC3PocCompanyMenu={0:"c0",1:"c1"},
                 WC3PocResearchMenu={0:"r0",1:"r1"},
                 WC3PocCouncilMenu={0:"g0",1:"g1"},
                 WC3PocDiplomacyMenu={0:"v0",1:"v1"},
                 WC3PocLedgerMenu={0:"q0",1:"q1"}, WC3Poc_LedgerClick=lambda *args:pages.append(("ledger click",*args)), WC3PocOldClueMenu={0:"k0",1:"k1"}, WC3Poc_OldClueClick=lambda *args:pages.append(("old clue",*args)), WC3PocRecordsMenu={0:"x0",1:"x1"}, WC3Poc_RecordsClick=lambda *args:pages.append(("records click",*args)), WC3Poc_RecordsShow=lambda *args:pages.append(("records",*args)), WC3PocRecordsChroniclePage={0:0}, WC3PocRecordsStoryPage={0:0}, IMaxBJ=max, WC3PocGrowthMenu={0:"y0",1:"y1"}, WC3Poc_GrowthClick=lambda *args:pages.append(("growth click",*args)), WC3PocPrizeMenu={0:"z0",1:"z1"}, WC3Poc_PrizeMenuClick=lambda *args:pages.append(("prize click",*args)), WC3PocAccessoryMenu={0:"a0",1:"a1"}, WC3PocCrewMenu={0:"u0",1:"u1"}, WC3PocChartMenu={0:"e0",1:"e1"}, WC3Poc_ChartMenuClick=lambda *args:pages.append(("chart click",*args)),
                 WC3Poc_CrewMenuClick=lambda *args:pages.append(("crew click",*args)), WC3Poc_CrewMenuShow=lambda *args:pages.append(("crew open",*args)),
                 WC3Poc_DiplomacyClick=lambda *args:pages.append(("diplomacy click",*args)),
                 WC3Poc_DiplomacyShow=lambda *args:pages.append(("diplomacy",*args)),
                 WC3Poc_CouncilMenuClick=lambda *args:pages.append(("council click",*args)),
                 WC3Poc_CouncilMenuShow=lambda *args:pages.append(("council",*args)),
                 WC3Poc_ResearchMenuClick=lambda *args:pages.append(("research click",*args)),
                 WC3Poc_ResearchMenuShow=lambda *args:pages.append(("research",*args)),
                 WC3Poc_CompanyMenuClick=lambda *args:pages.append(("company click",*args)),
                 WC3Poc_CompanyMenuShow=lambda *args:pages.append(("company",*args)),
                 WC3Poc_DockClick=lambda *args:pages.append(("dock click",*args)),
                 WC3Poc_DockShow=lambda *args:pages.append(("dock",*args)),
                 WC3Poc_WarehouseMenuClick=lambda *args:pages.append(("warehouse click",*args)),
                 WC3Poc_WarehouseMenuShow=lambda *args:pages.append(("warehouse",*args)),
                 WC3Poc_FreightMenuClick=lambda *args:pages.append(("freight click",*args)),
                 WC3Poc_FreightMenuShow=lambda *args:pages.append(("freight",*args)),
                 WC3Poc_StoryMenuClick=lambda *args:pages.append(("story click",*args)),
                 WC3Poc_StoryMenuBoard=lambda p,i,page:pages.append(("stories",p,i)),
                 WC3Poc_MarketMenuClick=lambda *args:pages.append(("market click",*args)),
                 WC3Poc_MarketMenuShow=lambda *args:pages.append(("market open",*args)),
                 WC3PocLogbookDetails=defaultdict(lambda:None,{0:"d0",1:"d1"}),
                 WC3PocHarborGroup={0:"v-group0",1:"c-group0",2:"r-group0",3:"g-group0"},
                 WC3PocHarborOptionDialog=defaultdict(lambda:None,{1:"r-group0",4:"p0",5:"p0",6:"v-group0",7:"v-group0",8:"p0",9:"d0",10:"d0",11:"d0",12:"d0",14:"c-group0",15:"v-group0",24:"p0",27:"p0",28:"v-group0",34:"p1"}),
                 WC3PocHarborPanelOption=defaultdict(lambda: None, {1: "fleet", 4: "next", 5: "close", 6: "stories", 7: "freight", 8: "details", 9: "finance", 10: "history", 11: "journal", 12: "back", 14: "inventory", 15: "chart", 24: "voyages", 27:"government", 28:"group back", 34: "their ports"}),
                 GetPlayerId=lambda p: p, GetTriggerPlayer=lambda: active["player"],
                 GetClickedDialog=lambda: active["dialog"], GetClickedButton=lambda: active["button"],
                 DialogDisplay=lambda *args: shows.append(args),
                 WC3Poc_Logbook=lambda *args: pages.append(args),
                 WC3Poc_FinanceStatement=lambda *args:pages.append(("finance",*args)),
                 WC3Poc_HistoryPage=lambda *args:pages.append(("history",*args)),
                 WC3Poc_PortJournal=lambda *args:pages.append(("journal",*args)),
                 WC3Poc_PortBoard=lambda *args: pages.append(("stories", *args)),
                 WC3Poc_DispatchBoard=lambda *args: pages.append(("freight", *args)),
                 WC3Poc_AccessoryClick=lambda *args:pages.append(("accessory click",*args)), WC3Poc_AccessoryShow=lambda *args:pages.append(("inventory",*args)), WC3Poc_ChartMenuShow=lambda *args:pages.append(("chart",*args)),
                 WC3Poc_LocalPort=lambda p: 3, WC3Poc_NextAction=lambda *args: pages.append(("next", *args)))
        s.update(WC3PocWorldContextPage=defaultdict(lambda:None),
                 WC3PocWorldRouteHook=None, WC3PocWorldDispatchPlayer=None, WC3PocWorldDispatchButton=None, WC3PocWorldBoundSite={}, WC3PocWorldBoundActor={}, WC3PocWorldBoundVessel={}, WC3PocWorldBoundCompany={}, TriggerExecute=lambda *_:None)
        s.update(WC3PocWorldLive=False, WC3Poc_DockBoundSlot=lambda *_:0, WC3Poc_CompanyBoundSlot=lambda *_:0)
        run_functions(s, [(SRC, "WC3Poc_RewardVisitReady"), (SRC, "WC3Poc_LocalServicePageExpired")] + [(SRC, "WC3Poc_Panel" + name) for name in ("Mode", "Open", "Route", "Click")])
        s["WC3Poc_PanelOpen"]()
        self.assertEqual(shows, [(0, "p0", True)])
        s["WC3Poc_PanelClick"]()
        self.assertEqual(pages, [(0, 1)])
        self.assertEqual(shows[-1], (0, "r-group0", False))
        for case in ({"player": 0, "dialog": "p1", "button": "their ports"},
                     {"player": 0, "dialog": "p0", "button": "their ports"},
                     {"player": 0, "dialog": "p0", "button": "close"},
                     {"player": 0, "dialog": "p0", "button": None}):
            active.update(case)
            s["WC3Poc_PanelClick"]()
        self.assertEqual(pages, [(0, 1)])
        self.assertEqual(shows.count((0, "p0", False)), 1)
        active.update(dialog="p0", player=0, button="next")
        s["WC3Poc_PanelClick"]()
        self.assertEqual(pages[-1], ("records", 0, 0, 0, 1))

        # Former hub, commerce, and voyage controls cannot launch live actions.
        last = len(shows), len(pages)
        for dialog, button in (("p0","voyages"), ("v-group0","stories"),
                               ("v-group0","freight"), ("v-group0","chart"),
                               ("c-group0","inventory"), ("v-group0","group back")):
            active.update(dialog=dialog, button=button)
            s["WC3Poc_PanelClick"]()
            self.assertEqual((len(shows), len(pages)), last)

        active.update(dialog="p0", button="details")
        s["WC3Poc_PanelClick"]()
        self.assertEqual(shows[-2:],[(0,"p0",False),(0,"d0",True)])
        for dialog, button in (("p0","finance"),("d1","finance"),("d0","fleet")):
            last = len(shows),len(pages)
            active.update(dialog=dialog,button=button)
            s["WC3Poc_PanelClick"]()
            self.assertEqual((len(shows),len(pages)),last)
        for button, expected in (("finance",("finance",0)),("history",("records",0,0,1,1)),("journal",("records",0,0,2,1))):
            active.update(dialog="d0",button=button)
            s["WC3Poc_PanelClick"]()
            self.assertEqual(pages[-1],expected)
            self.assertEqual(shows[-1],(0,"d0",False))
        active.update(dialog="d0",button="back")
        s["WC3Poc_PanelClick"]()
        self.assertEqual(shows[-2:],[(0,"d0",False),(0,"p0",True)])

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

    def test_story_click_keeps_scope_and_requires_explicit_abandon_confirmation(self):
        shown, branch, current, active = {0:20}, {0:41}, {0:20}, {0:41}
        calls=[]
        g=dict(WC3PocStoryMenuShown=shown,WC3PocStoryMenuBranch=branch,
               WC3PocCurrentStory=current,WC3PocCurrentBranch=active,
               WC3PocStoryMenuId={0:0},WC3PocStoryMenuAt={0:2},WC3PocStoryMenuPage={0:1},
               WC3PocHarborPanel={0:"main"}, DialogDisplay=lambda *a:calls.append(("show",*a)),
               WC3Poc_StoryMenuDetail=lambda *a:calls.append(("detail",*a)),
               WC3Poc_StoryMenuBoard=lambda *a:calls.append(("board",*a)), WC3Poc_StoryCompletionCue=lambda *_:None,
               WC3Poc_LocalPort=lambda _:2, WC3Poc_StoryIsOffered=lambda *_:True,
               WC3Poc_StoryPreview=lambda *_:True, WC3Poc_RouteStory=lambda *a:calls.append(("pin",*a)),
               WC3Poc_StoryPick=lambda *a:calls.append(("pick",*a)),
               WC3PocCivicSelectionCount={0:1}, WC3PocCivicWoodActor={0:"selected"},
               WC3PocStoryPreferredTraveler={0:"old"},
               WC3Poc_StoryTravelerChoose=lambda *a:calls.append(("traveler",*a)),
               WC3Poc_StoryClose=lambda *a:calls.append(("settle",*a)))
        g["WC3PocQuestNpcReady"] = False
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

    def test_freight_accepts_only_the_quoted_ship_and_active_order(self):
        calls = []
        current_port = [2]
        g = dict(WC3PocFreightShown={0:-3}, WC3PocDispatchActive={0:0}, WC3PocFreightButton=defaultdict(lambda:None),
                 WC3PocFreightWorldSite={0:7}, WC3PocFreightWorldActor={0:"quoted"},
                 WC3PocWorldBoundSite={0:7}, WC3PocWorldBoundActor={0:"quoted"},
                 WC3PocWorldRole={7:2}, WC3PocWorldWharf=2,
                 GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:100,
                 WC3Poc_Say=lambda *a:calls.append(("say",*a)),
                 WC3PocFreightOfferId={}, WC3PocDispatchFrom={}, WC3Poc_DispatchOffer=lambda _:True,
                 WC3Poc_RouteFreightDelivery=lambda *a:calls.append(("delivery route",*a)),
                 WC3PocFreightAt={0:2}, WC3PocFreightPage={0:1},
                 WC3Poc_LocalPort=lambda _:current_port[0], WC3PocFreightCarrier={0:"quoted"},
                 WC3PocCarrier={0:"changed"}, WC3PocDispatchCarrier={0:"quoted"},
                 WC3PocFreightDeadline={0:10}, WC3PocDispatchDeadline={0:10},
                 WC3Poc_FreightMenuShow=lambda *a:calls.append(("show",*a)),
                 WC3PocWorldLive=True, WC3PocActive={0:0}, WC3Poc_Remaining=lambda _:5,
                 WC3Poc_LedgerVisitReady=lambda p,i,site,actor,port: p==i==0 and site==g["WC3PocWorldBoundSite"][i] and actor==g["WC3PocWorldBoundActor"][i] and port==current_port[0],
                 WC3Poc_LedgerShow=lambda *a:calls.append(("starter",*a)),
                 WC3Poc_DispatchBook=lambda *a:calls.append(("book",*a)),
                 WC3Poc_DispatchClose=lambda *a:calls.append(("close",*a)),
                 WC3PocDispatchOpening={3:False}, WC3PocDispatchTo={}, WC3PocDispatchFulfilled={},
                 WC3Poc_FreightFollowupLead=lambda *a:calls.append(("lead",*a)) or True,
                 WC3Poc_RouteFreightReturn=lambda *a:calls.append(("return route",*a)),
                 WC3Poc_DispatchReturn=lambda *a:calls.append(("return",*a)))
        run_functions(g, [(SRC,"WC3Poc_FreightMenuAction")])
        action = g["WC3Poc_FreightMenuAction"]
        action(0,0,8)
        self.assertEqual(calls.pop(), ("show",0,0,1,0,False))
        g["WC3PocCarrier"][0] = "quoted"
        action(0,0,8)
        self.assertEqual(calls, [("book",0,0,3,True),("show",0,0,1,0,False)])
        calls.clear()
        g["WC3PocDispatchActive"][0] = 3
        action(0,0,8)
        self.assertEqual(calls.pop(), ("show",0,0,1,0,False))
        g["WC3PocFreightShown"][0] = 3
        action(0,0,11)
        self.assertEqual(calls.pop(), ("show",0,0,1,0,True))
        action(0,0,12)
        self.assertEqual(calls, [("close",0,0,False),("show",0,0,1,0,False)])
        calls.clear()
        action(0,0,9)
        action(0,0,10)
        self.assertEqual(calls[::2], [("return route",0,0),("return",0,0)])
        calls.clear()
        g["WC3PocDispatchDeadline"][0] = 11
        action(0,0,8)
        self.assertEqual(calls, [("show",0,0,1,0,False)])
        calls.clear()
        g["WC3PocDispatchDeadline"][0] = 10
        current_port[0] = 0
        action(0,0,8)
        self.assertEqual(calls, [("say", 0, "Your ship is no longer at this wharf. Return to the berth to resume the order.")])
        calls.clear()
        current_port[0] = 2
        g["WC3PocWorldBoundActor"][0] = "substitute"
        action(0,0,10)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], "say")
        calls.clear()
        action(0,0,14)
        self.assertEqual(calls, [])  # Close does not reopen the global logbook.
        current_port[0] = 2
        g["WC3PocWorldBoundActor"][0] = "quoted"
        g["WC3PocDispatchOpening"][3] = True
        g["WC3PocDispatchTo"][3] = 2
        g["WC3PocDispatchFulfilled"][3] = False
        action(0,0,8)
        self.assertEqual(calls,[("close",0,0,True),("show",0,0,1,0,False)])
        calls.clear()

        def settle(*args):
            calls.append(("close",*args))
            g["WC3PocDispatchFulfilled"][3] = True
            g["WC3PocDispatchActive"][0] = 0

        g["WC3Poc_DispatchClose"] = settle
        action(0,0,8)
        self.assertEqual(calls,[("close",0,0,True),("lead",0,2,"quoted")])
        # Native freight path selects the existing visit-bound starter ledger
        # on the unbooked local offers page as well.
        calls.clear()
        g["WC3PocDispatchActive"][0] = 0
        g["WC3PocFreightShown"][0] = 0
        g["WC3PocWorldBoundActor"][0] = "quoted"
        current_port[0] = 2
        action(0,0,15)
        self.assertEqual(calls,[("starter",0,0,0,0)])
        calls.clear()
        current_port[0] = 0
        action(0,0,15)
        self.assertEqual(calls[0][0],"say")
        self.assertEqual(len(calls),1)

    def test_freight_offers_expose_starter_contracts_only_at_the_exact_opening_visit(self):
        from collections import defaultdict
        offered,opened=[],[]
        port=[4]
        remaining=[5]
        g={"WC3Poc"+field:defaultdict(int) for field in (
           "FreightOfferId FreightPage FreightWorldSite FreightAt FreightShown FreightDeadline DispatchActive DispatchDeadline DispatchPay DispatchTo DispatchGood DispatchLots DispatchStudy DispatchCount DispatchFrom CouncilRounds Active").split()}
        for field in ("FreightButton","FreightWorldActor","FreightCarrier","DispatchCarrier","Carrier"):
            g["WC3Poc"+field]=defaultdict(lambda:None)
        g.update(WC3PocWorldLive=True, WC3PocWorldBoundSite={0:2},WC3PocWorldBoundActor={0:"ship"},
            WC3PocWorldRole={2:2},WC3PocWorldWharf=2,GetOwningPlayer=lambda _:0,GetWidgetLife=lambda _:100,
            WC3PocFreightMenu={0:"freight"}, WC3PocPortName=defaultdict(str,{4:"Hangzhou"}),
            WC3PocDispatchTitle=defaultdict(str), WC3PocDispatchBrief=defaultdict(str),
            WC3PocBranchStudyDone=defaultdict(bool),WC3PocBranchStudyName=defaultdict(str),
            WC3PocDispatchClosed=defaultdict(bool),WC3PocGoodName=defaultdict(str),
            WC3PocDispatchOpening=defaultdict(bool),WC3PocDispatchFulfilled=defaultdict(bool),
            I2S=str,IMaxBJ=max,WC3Poc_Say=lambda *_:None, WC3Poc_LocalPort=lambda _:port[0],
            WC3Poc_DispatchTerms=lambda *_:1,WC3Poc_DispatchOffer=lambda *_:False,
            WC3Poc_DispatchRenewable=lambda *_:False, WC3Poc_PoliticalTradeOpen=lambda *_:True,
            WC3Poc_MarketClosedMessage=lambda *_:"closed", WC3Poc_FreightAdd=lambda i,n,label:(offered.append(n),g["WC3PocFreightButton"].__setitem__(i*16+n,("btn",n))),
            WC3Poc_LedgerVisitReady=lambda p,i,site,actor,at: p==i==0 and site==2 and actor=="ship" and at==port[0] and at>0,
            WC3Poc_Remaining=lambda _:remaining[0], WC3Poc_LedgerShow=lambda *args:opened.append(args),
            WC3Poc_RouteFreightDelivery=lambda *_:None,WC3Poc_RouteFreightReturn=lambda *_:None,
            WC3Poc_DispatchBook=lambda *_:None,WC3Poc_DispatchClose=lambda *_:None,WC3Poc_DispatchReturn=lambda *_:None,
            WC3Poc_FreightFollowupLead=lambda *_:False,DialogClear=lambda *_:None,DialogSetMessage=lambda *_:None,DialogDisplay=lambda *_:None,
            WC3Poc_UiDialogClear=lambda *_:None,WC3Poc_UiDialogTitle=lambda *_:None,WC3Poc_UiDisplay=lambda *_:None)
        g["WC3PocDispatchCount"]=0
        g["WC3PocCouncilRounds"]=0
        g["WC3Poc_OpeningOriginFreightLine"]=lambda *_:""
        run_functions(g,[(SRC,"WC3Poc_FreightMenuShow"),(SRC,"WC3Poc_FreightMenuAction")])
        show,action=g["WC3Poc_FreightMenuShow"],g["WC3Poc_FreightMenuAction"]
        show(0,0,1,0,False)
        self.assertEqual(offered,[15,14])
        action(0,0,15)
        self.assertEqual(opened,[(0,0,0,0)])
        port[0]=0
        action(0,0,15)
        self.assertEqual(len(opened),1)
        offered.clear()
        port[0]=4
        remaining[0]=0
        show(0,0,1,0,False)
        self.assertEqual(offered,[14])
        offered.clear()
        g["WC3PocActive"][0]=1
        show(0,0,1,0,False)
        self.assertEqual(offered,[15,14])
        # Both contracts can coexist; opening the original ledger is read-only.
        g["WC3PocDispatchActive"][0]=3
        g["WC3PocDispatchDeadline"][0]=11
        g["WC3PocDispatchCarrier"][0]="bonded ship"
        offered.clear()
        show(0,0,1,0,False)
        self.assertEqual(offered,[7,8,11,15,14])
        action(0,0,15)
        self.assertEqual(opened,[(0,0,0,0),(0,0,0,0)])
        self.assertEqual((g["WC3PocDispatchActive"][0],g["WC3PocDispatchDeadline"][0],g["WC3PocDispatchCarrier"][0]),(3,11,"bonded ship"))
        offered.clear()
        show(0,0,1,0,True)
        self.assertEqual(offered,[12,13,14])
        action(0,0,15)
        self.assertEqual(len(opened),2)
        offered.clear()
        show(0,0,1,0,False)
        g["WC3PocWorldBoundActor"][0]="other ship"
        action(0,0,15)
        self.assertEqual(len(opened),2)
        # Reopen an exact starter offer at its own wharf. Contextual advice
        # must not be emitted through a stale actor or unrelated order.
        g["WC3PocDispatchActive"][0]=0
        g["WC3PocWorldBoundActor"][0]="ship"
        calls=[]
        g["WC3Poc_OpeningOriginFreightLine"]=lambda *a:calls.append(a) or "origin advice"
        spoken=[]
        g["WC3Poc_Say"]=lambda *a:spoken.append(a)
        show(0,0,1,27,False)
        self.assertEqual(calls,[(0,4,27)])
        self.assertIn((0,"origin advice"),spoken)
        g["WC3PocWorldBoundActor"][0]="other ship"
        show(0,0,1,27,False)
        self.assertEqual(len(calls),1)
        g["WC3PocWorldBoundActor"][0]="ship"
        show(0,0,1,1,False)
        self.assertEqual(len(calls),1)

    def test_clerk_pins_only_the_eligible_opening_story_without_displacing_other_offers(self):
        options = []
        eligible = {7:True}
        def clear(_):
            options.clear()
        arrays = ("StoryMenuAt","StoryMenuPage","StoryMenuShown","StoryMenuBranch","StoryMenuId",
                  "CurrentStory","CurrentBranch","StoryResult")
        env = {"WC3Poc"+name:defaultdict(int) for name in arrays}
        env.update(WC3Poc_LocalPort=lambda _:3, WC3PocQuestNpcReady=True,
                   WC3Poc_QuestNpcSessionPort=lambda p,i:3, WC3Poc_StoryMenuClear=clear,
                   WC3Poc_StoryMenuOption=lambda i,k,title:options.append((k,title)),
                   WC3PocPortOpeningFollowup={3:7},WC3PocStoryCount=7,
                   WC3PocStoryPort={i:3 for i in range(1,8)},WC3PocStoryTitle={i:str(i) for i in range(1,8)},
                   WC3Poc_StoryIsOffered=lambda n,i:eligible.get(n,True), WC3Poc_StoryLocalFollowup=lambda *_:False,
                   WC3PocPortName={3:"Wenzhou"}, WC3PocStoryMenu={0:"menu"},
                   DialogSetMessage=lambda *_:None,DialogDisplay=lambda *_:None)
        run_functions(env,[(SRC,"WC3Poc_StoryMenuBoard")])
        board=env["WC3Poc_StoryMenuBoard"]
        board(0,0,1)
        self.assertEqual(options[:5],[(1,"7"),(2,"1"),(3,"2"),(4,"3"),(5,"4")])
        board(0,0,2)
        self.assertEqual(options[:2],[(1,"5"),(2,"6")])
        eligible[7]=False
        board(0,0,1)
        self.assertEqual(options[:5],[(i,str(i)) for i in range(1,6)])
        eligible[7]=True
        env["WC3PocCurrentStory"][0]=3
        env["WC3PocCurrentBranch"][0]=6
        board(0,0,1)
        self.assertEqual(options,[(6,"3"),(9,"Back to the map")])
        env["WC3PocCurrentBranch"][0]=0
        env["WC3PocStoryResult"][7]=14
        board(0,0,1)
        self.assertEqual(options[:5],[(i,str(i)) for i in range(1,6)])

    def test_freight_followup_only_points_to_the_local_real_clerk(self):
        marks, notes = [], []
        env = dict(WC3PocQuestNpcUnit={3:"Xu"}, WC3PocQuestNpcReady=True,
                   WC3Poc_QuestNpcNear=lambda p,npc,actor,port:(p,npc,actor,port)==(0,"Xu","carrier",3),
                   GetUnitX=lambda _:12, GetUnitY=lambda _:25, GetUnitName=str,
                   PingMinimapForPlayer=lambda *a:marks.append(a), WC3Poc_Say=lambda *a:notes.append(a))
        run_functions(env,[(SRC,"WC3Poc_FreightFollowupLead")])
        lead = env["WC3Poc_FreightFollowupLead"]
        self.assertFalse(lead(0,3,"substitute"))
        self.assertEqual(marks,[])
        self.assertTrue(lead(0,3,"carrier"))
        self.assertEqual(marks,[(0,12,25,5.)])
        self.assertTrue(notes[0][1].startswith("Xu | "))

    def test_freight_click_rejects_foreign_and_replayed_handles(self):
        calls = []
        g = dict(WC3PocFreightButton=defaultdict(lambda:None,{12:"own",28:"other"}),
                 WC3PocFreightMenu={0:"freight"},
                 DialogDisplay=lambda *a:calls.append(("show",*a)),
                 WC3Poc_FreightMenuAction=lambda *a:calls.append(("act",*a)))
        run_functions(g, [(SRC,"WC3Poc_FreightMenuClick")])
        click = g["WC3Poc_FreightMenuClick"]
        for button in (None,"other","own","own"):
            click(0,0,button)
        self.assertEqual(calls,[("show",0,"freight",False),("act",0,0,12)])

    def test_warehouse_click_uses_exact_ship_port_and_donation_confirmation(self):
        calls = []
        port = [2]
        g = dict(WC3PocWarehouseMenuMode={0:2}, WC3PocWarehouseMenuAt={0:2},
                 WC3PocCarrier={0:None}, WC3PocCargoUsed={0:0}, WC3PocPortVisitor={0:"new"},
                 WC3PocWarehouseMenuShip={0:"old"}, WC3PocHarborPanel={0:"home"},
                 WC3PocMarketGoods=6, WC3Poc_LocalPort=lambda _:port[0],
                 DialogDisplay=lambda *a:calls.append(("display",*a)),
                 WC3Poc_WarehouseAccess=lambda *_:True,
                 WC3Poc_Say=lambda *_:None,
                 WC3Poc_WarehouseMenuShow=lambda *a:calls.append(("show",*a)),
                 WC3Poc_RelicWorkshopReady=lambda *_:False, WC3Poc_AccessoryShow=lambda *_:None,
                 WC3Poc_WarehouseDeposit=lambda *a:calls.append(("deposit",*a)) or True,
                 WC3Poc_WarehouseWithdraw=lambda *a:calls.append(("withdraw",*a)) or True,
                 WC3Poc_WarehouseDonate=lambda *a:calls.append(("donate",*a)) or True,
                 WC3PocWarehouseBulkGood={}, WC3PocWarehouseBulkLimit={}, I2S=str,
                 WC3Poc_WarehouseBatch=lambda *a:0, WC3Poc_WarehouseBulkQuote=lambda *a:0,
                 WC3PocExchangeUntil={2:0}, WC3PocSteward={2:0}, WC3Poc_OfficeOnDuty=lambda p:0, WC3PocCivicCredits={2:0},
                 WC3PocExchangeMenuTerm={}, WC3PocExchangeMenuSteward={}, WC3PocExchangeMenuDeputy={},
                 WC3PocExchangeMenuWorks={}, WC3PocExchangeMenuQuote={},
                 WC3Poc_ExchangeCommission=lambda *a:False, WC3Poc_ExchangeActive=lambda *a:False,
                 WC3Poc_ExchangeDeal=lambda *a:False, WC3Poc_Bid=lambda *a:0, WC3Poc_BuyPrice=lambda *a:0)
        run_functions(g, [(SRC,"WC3Poc_WarehouseMenuAction")])
        action = g["WC3Poc_WarehouseMenuAction"]
        action(0,0,1)
        self.assertEqual(calls.pop(),("show",0,0,2))
        g["WC3PocPortVisitor"][0] = "old"
        action(0,0,1)
        self.assertEqual(calls, [("withdraw",0,2,1),("show",0,0,2)])
        calls.clear()
        g["WC3PocWarehouseMenuMode"][0] = 0
        action(0,0,9)
        self.assertEqual(calls.pop(),("show",0,0,3))
        g["WC3PocWarehouseMenuMode"][0] = 3
        action(0,0,13)
        self.assertEqual(calls.pop(),("show",0,0,0))
        port[0] = 3
        action(0,0,12)
        self.assertEqual(calls.pop(),("show",0,0,0))
        port[0] = 2
        action(0,0,12)
        self.assertEqual(calls,[("donate",0,2),("show",0,0,0)])

    def test_native_warehouse_root_reaches_accessories_without_warehouse_access(self):
        g={"WC3Poc"+f:defaultdict(int) for f in ("WarehouseMenuAt WarehouseMenuMode WarehouseMenuWorldSite CargoUsed WarehouseCount WarehouseBulkGood WarehouseBulkLimit MarketOffer MarketDemand Cargo ExchangeMenuQuote ExchangeMenuTerm ExchangeMenuSteward ExchangeMenuDeputy ExchangeMenuWorks ExchangeUntil Steward CivicCredits").split()}
        for f in ("WarehouseMenuButton WarehouseMenuWorldActor WarehouseMenuShip Carrier PortVisitor").split():
            g["WC3Poc"+f]=defaultdict(lambda:None)
        visits={"port":2,"site":2,"actor":"ship","valid":True}
        calls, buttons=[],[]
        def local(_):
            g["WC3PocPortVisitor"][0]=visits["actor"]
            return visits["port"]
        g.update(WC3PocWorldLive=True, WC3PocWorldBoundSite={0:2},WC3PocWorldBoundActor={0:"ship"},
            WC3PocWarehouseMenu={0:"warehouse"},WC3PocMarketGoods=6,
            WC3PocPortName=defaultdict(str),WC3PocGoodName=defaultdict(str),
            WC3Poc_LocalPort=local,WC3Poc_WarehouseAccess=lambda *_:False,
            WC3Poc_WarehouseRow=lambda *_:0,WC3Poc_WarehouseKindCount=lambda *_:0,
            WC3Poc_WarehouseBulkQuote=lambda *_:0,WC3Poc_WarehouseBatch=lambda *_:0,
            WC3Poc_WarehouseDeposit=lambda *_:False,WC3Poc_WarehouseWithdraw=lambda *_:False,
            WC3Poc_WarehouseDonate=lambda *_:False,WC3Poc_ExchangeActive=lambda *_:False,
            WC3Poc_OfficeOnDuty=lambda *_:0,WC3Poc_ExchangeCommission=lambda *_:False,
            WC3Poc_ExchangeDeal=lambda *_:False,WC3Poc_Bid=lambda *_:0,WC3Poc_BuyPrice=lambda *_:0,I2S=str,
            WC3Poc_Say=lambda *_:None,DialogDisplay=lambda *_:None,DialogClear=lambda *_:None,
            DialogSetMessage=lambda *_:None,DialogAddButton=lambda *a:buttons.append(a) or len(buttons),
            WC3Poc_UiDialogClear=lambda *_:None,WC3Poc_UiDialogTitle=lambda *_:None,
            WC3Poc_UiDisplay=lambda *_:None,WC3Poc_UiDialogAddButton=lambda *a:buttons.append(a) or len(buttons),
            WC3Poc_RelicWorkshopReady=lambda p,i,port:visits["valid"] and p==i==0 and port==2,
            WC3Poc_AccessoryShow=lambda *a:calls.append(a))
        run_functions(g,[(SRC,"WC3Poc_WarehouseMenu"+n) for n in ("Add","Show","Action","Click")])
        show,click=g["WC3Poc_WarehouseMenuShow"],g["WC3Poc_WarehouseMenuClick"]
        b=g["WC3PocWarehouseMenuButton"]
        show(0,0,0)
        self.assertIsNotNone(b[6])
        self.assertIsNone(b[7])  # No warehouse tier requirement on collection.
        stale=b[6]
        g["WC3PocWorldBoundSite"][0]=3
        click(0,0,stale)
        self.assertEqual(calls,[])
        show(0,0,0)
        g["WC3PocWorldBoundActor"][0]="replacement"
        click(0,0,b[6])
        self.assertEqual(calls,[])
        show(0,0,0);visits["valid"]=False
        click(0,0,b[6])
        self.assertEqual(calls,[])
        show(0,0,0)
        self.assertIsNone(b[6])
        visits["valid"]=True
        show(0,0,1)
        self.assertIsNone(b[6])
        show(0,0,0)
        selected=b[6]
        click(0,0,selected);click(0,0,selected)
        self.assertEqual(calls,[(0,0,1,0,0,0)])
        g["WC3PocWorldLive"]=False
        show(0,0,0)
        self.assertIsNone(b[6])

    def test_dock_rechecks_exact_ship_and_cargo_before_transfer(self):
        calls = []
        location=[3]
        life=[55]
        g = dict(WC3PocDockSlot={0:2}, WC3PocCarrier={0:"cargo"},
                 WC3PocDockOrder=defaultdict(int), WC3PocDockQuotedPort={},
                 WC3PocDockQuotedDamage={}, WC3PocDockQuotedHull={}, WC3PocDockQuotedGold={}, WC3Poc_DockWorkGold=lambda *a:15,
                 WC3PocDockQuotedWharf=defaultdict(int), WC3PocDockQuotedYardSite=defaultdict(int), WC3PocWorldBoundSite={0:0},
                 WC3PocWorldRole={5:2}, WC3PocWorldWharf=2, WC3PocWorldBoundActor={0:None}, WC3Poc_WorldServiceYardSite=lambda *_:0,
                 WC3Poc_Say=lambda *a:calls.append(("note",*a)),
                 WC3Poc_DockVoyageAction=lambda *_:3, WC3Poc_PrizeMenuShow=lambda *a:calls.append(("prize",*a)), WC3Poc_GrowthShow=lambda *a:calls.append(("growth",*a)),
                 WC3Poc_DockSurveyAction=lambda *_:6, WC3Poc_ShipSpecial=lambda *_:True,
                 WC3PocSurveyCourse={0:0}, WC3PocShipVariant={2:0},
                 WC3PocDockView={0:0}, WC3PocDockYard={0:3}, WC3PocDockRepairDamage={0:40},
                 WC3Poc_LocalPort=lambda _:location[0], WC3Poc_DockYardOffer=lambda *_:True,
                 WC3Poc_ShipCommission=lambda *a:calls.append(("commission",*a)),
                 WC3Poc_Refit=lambda *a:calls.append(("refit",*a)),
                 BlzGetUnitMaxHP=lambda _:100, GetWidgetLife=lambda _:life[0], R2I=int,
                 WC3PocDockCargo={0:"cargo"}, WC3PocDockPort={0:3},
                 WC3PocDockShip={0:"quoted"}, WC3PocShip={2:"replacement"},
                 WC3PocDockOffer={2:"quoted"}, WC3PocHarborPanel={0:"home"},
                 DialogDisplay=lambda *a:calls.append(("display",*a)),
                 WC3Poc_FindPort=lambda *_:3,
                 WC3Poc_ShipSelect=lambda *a:calls.append(("select",*a)) or True,
                 WC3Poc_ShipCargoOrder=lambda *a:calls.append(("order",*a)),
                 WC3Poc_DockShow=lambda *a:calls.append(("show",*a)))
        g["WC3Poc_OriginalScreenReady"] = lambda *_: False
        g["WC3Poc_OriginalWarship"] = lambda *_: False
        g["WC3Poc_OriginalShipAtBerth"] = lambda *_: True
        g["WC3Poc_ShipScreen"] = lambda *_: None
        g.update(WC3PocWorldBoundVessel={0:None}, WC3Poc_DockBoundSlot=lambda *_:0)
        g.update(WC3PocPatrolPort=defaultdict(int), WC3PocPatrolShip=defaultdict(int), Player=int, GetOwningPlayer=lambda _:0, GetUnitTypeId=lambda _:1, WC3PocEscortAssignment=defaultdict(int), WC3PocImportEscortCaptain=defaultdict(int), WC3PocImportEscortKey=defaultdict(int), WC3PocImportEscortHull=defaultdict(lambda:None), WC3Poc_ImportEscortValid=lambda _:True)
        run_functions(g, [(SRC,"WC3Poc_DockNavalMatches"), (SRC,"WC3Poc_DockAction")])
        action = g["WC3Poc_DockAction"]
        action(0,0,8)
        self.assertEqual(calls.pop(),("show",0,0,2,0))
        g["WC3PocShip"][2] = "quoted"
        g["WC3PocDockPort"][0] = 4
        action(0,0,8)
        self.assertEqual(calls.pop(),("show",0,0,2,0))
        g["WC3PocDockPort"][0] = 3
        action(0,0,8)
        self.assertEqual(calls, [("select",0,0,2),("order",0,0,2),("show",0,0,2,0)])
        calls.clear()
        g["WC3PocDockView"][0] = 2
        action(0,0,4)
        self.assertEqual(calls.pop(), ("show",0,0,2,2))
        g["WC3PocDockRepairDamage"][0] = 45
        action(0,0,4)
        self.assertEqual(calls.pop(),("show",0,0,2,9))
        g["WC3PocDockView"][0]=9
        life[0]=54
        action(0,0,1)
        self.assertEqual([c[0] for c in calls],["note","show"])
        calls.clear()
        life[0]=55
        g["WC3PocDockView"][0]=2
        action(0,0,4)
        g["WC3PocDockView"][0]=9
        g["WC3PocDockShip"][0]=g["WC3PocShip"][2]="new"
        action(0,0,1)
        self.assertNotIn(("refit",0,4),calls)
        g["WC3PocDockView"][0]=2
        action(0,0,4)
        g["WC3PocDockView"][0]=9
        action(0,0,1)
        self.assertEqual(calls[-3:], [("select",0,0,2),("refit",0,4),("show",0,0,2,2)])
        calls.clear()
        g["WC3PocWorldBoundSite"][0]=5
        g["WC3PocWorldBoundActor"][0]="new"
        yard=[9]
        g["WC3Poc_WorldServiceYardSite"]=lambda *_:yard[0]
        g["WC3PocDockView"][0]=2
        action(0,0,4)
        self.assertEqual(g["WC3PocDockQuotedWharf"][0],5)
        self.assertEqual(g["WC3PocDockQuotedYardSite"][0],9)
        g["WC3PocDockView"][0]=9
        yard[0]=10  # It is not the exact quoted working yard anymore.
        action(0,0,1)
        self.assertNotIn(("refit",0,4),calls)
        yard[0]=9
        g["WC3PocDockView"][0]=2
        action(0,0,4)
        g["WC3PocDockView"][0]=9
        action(0,0,1)
        self.assertEqual(calls[-3:],[("select",0,0,2),("refit",0,4),("show",0,0,2,2)])
        g["WC3PocWorldBoundSite"][0]=0

        calls.clear()
        g["WC3PocDockView"][0] = 1
        g["WC3PocDockYard"][0] = 2
        action(0,0,1)
        self.assertEqual(calls.pop(),("show",0,0,2,1))
        g["WC3PocDockYard"][0] = 3
        action(0,0,1)
        self.assertEqual(calls.pop(),("show",0,0,2,8))
        g["WC3PocDockView"][0]=8
        action(0,0,2)
        self.assertEqual(calls.pop(),("show",0,0,2,1))
        g["WC3PocDockView"][0]=1
        action(0,0,1)
        g["WC3PocDockView"][0]=8
        location[0]=4
        action(0,0,1)
        self.assertNotIn(("commission",0,1),calls)
        location[0]=3
        g["WC3PocDockView"][0]=1
        action(0,0,1)
        g["WC3PocDockView"][0]=8
        action(0,0,1)
        self.assertEqual(calls[-2:],[("commission",0,1),("show",0,0,2,1)])
        # A stale direct ship page cannot operate its formerly selected hull.
        calls.clear()
        g["WC3PocWorldBoundVessel"][0]="new"
        g["WC3PocDockView"][0]=0
        g["WC3Poc_DockBoundSlot"]=lambda *_:0
        action(0,0,8)
        self.assertEqual(calls,[])
        g["WC3Poc_DockBoundSlot"]=lambda *_:2
        action(0,0,8)
        self.assertEqual(calls,[("select",0,0,2),("order",0,0,2),("show",0,0,2,0)])


    def test_dock_selected_ship_offers_refit_and_yard_lists_local_commissions(self):
        calls = []
        g = dict(WC3PocDockMenu={0:"dock"}, WC3PocDockButton=defaultdict(lambda:None),
                 WC3PocEscortAssignment={0:0}, WC3PocPatrolPort={0:0}, WC3PocPatrolShip={0:0}, WC3PocPatrolRaider={0:None}, Player=int,
                 WC3PocSurveyCourse={0:0}, WC3PocSurveyDone={}, WC3PocSurveyHull={},
                 WC3Poc_SurveyNext=lambda _:0, WC3PocDockSurveySerial={}, WC3PocSurveySerial={0:0}, WC3PocDockSurveyCourse={}, WC3PocDockSurveyNext={}, WC3PocDockSurveyHull={},
                 WC3PocShipVariant=defaultdict(int,{2:0}),
                 WC3PocDockVoyageId={}, WC3PocDockVoyageTarget={}, WC3PocDockConvoyCandidate={},
                 WC3PocImportCount=0, WC3PocImportSource={}, WC3PocImportShip={},
                 WC3PocImportThreatTried={}, WC3PocImportEscortCaptain={}, WC3PocImportTarget={},
                 WC3PocImportEscortKey={}, WC3PocImportEscortHull={}, WC3Poc_ImportEscortValid=lambda _:True,
                 WC3PocPortName={}, WC3PocPrizePreviewAction={}, WC3Poc_ImportLive=lambda _:False,
                 WC3Poc_RaidEligible=lambda *_:False,
                 WC3PocDockOffer=defaultdict(lambda:None), WC3PocDockSlot={}, WC3PocDockView={},
                 WC3PocDockYard={}, WC3PocDockOrder={}, WC3PocDockQuotedPort={}, WC3PocDockQuotedWharf={}, WC3PocDockQuotedYardSite={},
                 WC3PocDockQuotedDamage={}, WC3PocDockQuotedHull={}, WC3PocDockRepairDamage={}, WC3PocDockShip={}, WC3PocDockCargo={},
                 WC3PocDockPort={}, WC3PocShip=defaultdict(lambda:None,{2:"ship"}),
                 WC3PocCarrier={0:None}, WC3PocCargoUsed={0:0}, WC3PocPreferredCarrier={0:None},
                 WC3PocShipClass={2:3}, WC3Poc_LocalPort=lambda _:8,
                 WC3Poc_FindPort=lambda *_:8, WC3Poc_DockYardOffer=lambda p,n:n in (1,3,4),
                 WC3Poc_DockOrderLabel=lambda n:str(n), WC3Poc_DockRefitLabel=lambda p,port,n,d:str(n), WC3Poc_SurveyGold=lambda *_:30, WC3PocDockSurveyGold={},
                 DialogClear=lambda *_:None, DialogDisplay=lambda *_:None, DialogSetMessage=lambda *_:None,
                 GetUnitName=str, GetOwningPlayer=lambda _:0, GetUnitTypeId=lambda _:1,
                 GetWidgetLife=lambda _:92, BlzGetUnitMaxHP=lambda _:100, R2I=int, I2S=str,
                 WC3Poc_OriginalShipAtBerth=lambda *_:True,
                 WC3Poc_HoldCapacity=lambda *_:16, WC3Poc_OriginalShipPhysicalLots=lambda *_:0, WC3Poc_DockAdd=lambda i,n,label:calls.append(n))
        g["WC3Poc_OriginalScreenReady"] = lambda *_: False
        g["WC3Poc_OriginalWarship"] = lambda *_: False
        g["WC3Poc_OriginalShipAtBerth"] = lambda *_: True
        g.update(WC3PocWorldBoundVessel={0:None}, WC3PocCivicSelectionCount={0:1},
                 WC3PocCivicWoodActor={0:"ship"}, WC3Poc_PortVisitorValid=lambda u:u in ("ship","original"),
                 WC3Poc_UsesBerth=lambda u:u in ("ship","original"))
        run_functions(g, [(SRC,"WC3Poc_DockBoundSlot"),(SRC,"WC3Poc_DockNavalMatches"),(SRC,"WC3Poc_DockShow")])
        show=g["WC3Poc_DockShow"]
        show(0,0,2,0)
        self.assertEqual(calls,[7,6,12,13,10,15,14])
        g["WC3PocShip"][5]="fifth"
        g["WC3PocSurveyCourse"][0]=1
        calls.clear()
        show(0,0,0,0)
        self.assertEqual(calls.count(5),1)
        self.assertEqual(g["WC3PocDockOffer"][5],"fifth")
        del g["WC3PocShip"][5]
        g["WC3PocSurveyCourse"][0]=0
        g["WC3PocShip"][7]="original"
        calls.clear()
        show(0,0,7,0)
        self.assertEqual(calls,[7,6,12,10,15,14])
        g["WC3Poc_OriginalWarship"]=lambda u:u=="original"
        calls.clear()
        show(0,0,7,0)
        self.assertEqual(calls,[7,6,12,11,10,15,14])
        g["WC3PocEscortAssignment"][0]=1
        g["WC3PocImportEscortCaptain"][1]=1
        g["WC3PocImportEscortKey"][1]=7
        g["WC3PocImportEscortHull"][1]="original"
        g["WC3PocImportShip"][1]="convoy"
        calls.clear()
        show(0,0,2,3)
        self.assertEqual(g["WC3PocDockView"][0],0)
        self.assertNotIn(13,calls)
        calls.clear()
        show(0,0,7,3)
        self.assertEqual(g["WC3PocDockView"][0],3)
        self.assertIn(3,calls)
        g["WC3PocImportEscortKey"][1]=2
        g["WC3PocImportEscortHull"][1]="ship"
        calls.clear()
        show(0,0,7,3)
        self.assertEqual(g["WC3PocDockView"][0],0)
        self.assertNotIn(11,calls)
        calls.clear()
        show(0,0,2,3)
        self.assertEqual(g["WC3PocDockView"][0],3)
        self.assertIn(3,calls)
        g["WC3PocEscortAssignment"][0]=0
        g["WC3PocPatrolPort"][0]=8
        g["WC3PocPatrolShip"][0]=2
        g["WC3PocPatrolRaider"][0]="raider"
        g["WC3PocPortName"][8]="harbor"
        calls.clear()
        show(0,0,7,3)
        self.assertEqual(g["WC3PocDockView"][0],0)
        self.assertNotIn(3,calls)
        calls.clear()
        show(0,0,2,3)
        self.assertEqual(g["WC3PocDockView"][0],3)
        self.assertIn(3,calls)
        calls.clear()
        show(0,0,0,3)
        self.assertEqual(g["WC3PocDockView"][0],3)
        self.assertIn(3,calls)
        g["WC3PocPatrolPort"][0]=0
        g["WC3Poc_OriginalWarship"]=lambda *_:False
        calls.clear()
        show(0,0,7,2)
        self.assertEqual(calls,[4,10,14])
        calls.clear()
        show(0,0,0,1)
        self.assertEqual(calls,[1,3,4,10,14])
        calls.clear()
        show(0,0,2,2)
        self.assertEqual(calls,[1,2,3,4,5,6,10,14])
        self.assertEqual(g["WC3PocDockRepairDamage"][0],8)
        # Back from a direct hull's refit or prize page never opens a fleet list.
        g["WC3PocWorldBoundVessel"][0]="ship"
        calls.clear()
        show(0,0,0,0)
        self.assertEqual(g["WC3PocDockSlot"][0],2)
        self.assertEqual(calls,[7,6,12,13,15,14])
        self.assertFalse(any(g["WC3PocDockOffer"].values()))
        calls.clear()
        show(0,0,7,1)
        self.assertEqual(g["WC3PocDockSlot"][0],2)
        self.assertEqual(g["WC3PocDockView"][0],0)
        self.assertEqual(calls,[7,6,12,13,15,14])
        g["WC3PocCivicWoodActor"][0]="original"
        calls.clear()
        show(0,0,7,0)
        self.assertEqual(calls,[])
        self.assertEqual(g["WC3PocDockSlot"][0],2)


    def test_convoy_identity_and_prize_preview_are_checked_before_commit(self):
        calls=[]
        g=dict(WC3PocEscortAssignment={0:1},WC3PocDockSlot={0:2},WC3PocDockVoyageTarget={0:"old"},
               WC3PocDockShip={0:"own"},WC3PocDockVoyageId={0:1},
               WC3PocImportShip={1:"new"},WC3PocImportEscortCaptain={1:1},
               WC3PocImportEscortKey={1:2},WC3PocImportEscortHull={1:"own"},
               WC3Poc_ImportEscortEnd=lambda *a:calls.append(("withdraw",*a)),
               WC3Poc_ImportLive=lambda *_:True,WC3Poc_ImportEscortValid=lambda *_:True,
               PingMinimapForPlayer=lambda *_:None,GetUnitX=lambda _:0,GetUnitY=lambda _:0,
               WC3Poc_EscortReadiness=lambda *_:None,WC3Poc_Say=lambda *_:None,
               WC3PocPatrolPort={0:0}, WC3PocPatrolShip={0:0}, WC3PocPatrolRaider={0:"courier"},
               Player=int, GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:100, GetUnitTypeId=lambda _:1,
               WC3PocPrizePreviewTarget={0:"courier"},WC3PocPrizePreviewAction={0:3},
               WC3Poc_PrizeConfirm=lambda *a:calls.append(("prize",*a)),
               WC3Poc_PrizeClear=lambda *a:calls.append(("cancel",*a)),
               WC3Poc_PrizePreview=lambda *a:calls.append(("preview",*a)),
               WC3PocShip={2:"own"},WC3PocDockYard={0:2},WC3Poc_FindPort=lambda *_:2,
               WC3Poc_OriginalWarship=lambda u:u=="original", WC3Poc_OriginalShipAtBerth=lambda *_:True,
               WC3Poc_ShipSelect=lambda *_:True,WC3Poc_ShipPatrol=lambda *_:None,
               WC3Poc_ShipScreen=lambda *_:None,WC3Poc_ShipRaid=lambda *_:None,
               WC3PocDockConvoyCandidate={1:"old"},
               WC3Poc_ImportEscortJoin=lambda *a:calls.append(("join",*a)) or True)
        run_functions(g,[(SRC,"WC3Poc_DockNavalMatches"),(SRC,"WC3Poc_DockVoyageAction")])
        act=g["WC3Poc_DockVoyageAction"]
        self.assertEqual(act(0,0,13,4),3)
        self.assertEqual(calls,[])
        g["WC3PocDockVoyageTarget"][0]="new"
        # Same captain is not enough when a different ship opens the local page.
        g["WC3PocShip"][7]="original"
        g["WC3PocDockSlot"][0]=7
        g["WC3PocDockShip"][0]="original"
        self.assertEqual(act(0,0,3,3),3)
        act(0,0,13,4)
        self.assertEqual(calls,[])
        g["WC3PocImportEscortKey"][1]=7
        g["WC3PocImportEscortHull"][1]="original"
        g["WC3PocDockSlot"][0]=2
        g["WC3PocDockShip"][0]="own"
        act(0,0,13,4)
        self.assertEqual(calls,[])
        g["WC3PocImportEscortKey"][1]=2
        g["WC3PocImportEscortHull"][1]="own"
        self.assertEqual(act(0,0,3,3),4)
        self.assertEqual(calls,[])
        act(0,0,13,4)
        self.assertEqual(calls.pop(),("withdraw",1))
        g["WC3PocEscortAssignment"][0]=0
        act(0,0,1,3)
        self.assertEqual(calls,[])
        g["WC3PocDockConvoyCandidate"][1]="new"
        act(0,0,1,3)
        self.assertEqual(calls.pop(),("join",0,0,1))
        g["WC3PocDockSlot"][0]=7
        g["WC3PocShip"][7]=g["WC3PocDockShip"][0]="original"
        act(0,0,1,3)
        self.assertEqual(calls.pop(),("join",0,0,1))
        g["WC3Poc_OriginalShipAtBerth"]=lambda *_:False
        act(0,0,1,3)
        self.assertEqual(calls,[])
        g["WC3PocDockSlot"][0]=2
        g["WC3PocDockShip"][0]="own"
        g["WC3PocPatrolPort"][0]=2
        g["WC3PocPatrolShip"][0]=2
        g["WC3PocDockVoyageTarget"][0]="courier"
        g["WC3PocDockSlot"][0]=7
        g["WC3PocDockShip"][0]="original"
        self.assertEqual(act(0,0,3,3),3)
        g["WC3PocDockVoyageId"][0]=-3
        act(0,0,13,5)
        self.assertEqual(calls,[])
        g["WC3PocDockSlot"][0]=2
        g["WC3PocDockShip"][0]="own"
        self.assertEqual(act(0,0,3,3),5)
        self.assertEqual(calls.pop(),("preview",0,0,3))
        g["WC3PocDockVoyageId"][0]=-1
        act(0,0,13,5)
        self.assertEqual(calls,[])
        g["WC3PocDockVoyageId"][0]=-3
        act(0,0,13,5)
        self.assertEqual(calls,[("prize",0,0)])
        calls.clear()
        g["WC3PocDockSlot"][0]=0
        g["WC3PocDockShip"][0]=None
        act(0,0,13,5)
        self.assertEqual(calls,[("prize",0,0)])

    def test_company_rechecks_roster_unit_rice_price_and_war_objective(self):
        calls=[]
        price=[15]
        objective=[4]
        g=dict(WC3PocCompanyMenuSlot={0:1},WC3PocCompanyMenuView={0:0},
               WC3PocCompanyMenuPort={0:1},WC3PocCompanyMenuUnit={0:"original"},
               WC3PocCompanyMenuOffer=defaultdict(lambda:None),WC3PocCompanyMenuUnitPort={0:2},
               WC3PocCompanyUnit={1:"replacement",2:"second"},WC3Poc_LocalPort=lambda _:1,
               WC3Poc_FindPort=lambda *_:2,WC3PocHarborPanel={0:"home"},DialogDisplay=lambda *_:None,
               WC3PocCompanyOfferLast=9, WC3Poc_CrewAlive=lambda u,p:bool(u),
               WC3PocCompanyMenuRice={0:10},WC3Poc_BuyPrice=lambda *_:price[0],
               WC3PocCompanyMenuAttack={0:2},WC3PocCompanyMenuDefense={0:3},WC3PocAllegiance={0:1},
               WC3Poc_WarObjective=lambda _:objective[0],WC3Poc_DefensiveObjective=lambda _:3,
               WC3PocCompanyMenuQuote={0:65},WC3PocCompanyRole={1:2},WC3Poc_CompanyOutfitPrice=lambda *_:65,
               WC3PocCompanyVariant={1:7}, WC3Poc_CompanySpecial=lambda *a:not calls.append(("special",*a)),
               WC3Poc_CompanyMenuShow=lambda *a:calls.append(("show",*a)),
               WC3Poc_CompanySupply=lambda *a:calls.append(("supply",*a)),
               WC3Poc_CompanyCargoSupply=lambda *a:calls.append(("resupply cargo",*a)),WC3Poc_CompanyStoreSupply=lambda *_:None,
               WC3PocCompanyMenuRiceCarrier={0:"original ship"},WC3PocCarrier={0:"replacement ship"},
               WC3Poc_CompanyHire=lambda *_:None,WC3Poc_CompanyConvoy=lambda *_:None,
               WC3Poc_CompanyConvoyStore=lambda *_:None,WC3Poc_CompanySupplyLocal=lambda *_:True,WC3Poc_CompanyShare=lambda *a:calls.append(("share",*a)),
               WC3Poc_CompanyWarOrder=lambda *a:calls.append(("war",*a)),
               WC3Poc_CompanyFrontSupport=lambda *_:True,WC3Poc_Say=lambda *_:None,
               WC3Poc_HarborWatchOrder=lambda *_:None,WC3Poc_CompanyFit=lambda *_:None,
               WC3Poc_RouteHarborWatch=lambda *a:calls.append(("port-pin",*a)),
               WC3Poc_RouteCompany=lambda *a:calls.append(("company-pin",*a)), WC3Poc_RouteInland=lambda *_:None,
               WC3PocWatchPort={0:0}, WC3PocWatchThreat={0:None}, WC3PocWatchCaptain={0:"original"},
               WC3PocCompanyMenuFrontFaction={0:1},WC3PocCompanyMenuFrontEpoch={0:4},
               WC3PocWarEpisode={1:4},WC3PocFrontAssault={1:"live front"},
               WC3PocCompanyMenuFrontUnit={0:"live front"},
               WC3Poc_FrontRationIssue=lambda *a:calls.append(("ration",*a)),
               WC3PocCompanyMenu={0:"company menu"},WC3PocCompanyMenuButton=defaultdict(lambda:None),
               WC3PocFieldSupplyTarget=defaultdict(int), WC3PocFieldSupplyKey=defaultdict(int),
               WC3PocFieldSupplyCourier=defaultdict(lambda:None), WC3PocFrontPostX={3:91}, WC3PocFrontPostY={3:56},
               WC3Poc_FieldSupplyPickup=lambda *a:not calls.append(("pickup",*a)),
               WC3Poc_FieldSupplyDeliver=lambda *a:not calls.append(("deliver",*a)),
               WC3Poc_FieldSupplyClear=lambda *a:calls.append(("discard",*a)),
               PingMinimapForPlayer=lambda *a:calls.append(("ping",*a)),
               WC3Poc_WatchPreview=lambda *a:calls.append(("preview",*a)),
               WC3Poc_WatchStart=lambda *a:calls.append(("start",*a)),
               WC3Poc_WatchAbandon=lambda *a:calls.append(("withdraw",*a)))
        g["WC3PocWorldBoundCompany"]=defaultdict(lambda:None)
        g["WC3Poc_CompanyBoundSlot"]=lambda *_:0
        g["WC3Poc_CrewRecruitVisitor"]=lambda *_:None
        run_functions(g,[(SRC,"WC3Poc_CompanyMenuAction"),(SRC,"WC3Poc_CompanyMenuClick")])
        act=g["WC3Poc_CompanyMenuAction"]
        click=g["WC3Poc_CompanyMenuClick"]
        g["WC3PocCompanyMenuButton"][16]="load"
        click(0,0,"load")
        self.assertNotIn(("pickup",0,0,1,2,2,4,"live front"),calls)
        g["WC3PocCompanyUnit"][1]="original"
        g["WC3PocCompanyMenuButton"][16]="new load"
        click(0,0,"new load")
        click(0,0,"new load")  # Duplicate clicks cannot reopen a used button.
        self.assertEqual(sum(row[0]=="pickup" for row in calls),1)
        self.assertIn(("pickup",0,0,1,2,2,4,"live front"),calls)
        g["WC3PocFieldSupplyTarget"][0]=3
        g["WC3PocFieldSupplyKey"][0]=1
        g["WC3PocFieldSupplyCourier"][0]="original"
        act(0,0,18)
        self.assertIn(("ping",0,91,56,5.0),calls)
        act(0,0,17)
        self.assertIn(("deliver",0,0,1),calls)
        g["WC3PocFieldSupplyTarget"][0]=0
        g["WC3PocCompanyUnit"][1]="replacement"
        calls.clear()
        act(0,0,1)
        self.assertEqual(calls.pop(),("show",0,0,0,0))
        g["WC3PocCompanyUnit"][1]="original"
        act(0,0,1)
        self.assertEqual(calls.pop(),("show",0,0,1,0))
        price[0]=10
        act(0,0,1)
        self.assertEqual(calls,[("supply",0,1),("show",0,0,1,0)])
        calls.clear()
        act(0,0,5)
        self.assertEqual(calls.pop(),("show",0,0,1,0))
        objective[0]=2
        act(0,0,5)
        self.assertEqual(calls,[("war",0,1,True),("show",0,0,1,0)])
        calls.clear()
        # Same objective in a later campaign is not the action the player saw.
        g["WC3PocWarEpisode"][1]=5
        act(0,0,5)
        self.assertNotIn(("war",0,1,True),calls)
        # Campaign-specific scouts/cavalry cannot execute a stale quote;
        # independent engineer work is still allowed at the same local port.
        for variant in (6,8):
            g["WC3PocCompanyVariant"][1]=variant
            calls.clear()
            act(0,0,11)
            self.assertFalse(any(c[0]=="special" for c in calls))
        g["WC3PocCompanyVariant"][1]=7
        act(0,0,11)
        self.assertIn(("special",0,0,1,2),calls)
        g["WC3PocWarEpisode"][1]=4
        g["WC3PocCompanyVariant"][1]=8
        calls.clear()
        act(0,0,11)
        self.assertIn(("special",0,0,1,2),calls)
        g["WC3PocCompanyVariant"][1]=7
        calls.clear()
        # A different merchant hull cannot satisfy an already displayed charge.
        act(0,0,2)
        self.assertNotIn(("resupply cargo",0,0,1),calls)
        g["WC3PocCarrier"][0]="original ship"
        act(0,0,2)
        self.assertIn(("resupply cargo",0,0,1),calls)
        calls.clear()
        g["WC3PocCompanyMenuView"][0]=2
        g["WC3PocCompanyMenuOffer"][2]="replaced-share-target"
        act(0,0,2)
        self.assertEqual(calls.pop(),("show",0,0,1,0))
        g["WC3PocCompanyMenuOffer"][2]="second"
        act(0,0,2)
        self.assertEqual(calls,[("share",0,1,2),("show",0,0,1,0)])

        calls.clear()
        g["WC3PocCompanyMenuView"][0]=0
        act(0,0,12)
        self.assertEqual(calls,[("company-pin",0,0,1),("show",0,0,1,0)])
        calls.clear()
        act(0,0,13)
        self.assertEqual(calls.pop(),("show",0,0,1,5))
        g["WC3PocCompanyMenuView"][0]=5
        act(0,0,14)
        self.assertEqual(calls,[("preview",0,0,1),("show",0,0,1,5)])
        calls.clear()
        g["WC3PocCompanyMenuUnitPort"][0]=1  # The company moved since preview.
        act(0,0,13)
        self.assertEqual(calls.pop(),("show",0,0,1,5))
        g["WC3PocCompanyMenuUnitPort"][0]=2
        act(0,0,13)
        self.assertEqual(calls,[("start",0,0,1),("show",0,0,1,5)])

        calls.clear()
        g["WC3PocCompanyMenuView"][0]=6
        g["WC3PocWarEpisode"][1]=5
        act(0,0,14)
        self.assertEqual(calls,[("show",0,0,1,0)])
        g["WC3PocCompanyMenuFrontUnit"][0]="live front"
        g["WC3PocWarEpisode"][1]=4
        act(0,0,14)
        self.assertEqual(calls[-2:],[("ration",0,0,1,2),("show",0,0,1,0)])

        g["WC3PocCompanyMenuSlot"][0]=0
        g["WC3PocWatchPort"][0]=2
        g["WC3PocWatchThreat"][0]="current encounter"
        g["WC3PocCompanyMenuOffer"][13]="current encounter"
        g["WC3PocCompanyMenuView"][0]=3
        act(0,0,13)
        self.assertEqual(calls[-1],("show",0,0,0,4))
        g["WC3PocCompanyMenuView"][0]=4
        g["WC3PocWatchThreat"][0]="replacement encounter"
        act(0,0,13)
        self.assertEqual(calls[-1],("show",0,0,0,3))
        self.assertNotIn(("withdraw",0,0),calls)
        g["WC3PocCompanyMenuOffer"][13]="replacement encounter"
        act(0,0,13)
        self.assertEqual(calls[-2:],[("withdraw",0,0),("show",0,0,0,0)])

        # Campaign donation root is bound to its quoted visitor and war.
        g.update(WC3PocWorldLive=True, WC3PocCompanyMenuSlot={0:0},WC3PocCompanyMenuView={0:0},
                 WC3PocCompanyMenuSupplyFaction={0:1},WC3PocFactionSeat={1:1},
                 WC3PocCompanyMenuSupplyEpoch={0:4},WC3PocCompanyMenuSupplyGoal={0:2},
                 WC3PocFactionCampaignGoal={1:2},WC3PocCompanyMenuSupplySite={0:1},WC3PocWorldBoundSite={0:1},
                 WC3PocCompanyMenuSupplyVisitor={0:"captain"},WC3PocWorldBoundActor={0:"captain"},
                 WC3PocCompanyMenuSupplyCarrier={0:"ship"},WC3PocCarrier={0:"ship"},
                 WC3Poc_CompanyConvoy=lambda *a:calls.append(("cargo",*a)),
                 WC3Poc_CompanyConvoyStore=lambda *a:calls.append(("store",*a)))
        calls.clear()
        g["WC3PocWorldBoundSite"][0]=2
        act(0,0,6);act(0,0,7)
        self.assertFalse(any(c[0] in ("cargo","store") for c in calls))
        g["WC3PocWorldBoundSite"][0]=1
        g["WC3PocWorldBoundActor"][0]="other"
        act(0,0,7)
        self.assertFalse(any(c[0]=="store" for c in calls))
        g["WC3PocWorldBoundActor"][0]="captain"
        g["WC3PocWarEpisode"][1]=5
        act(0,0,6)
        self.assertFalse(any(c[0]=="cargo" for c in calls))
        g["WC3PocWarEpisode"][1]=4
        g["WC3PocFactionCampaignGoal"][1]=3
        act(0,0,7)
        self.assertFalse(any(c[0]=="store" for c in calls))
        g["WC3PocFactionCampaignGoal"][1]=2
        g["WC3PocCarrier"][0]="replacement"
        act(0,0,6)
        self.assertFalse(any(c[0]=="cargo" for c in calls))
        g["WC3PocCarrier"][0]="ship"
        act(0,0,6);act(0,0,7)
        self.assertEqual([c for c in calls if c[0] in ("cargo","store")],[("cargo",0,0),("store",0,0)])

        # Exercise the actual view1 renderer and click with a quoted visitor.
        buttons=[]
        visitor=["captain"]
        def add(*args):
            buttons.append(args)
            return len(buttons)
        g.update(WC3PocWorldLive=True, WC3PocWorldBoundSite={0:1}, WC3PocCompanyUnit=defaultdict(lambda:None),
                 WC3PocCompanyMenuHireSite=defaultdict(int), WC3PocCompanyMenuHireVisitor=defaultdict(lambda:None),
                 WC3PocCompanyOfferPort=defaultdict(int), WC3Poc_CrewRecruitVisitor=lambda *_:visitor[0],
                 WC3Poc_CompanyHire=lambda *a:calls.append(("hire",*a)),
                 DialogClear=lambda *_:None,DialogSetMessage=lambda *_:None,DialogAddButton=add,
                 WC3Poc_CompanyMusterLabel=lambda n:str(n), GetUnitName=str, I2S=str)
        def unused(*_):
            raise AssertionError("unexpected company view")
        for n in ("CompanyResupplyCaption CompanySupplySeat FrontRationEligible PoliticalTradeOpen WatchGold WatchTime WatchTitle WatchTrust").split():
            g.setdefault("WC3Poc_"+n,unused)
        run_functions(g,[(SRC,"WC3Poc_CompanyMenuAdd"),(SRC,"WC3Poc_CompanyMenuShow")])
        show=g["WC3Poc_CompanyMenuShow"]
        b=g["WC3PocCompanyMenuButton"]
        calls.clear()
        visitor[0]=None
        show(0,0,0,1)
        self.assertIsNone(b[1])
        visitor[0]="captain"
        show(0,0,0,1)
        old=b[1]
        visitor[0]="replacement captain"
        click(0,0,old)
        self.assertEqual(calls,[])
        old=b[1]
        g["WC3PocWorldBoundSite"][0]=2
        click(0,0,old)
        self.assertEqual(calls,[])
        ready=b[1]
        click(0,0,ready);click(0,0,ready)
        self.assertEqual(calls,[("hire",0,1)])

        # The selected company itself can locate each live inland front.
        # Exercise the real RouteInland, not a fake label or a journal.
        calls.clear()
        objective[0]=2
        g.update(GetPlayerId=int, WC3PocCompanyRations={1:8},
                 WC3PocCompanyKit={1:0}, WC3PocCompanyFieldWork={1:False},
                 WC3PocPortName={2:"attack",3:"defense",4:"new target"},
                 WC3PocFrontPostX={2:12,3:33,4:44},WC3PocFrontPostY={2:21,3:34,4:45},
                 WC3PocWorldBoundCompany={0:"company"},
                 WC3Poc_CompanyBoundSlot=lambda *_:1,
                 WC3Poc_FrontRationEligible=lambda *_:False)
        g["WC3PocCompanyUnit"][1]="company"
        run_functions(g,[(SRC.with_name("routes.j"),"WC3Poc_RouteInland")])
        show(0,0,1,0); old=b[20]
        self.assertIsNotNone(old); self.assertIsNotNone(b[23])
        g["WC3PocWarEpisode"][1]+=1
        click(0,0,old)
        self.assertFalse(calls)
        old=b[20]; objective[0]=4
        click(0,0,old)
        self.assertFalse(calls)
        click(0,0,b[23])
        self.assertEqual(calls,[("ping",0,33,34,5.0)])
        self.assertIsNone(b[20])
        show(0,0,1,0); ready=b[20]
        click(0,0,ready);click(0,0,ready)
        self.assertEqual(calls,[("ping",0,33,34,5.0),("ping",0,44,45,5.0)])

    def test_survey_abandon_requires_current_exact_hull_and_course(self):
        calls=[]
        next_port=[5]
        g=dict(WC3PocSurveyCourse={0:1},WC3Poc_SurveyNext=lambda _:next_port[0],
               WC3PocDockSlot={0:2},WC3PocSurveyKey={0:2},WC3PocSurveyHull={0:"old"},
               WC3PocDockSurveyCourse={0:1},WC3PocDockSurveySerial={0:1},WC3PocSurveySerial={0:1},WC3PocDockSurveyNext={0:5},WC3PocDockSurveyHull={0:"old"},
               WC3Poc_SurveyCancel=lambda *a:calls.append(("cancel",*a)),
               WC3Poc_SurveyCheck=lambda *a:calls.append(("check",*a)),
               WC3Poc_SurveyHullValid=lambda *_:True,WC3Poc_PoliticalTradeOpen=lambda *_:True,
               WC3Poc_RoutePing=lambda *a:calls.append(("pin",*a)),
               WC3PocDockShip={0:"old"},WC3PocShip={2:"old"},WC3Poc_ShipSelect=lambda *_:True,
               WC3PocWorldRole={2:3},WC3PocWorldYard=3,WC3PocWorldBoundSite={0:2},WC3Poc_LocalPort=lambda _:6,
               WC3Poc_SurveyStart=lambda *a:calls.append(("start",*a)), WC3Poc_SurveyGold=lambda *_:30, WC3PocDockSurveyGold={0:30}, WC3Poc_Say=lambda *_:None)
        run_functions(g,[(SRC,"WC3Poc_DockSurveyAction")])
        act=g["WC3Poc_DockSurveyAction"]
        self.assertEqual(act(0,0,3,6),7)
        self.assertEqual(calls,[])
        next_port[0]=6
        self.assertEqual(act(0,0,5,7),6)
        self.assertEqual(calls,[])
        next_port[0]=5
        g["WC3PocSurveySerial"][0]=2
        act(0,0,5,7) # Restarted on the same ship, at the same stage.
        self.assertEqual(calls,[])
        g["WC3PocDockSurveySerial"][0]=2
        act(0,0,5,7)
        self.assertEqual(calls,[("cancel",0)])
        calls.clear()
        g["WC3PocSurveyHull"][0]="new"
        act(0,0,2,6)
        self.assertEqual(calls,[])

        # A second ship's helm cannot record the first ship's arrival.
        g["WC3PocSurveyHull"][0]="old"
        g["WC3PocDockSlot"][0]=3
        g["WC3PocDockShip"][0]="new"
        act(0,0,2,6)
        act(0,0,5,7)
        self.assertEqual(calls,[])
        # A captain ashore at the original shipyard can close a lost-hull
        # order without spending anything or advancing the route.
        g["WC3PocDockSlot"][0]=0
        g["WC3PocDockShip"][0]=None
        act(0,0,2,6)
        self.assertEqual(calls,[])
        self.assertEqual(act(0,0,3,6),7)
        g["WC3Poc_LocalPort"]=lambda _:1
        act(0,0,5,7)
        self.assertEqual(calls,[])
        g["WC3Poc_LocalPort"]=lambda _:6
        act(0,0,5,7)
        self.assertEqual(calls,[("cancel",0)])
        calls.clear()
        g["WC3PocDockSlot"][0]=2
        g["WC3PocDockShip"][0]="old"

        # Changing a commission invalidates the price shown on an unopened course.
        g["WC3PocSurveyCourse"][0]=0
        g["WC3PocDockSurveyCourse"][0]=0
        g["WC3PocDockSurveyGold"][0]=20
        act(0,0,1,6)
        self.assertNotIn(("start",0,0,1),calls)
        g["WC3PocDockSurveyGold"][0]=30
        act(0,0,1,6)
        self.assertIn(("start",0,0,1),calls)

    def test_research_preview_and_commit_recheck_school_gate_and_price(self):
        calls=[]
        gold=[75]
        port=[2]
        block=[0]
        g=dict(WC3PocWorldLive=False,WC3Poc_SchoolVisitReady=lambda *_: True, WC3Poc_SchoolMark=lambda *a:calls.append(("mark",*a)), WC3Poc_StudyMarkDestination=lambda *a:calls.append(("destination",*a)), WC3PocBranchStudyDone=defaultdict(bool),WC3PocResearchMenuSelected={0:0},WC3Poc_LocalPort=lambda _:port[0],
               WC3Poc_FaithMenuAction=lambda *_:-10,
               udg_Date={0:1660},WC3PocCivicSchool={2:2,3:1},WC3PocHarborPanel={0:"home"},
               DialogDisplay=lambda *_:None, WC3PocResearchMenuPort={0:2},
               WC3PocBranchStudyCount=10,WC3PocBranchStudyPort={4:2},
               WC3Poc_BranchStudyBlock=lambda *_:block[0],WC3Poc_BranchStudyLocalPrice=lambda *_:gold[0],
               WC3PocResearchMenuGold={0:70},WC3PocResearchMenuLumber={0:10},
               WC3PocBranchStudyLumber={4:10},WC3Poc_PoliticalTradeOpen=lambda *_:True,
               WC3Poc_CivicStudyLocalPrice=lambda *_:gold[0],WC3PocTechLumber={2:10},
               WC3Poc_CivicStudy=lambda *a:calls.append(("civic",*a)),
               WC3Poc_StudyBranch=lambda *a:calls.append(("branch",*a)),
               WC3Poc_ResearchMenuShow=lambda *a:calls.append(("show",*a)))
        run_functions(g,[(SRC,"WC3Poc_ResearchMenuAction")])
        act=g["WC3Poc_ResearchMenuAction"]
        act(0,0,4)
        self.assertEqual(calls.pop(),("show",0,0,4))
        g["WC3PocResearchMenuSelected"][0]=4
        act(0,0,20)
        self.assertEqual(calls.pop(),("show",0,0,0))
        gold[0]=70
        block[0]=6
        act(0,0,20)
        self.assertEqual(calls.pop(),("show",0,0,0))
        block[0]=0
        act(0,0,20)
        self.assertEqual(calls,[("branch",0,2,4),("show",0,0,0)])
        calls.clear()
        act(0,0,23)
        self.assertEqual(calls,[("mark",0,2),("show",0,0,4)])
        calls.clear()
        g["WC3PocBranchStudyDone"][4]=True
        act(0,0,20)
        self.assertEqual(calls,[("branch",0,2,4),("show",0,0,4)])
        calls.clear()
        act(0,0,17)
        self.assertEqual(calls,[("destination",0,0,4),("show",0,0,4)])
        calls.clear()
        g["WC3PocResearchMenuSelected"][0]=-3
        port[0]=3
        act(0,0,20)
        self.assertEqual(calls.pop(),("show",0,0,0))
        port[0]=2
        act(0,0,20)
        self.assertEqual(calls,[("civic",0,2),("show",0,0,0)])

    def test_council_bank_uses_exact_port_and_amount_and_works_quote(self):
        calls=[]
        p=[2]
        gold=[123]
        works=[75]
        g=dict(WC3Poc_LocalPort=lambda _:p[0],WC3PocCouncilMenuView={0:1},
               WC3PocOfficeTurnover={2:0},WC3PocCouncilMenuTurnover={0:0},WC3PocOfficeCompanion={2:0},
               WC3PocCouncilMenuOfficeCrew={0:0},WC3PocCrewCount=4,WC3PocCouncilMenuCandidate={},WC3PocCrewUnit={},
               WC3PocCivicWoodActor={},WC3PocCouncilMenuWoodActor={},WC3PocCouncilMenuWood={},
               WC3Poc_OfficeAppoint=lambda *_:True,WC3Poc_OfficeRelease=lambda *_:None,
               WC3Poc_Say=lambda *_:None,
               WC3Poc_CivicRebuildWoodExact=lambda *_:None,WC3Poc_CivicCanRebuild=lambda *_:True,
               WC3Poc_CivicSelectedTimber=lambda *_:None, WC3Poc_CivicTimberActor=lambda *_:None,
               WC3PocCouncilMenuAmount={0:0},WC3PocCouncilMenuPort={0:2},
               WC3PocCouncilMenuLevel={0:1},WC3PocCivicSavings={2:7000,3:0},
               WC3PocCouncilGranaryPort={},WC3PocCouncilGranaryOwner={},WC3PocCouncilGranaryRepair={},
               WC3PocPoliticalOwner={2:1},WC3PocPortRepairUntil={2:0},
               WC3Poc_CivicGranary=lambda *a:calls.append(("granary",*a)),
               GetPlayerState=lambda *_:gold[0],PLAYER_STATE_RESOURCE_GOLD=1,
               IMinBJ=min,WC3PocHarborPanel={0:"home"},DialogDisplay=lambda *_:None,
               WC3PocCivicLevel={2:1},WC3PocCivicGood={2:1},WC3PocCouncilMenuGold={0:60},
               WC3Poc_SponsorWorksPrice=lambda *_:works[0],WC3Poc_PoliticalTradeOpen=lambda *_:True,
               WC3PocCouncilMenuPublicGold={0:8},WC3PocPolityFormRepairGold={1:9},WC3PocCommonwealthForm={0:1},
               WC3Poc_CouncilMenuShow=lambda *a:calls.append(("show",*a)),
               WC3Poc_CivicBank=lambda *a:calls.append(("bank",*a)),
               WC3Poc_CivicImprove=lambda *a:calls.append(("improve",*a)),
               WC3Poc_CivicRebuildPublic=lambda *a:calls.append(("public",*a)),
               WC3Poc_CivicRebuild=lambda *_:None,WC3Poc_CivicRebuildStore=lambda *_:None,
               WC3Poc_OccupationPolicy=lambda *_:None,WC3Poc_GrainPolicy=lambda *_:None,
               WC3Poc_CivicPublicRepairOrder=lambda *_:None,WC3Poc_CivicClaim=lambda *_:None,
               WC3Poc_CivicCollect=lambda *_:None,WC3Poc_CivicBoard=lambda *_:None,
               WC3Poc_FinanceStatement=lambda *_:None)
        run_functions(g,[(SRC,"WC3Poc_CouncilMenuAction")])
        act=g["WC3Poc_CouncilMenuAction"]
        act(0,0,4)
        self.assertEqual(calls.pop(),("show",0,0,1,123))
        g["WC3PocCouncilMenuAmount"][0]=123
        gold[0]=122
        act(0,0,7)
        self.assertEqual(calls.pop(),("show",0,0,1,123))
        gold[0]=123
        p[0]=3
        act(0,0,7)
        self.assertEqual(calls.pop(),("show",0,0,0,0))
        p[0]=2
        act(0,0,7)
        self.assertEqual(calls,[("bank",0,2,123,True),("show",0,0,1,0)])
        calls.clear()
        g["WC3PocCouncilMenuView"][0]=3
        act(0,0,1)
        self.assertEqual(calls.pop(),("show",0,0,3,123))
        works[0]=60
        act(0,0,1)
        self.assertEqual(calls,[("improve",0,2),("show",0,0,3,123)])
        calls.clear()
        act(0,0,4)
        self.assertEqual(calls.pop(),("show",0,0,3,123))
        g["WC3PocPolityFormRepairGold"][1]=8
        act(0,0,4)
        self.assertEqual(calls,[("public",0,2),("show",0,0,3,123)])
        calls.clear()
        act(0,0,12)
        self.assertEqual(calls.pop(),("show",0,0,6,123))
        g["WC3PocCouncilMenuView"][0]=6
        act(0,0,2)
        self.assertEqual(calls.pop(),("show",0,0,3,123))
        g["WC3PocCouncilMenuView"][0]=3
        act(0,0,12)
        g["WC3PocCouncilMenuView"][0]=6
        g["WC3PocPoliticalOwner"][2]=3
        act(0,0,1)
        self.assertNotIn(("granary",0,0,2),calls)
        g["WC3PocCouncilMenuView"][0]=3
        act(0,0,12)
        g["WC3PocCouncilMenuView"][0]=6
        act(0,0,1)
        self.assertEqual(calls[-2:],[("granary",0,0,2),("show",0,0,3,123)])
        act(0,0,1)
        self.assertEqual(calls.count(("granary",0,0,2)),1)
        calls.clear()
        g["WC3PocCouncilMenuView"][0]=4
        g["WC3Poc_OfficeAppoint"]=lambda *a:calls.append(("appoint",*a)) or True
        g["WC3PocCouncilMenuCandidate"][1]="candidate"
        g["WC3PocCrewUnit"][1]="replacement"
        act(0,0,1)
        self.assertEqual(calls.pop(),("show",0,0,4,123))
        g["WC3PocCrewUnit"][1]="candidate"
        g["WC3PocOfficeTurnover"][2]=1
        act(0,0,1)
        self.assertEqual(calls.pop(),("show",0,0,4,123))
        g["WC3PocCouncilMenuTurnover"][0]=1
        act(0,0,1)
        self.assertEqual(calls,[("appoint",0,2,1),("show",0,0,4,123)])
        calls.clear()
        g["WC3PocCouncilMenuView"][0]=3
        g["WC3PocCivicWoodActor"][0]="neutral council"
        g["WC3Poc_CivicSelectedTimber"]=lambda *_:"exact timber"
        g["WC3Poc_CivicTimberActor"]=lambda *_:"bound visitor"
        g["WC3Poc_CivicRebuildWoodExact"]=lambda *a:calls.append(("physical",*a))
        act(0,0,11)
        self.assertEqual(g["WC3PocCouncilMenuWoodActor"][0],"bound visitor")
        self.assertEqual(g["WC3PocCouncilMenuWood"][0],"exact timber")
        g["WC3PocCouncilMenuView"][0]=5
        act(0,0,1)
        self.assertIn(("physical",0,2,"bound visitor","exact timber"),calls)

    def test_diplomacy_rejects_changed_counterparty_and_preserves_clause(self):
        calls=[]
        g=dict(WC3PocDiplomacyView={0:2},WC3Poc_LocalPort=lambda _:3,WC3PocAllegiance={0:1},
               WC3Poc_PolityMenuAction=lambda *_:4,
               WC3PocHarborPanel={0:"home"},DialogDisplay=lambda *_:None,
               WC3PocDiplomacyPort={0:3},WC3PocPoliticalOwner={3:4},WC3PocDiplomacyOwner={0:2},
               WC3PocDiplomacyFaction={0:1},WC3PocCoastalWar={1:0},WC3PocDiplomacyRival={0:0},
               WC3Poc_AllyOf=lambda _:0,WC3PocDiplomacyAlly={0:0},ModuloInteger=lambda a,b:a%b,
               WC3Poc_PoliticsBoard=lambda *_:None,WC3Poc_ChooseOrigin=lambda *_:None,
               WC3Poc_JoinCommission=lambda *_:None,WC3Poc_ResignCommission=lambda *_:None,
               WC3Poc_AccordTerm=lambda *a:calls.append(("accord",*a)) or True,
               WC3Poc_AllianceSign=lambda *_:None,WC3Poc_AllianceRenew=lambda *_:None,
               WC3Poc_AllianceWithdraw=lambda *_:None,WC3Poc_PetitionWar=lambda *_:None,
               WC3Poc_PeaceTerms=lambda *a:calls.append(("peace",*a)),
               WC3Poc_LetterIssue=lambda *_:None, WC3Poc_FortifyPort=lambda *_:None,
               WC3Poc_WarBrief=lambda *_:None,WC3Poc_LetterStatus=lambda *_:None,
               WC3Poc_Say=lambda *_:None,WC3Poc_DiplomacyShow=lambda *a:calls.append(("show",*a)))
        def show(p,i,view):
            g["WC3PocDiplomacyView"][i]=view
            calls.append(("show",p,i,view))
        g.update(WC3Poc_DiplomacyShow=show, WC3PocWarEpisode={1:5},
                 WC3PocDiplomacyEpisode={0:5}, WC3PocDiplomacyPendingView={},
                 WC3PocDiplomacyPendingAction={}, WC3PocDiplomacyPendingLabel={},
                 WC3PocDiplomacyOriginSite={},WC3PocDiplomacyOriginActor={},
                 WC3PocDiplomacyLabel=defaultdict(str),
                 WC3Poc_SovereigntyRead=lambda *a:calls.append(("authority",*a)))
        g["WC3Poc_OpenOriginalDiplomacy"] = lambda p:calls.append(("original diplomacy",p))
        g["WC3Poc_OriginalInvitation"] = lambda p:calls.append(("invitation",p))
        g["WC3Poc_OriginalAccessionClick"] = lambda *a:calls.append(("accession",*a))
        g["WC3Poc_CoastOffer"]=lambda *_:0
        g["WC3Poc_CoastCommit"]=lambda *_:False
        g["WC3Poc_WorldOriginReady"]=lambda *_:False
        g.update(GetPlayerId=int, Player=int, PLAYER_SLOT_STATE_PLAYING=1,
                 GetPlayerSlotState=lambda p: int(p != 3), WC3PocWorldCouncil=4,
                 WC3PocWorldRole={5:4}, WC3PocWorldPort={5:3},
                 WC3Poc_OriginalRelationCommit=lambda *a:calls.append(("relation",*a)))
        run_functions(g,[(SRC,"WC3Poc_OriginalRelationTarget"),(SRC,"WC3Poc_OriginalRelationReady"),(SRC,"WC3Poc_DiplomacyAction")])
        act=g["WC3Poc_DiplomacyAction"]
        act(0,0,4)
        self.assertEqual(calls.pop(),("show",0,0,2))
        g["WC3PocPoliticalOwner"][3]=2
        act(0,0,4)  # Preview only.
        self.assertEqual(calls,[("show",0,0,53)])
        act(0,0,2)  # Cancel does not renew the non-aggression accord.
        self.assertEqual(calls[-1],("show",0,0,2))
        act(0,0,4)
        g["WC3PocPoliticalOwner"][3]=5
        act(0,0,1)
        self.assertFalse(any(row[0]=="accord" for row in calls))
        g["WC3PocPoliticalOwner"][3]=2
        act(0,0,4)
        act(0,0,1)
        self.assertEqual(calls[-2:],[("accord",0,0,3,2,True),("show",0,0,2)])
        calls.clear()
        available=[True]
        g.update(WC3PocWorldBoundSite={0:5},WC3PocWorldBoundActor={0:"starter"},
                 WC3Poc_WorldOriginReady=lambda p,i,site,actor: available[0] and (p,i,site,actor)==(0,0,5,"starter"),
                 WC3Poc_ChooseOrigin=lambda *a:calls.append(("origin",*a)))
        g["WC3PocDiplomacyView"][0]=62
        act(0,0,2)
        self.assertEqual(calls,[("show",0,0,53)])
        available[0]=False
        act(0,0,1)
        self.assertEqual(calls,[("show",0,0,53)])
        self.assertEqual(g["WC3PocDiplomacyPendingAction"][0],0)
        available[0]=True
        g["WC3PocDiplomacyView"][0]=62
        act(0,0,2)
        act(0,0,2)
        self.assertEqual(calls[-2:],[("show",0,0,53),("show",0,0,62)])
        act(0,0,2)
        act(0,0,1)
        self.assertEqual(calls[-2:],[("show",0,0,53),("origin",0,2)])
        g["WC3Poc_WorldOriginReady"]=lambda *_:True
        g["WC3PocDiplomacyView"][0]=62
        act(0,0,1)
        g["WC3PocWorldBoundActor"][0]="replacement"
        act(0,0,1)
        self.assertEqual([row for row in calls if row[0]=="origin"],[("origin",0,2)])
        self.assertIsNone(g["WC3PocDiplomacyOriginActor"][0])
        # Exact current council opens the original faction decision. No second
        # diplomacy ledger, no mutation before explicitly choosing a target.
        calls.clear()
        def bind_relation():
            g["WC3PocWorldBoundActor"][0] = "starter"
            g["WC3PocDiplomacyOriginSite"][0] = 5
            g["WC3PocDiplomacyOriginActor"][0] = "starter"
            g["WC3PocDiplomacyView"][0] = 63
        bind_relation()
        act(0,0,1)
        self.assertEqual(calls,[ ("show",0,0,64) ])
        act(0,0,1)  # self not eligible
        act(0,0,4)  # absent human slot not eligible
        self.assertEqual(len(calls),1)
        act(0,0,2)
        self.assertEqual(calls[-1],("relation",0,1,13))
        act(0,0,3)  # origin consumed, cannot replay a sibling choice
        self.assertEqual(len(calls),2)
        bind_relation()
        act(0,0,2)
        g["WC3PocWorldBoundActor"][0]="foreign visitor"
        act(0,0,8)
        self.assertEqual(calls[-1],("show",0,0,65))
        bind_relation()
        act(0,0,2)
        act(0,0,8)
        self.assertEqual(calls[-1],("relation",0,7,14))



        calls.clear()
        g["WC3PocDiplomacyView"][0]=3
        g["WC3PocCoastalWar"][1]=4
        act(0,0,2)
        self.assertEqual(calls.pop(),("show",0,0,3))
        g["WC3PocDiplomacyRival"][0]=4
        act(0,0,2)
        g["WC3PocWarEpisode"][1]=6  # Same rival, different war.
        act(0,0,1)
        self.assertFalse(any(row[0]=="peace" for row in calls))
        g["WC3PocDiplomacyEpisode"][0]=6
        act(0,0,2)
        act(0,0,1)
        self.assertEqual(calls[-2:],[("peace",0,0,3,1),("show",0,0,3)])
        g["WC3PocDiplomacyView"][0]=0
        act(0,0,8)
        self.assertEqual(calls[-2:],[("authority",0,3),("show",0,0,0)])

        g.update(WC3PocCoastSerial=5, WC3PocDiplomacyCoastSerial={}, WC3PocDiplomacyCoastAction={},
                 WC3Poc_CoastOffer=lambda *_:2,
                 WC3Poc_CoastCommit=lambda *a:calls.append(("coast",*a)))
        calls.clear()
        act(0,0,9)
        act(0,0,1)
        self.assertEqual(calls,[("show",0,0,60),("show",0,0,61)])
        act(0,0,2)
        self.assertEqual(calls[-1],("show",0,0,60))
        act(0,0,1)
        g["WC3PocPoliticalOwner"][3]=5
        act(0,0,1)
        self.assertFalse(any(row[0]=="coast" for row in calls))
        g["WC3PocPoliticalOwner"][3]=2
        act(0,0,1)
        act(0,0,1)
        self.assertEqual(calls[-2:],[("coast",0,0,3,2,5),("show",0,0,60)])

    def test_polity_previews_founding_and_rechecks_return_and_form(self):
        calls=[]
        g=dict(WC3PocFreePort={0:2},WC3PocCommonwealthMember={0:3},WC3PocCommonwealthForm={0:1},
               WC3PocDiplomacyCapital={0:2},WC3PocDiplomacyMember={0:3},WC3PocDiplomacyForm={0:1},
               WC3PocCommonwealthTreasury={0:11},WC3PocDiplomacyTreasury={0:10},
               WC3PocPolityFormCount=3,WC3Poc_Say=lambda *_:None,
               WC3Poc_FreePortAction=lambda *a:calls.append(("port",*a)),
               WC3Poc_CommonwealthFederate=lambda *_:None,WC3Poc_RecognitionSign=lambda *_:None,
               WC3Poc_CommonwealthStatus=lambda *_:None,WC3Poc_CommonwealthFound=lambda *a:calls.append(("found",*a)),
               WC3Poc_CommonwealthAmend=lambda *a:calls.append(("amend",*a)),
               WC3Poc_CommonwealthSecede=lambda *a:calls.append(("release",*a)),
               WC3Poc_CommonwealthRelief=lambda *_:None,WC3Poc_CommonwealthRiceTransfer=lambda *_:None,
               WC3Poc_CommonwealthRiceOrders=lambda *a:calls.append(("rice",*a)))
        run_functions(g,[(SRC,"WC3Poc_PolityMenuAction")])
        act=g["WC3Poc_PolityMenuAction"]
        self.assertEqual(act(0,0,4,2,2),8)
        self.assertEqual(act(0,0,8,2,1),4)
        self.assertEqual(calls,[])
        g["WC3PocCommonwealthTreasury"][0]=10
        act(0,0,8,2,1)
        self.assertEqual(calls.pop(),("port",0,0,2,2))
        g["WC3PocCommonwealthMember"][0]=5
        self.assertEqual(act(0,0,9,3,1),4)
        self.assertEqual(calls,[])
        g["WC3PocCommonwealthMember"][0]=3
        self.assertEqual(act(0,0,4,2,7),7)
        act(0,0,7,2,2)
        self.assertEqual(calls.pop(),("amend",0,0,2,2))
        self.assertEqual(act(0,0,10,0,4),10)
        self.assertEqual(calls.pop(),("rice",0,0,0,False))

    def test_faith_leaving_requires_confirmation_and_stale_support_price_is_rejected(self):
        calls=[]
        g=dict(WC3PocResearchMenuPort={0:3},WC3PocFaith={0:1},WC3PocFaithHost={3:1},
               WC3PocFaithMenuAffiliation={0:1},WC3PocFaithMenuHost={0:1},
               WC3PocAllegiance={0:2},WC3PocFaithMenuFaction={0:2},
               WC3PocFaithSupport={0:1},WC3PocFaithMenuTier={0:0},ModuloInteger=lambda a,b:a%b,
               WC3Poc_FaithPersonal=lambda *a:calls.append(("personal",*a)),
               WC3Poc_FaithGrant=lambda *a:calls.append(("grant",*a)),
               WC3Poc_FaithCivic=lambda *_:None,WC3Poc_FaithHistoryRead=lambda *_:None,
               WC3Poc_FaithBoard=lambda *_:None)
        g["WC3Poc_SchoolFundOpen"]=lambda *_:False
        g["WC3Poc_SchoolFundOffer"]=lambda *_:False
        run_functions(g,[(SRC,"WC3Poc_FaithMenuAction")])
        act=g["WC3Poc_FaithMenuAction"]
        self.assertEqual(act(0,0,-10,3,3),-11)
        self.assertEqual(act(0,0,-11,3,15),-10)
        self.assertEqual(act(0,0,-10,3,4),-10)
        self.assertEqual(calls,[])
        g["WC3PocFaithMenuTier"][0]=1
        act(0,0,-10,3,4)
        self.assertEqual(calls.pop(),("personal",0,0,3,4))
        g["WC3PocFaith"][0]=2
        act(0,0,-11,3,3)
        self.assertEqual(calls,[])
        g["WC3PocFaith"][0]=1
        act(0,0,-11,3,3)
        self.assertEqual(calls.pop(),("personal",0,0,3,3))
        act(0,0,-10,3,8)
        self.assertEqual(calls.pop(),("grant",0,0,3,2,False))

    def test_council_faith_uses_visible_research_dialog_without_school_access(self):
        calls=[]
        g=dict(WC3PocWorldLive=True, WC3PocWorldCouncil=4, WC3PocWorldBoundSite={0:1},
               WC3PocWorldRole={1:4}, WC3PocResearchMenu={0:"faith-dialog"},
               WC3PocResearchMenuSelected={0:0}, WC3PocResearchMenuPort={},
               WC3PocResearchMenuButton=defaultdict(lambda:None),WC3PocResearchMenuGold={},WC3PocResearchMenuLumber={},
               WC3Poc_LocalPort=lambda _:3,WC3PocCivicSchool={3:2},udg_Date={0:1660},
               WC3PocFaith={0:0},WC3PocFaithHost={3:1},WC3PocAllegiance={0:0},WC3PocFaithSupport={0:0},
               WC3PocFaithMenuAffiliation={},WC3PocFaithMenuHost={},WC3PocFaithMenuTier={},WC3PocFaithMenuFaction={},
               WC3PocFaithName={1:"Community"},WC3PocFactionSeat=defaultdict(int),WC3PocFreePort={0:0},
               WC3Poc_CommonwealthGoverns=lambda *_:False, WC3Poc_SchoolFundOffer=lambda *_:False,
               DialogClear=lambda *a:calls.append(("clear",*a)),DialogSetMessage=lambda *a:calls.append(("title",*a)),
               DialogAddButton=lambda d,label,shortcut:label,DialogDisplay=lambda *a:calls.append(("display",*a)),
               WC3Poc_FaithPersonal=lambda *a:calls.append(("join",*a)),WC3Poc_Say=lambda *_:None,
               I2S=str,ModuloInteger=lambda a,b:a%b)
        for name in ("CivicStudyNotice","SchoolFundCredit","CivicStudyLocalPrice","PoliticalTradeOpen",
                     "BranchStudyLocalPrice","BranchStudyInspect","BranchStudyBlock","BranchStudyStatus","SchoolVisitReady","SchoolLocation","SchoolMark","StudyDestination","StudyMarkDestination",
                     "FaithGrant","FaithCivic","FaithHistoryRead","FaithBoard","SchoolFundOpen","CivicStudy","StudyBranch"):
            g["WC3Poc_"+name]=lambda *_:self.fail("Unexpected school/grant action in council visit")
        run_functions(g,[(SRC,"WC3Poc_ResearchMenuAdd"),(SRC,"WC3Poc_FaithMenuShow"),
                         (SRC,"WC3Poc_FaithMenuAction"),(SRC,"WC3Poc_ResearchMenuShow"),(SRC,"WC3Poc_ResearchMenuAction")])
        g["WC3Poc_ResearchMenuShow"](0,0,-10)
        self.assertEqual(g["WC3PocResearchMenuSelected"][0],-10)
        self.assertEqual(g["WC3PocResearchMenuPort"][0],3)
        self.assertIn(("display",0,"faith-dialog",True),calls)
        self.assertIsNone(g["WC3PocResearchMenuButton"][21])
        self.assertIsNotNone(g["WC3PocResearchMenuButton"][22])
        self.assertIn("Community",g["WC3PocResearchMenuButton"][1])
        calls.clear();g["WC3Poc_ResearchMenuAction"](0,0,1)
        self.assertIn(("join",0,0,3,1),calls)
        calls.clear();g["WC3Poc_ResearchMenuAction"](0,0,21)
        self.assertEqual(calls,[])
        g["WC3PocResearchMenuSelected"][0]=0
        g["WC3Poc_ResearchMenuAction"](0,0,19)
        self.assertEqual(calls,[])
        # A genuine school retains its research back link.
        g["WC3PocWorldRole"][1]=5
        g["WC3Poc_ResearchMenuShow"](0,0,-10)
        self.assertIsNotNone(g["WC3PocResearchMenuButton"][21])
