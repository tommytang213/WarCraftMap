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
        state={"active":True,"x":0.0,"hidden":False}
        answers=[]
        def settle():
            answers.append("revealed")
            state["active"]=False
        g=dict(WC3PocOldClueCurrent={0:2},WC3PocOldClueSpeaker={0:"original"},
               WC3PocOriginalClueWitness=defaultdict(lambda:None,{2:"original"}),
               WC3PocOriginalClueX={2:0.0}, WC3PocOriginalClueY={2:0.0},
               GetUnitX=lambda _:state["x"], GetUnitY=lambda _:0.0,
               IsUnitHidden=lambda _:state["hidden"], IsUnitLoaded=lambda _:False,
               WC3Poc_OldClueShow=lambda *_:None, WC3Poc_OldClueArmed=lambda _:state["active"],
               WC3Poc_CrewAlive=lambda u,p:u=="original" and p==0,
               WC3Poc_Say=lambda *_:None, ModuloInteger=lambda a,b:a%b,
               WC3Poc_OriginalDiscovery2=settle, WC3Poc_OriginalDiscovery3=settle)
        for n in range(4,10):
            g[f"WC3Poc_OriginalQuestReply{n}"] = lambda *_:None
        run_functions(g,[(ROOT/"src/panel.j",f"WC3Poc_OldClue{name}") for name in ("Here","ForHero","Action")])
        click=g["WC3Poc_OldClueAction"]
        click(0,0,3)  # Incorrect, even while original clue is armed.
        g["WC3PocOriginalClueWitness"][2]="replaced"
        click(0,0,2)
        self.assertEqual(answers,[])
        g["WC3PocOriginalClueWitness"][2]="original"
        state["x"] = 221.0
        self.assertEqual(g["WC3Poc_OldClueForHero"](0,0,"original"),0)
        click(0,0,2)
        state["x"] = 220.0
        state["hidden"] = True
        click(0,0,2)
        state["hidden"] = False
        click(1,0,2)
        self.assertEqual(answers,[])
        self.assertEqual(g["WC3Poc_OldClueForHero"](0,0,"original"),2)
        click(0,0,12)
        self.assertEqual(answers,[])
        click(0,0,2)
        click(0,0,2)
        self.assertEqual(answers,["revealed"])

    def test_private_quest_adapter_shares_actor_scope_and_closes_both_triggers_once(self):
        from legacy_controls import add_private_quest_reply
        prompt = b"local integer existing = 2\ncall EnableTrigger(gg_trg_End)\n"
        body = (b"if((IsUnitInRange(GetEnumUnit(),npc,100.)==true))then\n"
                b"call Award(GetTriggerUnit(),GetTriggerPlayer())\n"
                b"call DestroyTrigger(gg_trg_Start)\n"
                b"call DestroyTrigger(GetTriggeringTrigger())\nendif\n")
        main = (b"local unit old = null\n"
                b"call ForGroupBJ(Owned(GetTriggerPlayer()),function Trig_EndFirstA)\n"
                b"call ForGroupBJ(Owned(GetTriggerPlayer()),function Trig_EndSecondA)\n")
        groups=[(b"Trig_EndFirstA",body),(b"Trig_EndSecondA",body),(b"Trig_EndActions",main)]
        span = b"".join(b"function "+n+b" takes nothing returns nothing\n"+b+b"endfunction\n"
                        for n,b in groups)
        tokens = b"".join(f'call TriggerRegisterPlayerChatEvent(gg_trg_End,Player({i}),"original answer",true)\n'.encode()
                         for i in range(16))
        sample = (b"function Trig_StartActions takes nothing returns nothing\n" +
                  prompt + b"endfunction\n" + span + tokens + b'return "@@ORIGINAL_QUEST_4@@"\n')
        transformed = add_private_quest_reply(
            sample,4,b"Start",b"End",hashlib.sha256(prompt).hexdigest(),
            hashlib.sha256(b"".join(n+b"\n"+b for n,b in groups)).hexdigest())
        self.assertEqual(transformed.count(b"call DestroyTrigger(gg_trg_End)"),1)
        self.assertEqual(transformed.count(b"call DestroyTrigger(gg_trg_Start)"),1)
        self.assertEqual(transformed.count(b"GetEnumUnit()==WC3PocOriginalReplyHero"),2)
        self.assertIn(b"call Award(WC3PocOriginalReplyHero,WC3PocOriginalReplyPlayer)",transformed)
        self.assertIn(b"call WC3Poc_OriginalQuestReply4(GetTriggerPlayer())",transformed)
        self.assertIn(b"return \"original answer\"",transformed)
        self.assertIn(b"set WC3PocOriginalClueWitness[i * 16 + 4] = visitor",transformed)
        self.assertIn(b"set WC3PocOriginalClueX[i * 16 + 4] = GetUnitX(visitor)",transformed)
        self.assertIn(b"set WC3PocOriginalClueIndex = 4\ncall TriggerExecute(WC3PocOriginalClueHook)",transformed)
        self.assertIn(b"set WC3PocOriginalCluePlayer = null\nset WC3PocOriginalClueIndex = 0",transformed)
        self.assertNotIn(b"DestroyTrigger(GetTriggeringTrigger())",transformed)
