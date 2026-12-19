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
                 WC3PocHarborPanelOption=defaultdict(lambda: None, {1: "fleet", 4: "next", 5: "close", 6: "stories", 7: "freight", 10: "their ports"}),
                 GetPlayerId=lambda p: p, GetTriggerPlayer=lambda: active["player"],
                 GetClickedDialog=lambda: active["dialog"], GetClickedButton=lambda: active["button"],
                 DialogDisplay=lambda *args: shows.append(args),
                 WC3Poc_Logbook=lambda *args: pages.append(args),
                 WC3Poc_PortBoard=lambda *args: pages.append(("stories", *args)),
                 WC3Poc_DispatchBoard=lambda *args: pages.append(("freight", *args)),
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
