from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src" / "panel.j"


class PrizeMenuRuntimeTests(unittest.TestCase):
    def test_prize_and_haven_confirmations_bind_captive_ship_cargo_and_quote(self):
        g = {}
        for k in ("Pending Port Haven Broker Payer Source Until Authority ShipKey Price").split():
            g["WC3PocPrizeMenu" + k] = defaultdict(int)
        for k in ("Button Escort Ship Carrier Visitor").split():
            g["WC3PocPrizeMenu" + k] = {} if k != "Button" else defaultdict(lambda:None)
        g.update(WC3PocPrizeMenu={0:"prize",1:"other"}, WC3PocCaptiveBroker={0:3},
                 WC3PocCaptivePayer={0:2}, WC3PocCaptiveSource={0:5},
                 WC3PocCaptiveUntil={0:15}, WC3PocCaptiveAuthority={0:3},
                 WC3PocCaptiveEscort={0:"escort"}, WC3PocHavenPort={0:3},
                 WC3PocShipSelected={0:1}, WC3PocShip={1:"escort"},
                 WC3PocShipClass={1:2}, WC3PocCarrier={0:"cargo"},
                 WC3PocCouncilRounds=1, WC3PocPortName={3:"Haven"},
                 WC3PocPirateInfamy={0:7}, WC3PocPiratePrizeCases={0:1},
                 WC3PocPiratePrizeProceeds={0:0}, WC3PocPortVisitor={0:"witness"})
        host = {"price":7,"port":3}
        calls, buttons = [], []
        def add(*args):
            buttons.append(args)
            return len(buttons)
        g.update(DialogDisplay=lambda *_:None, DialogSetMessage=lambda *_:None,
                 DialogClear=lambda *_:None, DialogAddButton=add, I2S=str,
                 WC3Poc_LocalPort=lambda _:host["port"], WC3Poc_MarketPeekPort=lambda _:host["port"],
                 WC3Poc_HavenSite=lambda p:p in (3,7), WC3Poc_HavenMemberAt=lambda *a:True,
                 WC3Poc_CaptiveAboard=lambda *_:True, WC3Poc_FindPortMatching=lambda p,u,k:k,
                 WC3Poc_FencePrice=lambda *_:host["price"], WC3Poc_Say=lambda *_:None)
        for k in ("RoutePing", "HavenReport", "CaptiveResolve", "HavenJoin", "HavenRepair",
                  "HavenRig", "HavenLeave", "FenceSale", "DockShow"):
            g["WC3Poc_" + k] = lambda *args, method=k:calls.append((method,*args))
        run_functions(g,[(SRC,"WC3Poc_PrizeMenu"+k) for k in
                         ("Add","Label","Show","SameCaptive","Action","Click")])
        show, click = g["WC3Poc_PrizeMenuShow"], g["WC3Poc_PrizeMenuClick"]
        b = g["WC3PocPrizeMenuButton"]
        show(0,0,0)
        click(0,0,b[3])
        confirm = b[11]
        click(1,1,confirm)
        g["WC3PocCaptiveUntil"][0] = 16
        click(0,0,confirm)
        self.assertEqual(calls,[])
        click(0,0,b[3])
        confirm = b[11]
        click(0,0,confirm)
        click(0,0,confirm)
        self.assertEqual(calls,[("CaptiveResolve",0,0,2)])
        click(0,0,b[6])
        g["WC3PocShip"][1] = "replacement"
        click(0,0,b[11])
        self.assertEqual(len(calls),1)
        click(0,0,b[7])
        click(0,0,b[12])
        self.assertEqual(len(calls),1)
        click(0,0,b[9])
        host["price"] = 6
        click(0,0,b[11])
        self.assertEqual(len(calls),1)
        click(0,0,b[9])
        click(0,0,b[11])
        self.assertEqual(calls[-1],("FenceSale",0,0,3))
