"""Replace obsolete typed-command guidance after the private control adapters.

Original private strings stay in the map. Exact line hashes enforce scope;
only a display literal is rewritten, not registration or quest semantics.
"""
import hashlib
import re
from collections import Counter

# (original literal line witness, field index, authored replacement, count)
# None indicates append a local reply hint to the existing private clue.
GUIDANCE = (
    ("7f1641448598b40d47995fac05e0803ecfd104261d9599d164e92fb51ced20ea", 1,
     r"在港口議事處選擇「勢力宣戰與結盟」，即可設定外交。結盟須雙方同意；敵對電腦不會同意結盟。\n攻擊其他勢力單位會使雙方成為敵對關係。", 1),
    ("d834bdd74612a8e4ba9ebf863cd45839734890525d8cb45dfa88f3f02da6b98f", 0,
     "禁止攻擊非敵對國。請到港口議事處選擇「勢力宣戰與結盟」。", 1),
    ("9cf5f7a2b6ecd05e8b76da36d1642c14ac94da8d2d580d9947c1d61ec81284cd", 0,
     r"|cffff8c00歡迎來到大航海時代\n在貨運碼頭可選擇「擴闊鏡頭視野」。\n等級提高會增加原有物品欄。\n除特殊情況外，一般任務均由船長接取及完成。|r", 5),
    ("aa3079d40308637e7f1d2da91a11a5c4a8a336a3d69d7d4503e6087ae84ab588", 0,
     "|cffff8c00在港口議事處選擇「勢力宣戰與結盟」可改變外交關係。結盟須雙方同意。|r", 3),
    ("7449d1f08589e3c6f89fa50d21c44498dbf18b47e00f74128a87ac05f7bc5726", 0, None, 1),
    ("c0c7069fcfe088c69fb5b2114c0f868cbe89ee5f03b0aa5d92b1f17af0bfda00", 0, None, 1),
)
LITERAL = re.compile(rb'"(?:\\.|[^"\\])*"')


def localize_original_control_guidance(script: bytes) -> bytes:
    indexed = {row[0]: row[1:] for row in GUIDANCE}
    counts = Counter()
    lines = []
    for padded in script.splitlines(keepends=True):
        line = padded.rstrip(b"\r\n")
        witness = hashlib.sha256(line).hexdigest()
        if witness in indexed:
            index, authored, _ = indexed[witness]
            fields = list(LITERAL.finditer(line))
            if index >= len(fields):
                raise ValueError("inherited display literal boundary changed")
            field = fields[index]
            if authored is None:
                original = field[0].decode("utf-8")
                if not original.endswith('答案）"') or '（' not in original:
                    raise ValueError("inherited clue guidance boundary changed")
                authored = original[:original.rfind('（')][1:] + "（請讓原來的英雄留在附近，並選擇回答。）"
            new = line[:field.start()] + b'"' + authored.encode("utf-8") + b'"' + line[field.end():]
            counts[witness] += 1
            padded = new + padded[len(line):]
        lines.append(padded)
    if counts != Counter({row[0]:row[3] for row in GUIDANCE}):
        raise ValueError("original control guidance witness count changed")
    return b"".join(lines)


def share_original_relation_commit(script: bytes) -> bytes:
    """Share the exact observed alliance/war body, keeping old modal aliases."""
    witnesses = {4: "49e14c0aa63a5044cafb81237f26b540d89c6972d86d30615918d27ff20d6a6a",
                 5: "339b82517b15202dd1f24cc56f88f20a93fdb8ba2846ce12b187cad4015020c2"}
    bodies = []
    changes = []
    start_mark = b"if((udg_WaiJiaoID[GetConvertedPlayerId(GetTriggerPlayer())]==13))then\n"
    end_mark = b"else\nendif\nset bj_forLoopAIndex=bj_forLoopAIndex+1\nendloop\n"
    for n, witness in witnesses.items():
        pattern = rb"(?ms)^function Trig_WaiJiao" + str(n).encode() + rb"Actions takes nothing returns nothing\n(.*?)^endfunction"
        matches = list(re.finditer(pattern, script))
        if len(matches) != 1 or hashlib.sha256(matches[0][1]).hexdigest() != witness:
            raise ValueError("original diplomacy commit boundary changed")
        match = matches[0]
        body = match[1]
        offset = body.index(start_mark)
        if not body.endswith(end_mark):
            raise ValueError("original diplomacy exit changed")
        stop = len(body) - len(end_mark)
        shared = body[offset:stop]
        shared = shared.replace(b"udg_WaiJiaoID[GetConvertedPlayerId(GetTriggerPlayer())]", b"mode")
        shared = shared.replace(b"GetTriggerPlayer()", b"p").replace(b"ConvertedPlayer(bj_forLoopAIndex)", b"target")
        bodies.append(shared)
        old_dispatch = (b"call WC3Poc_OriginalRelationCommit(GetTriggerPlayer(),ConvertedPlayer(bj_forLoopAIndex),"
                        b"udg_WaiJiaoID[GetConvertedPlayerId(GetTriggerPlayer())])\n")
        changes.append((match, body[:offset] + old_dispatch + body[stop:]))
    if bodies[0] != bodies[1] or b"GetTriggerPlayer" in bodies[0] or b"bj_forLoopAIndex" in bodies[0]:
        raise ValueError("original diplomacy branches diverged")
    for match, body in reversed(changes):
        script = script[:match.start(1)] + body + script[match.end(1):]
    anchor = b"function Trig_WaiJiao4Actions takes nothing returns nothing\n"
    shared = b"function WC3Poc_OriginalRelationCommit takes player p, player target, integer mode returns nothing\n" + bodies[0] + b"endfunction\n"
    if script.count(anchor) != 1:
        raise ValueError("original diplomacy insertion point changed")
    return script.replace(anchor, shared + anchor, 1)
