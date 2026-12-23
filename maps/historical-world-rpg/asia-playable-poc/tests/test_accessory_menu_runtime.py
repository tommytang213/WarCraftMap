from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "panel.j"


class AccessoryMenuRuntimeTests(unittest.TestCase):
    def test_preview_keeps_custody_and_rejects_a_changed_wearer_or_workshop(self):
        state = {}
        for key in ("AccessoryPage AccessoryId AccessoryCrew AccessoryPending AccessoryPort AccessoryWorldSite "
                    "AccessoryWearer AccessoryRefined AccessoryReplaced AccessoryOwned "
                    "RelicWearer RelicOwned RelicRefined RelicAtCrew RelicValue").split():
            state["WC3Poc" + key] = defaultdict(int)
        for key in ("AccessoryButton AccessoryUser AccessoryPrior AccessoryWitness "
                    "PortVisitor CrewUnit").split():
            state["WC3Poc" + key] = defaultdict(lambda: None)
        calls, buttons = [], []
        state["WC3PocRelicWearer"][1] = 1
        state["WC3PocRelicAtCrew"].update({1:1,2:2})
        state["WC3PocRelicOwned"][1] = True
        state["WC3PocCrewUnit"].update({1:"Giver",2:"Receiver"})
        state["WC3PocRelicValue"][1] = 2
        workshop = {"visitor":"witness", "port":2}
        def match(p, u, port):
            if port == workshop["port"]:
                state["WC3PocPortVisitor"][p] = workshop["visitor"] if u is None else u
                return port
            return 0
        def add_button(*args):
            buttons.append(args)
            return len(buttons)
        state.update(WC3PocWorldLive=False, WC3PocWorldBoundSite=defaultdict(int),
                     WC3Poc_RelicWorkshopReady=lambda p,i,port: match(p,None,port)==port,
                     WC3PocHarborPanel={0:"ledger",1:"other ledger"},
                     WC3PocAccessoryMenu={0:"bag",1:"other bag"}, WC3PocRelicCount=25,
                     WC3PocCrewCount=4, WC3PocCrewName={1:"Giver",2:"Receiver"},
                     WC3PocRelicName={1:"Jade",2:"Ring"}, WC3PocRelicGrade={1:"Rare"},
                     WC3PocRelicSource={1:"Quest"}, WC3PocRelicPort={0:0,1:2},
                     WC3PocPortName={0:"Sea",2:"Harbor"},
                     DialogAddButton=add_button, DialogDisplay=lambda *_:None,
                     DialogClear=lambda *_:None, DialogSetMessage=lambda *_:None, I2S=str,
                     WC3Poc_FindPort=lambda p,u:workshop["port"],
                     WC3Poc_FindPortMatching=match, WC3Poc_PoliticalTradeOpen=lambda *_:True,
                     WC3Poc_RelicAvailable=lambda *_:True, WC3Poc_RelicLine=lambda *_:"+2 STR",
                     WC3Poc_RelicMasterLabel=lambda _:"Balanced fittings (+1 AGI)",
                     WC3Poc_CrewAlive=lambda u,p:u is not None and p==0,
                     WC3Poc_PanelInventory=lambda *_:None, WC3Poc_Say=lambda *_:None)
        for action in ("Claim","Compare","Equip","Unequip","Refine"):
            state["WC3Poc_Relic"+action] = lambda *args, action=action:calls.append((action,*args))
        run_functions(state, [(SRC, "WC3Poc_Accessory"+k)
                              for k in ("Add","Show","Action","Click")])
        show, click = state["WC3Poc_AccessoryShow"],state["WC3Poc_AccessoryClick"]
        b = state["WC3PocAccessoryButton"]
        show(0,0,1,1,2,0)
        click(0,0,b[9])
        self.assertEqual(calls,[("Compare",0,0,1,2)])
        show(0,0,1,1,2,0)
        click(0,0,b[10])
        stale = b[20]
        click(1,1,stale)
        state["WC3PocRelicAtCrew"][2] = 3
        click(0,0,stale)
        self.assertEqual(len(calls),1)
        state["WC3PocRelicAtCrew"][2] = 2
        show(0,0,1,1,2,0)
        click(0,0,b[10])
        confirm = b[20]
        click(0,0,confirm)
        click(0,0,confirm)
        self.assertEqual(calls[-1],("Equip",0,0,1,2))
        self.assertEqual(len(calls),2)
        show(0,0,1,1,0,0)
        click(0,0,b[16])
        workshop["visitor"] = "replaced witness"
        click(0,0,b[20])
        self.assertEqual(len(calls),2)
        click(0,0,b[16])
        click(0,0,b[21])
        self.assertEqual(len(calls),2)
        click(0,0,b[16])
        click(0,0,b[20])
        self.assertEqual(calls[-1],("Refine",0,0,1))
        state["WC3PocRelicRefined"][1] = 1
        show(0,0,1,1,0,0)
        click(0,0,b[16])
        stale = b[20]
        state["WC3PocRelicRefined"][1] = 2
        click(0,0,stale)
        self.assertEqual(len(calls),3)  # Receipt advanced while the dialog was open.
        show(0,0,1,1,0,0)
        self.assertIsNone(b[16])  # No third tier or reroll.
        state["WC3PocRelicRefined"][1] = 1
        show(0,0,1,1,0,0)
        click(0,0,b[16])
        click(0,0,b[20])
        self.assertEqual(len(calls),4)

        # World mode: same port and a generic bystander are not sufficient.
        state["WC3PocWorldLive"]=True
        state["WC3PocWorldBoundSite"][0]=1
        state["WC3PocWorldPort"]={1:1,2:2,3:2}
        state["WC3PocWorldRole"]={1:2,2:2,3:2}
        state["WC3PocWorldWharf"]=2
        state["WC3PocWorldBoundActor"]={0:"exact actor"}
        state["WC3PocWorldBoundVessel"]={0:None}
        state["WC3PocWorldBoundCompany"]={0:None}
        state["GetPlayerId"]=int
        def local(p):
            state["WC3PocPortVisitor"][p]=state["WC3PocWorldBoundActor"][p]
            return state["WC3PocWorldPort"][state["WC3PocWorldBoundSite"][p]]
        state["WC3Poc_LocalPort"]=local
        run_functions(state,[(SRC.parent/"relics.j","WC3Poc_RelicWorkshopReady")])
        show(0,0,1,1,0,0)
        self.assertIsNone(b[16])
        state["WC3PocWorldBoundSite"][0]=2
        show(0,0,1,1,0,0)
        click(0,0,b[16])
        state["WC3PocWorldBoundSite"][0]=3
        click(0,0,b[20])
        self.assertEqual(len(calls),4)  # Different wharf in same port.
        state["WC3PocWorldBoundSite"][0]=2
        show(0,0,1,1,0,0)
        click(0,0,b[16])
        state["WC3PocWorldBoundActor"][0]="replacement"
        click(0,0,b[20])
        self.assertEqual(len(calls),4)  # Different visitor.
        show(0,0,1,1,0,0)
        click(0,0,b[16]);click(0,0,b[20])
        self.assertEqual(len(calls),5)
        self.assertEqual(calls[-1],("Refine",0,0,1))
        state["WC3PocRelicOwned"][1]=False
        state["WC3PocWorldBoundSite"][0]=1
        show(0,0,1,1,0,0)
        self.assertIsNone(b[10])
        state["WC3PocWorldBoundSite"][0]=2
        show(0,0,1,1,0,0)
        stale=b[10]
        state["WC3PocWorldBoundSite"][0]=3
        click(0,0,stale)
        self.assertEqual(len(calls),5)
        state["WC3PocWorldBoundSite"][0]=2
        show(0,0,1,1,0,0)
        click(0,0,b[10])
        self.assertEqual(calls[-1],("Claim",0,0,1))
        self.assertEqual(len(calls),6)
