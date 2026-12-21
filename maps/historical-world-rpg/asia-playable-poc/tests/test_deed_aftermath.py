from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions
from original_goal_text import align_original_goal_text

SRC = Path(__file__).resolve().parents[1] / "src"


class DeedAftermathTests(unittest.TestCase):
    def test_personal_original_deed_flag_opens_only_its_own_port_story(self):
        env = dict(WC3PocStoryGateKind={244:19,245:19,246:19,247:19},
                   WC3PocStoryGateValue={244:1,245:2,246:3,247:4},
                   WC3PocDeedDone=defaultdict(bool,{1:True,6:True,11:True,4:True}),
                   Player=int, GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:100,
                   WC3Poc_SponsorAudience=lambda *_:False, WC3Poc_PoliticalTradeOpen=lambda *_:False,
                   WC3Poc_TownPetitionChoice=lambda *_:0, WC3Poc_SponsorPetition=lambda *_:False,
                   WC3Poc_StoryGateOpen=lambda _:self.fail("must not use global gate"))
        run_functions(env, [(SRC/"ports.j","WC3Poc_StoryPlayerGateOpen")])
        f=env["WC3Poc_StoryPlayerGateOpen"]
        for player in range(3):
            self.assertEqual([f(n,player) for n in range(244,248)],
                             [idx==player for idx in range(4)])
        self.assertFalse(f(244,12))

    def test_unknown_native_objective_text_requires_review(self):
        with self.assertRaisesRegex(ValueError,"witness changed"):
            align_original_goal_text('call CreateQuestBJ(bj_QUESTTYPE_REQ_DISCOVERED,"勝利","unexpected","icon")'.encode())
