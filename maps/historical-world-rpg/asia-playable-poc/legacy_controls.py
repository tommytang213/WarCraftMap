"""Small, build-checked adapters for inherited native player actions.

Only adapters and witnesses are stored here, never a copy of the base script.
The exact private base is already pinned by the builder.
"""
from __future__ import annotations

import hashlib
import re

# The two adapters run existing operations, without synthesizing a chat event.
# One reset is visual; the other opens the original player diplomacy dialog.
PLAYER_ACTIONS = (
    (b"Trig_JINGTOUActions", b"WC3Poc_OriginalCameraReset",
     "eaa7d7c3d2498a370fab755d02bef6a8a2bfc52eaba8cd287cbc84bcc4e9bc10"),
    (b"Trig_WaiJiao1Actions", b"WC3Poc_OpenOriginalDiplomacy",
     "36ef9426badf8a8cf2d0685eeba21517734e8a2f3d2f71989a03aed4fcb805d0"),
)


def share_player_action(script: bytes, original: bytes, shared: bytes, body_sha: str) -> bytes:
    """Move the existing body to a shared action parameterized by the event player."""
    anchor = b"function " + original + b" takes nothing returns nothing\n"
    pat = re.compile(rb"(?m)^" + re.escape(anchor) + rb"([^\n]+\n)^endfunction\n")
    matches = list(pat.finditer(script))
    if len(matches) != 1 or b"function " + shared + b" takes " in script:
        raise ValueError("original player action boundary changed: " + original.decode())
    match = matches[0]
    body = match[1]
    if (hashlib.sha256(body).hexdigest() != body_sha
            or body.count(b"GetTriggerPlayer()") != 1):
        raise ValueError("original player action witness changed: " + original.decode())
    shared_body = body.replace(b"GetTriggerPlayer()", b"p")
    return (script[:match.start()]
            + b"function " + shared + b" takes player p returns nothing\n"
            + shared_body + b"endfunction\n\n"
            + anchor + b"call " + shared + b"(GetTriggerPlayer())\nendfunction\n"
            + script[match.end():])


def add_original_controls(script: bytes) -> bytes:
    for args in PLAYER_ACTIONS:
        script = share_player_action(script, *args)
    for world in WORLD_ACTIONS:
        script = share_world_action(script, *world)
    script = add_private_discoveries(script)
    for quest in QUEST_REPLIES:
        script = add_private_quest_reply(script, *quest)
    return script

WORLD_ACTIONS = (
    (b"JIATIE", b"WC3Poc_OriginalInvitation",
     "9604c8e5ed834a8d319e97629b8188698097f00464249e76216654688d708159", False),
    (b"CHUANGUOYUXI2", b"WC3Poc_OriginalAccession",
     "8aef5d55901545340a5d7eeda8bebc8cd9393bb1a016099bc7d183331f3e5f39", True),
)


def share_world_action(script: bytes, family: bytes, shared: bytes,
                       family_sha: str, accession: bool) -> bytes:
    """Share one original synchronous world action while preserving its trigger."""
    pattern = re.compile(rb"(?ms)^function (Trig_" + re.escape(family)
                         + rb"\w+) takes nothing returns nothing\n(.*?)^endfunction\n")
    matches = list(pattern.finditer(script))
    names = [m[1] for m in matches]
    witnessed = b"".join(m[1] + b"\n" + m[2] for m in matches)
    original = b"Trig_" + family + b"Actions"
    trigger = b"gg_trg_" + family
    if (not matches or len(set(names)) != len(names) or names[-1] != original
            or len(re.findall(rb"(?m)^function " + re.escape(original) + rb" takes ", script)) != 1
            or hashlib.sha256(witnessed).hexdigest() != family_sha
            or b"function " + shared + b" takes " in script):
        raise ValueError("original world action boundary changed: " + family.decode())
    if re.search(rb"\b(?:TriggerSleepAction|PolledWait|GetTriggerUnit|GetEventPlayerChatString)\b", witnessed):
        raise ValueError("original world action requires unsupported event context")
    count = witnessed.count(b"DestroyTrigger(GetTriggeringTrigger())")
    if count != (2 if accession else 0):
        raise ValueError("original trigger lifecycle changed")
    snippets = []
    for match in matches:
        name, body = match.groups()
        if name == original:
            body = body.replace(b"GetTriggerPlayer()", b"p")
            action = (b"function " + shared + b" takes player p returns nothing\n"
                      + body + b"endfunction\n\n"
                      + b"function " + original + b" takes nothing returns nothing\n"
                      + b"call " + shared + b"(GetTriggerPlayer())\nendfunction\n")
        else:
            if accession:
                body = body.replace(b"GetTriggerPlayer()", b"GetOwningPlayer(GetEnumUnit())")
                body = body.replace(b"DestroyTrigger(GetTriggeringTrigger())",
                                    b"WC3Poc_EndOriginalAccession()")
            if b"GetTriggerPlayer()" in body or b"GetTriggeringTrigger()" in body:
                raise ValueError("unbound nested original event response")
            action = b"function " + name + b" takes nothing returns nothing\n" + body + b"endfunction\n"
        snippets.append((match.start(), match.end(), action))
    if accession:
        # Call from either original branch. Nulling the known trigger once
        # makes the click preview reflect the same one-shot lifecycle.
        lifecycle = (
            b"function WC3Poc_EndOriginalAccession takes nothing returns nothing\n"
            b"if " + trigger + b" != null then\n"
            b"call DestroyTrigger(" + trigger + b")\n"
            b"set " + trigger + b" = null\n"
            b"endif\nendfunction\n\n"
        )
        start, end, replacement = snippets[0]
        snippets[0] = (start, end, lifecycle + replacement)
    for start, end, replacement in reversed(snippets):
        script = script[:start] + replacement + script[end:]
    return script

# The expected answers are recovered from the owner's private map at build
# time and never stored in the public source. The original clue is untouched.
DISCOVERIES = (
    (2, "8a2bd39e853be89cbf474a2c2b610e6b244fba924511b6d78004d7898a39ec18",
     "e41b3f82a52d851826a56f8b90d3029b848043143bdcef109c460b41aeff7468"),
    (3, "f1c2712ef5dac16d9716882e237f6dd8bb2164cd3c79910fc4865eed67375c32",
     "ce0e16c04b022cbdcf664f81d40b5b5952b16301147df84d81d6169b2f88cd74"),
)


def _show_original_encounter(index: bytes) -> bytes:
    # The inherited code is compiled before authored JASS; dispatch through
    # a fixed initialized trigger, with no event-context or chat spoofing.
    return (b"if i >= 0 and i < 12 and WC3PocOriginalClueHook != null then\n"
            b"set WC3PocOriginalCluePlayer = Player(i)\n"
            b"set WC3PocOriginalClueIndex = " + index + b"\n"
            b"call TriggerExecute(WC3PocOriginalClueHook)\n"
            b"set WC3PocOriginalCluePlayer = null\n"
            b"set WC3PocOriginalClueIndex = 0\nendif\n")


def private_discovery(script: bytes, zone: int, prompt_sha: str, answer_sha: str) -> tuple[bytes, bytes]:
    region = str(zone).encode("ascii")
    trigger = b"gg_trg_MAP" + region + b"1"
    prompt = b"Trig_MAP" + region + b"Actions"
    answer = b"Trig_MAP" + region + b"1Actions"
    shared = b"WC3Poc_OriginalDiscovery" + region

    def exact(name, expected):
        header = b"function " + name + b" takes nothing returns nothing\n"
        matches = list(re.finditer(rb"(?ms)^" + re.escape(header)
                                   + rb"(.*?)^endfunction\n", script))
        if len(matches) != 1 or hashlib.sha256(matches[0][1]).hexdigest() != expected:
            raise ValueError("original discovery witness changed")
        return header, matches[0]

    opener, start = exact(prompt, prompt_sha)
    _, finish = exact(answer, answer_sha)
    tokens = re.findall(rb'(?m)^call TriggerRegisterPlayerChatEvent\(' + trigger
                        + rb',Player\(\d+\),"([^"\\\r\n]+)",true\)$', script)
    enabled = b"call EnableTrigger(" + trigger + b")\n"
    destroy = b"call DestroyTrigger(GetTriggeringTrigger())\n"
    if (len(tokens) != 16 or len(set(tokens)) != 1 or start[1].count(enabled) != 1
            or finish[1].count(destroy) != 1 or start.start() >= finish.start()):
        raise ValueError("original discovery routing changed")

    opener_body = (b"local unit visitor = GetTriggerUnit()\n"
                   b"local integer i = GetPlayerId(GetOwningPlayer(visitor))\n"
                   b"if " + trigger + b" != null then\n"
                   + start[1].replace(enabled,
                                      b"if i >= 0 and i < 12 then\n"
                                      b"set WC3PocOriginalClueWitness[i * 16 + " + region + b"] = visitor\n"
             b"set WC3PocOriginalClueX[i * 16 + " + region + b"] = GetUnitX(visitor)\n"
             b"set WC3PocOriginalClueY[i * 16 + " + region + b"] = GetUnitY(visitor)\n"
                                      b"endif\n" + enabled)
                   + _show_original_encounter(region) + b"endif\nset visitor = null\n")
    action_body = (b"if " + trigger + b" == null or not IsTriggerEnabled(" + trigger + b") then\n"
                   b"return\nendif\n"
                   + finish[1].replace(destroy,
                                       b"call DestroyTrigger(" + trigger + b")\n"
                                       b"set " + trigger + b" = null\n"))
    # Existing chat and the new click both call the same one-shot reward.
    new_finish = (b"function " + shared + b" takes nothing returns nothing\n"
                  + action_body + b"endfunction\n\n"
                  + b"function " + answer + b" takes nothing returns nothing\n"
                  + b"call " + shared + b"()\nendfunction\n")
    script = (script[:start.start()] + opener + opener_body + b"endfunction\n"
              + script[start.end():finish.start()] + new_finish + script[finish.end():])
    return script, tokens[0]


def add_private_discoveries(script: bytes) -> bytes:
    for zone, prompt_sha, answer_sha in DISCOVERIES:
        script, token = private_discovery(script, zone, prompt_sha, answer_sha)
        marker = b'"@@ORIGINAL_DISCOVERY_' + str(zone).encode("ascii") + b'@@"'
        if script.count(marker) != 1:
            raise ValueError("original discovery answer marker drifted")
        script = script.replace(marker, b'"' + token + b'"')
    return script

QUEST_REPLIES = (
    (4, b"RENWU75KAISHI", b"RENWU75JIESHU",
     "336837a19e3e5b2efdea70ceef666a6ae1bafe5eabf0f539e4ff3fada7990f48",
     "f67fac1387341c13899ed7b5a518a4f8e314177163239ccae99e99671b451657"),
    (5, b"RENWU96KAISHI", b"RENWU96JIESHU",
     "c4c54ba9f3e0409c36c8303e39d3caf36b055a5e20c4d33f33d3b69f7feecde7",
     "c90fcf55ef65195e568af98cc1818ab5963391b8048d86518a379bebae0a1409"),
    (6, b"RENWU105KAISHI", b"RENWU105JIESHU",
     "44b3295906dfe15168e70d81b68f1a6211bd60f7f976273265dbc2234491edc0",
     "429efae33f3fb9c38e2441d023ba9f390db9a9d25b58bf988bae73f7b6374557"),
    (7, b"RENWU106KAISHI", b"RENWU106JIESHU",
     "1e770bd47933c133b82d0574794466ef2592190bf55398e8f0dcbad99c12b6c0",
     "8763fe672bbda172b48f116a28574699f21c8335396b89f49648febbb40b0c57"),
    (8, b"RENWU112KAISHI", b"RENWU112JIESHU",
     "ec6f5f933b593746d4c444d855ee415786a39351aff87370e0138d9fbea78d6c",
     "2cd5b34de9600b4221fc4fba1a12e9caf05b807a3fff8eb83ef02e1fa6ef1073"),
    (9, b"JUQING7JIESHU1", b"JUQING7JIESHU2",
     "4d09e04b89739ea4e74249ab6efdeff4af7bf14d1b62f33b84e372aec05515cc",
     "3a7ae3934a99ecdcb3081135386a4a6c883cff9d01d404f4a7dcd12cfc3a2aec"),
)


def add_private_quest_reply(script: bytes, index: int, start_name: bytes,
                            finish: bytes, opener_sha: str, finish_sha: str) -> bytes:
    """Bind the original quest reply to its witnessed hero, without fabricating chat."""
    idx = str(index).encode("ascii")
    trigger = b"gg_trg_" + finish
    starter = b"gg_trg_" + start_name
    shared = b"WC3Poc_OriginalQuestReply" + idx
    end = b"WC3Poc_EndOriginalQuestReply" + idx
    opener = b"function Trig_" + start_name + b"Actions takes nothing returns nothing\n"
    openings = list(re.finditer(rb"(?ms)^" + re.escape(opener) + rb"(.*?)^endfunction\n", script))
    group = list(re.finditer(rb"(?ms)^function (Trig_" + re.escape(finish)
                            + rb"\w+) takes nothing returns nothing\n(.*?)^endfunction\n", script))
    action = b"Trig_" + finish + b"Actions"
    original = b"".join(m[1] + b"\n" + m[2] for m in group)
    tokens = re.findall(rb'(?m)^call TriggerRegisterPlayerChatEvent\(' + trigger
                        + rb',Player\(\d+\),"([^"\\\r\n]+)",true\)$', script)
    marker = b'"@@ORIGINAL_QUEST_' + idx + b'@@"'
    destroy_end = b"call DestroyTrigger(GetTriggeringTrigger())"
    destroy_start = b"call DestroyTrigger(" + starter + b")\n"
    enabled = b"call EnableTrigger(" + trigger + b")\n"
    if (len(openings) != 1 or not group or group[-1][1] != action
            or hashlib.sha256(openings[0][1]).hexdigest() != opener_sha
            or hashlib.sha256(original).hexdigest() != finish_sha
            or original.count(destroy_end) != 2 or original.count(destroy_start) != 2
            or openings[0][1].count(enabled) != 1
            or len(tokens) != 16 or len(set(tokens)) != 1 or script.count(marker) != 1
            or re.search(rb"\b(?:TriggerSleepAction|PolledWait|GetEventPlayerChatString)\b", original)):
        raise ValueError("original quest reply witness changed: " + finish.decode())

    # Preserve the original range, item/title and quest-book conditions.
    # Original chat lacked an event unit; the witnessed hero is now supplied
    # explicitly by both click and optional chat to the same reward code.
    final = []
    for match in group:
        name, body = match.groups()
        header = b"function " + name + b" takes nothing returns nothing\n"
        if name == action:
            body = body.replace(b"GetTriggerPlayer()", b"p")
            first_call = body.index(b"call ForGroupBJ(")
            body = (body[:first_call]
                    + b"local integer i = GetPlayerId(p)\n"
                    + b"local unit hero = null\n"
                    + b"if i < 0 or i >= 12 or " + trigger + b" == null or not IsTriggerEnabled(" + trigger + b") or WC3PocOriginalReplyPlayer != null then\nreturn\nendif\n"
                    + b"set hero = WC3PocOriginalClueWitness[i * 16 + " + idx + b"]\n"
                    + b"if hero == null or GetOwningPlayer(hero) != p or GetWidgetLife(hero) <= 0.405 or IsUnitType(hero, UNIT_TYPE_DEAD) then\nset hero = null\nreturn\nendif\n"
                    + b"set WC3PocOriginalReplyPlayer = p\nset WC3PocOriginalReplyHero = hero\n"
                    + body[first_call:]
                    + b"set WC3PocOriginalReplyHero = null\nset WC3PocOriginalReplyPlayer = null\nset hero = null\n")
            replacement = (b"function " + shared + b" takes player p returns nothing\n" + body
                           + b"endfunction\n\n" + header + b"call " + shared
                           + b"(GetTriggerPlayer())\nendfunction\n")
        else:
            if destroy_end in body:
                gate = b'if((IsUnitInRange(GetEnumUnit(),'
                if body.count(gate) != 1:
                    raise ValueError("original quest range gate drifted")
                body = body.replace(gate, b"if((" + trigger
                                    + b"!=null)and(GetEnumUnit()==WC3PocOriginalReplyHero)and(IsUnitInRange(GetEnumUnit(),")
            body = (body.replace(destroy_start, b"")
                    .replace(destroy_end, b"call " + end + b"()")
                    .replace(b"GetTriggerPlayer()", b"WC3PocOriginalReplyPlayer")
                    .replace(b"GetTriggerUnit()", b"WC3PocOriginalReplyHero"))
            if b"GetTriggeringTrigger()" in body:
                raise ValueError("unbound original quest trigger response")
            replacement = header + body + b"endfunction\n"
        final.append((match.start(), match.end(), replacement))

    lifecycle = (b"function " + end + b" takes nothing returns nothing\n"
                 + b"if " + starter + b" != null then\ncall DestroyTrigger(" + starter
                 + b")\nset " + starter + b" = null\nendif\n"
                 + b"if " + trigger + b" != null then\ncall DestroyTrigger(" + trigger
                 + b")\nset " + trigger + b" = null\nendif\nendfunction\n\n")
    a,b,r = final[0]
    final[0] = (a,b,lifecycle + r)
    opening = openings[0]
    learn = (b"set visitor = GetTriggerUnit()\n"
             b"set i = GetPlayerId(GetOwningPlayer(visitor))\n"
             b"if i >= 0 and i < 12 then\n"
             b"set WC3PocOriginalClueWitness[i * 16 + " + idx + b"] = visitor\n"
             b"set WC3PocOriginalClueX[i * 16 + " + idx + b"] = GetUnitX(visitor)\n"
             b"set WC3PocOriginalClueY[i * 16 + " + idx + b"] = GetUnitY(visitor)\n"
             b"endif\n" + enabled)
    body = opening[1]
    locals_end = re.match(rb"(?:local [^\n]+\n)*",body).end()
    body = (body[:locals_end] + b"local unit visitor = null\nlocal integer i = 0\n"
            + b"if " + trigger + b" == null then\nreturn\nendif\n"
            + body[locals_end:].replace(enabled,learn) + _show_original_encounter(idx) + b"set visitor = null\n")
    final.append((opening.start(),opening.end(),opener + body + b"endfunction\n"))
    for a,b,replacement in sorted(final, reverse=True):
        script = script[:a] + replacement + script[b:]
    return script.replace(marker, b'"' + tokens[0] + b'"')
