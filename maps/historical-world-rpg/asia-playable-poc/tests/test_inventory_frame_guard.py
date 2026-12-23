from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/inventory_view.j"


class InventoryFrameBoot(unittest.TestCase):
    def test_rejected_children_do_not_use_invalid_frame_handles(self):
        calls=[]
        state={"frame":None}
        def use(*args):
            self.assertIsNotNone(args[0])
            calls.append(args)
        env=dict(WC3PocInvViewRoot="root",FRAMEPOINT_TOPLEFT=1,TEXT_JUSTIFY_MIDDLE=2,TEXT_JUSTIFY_LEFT=3,
                 BlzCreateFrameByType=lambda *a:state["frame"])
        for key in ("AbsPoint","Size","Texture","Enable","Level","TextAlignment","Text","Scale"):
            env["BlzFrameSet"+key]=use
        run_functions(env,[(SRC,"WC3Poc_"+n) for n in ("InvViewArt","InvViewText")])
        self.assertIsNone(env["WC3Poc_InvViewArt"]("art","background",0,0,1,1,0))
        self.assertIsNone(env["WC3Poc_InvViewText"]("text","title",0,0,1,1,1))
        self.assertEqual(calls,[])
        state["frame"]="alive"
        self.assertEqual(env["WC3Poc_InvViewArt"]("art","background",0,0,1,1,0),"alive")
        self.assertEqual(env["WC3Poc_InvViewText"]("text","title",0,0,1,1,1),"alive")
        self.assertGreater(len(calls),0)

    def test_aborted_optional_overlay_does_not_dismiss_or_mutate_other_ui(self):
        removed,notes=[],[]
        def unexpected(*_):
            self.fail("An unavailable panel must not mutate or hide other UI")
        env=dict(WC3PocInvViewRoot="old root",WC3PocInvLauncher="sibling",WC3PocInvInputReady=True,GetPlayerId=int,
            DestroyTrigger=lambda t:removed.append(("trigger",t)),BlzDestroyFrame=lambda f:removed.append(("frame",f)),
            WC3Poc_Say=lambda p,s:notes.append((p,s)), WC3Poc_InvSelectedHero=lambda _:None, WC3Poc_UiDismiss=unexpected, WC3Poc_InvQuoteClear=unexpected,
            WC3PocInvViewVisible={}, WC3PocInvViewCell={}, WC3Poc_InvViewRender=unexpected,
            GetLocalPlayer=lambda:0,BlzFrameSetVisible=unexpected)
        run_functions(env,[(SRC,"WC3Poc_"+n) for n in ("InvViewBootAbort","InvViewOpen")])
        env["WC3Poc_InvViewBootAbort"]("click","escape")
        env["WC3Poc_InvViewBootAbort"](None,None)
        env["WC3Poc_InvViewOpen"](0)
        self.assertEqual(removed,[("trigger","click"),("trigger","escape"),("frame","sibling"),("frame","old root")])
        self.assertFalse(env["WC3PocInvInputReady"])
        self.assertIsNone(env["WC3PocInvLauncher"])
        self.assertIn("original inventory still works",notes[0][1])
        self.assertEqual(env["WC3PocInvViewVisible"],{})

    def test_characters_only_overlay_closes_on_ship_selection_without_stealing_other_ui(self):
        events=[]
        selected={0:"hero"}
        env=dict(GetPlayerId=int,Player=int,GetLocalPlayer=lambda:0,
            WC3PocInvViewRoot="root",WC3PocInvLauncher="launcher",WC3PocInvInputReady=True,WC3PocBootComplete=True,
            WC3PocInvViewVisible=defaultdict(bool), WC3PocInvViewCell=defaultdict(int),
            WC3PocInvViewHeroToken={0:"hero"}, WC3PocUiPage=defaultdict(lambda:None),
            WC3Poc_InvSelectedHero=selected.get, GetUnitAbilityLevel=lambda u,a:0,
            WC3Poc_UiDismiss=lambda _:events.append("dismiss"),
            WC3Poc_InvQuoteClear=lambda _:events.append("clear quote"),
            WC3Poc_SatchelUiClear=lambda _:events.append("clear bag"),
            WC3Poc_GearUiClear=lambda _:events.append("clear gear"),
            WC3Poc_InvViewRender=lambda _:events.append("render"),
            WC3Poc_Say=lambda *_:None,BlzFrameSetVisible=lambda *a:events.append(a))
        run_functions(env,[(SRC,"WC3Poc_"+n) for n in ("InvViewOpen","InvViewClose","InvViewRefreshOpen")])
        op,refresh=env["WC3Poc_InvViewOpen"],env["WC3Poc_InvViewRefreshOpen"]
        op(0)
        self.assertTrue(env["WC3PocInvViewVisible"][0])
        self.assertIn(("root",True),events)
        selected[0]=None
        events.clear()
        refresh()
        self.assertFalse(env["WC3PocInvViewVisible"][0])
        self.assertIsNone(env["WC3PocInvViewHeroToken"][0])
        self.assertIn(("root",False),events)
        self.assertNotIn("render",events)
        self.assertNotIn("dismiss",events)
        events.clear()
        op(0)
        self.assertEqual(events,[])
        selected[0]="other hero"
        refresh()
        self.assertFalse(env["WC3PocInvViewVisible"][0])
        op(0)
        self.assertTrue(env["WC3PocInvViewVisible"][0])
        env["WC3PocInvViewRoot"]=None  # Lost optional view, still clear logic safely.
        events.clear()
        refresh()
        self.assertFalse(env["WC3PocInvViewVisible"][0])
        self.assertNotIn(("root",False),events)
        self.assertNotIn((None,False),events)

    def test_one_failed_frame_registration_stops_the_whole_sheet_from_opening(self):
        bound=[]
        def register(trigger,frame,event):
            bound.append((trigger,frame,event))
            return None if frame=="no receiver" else "event"
        env=dict(WC3PocInvInputReady=True,FRAMEEVENT_CONTROL_CLICK=1,BlzTriggerRegisterFrameEvent=register)
        run_functions(env,[(SRC.with_name("panel_nonmodal.j"),"WC3Poc_InvViewBindFrame")])
        bind=env["WC3Poc_InvViewBindFrame"]
        bind("receiver","healthy",)
        self.assertTrue(env["WC3PocInvInputReady"])
        bind("receiver","no receiver")
        bind("receiver","later")
        self.assertFalse(env["WC3PocInvInputReady"])
        self.assertEqual(bound,[("receiver","healthy",1),("receiver","no receiver",1)])

    def test_the_native_cast_listener_is_registered_before_frame_setup(self):
        source=SRC.read_text().split("function WC3Poc_InvViewInit takes",1)[1]
        self.assertLess(source.index("EVENT_PLAYER_UNIT_SPELL_EFFECT"),source.index("if origin == null"))
        self.assertLess(source.index("function WC3Poc_OriginalCaptainAction"),source.index("BlzCreateFrameByType"))
        self.assertEqual(source.count("function WC3Poc_OriginalCaptainAction"),1)
