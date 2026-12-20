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
    return add_private_discoveries(script)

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
                                      b"set WC3PocOriginalClueWitness[i * 8 + " + region + b"] = visitor\n"
                                      b"endif\n" + enabled)
                   + b"endif\nset visitor = null\n")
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
