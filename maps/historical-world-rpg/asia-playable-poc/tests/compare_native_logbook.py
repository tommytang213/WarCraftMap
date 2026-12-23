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
HARBOR_WATCH_ROWS = {(36, 0)} | {(37, port) for port in range(1, 12)}
ALLIANCE_ROWS = {(38, faction) for faction in range(1, 6)}
MASTERY_ROWS = {(39, recruit) for recruit in range(1, 5)}
LAND_WATCH_ROWS = {(40, 0), (41, 0)}
FACTION_GRANT_ROWS = {(12, faction) for faction in range(1, 6)}
CAMPAIGN_LOGISTICS_ROWS = {(43, faction) for faction in range(1, 6)}
VERSION_ROWS = {
    16: TRADE_AUTHORITY_ROWS,
    17: MERCHANT_ROWS,
    18: FOOD_ROWS,
    19: DEED_ROWS,
    20: PERSONAL_ROWS,
    21: STANDING_FREIGHT_ROWS,
    22: ORIGINAL_BANK_ROWS,
    23: HARBOR_WATCH_ROWS,
    24: ALLIANCE_ROWS,
    25: MASTERY_ROWS,
    26: LAND_WATCH_ROWS,
    27: {(42, 0)},
    28: CAMPAIGN_LOGISTICS_ROWS,
    30: {(44, 0), (45, 0)},
    34: {(48, 0), (49, 0)},
    35: {(50, 0)},
}


def check_faith_snapshot(rows):
    """All 5 faction flags and the captain's recent conversions are authoritative."""
    for label in FACTION_GRANT_ROWS:
        if not re.fullmatch(r"[01],[01]", rows.get(label, "")):
            raise ValueError(f"missing or invalid faction grant row: {label}")
    if not re.fullmatch(r"[0-2],[0-2],\d+,\d+", rows[(11, 0)]):
        raise ValueError("invalid personal affiliation row")
    current, support, count, last = map(int, rows[(11, 0)].split(","))
    expected = set(range(max(1, count - 7), count + 1))
    if {n for k, n in rows if k == 13} != expected:
        raise ValueError("incomplete affiliation history")
    if not re.fullmatch(r"\d+,\d+", rows[(12, 0)]) or (current == 0 and support):
        raise ValueError("invalid current influence or support")
    previous = None
    for n in sorted(expected):
        raw = rows[(13, n)]
        if not re.fullmatch(r"\d+,[0-2],[0-2],\d+,\d+,\d+", raw):
            raise ValueError(f"invalid affiliation transition: {n}")
        stamp, before, after, port, gold, trust = map(int, raw.split(","))
        if (before == after or not 0 <= port <= 11
                or (after == 0 and (gold != 0 or trust != 0))
                or (after != 0 and (port == 0 or gold != 10 or trust != int(before != 0)))
                or (n == 1 and before != 0)
                or (previous is not None and (before != previous[0] or stamp < previous[1] + 3))):
            raise ValueError(f"inconsistent affiliation transition: {n}")
        previous = (after, stamp)
    if (previous is None and (current != 0 or last != 0)) or (previous is not None and previous != (current, last)):
        raise ValueError("affiliation history disagrees with current state")


def last_snapshot(text):
    result = None
    active = {}
    for line in text.splitlines():
        if not (m := ROW.search(line)):
            if "[#40]" in line:
                raise ValueError("malformed or clipped native audit row")
            continue
        kind, key, data = m.groups()
        label = int(kind), int(key)
        if label == (0, 0):
            if active:
                raise ValueError("unfinished native audit before next header")
            active = {}
        elif not active:
            if result is not None:
                raise ValueError("native audit row after footer without a new header")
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
                r"[01]{11},[01]{6},[01]{11},[01]{11},(?:[01]{22}|[01]{24}|[01]{26}|[01]{28})", data)):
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
            if (label not in STANDING_FREIGHT_ROWS or len(parts) not in {24,26,28,30} or parts[0] not in {"0","1"}
                    or not re.fullmatch(r"[01]+", parts[1]) or len(parts[1]) != len(parts) - 2 or not all(n.isdigit() for n in parts[2:])
                    or any((f=="0") != (int(n)==0) for f,n in zip(parts[1],parts[2:]))):
                raise ValueError(f"invalid standing freight row: {label}")
        if label[0] == 35 and (label not in ORIGINAL_BANK_ROWS or len(parts) != 2
                or parts[0] not in {"0", "1"} or not re.fullmatch(r"-?\d+", parts[1])
                or (parts[0] == "0" and parts[1] != "0")):
            raise ValueError(f"invalid original bank balance row: {label}")
        if label[0] == 36:
            if (label != (36, 0) or len(parts) != 5 or not all(v.isdigit() for v in parts)
                    or any(v not in {"0", "1"} for v in parts[3:])):
                raise ValueError(f"invalid harbor watch assignment: {label}")
            port, slot, review = map(int, parts[:3])
            if not (data == "0,0,0,0,0" or (1 <= port <= 11 and 1 <= slot <= 4 and review > 0)):
                raise ValueError(f"invalid harbor watch assignment: {label}")
        if label[0] == 37 and (label not in HARBOR_WATCH_ROWS or len(parts) != 2
                or not all(v.isdigit() for v in parts)):
            raise ValueError(f"invalid harbor watch deadline: {label}")
        if label[0] == 38:
            if label not in ALLIANCE_ROWS or len(parts) != 4 or not all(v.isdigit() for v in parts):
                raise ValueError(f"invalid alliance fields: {label}")
            partner, expiry, spent, current = map(int, parts)
            if (partner not in set(range(6)) - {label[1]} or not 0 <= spent <= 4
                    or current not in {0, partner}
                    or (partner == 0 and (expiry > 0 or spent > 0))
                    or (partner > 0 and expiry == 0)):
                raise ValueError(f"invalid alliance state: {label}")
        if label[0] == 39:
            if label not in MASTERY_ROWS or len(parts) != 8 or not all(v.isdigit() for v in parts):
                raise ValueError(f"invalid mastery fields: {label}")
            level, strength, agility, intellect, mastery, *attributes = map(int, parts)
            allocations = (strength, agility, intellect)
            earned = min(9, max(0, level - 1)) + (level >= 25) + (level >= 60) + (level >= 90)
            if (not 0 <= level <= 100 or not 0 <= mastery <= 3
                    or sum(allocations) > earned
                    or (level == 0 and any(attributes))
                    or (mastery > 0 and level < 90)
                    or (sum(allocations) == 12 and not mastery)
                    or any(value > (5 if mastery == stat else 4) or (mastery == stat and value != 5)
                           for stat, value in enumerate(allocations, 1))):
                raise ValueError(f"invalid mastery state: {label}")
        if label[0] == 40:
            if (label != (40, 0) or len(parts) != 4 or not parts[0].isdigit() or not parts[1].isdigit()
                    or not re.fullmatch(r"-?\d+", parts[2]) or parts[3] not in {"0", "1"}):
                raise ValueError(f"invalid land watch fields: {label}")
            port, timer, slot, _ = map(int, parts)
            limits = {1: 90, 2: 75, 6: 45, 8: 110}
            if data != "0,0,0,0" and (port not in limits or not 1 <= timer <= limits[port]
                    or slot not in {-1, 1, 2, 3, 4}):
                raise ValueError(f"invalid land watch state: {label}")
        if label[0] == 41 and (label != (41, 0) or not re.fullmatch(r"[0-3]{2}000[0-3]0[0-3]000", data)):
            raise ValueError(f"invalid land watch attempts: {label}")
        if label[0] == 42:
            if label != (42, 0) or len(parts) != 3 or len({len(v) for v in parts}) != 1 or len(parts[0]) not in {15, 21, 25} or not re.fullmatch(r"[01]+,[0-2]+,[0-4]+", data):
                raise ValueError("missing or invalid accessory slot state")
            owned, refined, wear = parts
            in_use = [c for c in wear if c != "0"]
            if (len(set(in_use)) != len(in_use)
                    or any(o == "0" and (r != "0" or w != "0") for o,r,w in zip(owned,refined,wear))):
                raise ValueError("inconsistent accessory slot state")
        if label[0] == 43:
            if label not in CAMPAIGN_LOGISTICS_ROWS or len(parts) != 5 or not all(v.isdigit() for v in parts):
                raise ValueError(f"invalid campaign logistics fields: {label}")
            rival, goal, treasury, reserve, used = map(int, parts)
            if (rival not in set(range(6)) - {label[1]} or not 0 <= goal <= 11
                    or not 0 <= treasury <= 20 or not 0 <= reserve <= 3 or not 0 <= used <= 6
                    or (rival == 0 and (goal > 0 or reserve > 0))):
                raise ValueError(f"invalid campaign logistics state: {label}")
        if label[0] == 44 and (label != (44, 0) or not re.fullmatch(r"[01]{10}", data)):
            raise ValueError(f"invalid institution flags: {label}")
        if label[0] == 45 and (label != (45, 0) or not re.fullmatch(r"[01],[01],[01]", data)):
            raise ValueError(f"invalid standing orders: {label}")
        if label[0] == 46 and (not 1 <= label[1] <= 6 or not re.fullmatch(r"[0456],[012]", data)):
            raise ValueError(f"invalid fleet fitting row: {label}")
        if label[0] == 47:
            if not 1 <= label[1] <= 4 or not re.fullmatch(r"(?:0|[4-9]|1[0-9]|2[0-7]),[01],[012],-?\d+,-?\d+", data):
                raise ValueError(f"invalid company outfit row: {label}")
            _, work, kit, _, _ = map(int, parts)
            if kit and not work:
                raise ValueError(f"outfit has no qualifying field service: {label}")
        if label[0] == 48:
            bound = 3 if len(parts) == 6 else 2
            pattern = fr"[0-{bound}],[0-{bound}],(?:-1|[0-6]),[01],[01]" + (r",[01]" if bound == 3 else "")
            if label != (48, 0) or not re.fullmatch(pattern, data):
                raise ValueError("invalid survey receipt")
            course, stage, slot, *done = map(int, parts)
            if ((course == 0 and (stage != 0 or slot != 0))
                    or (course > 0 and (stage == 0 or slot == 0 or done[course - 1]))
                    or (stage == 3 and course != 3)
                    or (bound == 3 and (course == 3 or done[2]) and not all(done[:2]))):
                raise ValueError("inconsistent survey receipt")
        if label[0] == 49 and (label != (49, 0) or not re.fullmatch(r"[0-3]{11}", data)):
            raise ValueError("invalid granary storage receipt")
        if label[0] == 50:
            if label != (50, 0) or len(parts) != 5 or not all(x.isdigit() for x in parts):
                raise ValueError("invalid grain and exchange receipt")
            grain, due, steward, paid, operating = map(int, parts)
            if grain > 12 or steward > 12 or operating not in (0, 1) or bool(steward) != bool(paid):
                raise ValueError("invalid grain and exchange receipt")
        active[label] = data
        if label == (99, 0):
            version = parts[0]
            if version not in {str(n) for n in range(15, 39)}:
                raise ValueError("incomplete native audit output")
            if (42, 0) in active and len(active[42, 0].split(",")[0]) != (25 if int(version) >= 33 else 21 if int(version) >= 29 else 15):
                raise ValueError("accessory slots do not match receipt version")
            mandatory = MANDATORY.copy()
            unexpected = set()
            for introduced, rows in VERSION_ROWS.items():
                if int(version) >= introduced:
                    mandatory |= rows
                else:
                    unexpected |= rows
            if (not mandatory.issubset(active) or unexpected.intersection(active)
                    or data != f"{version},{len(active)-1}"):
                raise ValueError("incomplete native audit output")
            if int(version) >= 34:
                survey = active[(48, 0)].split(",")
                if len(survey) != (6 if int(version) >= 36 else 5):
                    raise ValueError("survey does not match receipt version")
                survey_slot = int(survey[2])
                if survey_slot > 0 and not active.get((46, survey_slot), "").startswith("5,"):
                    raise ValueError("survey cutter disagrees with registered ship")
                for port, storage in enumerate(active[(49, 0)], 1):
                    if storage != "0" and int(active[(29, port)].split(",")[0]) == 0:
                        raise ValueError("extra storage without a granary")
            if int(version) >= 35:
                grain, due, steward, paid, operating = map(int, active[(50, 0)].split(","))
                now = int(active[(0, 0)].split(",")[1])
                if ((grain and active[(49, 0)][0] == "0")
                        or due > now + 3 or paid > now + 10
                        or (operating and (not steward or paid <= now))):
                    raise ValueError("inconsistent grain and exchange receipt")
            if int(version) >= 26:
                check_faith_snapshot(active)
            if int(version) >= 27:
                owned, refined, wear = active[(42, 0)].split(",")
                listed = ",".join(f"{n}={r}" for n, (o,r) in enumerate(zip(owned,refined),1) if o == "1")
                expected = f"{listed},0" if listed else "0"
                if active[(20, 0)] != expected:
                    raise ValueError("accessory collection disagrees with slot state")
            if int(version) >= 28:
                for _, faction in CAMPAIGN_LOGISTICS_ROWS:
                    rival = int(active[(43, faction)].split(",")[0])
                    if rival and int(active[(43, rival)].split(",")[0]) != faction:
                        raise ValueError("campaign sides disagree")
            if int(version) >= 21:
                bonds = active[(32, 0)].split(",")[-1]
                fulfilled = active[(34, 0)].split(",")[1]
                supported_freight = ({28} if int(version) >= 37 else {26} if int(version) >= 30 else
                                     {22,24,26} if int(version) == 29 else {22})
                if len(bonds) not in supported_freight or len(fulfilled) != len(bonds):
                    raise ValueError("freight slots do not match receipt version")
                if int(version) >= 30 and any(f == "1" and c != "1" for c, f in zip(bonds, fulfilled)):
                    raise ValueError("fulfilled freight must have closed its initial booking")
            if int(version) >= 37:
                for (kind, end), row in active.items():
                    if kind != 7:
                        continue
                    story_count = 263 if int(version) >= 38 else 259
                    if end not in {*range(10, story_count + 1, 10), story_count} or not re.fullmatch(r"(?:[1-9]\d{0,2}=(?:-1|[1-9]\d{0,2}),)+0", row):
                        raise ValueError("invalid personal story outcome row")
                    previous = (end // 10) * 10 if end % 10 else end - 10
                    for entry in row.split(",")[:-1]:
                        story, branch = map(int, entry.split("="))
                        if not previous < story <= end or branch not in (-1, story * 2, story * 2 + 1):
                            raise ValueError("invalid personal story outcome slot")
                        previous = story
            fleet = {n for k,n in active if k == 46}
            if int(version) < 30 and fleet:
                raise ValueError("fleet fitting rows require receipt version 30")
            if int(version) >= 30:
                # Two audited v37 builds used the same receipt version with
                # different catalog lengths. Preserve both, not arbitrary sizes.
                milestones = (49,) if int(version) >= 38 else (48,49) if int(version) == 37 else (45,) if int(version) >= 32 else (44,)
                if not any(re.fullmatch(r"(?:[0-4],){" + str(count) + r"}0", active[(9, 0)]) for count in milestones):
                    raise ValueError("incomplete dated campaign witness")
                if fleet != {n for k,n in active if k == 5}:
                    raise ValueError("fleet fittings disagree with living hulls")
                for n in fleet:
                    variant, fit = map(int, active[(46,n)].split(","))
                    hull_class = active[(5,n)].split(",")[0]
                    if (hull_class not in {"1","2","3"} or (hull_class != "3" and fit)
                            or (variant == 4 and hull_class != "3") or (variant in {5,6} and hull_class != "2")):
                        raise ValueError(f"contradictory hull and fitting: {n}")
            company = {n for k,n in active if k == 47}
            if int(version) < 31 and company:
                raise ValueError("company outfit rows require receipt version 31")
            if int(version) >= 31:
                if company != {n for k,n in active if k == 17}:
                    raise ValueError("company outfits disagree with living companies")
                for n in company:
                    if not re.fullmatch(r"[1-3],(?:[0-9]|10),\d+", active[(17,n)]):
                        raise ValueError(f"invalid living company: {n}")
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
