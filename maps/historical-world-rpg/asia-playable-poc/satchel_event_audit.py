"""Screen and isolate exact inherited item action paths for an opt-in test build."""
from hashlib import sha256
import re

EVENTS = rb"EVENT_PLAYER_UNIT_(?:PICKUP|DROP|PAWN|SELL)_ITEM"
REG = re.compile(rb"(?m)^call TriggerRegisterAnyUnitEventBJ\((\w+),(" + EVENTS + rb")\)$")
MARKERS = re.compile(EVENTS)
RAW_ID = re.compile(rb"(?:ZI[A-Z0-9]{2}|ZE0[1-9ABC]|ZP0[12])\Z")
ACTION_SHA = "32247ca151224926d45ccd3f73de10037532b57c8c662ca8cac656a6d5031347"


def action_plan(script):
    """Refuse unknown event registration forms, duplicate paths or changed witnesses."""
    rows = REG.findall(script)
    if len(MARKERS.findall(script)) != len(rows) or len(set(rows)) != len(rows) or not rows:
        raise ValueError("item event registration shape changed")

    verified = []
    proof = []
    for trigger, event in sorted(rows):
        actions = re.findall(rb"(?m)^call TriggerAddAction\(" + trigger + rb",function (\w+)\)$", script)
        if len(actions) != 1:
            raise ValueError("item event action count changed")
        name = actions[0]
        matches = list(re.finditer(rb"(?ms)^function " + name + rb" takes nothing returns nothing\n(.*?)^endfunction\b", script))
        if len(matches) != 1 or not matches[0][1] or matches[0][1].startswith(b"local "):
            raise ValueError("item action missing or has local initializer")
        match = matches[0]
        proof.append(b":".join((trigger,event,name,sha256(match[1]).hexdigest().encode("ascii"))))
        verified.append((match.start(1),name,event))
    if len({m for m,_,_ in verified}) != len(verified):
        raise ValueError("inherited item action has ambiguous ownership")
    return verified, sha256(b"\n".join(proof)).hexdigest()


def fixture_guard(raw_ids, native):
    return b"if " + b" or ".join(
        b"GetItemTypeId(" + native + b"())=='" + raw + b"'" for raw in sorted(raw_ids)
    ) + b" then\nreturn\nendif\n"


def guard_fixture(script, raw_ids, *, expected=ACTION_SHA):
    """Guard only isolated new object types; do not modify default map assembly."""
    if type(raw_ids) not in (tuple,list) or not raw_ids or len(raw_ids) > 24 or any(
        type(raw) is not bytes or not RAW_ID.fullmatch(raw) or b"'" + raw + b"'" in script for raw in raw_ids
    ) or len(set(raw_ids)) != len(raw_ids):
        raise ValueError("unknown or colliding satchel fixture item ID")
    plan, got = action_plan(script)
    if got != expected:
        raise ValueError("inherited item action witness changed")
    for pos, _, event in sorted(plan, reverse=True):
        native = b"GetSoldItem" if event.endswith((b"PAWN_ITEM", b"SELL_ITEM")) else b"GetManipulatedItem"
        guard = fixture_guard(raw_ids, native)
        script = script[:pos] + guard + script[pos:]
    return script
