"""Observe exact native quest settlements in verified named city regions."""
from hashlib import sha256
import re

# Quest ID, receiving region, exact receiver, and pinned action/init hashes.
# IDs are observational seams only: the original actions keep their rewards.
QUESTS = (
    (25, b"GUANGZHOU", b"gg_unit_h00P_0834", "151d9f2377b8b7c8a06c6c7b32984ba5a5171f47354a671d79a499522e6318b1", "71266dbce7cda262d4b9d3d86a61e234880a68a61518edc655e6d7d9a13250c9"),
    (38, b"QUAN_ZHOU", b"gg_unit_h03O_1030", "30452674845748cdf7ecda7622b92c89537c059797468a27b2de24de8d592650", "7c86d66da9c1294fe4f0465f4e092a2be58f1898df08a2a982a4cd1fbc745747"),
    (39, b"QUAN_ZHOU", b"gg_unit_h05D_0664", "83dd937b78f30f7e70d42ecfb483f1bb75143da6798158d37c6a375bd94037dd", "e0d6b6f0b59af4927e67673ea6cf5c54e345233957e81c3a35f1b8861f31dc06"),
    (81, b"CHANGQI", b"gg_unit_h005_0510", "fb64a408b0d79eaf40d16359fefcfbbb64c4e1d1294cc6c784d7a03cd78c7d0e", "ac7e1135db2065d03764243400a06be672e5c7c3c0eb9ac2bde37fe076b3dacd"),
    (82, b"CHANGQI", b"gg_unit_h052_0375", "9550f810aa6f36501f946e2767cf1a6b08108ebb608028137ae0dea395c6ea58", "1f82d0558c08c22121384e779912bcb8fdc4f8b8a40b19cfbd6b1665963f77f4"),
)
LABELS = {b"GUANGZHOU": "廣州府", b"QUAN_ZHOU": "泉州府", b"CHANGQI": "長崎町"}

def _function(script, name, digest):
    rows = re.findall(rb"(?ms)^function " + name + rb" takes[^\n]*\n.*?^endfunction$", script)
    if len(rows) != 1 or sha256(rows[0]).hexdigest() != digest:
        raise ValueError("original local quest function witness changed")
    return rows[0]

def record_original_local_quests(script):
    result = script
    for slot, (quest, region, receiver, action_sha, init_sha) in enumerate(QUESTS, 1):
        number = str(quest).encode()
        stem = b"RENWU" + number + b"JIESHU"
        action = _function(script, b"Trig_" + stem + b"Actions", action_sha)
        init = _function(script, b"InitTrig_" + stem, init_sha)
        if b"TriggerRegisterUnitInRangeSimple(gg_trg_" + stem + b",100.," + receiver + b")" not in init:
            raise ValueError("original quest receiver changed")
        rect = re.findall(rb"(?m)^set gg_rct_" + region + rb"=Rect\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)$", script)
        placed = re.findall(rb"(?m)^set " + receiver + rb"=CreateUnit\(p,'[A-Za-z0-9]{4}',([-\d.]+),([-\d.]+),[-\d.]+\)$", script)
        label = b'CreateTextTagLocBJ("' + LABELS[region].encode() + b'",GetRectCenter(gg_rct_' + region + b'),'
        if len(rect) != 1 or len(placed) != 1 or script.count(label) != 1:
            raise ValueError("original quest city witness changed")
        left, bottom, right, top = map(float, rect[0])
        x, y = map(float, placed[0])
        if not (left <= x <= right and bottom <= y <= top):
            raise ValueError("quest receiver outside verified city")
        # These action functions have one already verified reward path.
        if slot <= 2:
            anchor = b"set udg_wanjiarenwu" + number + b"F9[GetConvertedPlayerId(GetTriggerPlayer())]=Player(PLAYER_NEUTRAL_AGGRESSIVE)\nelse\n"
            insertion = anchor[:-len(b"else\n")]
            replaced = insertion + b"call WC3Poc_ObserveLocalQuest(GetOwningPlayer(GetTriggerUnit())," + str(slot).encode() + b")\nelse\n"
        else:
            anchor = b"call DestroyTrigger(GetTriggeringTrigger())\nelse\n"
            replaced = b"call WC3Poc_ObserveLocalQuest(GetOwningPlayer(GetTriggerUnit())," + str(slot).encode() + b")\n" + anchor
        if action.count(anchor) != 1 or result.count(action) != 1:
            raise ValueError("original quest commit seam changed")
        result = result.replace(action, action.replace(anchor, replaced, 1), 1)
    return result
