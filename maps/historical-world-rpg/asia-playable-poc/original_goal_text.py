"""Align the original F9 objectives with the non-terminal campaign."""
from hashlib import sha256
import re


def align_original_goal_text(script):
    pattern = rb'(?m)^call CreateQuestBJ\(bj_QUESTTYPE_REQ_DISCOVERED,"' + "勝利".encode() + rb'",.*$'
    rows = list(re.finditer(pattern, script))
    if len(rows) != 1 or sha256(rows[0][0]).hexdigest() != "9cc5c743f4d607364b90fc90a2ebeb1ac53d4702857766fceab9b92ade9995a0":
        raise ValueError("original F9 objectives witness changed")
    icon = rows[0][0].rsplit(b',', 1)[1]
    lines = r"擊敗蛟龍。\n你或盟友持有 6 座皇宮。\n在原來的國庫累積 5,000 兩金。\n達成後旅程繼續；可向港口聯絡人打聽後續委託。"
    copy = ('call CreateQuestBJ(bj_QUESTTYPE_REQ_DISCOVERED,"航海里程碑","'+lines+'",').encode()
    return script[:rows[0].start()] + copy + icon + script[rows[0].end():]
