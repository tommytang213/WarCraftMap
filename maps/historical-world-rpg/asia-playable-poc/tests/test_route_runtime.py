from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src/routes.j"


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.messages, self.pings = [], []
        self.cmd, self.war, self.captive = "-route front", 3, True
        self.loaded = set()
        self.owners = {"guard": 0, "other guard": 1}
        self.s = {
            "WC3PocCurrentBranch": defaultdict(int), "WC3PocCurrentStory": defaultdict(int),
            "WC3PocStoryTraveler": defaultdict(lambda: None), "WC3PocStoryDestination": {3: 9}, "WC3PocDispatchActive": defaultdict(int),
            "WC3PocEscortAssignment": defaultdict(int), "WC3PocImportEscortCaptain": defaultdict(int),
            "WC3PocImportShip": {2:"convoy"}, "WC3Poc_ImportLive": lambda u:u=="convoy",
            "WC3Poc_ImportEscortValid": lambda n:n==2,
            "GetUnitX": lambda _: -4890.0, "GetUnitY": lambda _: -7100.0,
            "WC3PocHarborWatchPort": defaultdict(int),
            "WC3PocHarborWatchKey": defaultdict(int),
            "WC3PocHarborWatchCompany": defaultdict(lambda: None),
            "WC3PocCompanyUnit": defaultdict(lambda: None, {1: "guard", 9: "other guard"}),
            "WC3Poc_CrewAlive": lambda u, p: self.owners.get(u) == p,
            "IsUnitLoaded": lambda u: u in self.loaded,
            "WC3PocExploreActive": defaultdict(int), "WC3PocAllegiance": {0: 1}, "WC3PocPortCount": 11,
            "WC3PocFrontPostX": {3: 1232.0}, "WC3PocFrontPostY": {3: -4880.0},
            "WC3PocPortName": {1: "Guangzhou", 3: "Wenzhou", 9: "Haojing"},
            "WC3PocCaptiveBroker": {0: 9}, "WC3PocCaptiveEscort": {0: "escort"},
            "WC3PocPortX": {1: -6000.0}, "WC3PocPortY": {1: -7440.0},
            "WC3PocExploreCharted": defaultdict(int),
            "WC3PocPortBerthX": {1: -6000.0, 9: -4304.0}, "WC3PocPortBerthY": {1: -7600.0, 9: -10096.0},
            "GetTriggerPlayer": lambda: 0, "GetPlayerId": lambda p: p,
            "GetEventPlayerChatString": lambda: self.cmd,
            "GetUnitName": lambda unit: unit, "WC3Poc_UsesBerth": lambda unit: unit == "escort",
            "WC3Poc_WarObjective": lambda faction: self.war if faction else 0,
            "WC3Poc_CaptiveAboard": lambda p, i: self.captive,
            "WC3Poc_Say": lambda p, message: self.messages.append((p, message)),
            "PingMinimapForPlayer": lambda *args: self.pings.append(args),
            "SubString": lambda s, a, b: s[a:b], "I2S": str, "S2I": int, "StringLength": len,
            "IMaxBJ": max, "WC3Poc_ExploreNextPort": lambda *_: 0,
        }
        self.s["WC3Poc_RouteFreightReturn"] = lambda *_: None  # Exercised with bonded cargo in the merchant fixture.
        self.closed = set()
        self.illicit = False
        for suffix in ("DispatchTo", "DispatchGood", "DispatchLots", "DispatchDeadline", "DispatchCarrier", "Carrier", "Cargo"):
            self.s["WC3Poc"+suffix] = defaultdict(int)
        self.s["WC3PocPortX"][3] = 896.0
        self.s["WC3PocPortY"][3] = -4608.0
        self.s.update(WC3PocCouncilRounds=12, GetUnitTypeId=lambda u:int(u in self.owners),
                      GetOwningPlayer=self.owners.get, GetWidgetLife=lambda _:30.,
                      WC3Poc_HasIllicitPrefix=lambda *args:self.illicit,
                      WC3Poc_MarketClosedMessage=lambda p,n:"Port closed.",
                      WC3Poc_PoliticalTradeOpen=lambda p,n:n not in self.closed)
        self.s.update(WC3PocCoastalWar=defaultdict(int), WC3PocFactionCampaignGoal=defaultdict(int),
                      WC3PocPoliticalOwner=defaultdict(int), WC3PocFrontStage=defaultdict(int))
        self.s["WC3Poc_SurveyNext"] = lambda *_: 0
        self.s["WC3Poc_SurveyHullValid"] = lambda *_: False
        run_functions(self.s, [(SRC.with_name("politics.j"), "WC3Poc_DefensiveObjective")])
        run_functions(self.s, [(SRC, "WC3Poc_" + n) for n in
                               ("RoutePing","RouteFreightDelivery","RouteStory","RouteStartingHarbor","RouteInland","RouteHarborWatch","RouteCompany","RoutesChat")])

    def test_story_pin_uses_exact_owned_traveler_and_never_closes_the_story(self):
        self.cmd = "-route story"
        s = self.s
        query = s["WC3Poc_RoutesChat"]
        query()
        self.assertIn("No committed story", self.messages[-1][1])
        self.owners["escort"] = 0
        s["WC3PocCurrentStory"][0] = 2
        s["WC3PocCurrentBranch"][0] = 3
        s["WC3PocStoryTraveler"][0] = "escort"
        query()
        self.assertEqual(self.pings, [(0, -4304.0, -10096.0, 5.0)])
        self.owners["escort"] = 1
        query()
        self.assertIn("local contact", self.messages[-1][1])
        self.owners["escort"] = 0
        s["GetWidgetLife"] = lambda _: 0.0
        query()
        self.assertEqual(len(self.pings), 1)
        self.assertEqual((s["WC3PocCurrentStory"][0], s["WC3PocCurrentBranch"][0],
                          s["WC3PocStoryTraveler"][0]), (2, 3, "escort"))

    def test_front_marks_post_not_port_or_berth(self):
        self.s["WC3Poc_RoutesChat"]()
        self.assertEqual(self.pings, [(0, 1232.0, -4880.0, 5.0)])
        self.war = 0
        self.s["WC3Poc_RoutesChat"]()
        self.assertEqual(len(self.pings), 1)

    def test_defense_pin_marks_incoming_front_not_our_offensive_post(self):
        s = self.s
        s["WC3PocCoastalWar"].update({1: 2, 2: 1})
        s["WC3PocFactionCampaignGoal"].update({1: 3, 2: 9})
        s["WC3PocPoliticalOwner"].update({3: 2, 9: 1})
        s["WC3PocFrontPostX"][9], s["WC3PocFrontPostY"][9] = -4380.0, -9400.0
        query = s["WC3Poc_RoutesChat"]
        query()
        self.cmd = "-route defense"
        query()
        self.assertEqual(self.pings, [(0,1232.0,-4880.0,5.0), (0,-4380.0,-9400.0,5.0)])
        s["WC3PocFrontStage"][2] = 4
        query()
        s["WC3PocFrontStage"][2] = 2
        s["WC3PocPoliticalOwner"][9] = 2
        query()
        s["WC3PocPoliticalOwner"][9] = 1
        s["WC3PocCoastalWar"][2] = 0
        query()
        self.assertEqual(len(self.pings), 2)
        self.assertEqual(s["WC3PocFactionCampaignGoal"][2], 9)

    def test_clicking_actual_defense_pin_rechecks_front_and_never_issues_orders(self):
        s = self.s
        redraws = []
        s.update(WC3PocRecordsView={0:4}, WC3PocRecordsPage={0:1},
                 WC3PocRecordsEntry=defaultdict(int),
                 WC3PocRecordsButton=defaultdict(lambda:None,{7:"own defense"}),
                 WC3PocRecordsMenu={0:"records"}, DialogDisplay=lambda *a:redraws.append(a))
        s["WC3PocCoastalWar"].update({1:2,2:1})
        s["WC3PocFactionCampaignGoal"].update({1:3,2:9})
        s["WC3PocPoliticalOwner"].update({3:2,9:1})
        s["WC3PocFrontPostX"][9],s["WC3PocFrontPostY"][9]=-4380.,-9400.
        for n in ("CountryCommendation","CountryCommendationPort","CountryRankRead","DeedRead","DoctrineRead",
                  "GazetteRead","HistoryPage","LegacyTraditionView","LocalPort","NextAction","OriginalCameraReset",
                  "OriginalSponsor","PortRecordedStory","RecordsShow","StoryResultIndex","RewardVisitReady","RewardMapHullKey"):
            s["WC3Poc_"+n]=lambda *a,n=n:self.fail("Unexpected records action: "+n)
        run_functions(s,[(SRC.with_name("panel.j"),"WC3Poc_Records"+n) for n in ("Click","Action")])
        click=s["WC3Poc_RecordsClick"]
        click(0,0,"own defense")
        click(0,0,"own defense")
        self.assertEqual(self.pings,[(0,-4380.,-9400.,5.)])
        self.assertEqual(redraws,[(0,"records",False)])
        # Occupation after the button was drawn cannot mark an obsolete objective.
        s["WC3PocPoliticalOwner"][9]=2
        s["WC3PocRecordsButton"][7]="old offer"
        click(0,0,"old offer")
        self.assertEqual(self.pings,[(0,-4380.,-9400.,5.)])
        self.assertIn("No active defensive objective",self.messages[-1][1])
        self.assertEqual(dict(s["WC3PocFactionCampaignGoal"]),{1:3,2:9})
        self.assertEqual(dict(s["WC3PocPoliticalOwner"]),{3:2,9:2})

    def test_exchange_marks_current_broker_berth_only_while_active(self):
        self.cmd = "-route captive"
        self.s["WC3Poc_RoutesChat"]()
        self.assertEqual(self.pings, [(0, -4304.0, -10096.0, 5.0)])
        self.captive = False
        self.s["WC3Poc_RoutesChat"]()
        self.assertEqual(len(self.pings), 1)
        self.assertEqual(self.s["WC3PocCaptiveBroker"][0], 9)

    def test_start_marks_exact_approach_without_marking_chart_as_completed(self):
        self.cmd = "-route start"
        self.s["WC3Poc_RoutesChat"]()
        self.cmd = "-route start sea"
        self.s["WC3Poc_RoutesChat"]()
        self.assertEqual(self.pings, [(0,-6000.0,-7440.0,5.0),(0,-6000.0,-7600.0,5.0)])
        self.assertEqual(dict(self.s["WC3PocExploreCharted"]), {})

    def test_convoy_pin_requires_your_exact_live_assignment(self):
        self.cmd="-route convoy"
        self.s["WC3PocEscortAssignment"][0]=2
        self.s["WC3PocImportEscortCaptain"][2]=2
        self.s["WC3Poc_RoutesChat"]()
        self.assertEqual(self.pings,[])
        self.s["WC3PocImportEscortCaptain"][2]=1
        self.s["WC3Poc_RoutesChat"]()
        self.assertEqual(self.pings,[(0,-4890.0,-7100.0,5.0)])
        self.s["WC3PocImportShip"][2]=None
        self.s["WC3Poc_RoutesChat"]()
        self.assertEqual(len(self.pings),1)

    def test_field_pin_does_not_show_loaded_or_other_players_company(self):
        self.cmd = "-route company 1"
        query = self.s["WC3Poc_RoutesChat"]
        query()
        self.assertEqual(self.pings, [(0, -4890.0, -7100.0, 5.0)])
        self.loaded.add("guard")
        query()
        self.loaded.clear()
        self.s["WC3PocCompanyUnit"][1] = "other guard"
        query()
        self.cmd = "-route company 9"
        query()
        self.assertEqual(len(self.pings), 1)

    def test_watch_pin_requires_exact_registered_company_not_replacement(self):
        self.cmd = "-route watch"
        query = self.s["WC3Poc_RoutesChat"]
        query()
        self.s["WC3PocHarborWatchPort"][0] = 1
        self.s["WC3PocHarborWatchKey"][0] = 1
        self.s["WC3PocHarborWatchCompany"][0] = "guard"
        query()
        self.assertEqual(self.pings, [(0, -6000.0, -7440.0, 5.0)])
        self.s["WC3PocCompanyUnit"][1] = "replacement"
        self.owners["replacement"] = 0
        query()
        self.s["WC3PocHarborWatchKey"][0] = 9
        query()
        self.assertEqual(len(self.pings), 1)


    def test_delivery_pin_refuses_closed_expired_or_illicit_dispatch_without_mutation(self):
        self.cmd = "-route freight"
        s = self.s
        query = s["WC3Poc_RoutesChat"]
        query()
        self.assertEqual(self.pings,[])
        s["WC3PocDispatchActive"][0] = 2
        s["WC3PocDispatchTo"][2] = 3
        s["WC3PocDispatchGood"][2] = 2
        s["WC3PocDispatchLots"][2] = 3
        s["WC3PocDispatchDeadline"][0] = 15
        s["WC3PocDispatchCarrier"][0] = "guard"
        s["WC3PocCarrier"][0] = "guard"
        s["WC3PocCargo"][2] = 3
        query()
        self.assertEqual(self.pings,[(0,896.0,-4608.0,5.0)])
        self.closed.add(3)
        query()
        self.assertIn("wharf",self.messages[-1][1])
        self.closed.clear()
        self.illicit = True
        query()
        self.illicit = False
        s["WC3PocCouncilRounds"] = 15
        query()
        self.assertIn("deadline has passed", self.messages[-1][1])
        s["WC3PocCouncilRounds"] = 12
        s["WC3PocCarrier"][0] = "other guard"
        query()
        self.assertEqual(len(self.pings),1)
        self.assertEqual((s["WC3PocDispatchActive"][0],s["WC3PocCargo"][2],s["WC3PocDispatchDeadline"][0]),(2,3,15))

    def test_survey_pin_tracks_original_cutter_and_open_berth_without_progress(self):
        s = self.s
        self.cmd = "-route survey"
        self.owners["cutter"] = 0
        s.update(WC3PocSurveyCourse={0: 1}, WC3PocSurveyOutbound={0: False}, WC3PocSurveySecond={0: False},
                 WC3PocSurveyHull={0: "cutter"}, WC3PocSurveyKey={0: 1},
                 WC3PocShip={1: "cutter"}, WC3PocShipClass={1: 2}, WC3PocShipVariant={1: 5},
                 WC3Poc_UsesBerth=lambda u: u == "cutter", IsUnitHidden=lambda u: False,
                 WC3Poc_ShipAssigned=lambda *_: False)
        s["WC3PocPortName"].update({5: "Tayouan", 6: "Ryukyu"})
        s["WC3PocPortBerthX"].update({5: 123., 6: 456.})
        s["WC3PocPortBerthY"].update({5: 789., 6: -321.})
        run_functions(s, [(SRC.with_name("survey.j"), "WC3Poc_" + n) for n in
                          ("SurveyStop", "SurveyNext", "SurveyHullValid")])
        query = s["WC3Poc_RoutesChat"]
        query()
        self.assertEqual(self.pings, [(0, 123., 789., 5.)])
        self.assertFalse(s["WC3PocSurveyOutbound"][0])
        s["WC3PocSurveyOutbound"][0] = True
        self.closed.add(6)
        query()
        self.closed.clear()
        self.owners["cutter"] = 1
        query()
        self.owners["cutter"] = 0
        query()
        self.assertEqual(self.pings, [(0, 123., 789., 5.), (0, 456., -321., 5.)])
        self.assertEqual(s["WC3PocSurveyCourse"][0], 1)

    def test_three_berth_circuit_from_cutter_controls_awards_once(self):
        s = self.s
        self.owners["cutter"] = 0
        berth = [6]
        paid, awarded = [], []
        s.update(
            WC3PocSurveyCourse={0: 0}, WC3PocSurveyOutbound={0: False},
            WC3PocSurveySecond={0: False}, WC3PocSurveySerial={0: 0},
            WC3PocSurveyHull={0: None}, WC3PocSurveyKey={0: 0},
            WC3PocSurveyDone=defaultdict(bool, {1: True, 2: True}),
            WC3PocShip={1: "cutter"}, WC3PocShipSelected={0: 1},
            WC3PocShipClass={1: 2}, WC3PocShipVariant={1: 5},
            WC3PocDockSlot={0: 1}, WC3PocDockShip={0: "cutter"},
            WC3PocDockSurveyCourse={0: 0}, WC3PocDockSurveySerial={0: 0},
            WC3PocDockSurveyNext={0: 0}, WC3PocDockSurveyHull={0: None},
            WC3PocDockSurveyGold={0: 30},
            WC3PocBranchStudyDone={10: True}, IsUnitHidden=lambda _: False,
            WC3Poc_ExactVesselPort=lambda *_: berth[0],
            WC3Poc_LocalPort=lambda *_: 0, WC3PocWorldRole={0: 0},
            WC3PocWorldBoundSite={0: 0}, WC3PocWorldYard=3,
            WC3Poc_ShipAssigned=lambda *_: False, WC3Poc_ShipSelect=lambda *_: True,
            WC3Poc_CoastalHonor=lambda *_: False,
            WC3Poc_StoryCost=lambda p, g, w: paid.append((p, g, w)) is None,
            WC3Poc_ConvoyService=lambda *a: awarded.append(a),
        )
        for port in (2, 6, 11):
            s["WC3PocExploreCharted"][port] = True
            s["WC3PocPortName"][port] = str(port)
        run_functions(s, [(SRC.with_name("survey.j"), "WC3Poc_Survey" + n) for n in
                          ("Stop", "Next", "HullValid", "Gold", "Start", "Check", "Cancel")] +
                      [(SRC.with_name("panel.j"), "WC3Poc_DockSurveyAction")])
        act = s["WC3Poc_DockSurveyAction"]

        def refresh():
            for name in ("Course", "Serial", "Hull"):
                s["WC3PocDockSurvey" + name][0] = s["WC3PocSurvey" + name][0]
            s["WC3PocDockSurveyNext"][0] = s["WC3Poc_SurveyNext"](0)

        act(0, 0, 4, 6)
        act(0, 0, 4, 6)
        self.assertEqual(paid, [(0, 75, 10)])
        self.assertEqual(s["WC3Poc_SurveyNext"](0), 11)
        refresh()
        berth[0] = 2                       # No skipping Nagasaki.
        act(0, 0, 2, 6)
        self.assertEqual(s["WC3Poc_SurveyNext"](0), 11)
        berth[0] = 11
        act(0, 0, 2, 6)
        self.assertEqual(s["WC3Poc_SurveyNext"](0), 2)
        berth[0] = 2
        act(0, 0, 2, 6)                    # Previous-berth click is stale.
        self.assertEqual(s["WC3Poc_SurveyNext"](0), 2)
        refresh()
        self.closed.add(2)
        act(0, 0, 2, 6)
        self.assertEqual(s["WC3Poc_SurveyNext"](0), 2)
        self.closed.remove(2)
        act(0, 0, 2, 6)
        self.assertEqual(s["WC3Poc_SurveyNext"](0), 6)
        self.assertEqual(awarded, [])
        refresh()
        berth[0] = 6
        self.owners["cutter"] = 1          # Ownership transfer cannot claim it.
        act(0, 0, 2, 6)
        self.assertEqual(awarded, [])
        self.owners["cutter"] = 0
        act(0, 0, 2, 6)
        act(0, 0, 2, 6)
        self.assertTrue(s["WC3PocSurveyDone"][3])
        self.assertEqual(s["WC3Poc_SurveyNext"](0), 0)
        self.assertEqual(awarded, [(0, 1, "cutter"), (0, 1, "cutter")])
