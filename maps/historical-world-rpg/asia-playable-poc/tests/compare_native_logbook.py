#!/usr/bin/env python3
"""Compare two native, non-paused logbook audit snapshots. Never creates evidence."""
from pathlib import Path
import re
import sys

ROW = re.compile(r"(?:^|\s)\[#40\] (\d+):(\d+):(-?\d+(?:[=,]-?\d+)*)(?:\s|$)")
MANDATORY = {(k, 0) for k in (0, 1, 2, 3, 4, 9, 10, 11, 12, 19, 20, 21, 22, 23, 24, 25, 99)}


TRADE_AUTHORITY_ROWS = {(26, port) for port in (1, 5, 8)}
MERCHANT_ROWS = {(27, port) for port in range(1, 12)} | {(28, 0)}
FOOD_ROWS = {(29, port) for port in range(1, 12)} | {(30, 0)}
DEED_ROWS = {(31, 0)}
PERSONAL_ROWS = {(32, 0), (33, 0)}
STANDING_FREIGHT_ROWS = {(34, 0)}
ORIGINAL_BANK_ROWS = {(35, 0)}


def last_snapshot(text):
    result = None
    active = {}
    for line in text.splitlines():
        if not (m := ROW.search(line)):
            continue
        kind, key, data = m.groups()
        label = int(kind), int(key)
        if label == (0, 0):
            active = {}
        elif not active:
            continue
        if label in active:
            raise ValueError(f"duplicate audit row: {label}")
        parts = data.split(",")
        if ((label[0] == 5 and (len(parts) != 8 or any(flag not in {"0", "1"} for flag in parts[5:]))) or
                (label == (24, 0) and not data.isdigit()) or
                (label == (25, 0) and (len(parts) != 3 or not all(x.isdigit() for x in parts) or parts[0] not in {"0", "1"}))):
            raise ValueError(f"invalid audit fields: {label}")
        if label[0] == 26:
            if label not in TRADE_AUTHORITY_ROWS or len(parts) != 4 or not all(p.lstrip("-").isdigit() for p in parts):
                raise ValueError(f"invalid trade authority row: {label}")
            native, customs, original_war, closure = map(int, parts)
            if (not -1 <= native <= 31 or not 0 <= customs <= 15 or original_war not in (0, 1)
                    or closure not in (0, 1, 2, 3) or (original_war == 0 and closure == 2)
                    or (original_war == 1 and (native == -1 or closure not in (1, 2)))):
                raise ValueError(f"invalid trade authority fields: {label}")
        if label[0] == 27:
            own_market = (label[1] - 1) * 6
            if (label not in MERCHANT_ROWS or not re.fullmatch(r"[0-3]{66}", data)
                    or data[own_market:own_market + 6] != "000000"):
                raise ValueError(f"invalid merchant route row: {label}")
        if label[0] == 28 and (label != (28, 0) or not re.fullmatch(r"-?\d+", data)):
            raise ValueError(f"invalid merchant profit row: {label}")
        if label[0] == 29 and (label not in FOOD_ROWS or len(parts) != 3
                or not all(v.isdigit() for v in parts) or parts[1] not in {"1", "2", "3", "4"}
                or (parts[1] == "4" and int(parts[0]) == 0)):
            raise ValueError(f"invalid rice reserve row: {label}")
        if label[0] == 30 and (label != (30, 0) or not data.isdigit()):
            raise ValueError(f"invalid relief deadline row: {label}")
        if label[0] == 31:
            if (label not in DEED_ROWS or len(parts) != 6 or not all(p.isdigit() for p in parts)
                    or any(parts[n] not in {"0", "1"} or (parts[n] == "0" and parts[n+1] != "0")
                           for n in (0, 2, 4))):
                raise ValueError(f"invalid original milestone row: {label}")
        if label[0] == 32 and (label != (32, 0) or not re.fullmatch(
                r"[01]{11},[01]{6},[01]{11},[01]{11},[01]{22}", data)):
            raise ValueError(f"invalid personal completion row: {label}")
        if label[0] == 33:
            if (label != (33, 0) or len(parts) != 3 or parts[1] not in {"0", "1"}
                    or not parts[0].isdigit() or not parts[2].lstrip("-").isdigit()):
                raise ValueError(f"invalid clue fields: {label}")
            clue, waypoint, actor = map(int, parts)
            if (not 0 <= clue <= 6 or actor not in {-1, 0, *range(1, 7), *range(11, 15)}
                    or (clue == 0 and (waypoint != 0 or actor != 0))
                    or (clue > 0 and (actor == 0 or (waypoint == 1 and clue < 4)))):
                raise ValueError(f"invalid active clue row: {label}")
        if label[0] == 34:
            if (label not in STANDING_FREIGHT_ROWS or len(parts) != 24 or parts[0] not in {"0","1"}
                    or not re.fullmatch(r"[01]{22}", parts[1]) or not all(n.isdigit() for n in parts[2:])
                    or any((f=="0") != (int(n)==0) for f,n in zip(parts[1],parts[2:]))):
                raise ValueError(f"invalid standing freight row: {label}")
        if label[0] == 35 and (label not in ORIGINAL_BANK_ROWS or len(parts) != 2
                or parts[0] not in {"0", "1"} or not re.fullmatch(r"-?\d+", parts[1])
                or (parts[0] == "0" and parts[1] != "0")):
            raise ValueError(f"invalid original bank balance row: {label}")
        active[label] = data
        if label == (99, 0):
            version = parts[0]
            mandatory = MANDATORY | (TRADE_AUTHORITY_ROWS if version in {"16", "17", "18", "19", "20", "21", "22"} else set())
            if version in {"17", "18", "19", "20", "21", "22"}:
                mandatory |= MERCHANT_ROWS
            if version in {"18", "19", "20", "21", "22"}:
                mandatory |= FOOD_ROWS
            if version in {"19", "20", "21", "22"}:
                mandatory |= DEED_ROWS
            if version in {"20", "21", "22"}:
                mandatory |= PERSONAL_ROWS
            if version in {"21", "22"}:
                mandatory |= STANDING_FREIGHT_ROWS
            if version == "22":
                mandatory |= ORIGINAL_BANK_ROWS
            if (version not in {"15", "16", "17", "18", "19", "20", "21", "22"} or not mandatory.issubset(active)
                    or (version not in {"19", "20", "21", "22"} and DEED_ROWS.intersection(active))
                    or (version not in {"20", "21", "22"} and PERSONAL_ROWS.intersection(active))
                    or (version not in {"21", "22"} and STANDING_FREIGHT_ROWS.intersection(active))
                    or (version != "22" and ORIGINAL_BANK_ROWS.intersection(active))
                    or (version not in {"18", "19", "20", "21", "22"} and FOOD_ROWS.intersection(active))
                    or (version in {"15", "16"} and MERCHANT_ROWS.intersection(active))
                    or (version == "15" and TRADE_AUTHORITY_ROWS.intersection(active))
                    or data != f"{version},{len(active)-1}"):
                raise ValueError("incomplete native audit output")
            result = active.copy()
            active = {}
    if active or result is None:
        raise ValueError("a complete native audit snapshot is required")
    return result


def compare(before, after):
    prev, next_ = last_snapshot(before), last_snapshot(after)
    return [(key, prev.get(key), next_.get(key))
            for key in sorted(prev.keys() | next_.keys()) if prev.get(key) != next_.get(key)]


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: compare_native_logbook.py before.txt after.txt")
    try:
        changes = compare(*(Path(p).read_text(encoding="utf-8") for p in sys.argv[1:]))
    except (ValueError, OSError) as e:
        sys.exit(str(e))
    if changes:
        for (kind, slot), before, after in changes:
            print(f"{kind}:{slot}: {before} -> {after}")
        sys.exit(1)
    print("Audit rows match. This does not attest which client or artifact produced them.")
