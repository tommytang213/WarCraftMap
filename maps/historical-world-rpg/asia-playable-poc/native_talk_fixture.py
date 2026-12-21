"""Private opt-in proof map; never a standard build or handoff."""
import argparse
from pathlib import Path
import re
import struct

from build import (
    GEAR_IDS, HERE, MAP_NAME, MEMBERS, SUPPLY_IDS, MpqReader,
    _member_index, digest, replace_members, replace_once, verify_original_bank_witness,
)
from satchel_event_audit import fixture_guard
from original_vessels import _unit_rows
from skin_bindings import _custom_count_offset

TOKEN = b"ZQTK"
SUFFIX = ".native-talk-fixture.w3x"
TITLE = MAP_NAME + "（交談測試）".encode()
FIELDS = {
    b"iabi": "", b"icla": "PowerUp", b"idrp": 0, b"idro": 0,
    b"iper": 0, b"ipow": 1, b"iusa": 1, b"iuse": 1,
    b"iprn": 0, b"isel": 0, b"ipaw": 0, b"imor": 0,
    b"igol": 0, b"ilum": 0, b"isto": 1, b"isst": 1, b"istr": 1,
    b"unam": "交談", b"utip": "與港口聯絡人交談", b"utub": "請先帶領船長靠近，再按此交談。",
    b"iico": r"ReplaceableTextures\CommandButtons\BTNScroll.blp",
}


def add_talk_token(data):
    old = list(_unit_rows(data, frozenset()))
    if any(TOKEN in row[:2] for row in old):
        raise ValueError("fixture item ID collision")
    index = _custom_count_offset(data)
    count, = struct.unpack_from("<I", data, index)
    fields = bytearray(struct.pack("<4s4sI", b"phea", TOKEN, len(FIELDS)))
    for name, value in sorted(FIELDS.items()):
        if type(value) is int:
            fields += struct.pack("<4sII", name, 0, value)
        else:
            fields += struct.pack("<4sI", name, 3) + value.encode() + b"\0"
        fields += TOKEN
    result = data[:index] + struct.pack("<I", count + 1) + data[index + 4:] + fields
    if list(_unit_rows(result, frozenset())) != [*old, (TOKEN, b"phea", {})]:
        raise ValueError("fixture object readback failed")
    return result


def fence_legacy_item_triggers(script):
    # These exact guards already protect the audited baseline gear and
    # supplies. Preserve every inherited action, only broaden its early
    # return to ignore the private command token in this proof map.
    current = GEAR_IDS + SUPPLY_IDS
    for native, count in ((b"GetManipulatedItem", 23), (b"GetSoldItem", 3)):
        old = fixture_guard(current, native)
        if script.count(old) != count:
            raise ValueError("inherited item event guard count changed")
        script = script.replace(old, fixture_guard(current + (TOKEN,), native))
    return script


def fixture_script(script):
    old = b"                set WC3PocQuestNpcUnit[port] = contact"
    new = old + b"\n                if port == 1 then\n                    call WC3Poc_NativeTalkSetup(contact)\n                endif"
    anchor = b"function WC3Poc_WorldDockVessel takes"
    adapter = (HERE / "src/world_native_contacts.j").read_bytes()
    script = replace_once(script, anchor, adapter + b"\n" + anchor)
    return replace_once(script, old, new)


def build_fixture(source, output, expected_sha):
    if not output.name.endswith(SUFFIX) or source.resolve() == output.resolve() or output.exists():
        raise ValueError("choose a new private native-talk fixture filename")
    initial = source.read_bytes()
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha) or digest(initial) != expected_sha:
        raise ValueError("unexpected private fixture baseline")
    archive = MpqReader(source)
    if any(TOKEN in archive.read(n) for n in ("war3map.j", "war3map.w3a", "war3map.w3u")):
        raise ValueError("fixture ID shadows an existing object")
    info = archive.read("war3map.w3i")
    if not info[12:].startswith(MAP_NAME + b"\0"):
        raise ValueError("unexpected baseline map name")
    script = fence_legacy_item_triggers(archive.read("war3map.j"))
    verify_original_bank_witness(script, item_guard=GEAR_IDS + SUPPLY_IDS + (TOKEN,))
    replacements = {
        "war3map.j": fixture_script(script),
        "war3map.w3i": info[:12] + TITLE + info[12 + len(MAP_NAME):],
        "war3map.w3u": archive.read("war3map.w3u"),
        "war3map.w3t": add_talk_token(archive.read("war3map.w3t")),
    }
    payload = replace_members(archive, replacements, native_talk_fixture=True)
    with output.open("xb") as f:
        f.write(payload)
    try:
        after = MpqReader(output)
        edited = {_member_index(archive, n) for n in (*MEMBERS, "war3map.w3t")}
        changed = {i for i, (a, b) in enumerate(zip(archive.blocks, after.blocks)) if a != b}
        if archive.hashes != after.hashes or len(archive.blocks) != len(after.blocks) or changed != edited:
            raise ValueError("non-fixture archive change")
        if any(after.read(n) != v for n, v in replacements.items()) or source.read_bytes() != initial:
            raise ValueError("fixture archive did not round-trip")
    except Exception:
        output.unlink()
        raise
    return digest(payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--baseline-sha", required=True, help="Exact checksum from the private build receipt")
    args = parser.parse_args()
    print(build_fixture(args.source, args.output, args.baseline_sha))
