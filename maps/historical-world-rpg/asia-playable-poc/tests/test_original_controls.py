import hashlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from legacy_controls import share_player_action


class OriginalControlTests(unittest.TestCase):
    def test_click_and_chat_use_one_action_and_reject_unknown_base(self):
        before = b"globals\nendglobals\n"
        header = b"function Old takes nothing returns nothing\n"
        body = b"call ExistingDialog(GetTriggerPlayer())\n"
        old = header + body + b"endfunction\n"
        after = b"function main takes nothing returns nothing\nendfunction\n"
        digest = hashlib.sha256(body).hexdigest()
        out = share_player_action(before + old + after, b"Old", b"Shared", digest)
        self.assertTrue(out.startswith(before))
        self.assertTrue(out.endswith(after))
        self.assertEqual(out.count(b"call ExistingDialog("), 1)
        self.assertIn(b"function Shared takes player p returns nothing\ncall ExistingDialog(p)", out)
        self.assertIn(header + b"call Shared(GetTriggerPlayer())\nendfunction", out)
        for invalid in (before + after, before + old + old + after,
                        before + old.replace(b"ExistingDialog", b"UnexpectedDialog") + after,
                        out):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                share_player_action(invalid, b"Old", b"Shared", digest)

    def test_world_sharing_preserves_nested_trigger_lifecycle_and_original_entry(self):
        from legacy_controls import share_world_action
        callback = (b"call Note(GetTriggerPlayer())\n"
                    b"call DestroyTrigger(GetTriggeringTrigger())\n"
                    b"call DestroyTrigger(GetTriggeringTrigger())\n")
        action = b"call Enroll(GetTriggerPlayer(), function Trig_EmpireCallback)\n"
        old = (b"function Trig_EmpireCallback takes nothing returns nothing\n" +
               callback + b"endfunction\n" +
               b"function Trig_EmpireActions takes nothing returns nothing\n" +
               action + b"endfunction\n")
        digest = hashlib.sha256(b"Trig_EmpireCallback\n" + callback +
                                b"Trig_EmpireActions\n" + action).hexdigest()
        out = share_world_action(old, b"Empire", b"Shared", digest, True)
        self.assertIn(b"call Enroll(p, function Trig_EmpireCallback)", out)
        self.assertIn(b"call Shared(GetTriggerPlayer())", out)
        self.assertEqual(out.count(b"call DestroyTrigger(gg_trg_Empire)"), 1)
        self.assertIn(b"set gg_trg_Empire = null", out)
        self.assertNotIn(b"GetTriggeringTrigger()", out)
        self.assertIn(b"call Note(GetOwningPlayer(GetEnumUnit()))", out)
        with self.assertRaises(ValueError):
            share_world_action(old.replace(b"call Note", b"call Other"), b"Empire", b"Shared", digest, True)

    def test_accession_click_requires_the_same_hero_and_seal(self):
        from jass_subset import run_functions
        state={"hero":"mine","seal":"seal"}
        calls=[]
        g=dict(WC3PocOriginalAccessionHero={0:"mine"},WC3PocOriginalAccessionSeal={0:"seal"},
               WC3Poc_OriginalAccessionCandidate=lambda p:state["hero"],
               GetItemOfTypeFromUnitBJ=lambda *_:state["seal"],
               WC3Poc_OriginalAccession=lambda *a:calls.append(a), WC3Poc_Say=lambda *_:None)
        run_functions(g,[(ROOT/"src/panel.j","WC3Poc_OriginalAccessionClick")])
        click=g["WC3Poc_OriginalAccessionClick"]
        state["seal"]="replacement"
        click(0,0)
        self.assertEqual(calls,[])
        g["WC3PocOriginalAccessionHero"][0]="mine"
        g["WC3PocOriginalAccessionSeal"][0]="seal"
        state["seal"]="seal"
        click(0,0)
        click(0,0)
        self.assertEqual(calls,[(0,)])

    def test_discovery_choice_rechecks_witness_before_original_one_shot_reward(self):
        from collections import defaultdict
        from jass_subset import run_functions
        state={"active":True}
        answers=[]
        def settle():
            answers.append("revealed")
            state["active"]=False
        g=dict(WC3PocOldClueCurrent={0:2},WC3PocOldClueSpeaker={0:"original"},
               WC3PocOriginalClueWitness=defaultdict(lambda:None,{2:"original"}),
               WC3PocHarborPanel={0:"ledger"}, DialogDisplay=lambda *_:None,
               WC3Poc_OldClueShow=lambda *_:None, WC3Poc_OldClueArmed=lambda _:state["active"],
               WC3Poc_CrewAlive=lambda u,p:u=="original" and p==0,
               WC3Poc_Say=lambda *_:None, ModuloInteger=lambda a,b:a%b,
               WC3Poc_OriginalDiscovery2=settle, WC3Poc_OriginalDiscovery3=settle)
        run_functions(g,[(ROOT/"src/panel.j","WC3Poc_OldClueAction")])
        click=g["WC3Poc_OldClueAction"]
        click(0,0,3)  # Incorrect, even while original clue is armed.
        g["WC3PocOriginalClueWitness"][2]="replaced"
        click(0,0,2)
        self.assertEqual(answers,[])
        g["WC3PocOriginalClueWitness"][2]="original"
        click(0,0,2)
        click(0,0,2)
        self.assertEqual(answers,["revealed"])
