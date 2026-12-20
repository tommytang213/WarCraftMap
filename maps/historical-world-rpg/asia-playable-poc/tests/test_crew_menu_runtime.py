from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class CrewMenuRuntimeTests(unittest.TestCase):
    def test_confirm_quote_and_bind_request_to_the_exact_living_companion(self):
        zero = ("CrewMenuIndex CrewMenuRequest CrewMenuCoat CrewMenuKit CrewMenuPending "
                "CrewMenuGold CrewMenuLumber CrewPersonal CrewCoat CrewKit CrewOath "
                "CrewGearOwned CrewGold CrewLumber CrewRespect").split()
        nullable = ("CrewUnit CrewMenuUnit CrewMenuWitness CrewMenuButton PortVisitor").split()
        g = {"WC3Poc" + k: defaultdict(int) for k in zero}
        g.update({"WC3Poc" + k: defaultdict(lambda: None) for k in nullable})
        g.update(WC3PocCrewMenu={0:"roster0",1:"roster1"}, WC3PocCrewCount=4,
                 WC3PocCrewPort={0:0,1:2}, WC3PocCrewPersonalTo={1:6},
                 WC3PocCrewName={1:"Pilot",2:"Scout",3:"Merchant",4:"Broker"},
                 WC3PocPortName={2:"Home",6:"Destination"},
                 WC3PocEquipmentGold={1:30,2:40}, WC3PocEquipmentLumber={1:3,2:4})
        g["WC3PocCrewGold"][1] = 80
        g["WC3PocCrewLumber"][1] = 10
        visitor = {"at":2, "who":"travel hero"}
        seen, buttons = [], []
        def match(p, u, port):
            g["WC3PocPortVisitor"][p] = u if u is not None else visitor["who"]
            return port if p == 0 and visitor["at"] == port else 0
        def recruit(p, n, key):
            seen.append(("recruited",p,n,key))
            g["WC3PocCrewUnit"][key] = "bound companion"
        def voyage(p, n, key, stage):
            seen.append(("voyage",p,n,key,stage))
            g["WC3PocCrewPersonal"][key] = stage
        def make_button(*a):
            buttons.append(a)
            return len(buttons)
        g.update(WC3Poc_FindPortMatching=match, WC3Poc_CrewAlive=lambda u,p:u is not None and p==0,
                 WC3Poc_CrewRecruit=recruit, WC3Poc_CrewPersonalAction=voyage,
                 WC3Poc_CrewEquip=lambda *a:seen.append(("gear",*a)),
                 WC3Poc_RoutePing=lambda *a:seen.append(("pin",*a)),
                 WC3Poc_Say=lambda *_:None, WC3Poc_GearKey=lambda k,i,c:k*8+i*2+int(c),
                 WC3Poc_GearCompare=lambda *_:None, WC3Poc_GrowthShow=lambda *_:None, GetOwningPlayer=lambda _:0, WC3PocHarborPanel={0:"main0",1:"main1"},
                 DialogAddButton=make_button, DialogClear=lambda *_:None,
                 DialogSetMessage=lambda *_:None, DialogDisplay=lambda *_:None,
                 ModuloInteger=lambda a,b:a%b, I2S=str)
        run_functions(g, [(SRC/"panel.j", "WC3Poc_CrewMenu"+k)
                          for k in ("Add","Quote","Show","Action","Click")])
        show, click = g["WC3Poc_CrewMenuShow"], g["WC3Poc_CrewMenuClick"]
        b = g["WC3PocCrewMenuButton"]
        show(0,0,0,0)
        click(0,0,b[1])
        click(0,0,b[5])
        self.assertEqual(g["WC3PocCrewMenuGold"][0],80)
        stale = b[20]
        click(1,1,stale)
        visitor["who"] = "other hero"
        click(0,0,stale)
        self.assertEqual(seen,[])
        click(0,0,b[5])
        click(0,0,b[21])
        self.assertEqual(seen,[])
        click(0,0,b[5])
        ok = b[20]
        click(0,0,ok)
        click(0,0,ok)
        self.assertEqual(seen,[("recruited",0,1,1)])
        click(0,0,b[12])
        cost = b[20]
        g["WC3PocEquipmentGold"][1] = 31
        click(0,0,cost)
        self.assertEqual(len(seen),1)
        click(0,0,b[12])
        click(0,0,b[20])
        self.assertEqual(seen[-1],("gear",0,1,1,1,True))
        click(0,0,b[6])
        self.assertEqual(seen[-1],("voyage",0,1,1,1))
        show(0,0,1,0)
        click(0,0,b[7])
        self.assertEqual(seen[-1],("pin",0,6,"Companion voyage","bound companion"))
        show(0,0,1,0)
        accept = b[8]
        g["WC3PocCrewUnit"][1] = "replacement"
        click(0,0,accept)
        self.assertEqual(g["WC3PocCrewPersonal"][1],1)
        g["WC3PocCrewUnit"][1] = "bound companion"
        show(0,0,1,0)
        click(0,0,b[8])
        show(0,0,1,0)
        click(0,0,b[9])
        self.assertEqual(seen[-2:],[("voyage",0,1,1,2),("voyage",0,1,1,3)])
