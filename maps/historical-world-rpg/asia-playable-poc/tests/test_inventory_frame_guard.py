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
            WC3Poc_Say=lambda p,s:notes.append((p,s)), WC3Poc_UiDismiss=unexpected, WC3Poc_InvQuoteClear=unexpected,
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
