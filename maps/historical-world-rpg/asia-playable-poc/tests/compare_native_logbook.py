#!/usr/bin/env python3
"""Compare two native, non-paused logbook audit snapshots. Never creates evidence."""
from pathlib import Path
import re
import sys

ROW = re.compile(r"(?:^|\s)\[#40\] (\d+):(\d+):(-?\d+(?:[=,]-?\d+)*)(?:\s|$)")
MANDATORY = {(k, 0) for k in (0, 1, 2, 3, 4, 9, 10, 11, 12, 19, 20, 21, 22, 23, 24, 25, 99)}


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
        active[label] = data
        if label == (99, 0):
            if not MANDATORY.issubset(active) or data != f"15,{len(active)-1}":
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
