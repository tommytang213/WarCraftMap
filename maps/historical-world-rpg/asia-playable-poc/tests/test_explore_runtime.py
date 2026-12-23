from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "explore.j"


class ExploreRuntimeTests(unittest.TestCase):
    def test_bound_scout_checks_waypoint_before_single_payout(self):
        fields = (
            "ExploreFound ExploreCharted ExploreActive ExploreWaypointSeen ExploreScout "
            "ExploreOrigin ExploreWaypoint ExploreDestination ExploreTitle ExploreClue "
            "ExploreWaypointText ExploreGold ExploreLumber PortName PortVisitor"
        )
        s = {f"WC3Poc{name}": defaultdict(int) for name in fields.split()}
        payment = []
        scout_locations = {"Scout": 3, "Bystander": 4}
        owners = {"Scout": 0, "Bystander": 0}

        def match(p, u, port):
            if u is None:
                u = next((q for q, at in scout_locations.items()
                          if at == port and owners[q] == p), None)
                s["WC3PocPortVisitor"][p] = u
            return port if scout_locations.get(u) == port and owners[u] == p else 0

        s.update(WC3Poc_FindPortMatching=match, WC3Poc_Say=lambda *_: None,
                 WC3Poc_StoryCost=lambda p, g, l: payment.append((p, g, l)) or True,
                 GetOwningPlayer=owners.get, GetWidgetLife=lambda _: 100,
                 IsUnitType=lambda *_: False, UNIT_TYPE_DEAD=0, I2S=str)
        s["WC3PocPortName"].update({2: "Quanzhou", 3: "Wenzhou", 4: "Hangzhou"})
        for k, v in {"Origin": 3, "Waypoint": 4, "Destination": 2,
                     "Title": "Two Halves", "Clue": "First stop Hangzhou",
                     "WaypointText": "Next stop Quanzhou", "Gold": 55, "Lumber": 8}.items():
            s[f"WC3PocExplore{k}"][4] = v
        run_functions(s, [(SRC, "WC3Poc_Explore" + k)
                          for k in ("Record", "StartFor", "Start", "NextPort", "Search")])
        start, search = s["WC3Poc_ExploreStart"], s["WC3Poc_ExploreSearch"]
        start(0, 0, 4)
        self.assertEqual(s["WC3PocExploreScout"][0], "Scout")
        scout_locations["Scout"] = 2
        search(0, 0)
        self.assertFalse(s["WC3PocExploreWaypointSeen"][0])
        self.assertEqual(payment, [])
        scout_locations["Scout"] = 4
        search(0, 0)
        self.assertEqual(s["WC3Poc_ExploreNextPort"](0, 4), 2)
        self.assertTrue(s["WC3PocExploreCharted"][4])
        self.assertEqual(payment, [])
        scout_locations["Scout"] = 2
        owners["Scout"] = 1
        search(0, 0)
        self.assertEqual(payment, [])
        owners["Scout"] = 0
        search(0, 0)
        search(0, 0)
        start(0, 0, 4)
        self.assertEqual(payment, [(0, -55, -8)])
        self.assertTrue(s["WC3PocExploreFound"][4])
        self.assertTrue(s["WC3PocExploreCharted"][2])
        self.assertEqual(s["WC3PocExploreActive"][0], 0)

    def test_click_board_rechecks_scout_and_route_and_consumes_stale_buttons(self):
        self.check_board(False)

    def test_local_chart_desk_binds_the_exact_visitor_across_each_wharf(self):
        self.check_board(True)

    def check_board(self, world):
        fields = (
            "ExploreFound ExploreCharted ExploreActive ExploreWaypointSeen ExploreScout "
            "ExploreOrigin ExploreWaypoint ExploreDestination ExploreTitle ExploreClue "
            "ExploreWaypointText ExploreGold ExploreLumber PortName PortVisitor "
            "ChartMenu ChartMenuButton ChartMenuPort ChartMenuSite ChartMenuClue ChartMenuNext "
            "ChartMenuScout ChartMenuVisitor ChartMenuConfirm HarborPanel"
        )
        g = {}
        for k in fields.split():
            g["WC3Poc" + k] = defaultdict(lambda: 0)
        for k in ("ChartMenuButton", "ExploreScout", "ChartMenuScout", "PortVisitor"):
            g["WC3Poc" + k] = defaultdict(lambda: None)
        g["WC3PocChartMenu"].update({0:"mine", 1:"other"})
        g.update(WC3PocExploreCount=6, WC3PocPortCount=11)
        g["WC3PocPortName"].update({2:"Quanzhou", 3:"Wenzhou", 4:"Hangzhou"})
        for k,v in dict(Origin=3, Waypoint=4, Destination=2, Title="Seal",
                        Clue="First stop", WaypointText="Second stop", Gold=55, Lumber=8).items():
            g["WC3PocExplore"+k][4] = v
        view = {"port":3, "visitor":"scout", "scout_port":3}
        payments, pins, buttons, origins, camera = [], [], [], [], []
        origin_ready = [True]
        bound_sites = {3: 13, 4: 14, 2: 12}
        g.update(WC3PocWorldLive=world, WC3PocWorldWharf=2,
                 WC3PocWorldRole={n:2 for n in bound_sites.values()},
                 WC3PocWorldBoundActor={0:"scout"}, WC3PocWorldBoundSite={0:13 if world else 0},
                 WC3Poc_WorldOriginReady=lambda p,i,site,actor: p == 0 and i == 0 and site == 13 and actor == "scout" and origin_ready[0],
                 WC3Poc_DiplomacyShow=lambda *a: origins.append(a), WC3Poc_OriginalCameraReset=lambda p:camera.append(p))
        def match(p, u, port):
            if u is not None:
                return port if p == 0 and u == "scout" and view["scout_port"] == port else 0
            g["WC3PocPortVisitor"][p] = view["visitor"]
            return port if view["port"] == port else 0
        def button(*args):
            buttons.append(args)
            return len(buttons)
        g.update(WC3Poc_FindPortMatching=match, WC3Poc_LocalPort=lambda _:view["port"],
                 WC3Poc_Say=lambda *_:None, WC3Poc_StoryCost=lambda *a:payments.append(a) or True,
                 WC3Poc_RoutePing=lambda *a:pins.append(a), GetOwningPlayer=lambda _:0,
                 GetWidgetLife=lambda _:100, IsUnitType=lambda *_:False, UNIT_TYPE_DEAD=0,
                 DialogAddButton=button, DialogClear=lambda *_:None,
                 DialogSetMessage=lambda *_:None, DialogDisplay=lambda *_:None, I2S=str)
        run_functions(g, [(SRC, "WC3Poc_Explore"+k)
                          for k in ("Record","StartFor","Start","NextPort","Search","Cancel","Journal")]
                         + [(SRC.with_name("panel.j"), "WC3Poc_ChartMenu"+k)
                            for k in ("Add","Show","Action","Click")])
        show, click = g["WC3Poc_ChartMenuShow"], g["WC3Poc_ChartMenuClick"]
        button_at = g["WC3PocChartMenuButton"].__getitem__
        active = g["WC3PocExploreActive"]
        show(0,0,False)
        if world:
            camera_button = button_at(15)
            self.assertIsNotNone(camera_button)
            g["WC3PocWorldBoundSite"][0] = 14
            click(0,0,camera_button)
            self.assertEqual(camera,[])
            g["WC3PocWorldBoundSite"][0] = 13
            show(0,0,False)
            camera_button = button_at(15)
            g["WC3PocWorldBoundActor"][0] = "other"
            click(0,0,camera_button)
            self.assertEqual(camera,[])
            g["WC3PocWorldBoundActor"][0] = "scout"
            show(0,0,False)
            camera_button = button_at(15)
            click(0,0,camera_button);click(0,0,camera_button)
            self.assertEqual(camera,[0])
            self.assertIsNone(button_at(15))
            self.assertEqual(active[0],0)
            show(0,0,False)
            origin = button_at(14)
            self.assertIsNotNone(origin)
            # A valid local wharf chart enters the same existing origin page.
            click(0,0,origin)
            self.assertEqual(origins,[(0,0,62)])
            self.assertIsNone(button_at(14))
            show(0,0,False)
            origin = button_at(14)
            origin_ready[0] = False
            click(0,0,origin)
            self.assertEqual(origins,[(0,0,62)])
            self.assertIsNone(button_at(14))
            # A later/remote visit must not reopen the early decision.
            self.assertFalse(payments)
        stale = button_at(4)
        click(1,1,stale)
        self.assertFalse(active[1])
        if world:
            g["WC3PocWorldBoundActor"][0] = "replacement"
        view["visitor"] = "replacement"
        click(0,0,stale)
        self.assertFalse(active[0])
        if world:
            g["WC3PocWorldBoundActor"][0] = "scout"
        else:
            view["visitor"] = "scout"
        show(0,0,False)
        click(0,0,button_at(4))
        self.assertEqual(active[0],4)
        click(0,0,button_at(8))
        self.assertEqual(pins,[(0,4,"Seal","scout")])
        if world:
            view["port"] = 0
            view["scout_port"] = 0
            click(0,0,button_at(8))
            self.assertEqual(pins,[(0,4,"Seal","scout")]*2)
            self.assertIsNone(button_at(9))
            self.assertIsNone(button_at(15))
            self.assertEqual(active[0],4)
            self.assertFalse(payments)
            click(0,0,button_at(11))
            self.assertTrue(g["WC3PocChartMenuConfirm"][0])
            self.assertIsNone(button_at(15))
            click(0,0,button_at(13))
            self.assertEqual(active[0],4)
            click(0,0,button_at(11))
            click(0,0,button_at(12))
            self.assertEqual(active[0],0)
            self.assertFalse(payments)
            self.assertTrue(g["WC3PocExploreCharted"][3])
            view["port"] = view["scout_port"] = 3
            show(0,0,False)
            click(0,0,button_at(4))
            self.assertEqual(active[0],4)
        view["scout_port"] = 2
        if world:
            self.assertIsNone(button_at(9))
        else:
            click(0,0,button_at(9))
        self.assertFalse(payments)
        view["scout_port"] = 4
        view["port"] = 4
        if world:
            g["WC3PocWorldBoundSite"][0] = 14
            show(0,0,False)
        stale = button_at(9)
        click(0,0,stale)
        click(0,0,stale)
        self.assertTrue(g["WC3PocExploreWaypointSeen"][0])
        click(0,0,button_at(11))
        self.assertTrue(g["WC3PocChartMenuConfirm"][0])
        click(0,0,button_at(13))
        self.assertEqual(active[0],4)
        view["port"] = view["scout_port"] = 2
        if world:
            g["WC3PocWorldBoundSite"][0] = 12
            show(0,0,False)
        stale = button_at(9)
        click(0,0,stale)
        click(0,0,stale)
        self.assertEqual(payments,[(0,-55,-8)])
        self.assertTrue(g["WC3PocExploreFound"][4])
        self.assertFalse(active[0])
