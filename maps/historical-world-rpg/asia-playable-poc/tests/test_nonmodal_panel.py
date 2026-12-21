from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class NonmodalPanelTests(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.draws=[]
        self.player=[0]
        self.local=[0]
        self.clicked=[None]
        self.serial=0
        self.records={}
        self.s=dict(
            WC3PocUiMetadata=self.records, WC3PocUiHeading="title", WC3PocUiCover="cover",
            WC3PocUiPage=defaultdict(lambda:None), WC3PocUiOffset=defaultdict(int),
            WC3PocUiBank=defaultdict(int), WC3PocUiAssigned=defaultdict(lambda:None),
            WC3PocUiButton={i:f"frame{i}" for i in range(32)},
            GetPlayerId=int, GetTriggerPlayer=lambda:self.player[0], GetLocalPlayer=lambda:self.local[0],
            BlzGetTriggerFrame=lambda:self.clicked[0], GetHandleId=int,
            DialogAddButton=self.button, DialogClear=lambda *_:None, FlushChildHashtable=self.flush,
            SaveStr=lambda table, d, k, text:table.__setitem__((d,k),text),
            SaveInteger=lambda table,d,k,n:table.__setitem__((d,k),n),
            SaveButtonHandle=lambda table,d,k,b:table.__setitem__((d,k),b),
            LoadInteger=lambda table,d,k:table.get((d,k),0),
            LoadStr=lambda table,d,k:table.get((d,k)),
            LoadButtonHandle=lambda table,d,k:table.get((d,k)),
            BlzFrameSetVisible=lambda f,v:self.draws.append(("visible",f,v)),
            BlzFrameSetText=lambda f,v:self.draws.append(("text",f,v)),
            WC3Poc_PanelRoute=self.route, IMaxBJ=max,
            WC3Poc_Say=lambda p,s:self.events.append((p,s)),
        )
        run_functions(self.s,[(SRC/"panel_nonmodal.j","WC3Poc_Ui"+n) for n in (
            "DialogClear","DialogTitle","DialogButton","Render","Display","Dismiss","FindButton")
        ]+[(SRC/"panel.j","WC3Poc_UiFrameClick")])
        self.show=self.s["WC3Poc_UiDisplay"]
        self.click=self.s["WC3Poc_UiFrameClick"]
        for box, size in ((1,13),(2,1)):
            self.s["WC3Poc_UiDialogTitle"](box,f"Panel {box}")
            for n in range(size):
                self.s["WC3Poc_UiDialogButton"](box,f"row {n}",0)

    def button(self,d,label,hotkey):
        self.serial+=1
        return self.serial

    def flush(self,t,d):
        for k in list(t):
            if k[0]==d:
                del t[k]

    def route(self,p,d,b):
        self.events.append((p,d,b))
        self.show(p,d,False)

    def active(self,p,row):
        return self.s["WC3PocUiButton"][self.s["WC3PocUiBank"][p]*16+row]

    def test_paginate_keep_button_identity_reject_stale_and_close(self):
        self.show(0,1,True)
        self.assertIn(("text","title","Panel 1"),self.draws)
        stale=self.active(0,0)
        self.clicked[0]=self.active(0,11)
        self.click()
        self.assertEqual(self.s["WC3PocUiOffset"][0],10)
        self.clicked[0]=stale
        self.click()
        self.assertEqual(self.events,[])
        self.clicked[0]=self.active(0,1)
        self.click()
        self.assertEqual(self.events,[(0,1,12)])
        self.assertIsNone(self.s["WC3PocUiPage"][0])
        self.click()
        self.assertEqual(len(self.events),1)
        self.show(0,1,True)
        self.clicked[0]=self.active(0,12)
        self.click()
        self.assertIsNone(self.s["WC3PocUiPage"][0])

    def test_state_per_player_and_no_remote_visual_mutation(self):
        self.show(0,1,True)
        count=len(self.draws)
        self.show(1,2,True)
        self.assertEqual(len(self.draws),count)
        self.player[0]=1
        self.clicked[0]=self.active(1,0)
        self.click()
        self.assertEqual(self.events,[(1,2,14)])
        self.assertEqual(self.s["WC3PocUiPage"][0],1)
        self.assertEqual(len(self.draws),count)
        self.s["WC3Poc_UiDismiss"](0)
        self.assertIn(("visible","cover",False),self.draws)


    def test_escape_engine_event_dismisses_only_the_triggering_players_view(self):
        from copy import deepcopy
        run_functions(self.s,[(SRC/"panel.j","WC3Poc_UiEscape")])
        self.show(0,1,True)
        self.clicked[0]=self.active(0,11)
        self.click()
        self.assertEqual(self.s["WC3PocUiOffset"][0],10)
        old_frame=self.active(0,0)
        self.show(1,2,True)
        other_actions = {i:self.s["WC3PocUiAssigned"][i] for i in range(16,26)}
        tables=deepcopy(self.records)
        self.draws.clear()
        self.s["WC3Poc_UiEscape"]()
        self.assertIsNone(self.s["WC3PocUiPage"][0])
        self.assertEqual(self.s["WC3PocUiOffset"][0],0)
        self.assertEqual(self.s["WC3PocUiPage"][1],2)
        self.assertEqual({i:self.s["WC3PocUiAssigned"][i] for i in range(16,26)},other_actions)
        self.assertIn(("visible","cover",False),self.draws)
        self.assertIn(("visible","title",False),self.draws)
        self.clicked[0]=old_frame
        self.click()
        self.assertEqual(self.events,[])
        self.player[0]=1
        self.draws.clear()
        self.s["WC3Poc_UiEscape"]() # Remote keyboard input cannot redraw local frames.
        self.assertIsNone(self.s["WC3PocUiPage"][1])
        self.assertEqual(self.draws,[])
        self.assertEqual(self.records,tables)

    def test_missing_ui_warns_only_on_open_and_leaves_controls_alone(self):
        self.s["WC3PocUiHeading"]=None
        self.show(0,1,False)
        self.assertEqual(self.events,[])
        self.show(0,1,True)
        self.assertEqual(len(self.events),1)
        self.assertEqual(self.events[0][0],0)
        self.assertIn("original controls still work",self.events[0][1])
        self.assertIsNone(self.s["WC3PocUiPage"][0])
        self.assertEqual(self.draws,[])

    def test_partial_boot_removes_every_created_sibling_and_trigger(self):
        removed=[]
        self.s.update(WC3PocUiButton=defaultdict(lambda:None,{0:"row 0",16:"row 16"}),
            BlzDestroyFrame=lambda f:removed.append(f),
            DestroyTrigger=lambda t:removed.append(t))
        run_functions(self.s,[(SRC/"panel.j","WC3Poc_UiBootAbort")])
        self.s["WC3Poc_UiBootAbort"]("press trigger","escape trigger")
        self.assertEqual(removed,["press trigger","escape trigger","row 0","row 16","cover","title"])
        self.assertFalse(any(self.s["WC3PocUiButton"].values()))
        self.assertIsNone(self.s["WC3PocUiHeading"])
        self.assertIsNone(self.s["WC3PocUiCover"])
        init=(SRC/"panel.j").read_text().split("function WC3Poc_UiInit takes",1)[1].split("endfunction",1)[0]
        self.assertEqual(init.count("call WC3Poc_UiBootAbort(pressed, escape)"),7)
        for guard in ("if BlzTriggerRegisterFrameEvent", "if BlzTriggerRegisterPlayerKeyEvent",
                      "if TriggerAddAction(pressed, function WC3Poc_UiFrameClick)"):
            path = init.split(guard, 1)[1]
            self.assertLess(path.index("== null"),path.index("call WC3Poc_UiBootAbort"))
        self.s["WC3Poc_UiBootAbort"](None,None)
        self.assertNotIn(None,removed)


    def test_unbuilt_page_cannot_show_blank_cover_or_consume_action_rows(self):
        self.s["DialogAddButton"] = lambda *_: None
        self.assertIsNone(self.s["WC3Poc_UiDialogButton"](3, "Failed row", 0))
        self.assertNotIn((3, 0), self.records)
        self.show(0, 3, True)
        self.assertIsNone(self.s["WC3PocUiPage"][0])
        self.assertEqual(self.draws, [])

        self.show(0, 1, True)
        self.show(0, 3, True)
        self.assertEqual(self.s["WC3PocUiPage"][0], 1)
        self.s["WC3Poc_UiDialogClear"](1)
        self.show(0, 1, True)
        self.assertIsNone(self.s["WC3PocUiPage"][0])
        self.assertIn(("visible", "cover", False), self.draws)

        self.s["WC3Poc_UiDialogTitle"](3, "Port closed")
        self.show(0, 3, True)
        self.assertIn(("text", "title", "Port closed"), self.draws)
        self.assertIn(("visible", self.active(0, 12), True), self.draws)
