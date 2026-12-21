"""Observe the original Hangzhou commerce-opening quest at its commit point."""
from hashlib import sha256
import re

PROOF = {
    b"Trig_RENWU79KAISHIConditions": "5a14872c8edb7e56dfa1dcbe324db34ab5692558823b7cade809ba76d191f539",
    b"Trig_RENWU79KAISHIActions": "076963fb6f5b38e8b17e51586b2c1c65b2f0aaf9aff5b776059610d8dab778ff",
    b"InitTrig_RENWU79KAISHI": "1fed60dfba984c3052132d2d7fedc4581694f7bc5f4098e0836a07595be1fda1",
}


def record_hangzhou_opening(script):
    for name, expected in PROOF.items():
        rows = list(re.finditer(rb"(?ms)^function " + name + rb" takes[^\n]*\n.*?^endfunction$", script))
        if len(rows) != 1 or sha256(rows[0][0]).hexdigest() != expected:
            raise ValueError("original Hangzhou opening witness changed")
    anchor = b"call DestroyTrigger(GetTriggeringTrigger())\nendfunction\nfunction InitTrig_RENWU79KAISHI takes"
    if script.count(anchor) != 1:
        raise ValueError("original Hangzhou commit seam changed")
    return script.replace(anchor, b"call WC3Poc_ObserveHangzhouOpening(GetOwningPlayer(GetTriggerUnit()))\n" + anchor, 1)


def bind_hangzhou_dispatch(source):
    anchor = b"    if (port == 4 and WC3PocStoryResult[i * 256 + 216] == 432)"
    if source.count(anchor) != 1:
        raise ValueError("Hangzhou freight surety seam changed")
    eligibility = (b"(port == 4 and WC3PocLegacyHangzhouOpened[i] and not IsPlayerEnemy(p, Player(7))"
                   b" and not IsPlayerEnemy(Player(7), p))")
    return source.replace(anchor, anchor + b" or " + eligibility, 1)
