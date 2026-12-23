#!/usr/bin/env python3
"""Build a private standalone W3X without extracting or copying its assets into Git."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
import tempfile
from pathlib import Path

from authored_art import load_bundle, patch_service_art
from art.civic.make_outfitter import ATLAS_PATH as OUTFITTER_ATLAS, build_outfitter
from company_catalog import compile_companies
from import_pack import append_imports, key as import_key, metadata as import_metadata
from legacy_locale_hk import (LEGACY_UPGRADE_TEXT, LEGACY_ITEM_TEXT, LEGACY_NEUTRAL_ABILITY_TEXT,
                              localize_legacy_unit_text, localize_legacy_upgrade_text,
                              localize_legacy_extended_ability_text, localize_legacy_item_text, verify_item_profile_scope, verify_legacy_upgrade_effects)
from skin_bindings import append_model_skins, build_catalog, compile_spawn_bindings
from institution_catalog import compile_institutions
from legacy_controls import add_original_controls
from locale_tc import localize, read_catalog
from jass_order import move_origin_helpers, move_school_helpers, verify_order
from original_captain import NATIVE_MEMBERS, ABILITY_FUNC, extend_captain_logbook
from original_goal_text import align_original_goal_text
from original_control_guidance import localize_original_control_guidance, share_original_relation_commit
from original_hires import compile_original_hires, verify_original_hire_positions, wire_shop_gear
from original_hangzhou import bind_hangzhou_dispatch, record_hangzhou_opening
from original_local_quests import record_original_local_quests
from original_residences import bind_named_residence_lookup, capture_named_residences
from original_start_ships import bind_starter_hulls
from native_hull_controls import (verify_acquired_hull_witness, wire_hull_source,
                                  verify_hull_wiring, GLOBALS as NATIVE_HULL_GLOBALS)
from original_traditions import original_tradition_hook, shared_attack_projection
from original_market_ports import bind_market_ports
from original_yards import bind_original_yard_sites, capture_original_yards, verify_original_yard_investment
from original_vessels import _unit_rows, compile_berths, verify_native_post_soldiers, verify_native_warships, verify_tradition_consumers
from satchel_event_audit import fixture_guard, guard_fixture, compact_guard_helper, compact_fixture_guard
from supplies_codegen import compile_supplies, SUPPLY_IDS, SUPPLY_ART
from paid_bag_codegen import paid_custody, paid_equipment, paid_rewards, paid_world, paid_panel, paid_inventory_ui, paid_supply_ui, paid_gear_effects
from satchel_item_catalog import compile_fixture, compile_gear, IDS, GEAR_IDS
from satchel_ui_codegen import inject as inject_satchel_ui
from satchel_reward_ui_codegen import wire as wire_satchel_rewards
from satchel_gear_ui_codegen import wire as wire_satchel_gear
from world_gear_pack import validate_art as validate_world_gear_art, remove_test_custody, remove_test_declarations, remove_test_controls
from service_catalog import compile_services
from single_bank import single_personal_bank
from world_boot import GLOBALS as WORLD_BOOT_GLOBALS, segment_startup
from port_catalog import compile_civic, compile_crews, compile_dispatches, compile_faith, compile_gazette, compile_history, compile_imports, compile_markets, compile_marches, compile_offices, compile_personal_stories, compile_polity_forms, compile_politics, compile_ports, compile_relics

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_shared" / "tooling"))
from warcraft_campaign import (  # noqa: E402
    FILE_EXISTS, FILE_SINGLE_UNIT, MpqReader, _encrypt, _hash,
)

BASE_SHA = "9b0ef14cf0f10ce23790d7fefb5dffe8c704ba76efaf792dcaf2c42121370904"
MAP_NAME = "大航海時代亞洲篇：港灣試煉".encode("utf-8")
MAIN = b"function main takes nothing returns nothing"
CONFIG = b"function config takes nothing returns nothing"
INIT = b"call WC3Poc_Init()"
MEMBERS = ("war3map.j", "war3map.w3i", "war3map.w3u")


def digest(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def replace_once(b: bytes, old: bytes, new: bytes) -> bytes:
    if b.count(old) != 1:
        raise ValueError(f"expected one exact insertion marker, got {b.count(old)}")
    return b.replace(old, new, 1)


def compile_catalog(path: Path, jass: bytes) -> bytes:
    doc = json.loads(path.read_text(encoding="utf-8"))
    kinds = ("travel", "hostile_kills", "repair_lumber", "round_trip", "net_lumber")
    rows = doc.get("contracts", [])
    if doc.get("schema") != 1 or len(rows) != len(kinds):
        raise ValueError("unexpected contract catalog schema or count")
    fields = {"title": "Title", "brief": "Brief", "gold": "GoldPay",
              "lumber": "LumberPay", "target": "Target"}
    lines = []
    for i, (kind, row) in enumerate(zip(kinds, rows), 1):
        if row.get("id") != i or row.get("kind") != kind or set(row) != set(fields) | {"id", "kind"}:
            raise ValueError("contract IDs and mechanic types must match the runtime")
        for key, name in fields.items():
            value = row[key]
            if key in ("title", "brief"):
                if not isinstance(value, str) or not re.fullmatch(r"[ -!#-\[\]-~]{1,160}", value):
                    raise ValueError("contract text must be safe printable ASCII")
                expr = json.dumps(value, ensure_ascii=True)
            else:
                minimum = 301 if kind == "round_trip" and key == "target" else int(key == "target")
                if type(value) is not int or not minimum <= value <= 10000:
                    raise ValueError("contract amount is out of range")
                expr = str(value)
            lines.append(f"    set WC3Poc{name}[{i}] = {expr}")
    return replace_once(jass, b"    // @HARBOR_CONTRACT_CATALOG@", "\n".join(lines).encode("ascii"))


def compile_doctrine(doc: dict, jass: bytes) -> bytes:
    fields = {
        "guard_armor": "GuardArmor", "bow_damage": "BowDamage", "escort_damage": "EscortDamage",
        "faction_attack": "FactionAttack", "faction_defense": "FactionDefense",
        "faction_guard_damage": "FactionGuardDamage", "faction_flotilla_speed": "FactionFlotillaSpeed",
    }
    if set(doc) != {"schema", *fields} or type(doc["schema"]) is not int or doc["schema"] != 1:
        raise ValueError("unexpected doctrine coefficient schema")
    lines = []
    for key, name in fields.items():
        value = doc[key]
        if type(value) is not int or not 1 <= value <= 5000:
            raise ValueError(f"invalid doctrine coefficient: {key}")
        lines.append(f"    set WC3Poc{name}PerService = {value // 1000}.{value % 1000:03}")
    return replace_once(jass, b"    // @DOCTRINE_COEFFICIENTS@", "\n".join(lines).encode("ascii"))


RANK_STEPS = ("NANJUE", "ZIJUE", "BOJUE", "HOUJUE", "GONGJUE")


def verify_original_bank_witness(script: bytes, *, item_guard=(), compact_item_guard=False) -> None:
    """Require exact native deposit/withdrawal/reporting routines; never call them."""
    routines = {
        b"Trig_CUNKUAN500Actions": "01174c18429e496d6b67ac53fae483cb6823bef3a5c68d62bd874791ae0ae99e",
        b"Trig_QUKUAN500Actions": "e073e1a65230954d94998771c18fe777489b700bad41379dbd487e00df8f305e",
        b"Trig_ShuaXingChunKuangActions": "82cf8c435c39628ca0d32ac3d5ca8ffc79923969e8110353a54ed3b7fc146ccb",
    }
    if len(re.findall(rb"(?m)^integer array udg_ChunKuang$", script)) != 1:
        raise ValueError("original savings ledger witness changed")
    if compact_item_guard and (not item_guard or script.count(compact_guard_helper(item_guard)) != 1):
        raise ValueError("native compact item guard helper witness changed")
    for name, expected in routines.items():
        matched = re.findall(rb"(?m)^function " + name + rb" takes[^\n]*\n.*?^endfunction$", script, re.S)
        if len(matched) != 1:
            raise ValueError("original bank routine witness changed")
        routine = matched[0]
        if item_guard and name != b"Trig_ShuaXingChunKuangActions":
            opening, body = routine.split(b"\n", 1)
            guard = compact_fixture_guard(b"GetManipulatedItem") if compact_item_guard else fixture_guard(item_guard, b"GetManipulatedItem")
            if not body.startswith(guard):
                raise ValueError("native bank lost protection from unrelated new items")
            routine = opening + b"\n" + body[len(guard):]
        if digest(routine) != expected:
            raise ValueError("original bank routine witness changed")


def verify_original_sovereign_witness(script: bytes) -> None:
    # Tainan is tied to the exact unit checked by the original Taiwan capture
    # reward. A nearby building or other unit of the same type is not evidence.
    guards = (
        b"set gg_unit_h00T_0043=CreateUnit(p,'h00T',",
        b"gg_trg_C_H_CHONTU1CHS,gg_unit_h00T_0043,EVENT_UNIT_CHANGE_OWNER",
        b"function Trig_HCZZ_JIESHUConditions takes nothing returns boolean\n"
        b"return(((GetTriggerUnit()==gg_unit_h00T_0043)and(GetOwningPlayer(GetTriggerUnit())==Player(9))))",
    )
    if any(script.count(witness) != 1 for witness in guards):
        raise ValueError("Tainan original ownership witness changed")
    # Guangzhou independently ties its named siege event and capture outcome
    # to the same exact residence. Never map a settlement by proximity.
    guards = (
        b"set gg_unit_h00T_0359=CreateUnit(p,'h00T',",
        b"gg_trg_C_GUANGZHOU_JINGONG_KS,gg_unit_h00T_0359,EVENT_UNIT_CHANGE_OWNER",
        b"function Trig_JCZZ_JIESHU1Conditions takes nothing returns boolean\n"
        b"return(((GetTriggerUnit()==gg_unit_h00T_0359)and(GetOwningPlayer(GetTriggerUnit())==Player(6))))",
        b"function Trig_JCZZ_JIESHU1Actions takes nothing returns nothing\n"
        + 'call DisplayTextToForce(GetPlayersAll(),"廣州府被倭寇佔領！！")'.encode(),
    )
    if any(script.count(witness) != 1 for witness in guards):
        raise ValueError("Guangzhou original ownership witness changed")

    # Manila's named original capture condition and award both bind this seat.
    guards = (
        b"set gg_unit_h00T_0616=CreateUnit(p,'h00T',",
        b"gg_trg_H_N_CHONTU1NHS,gg_unit_h00T_0616,EVENT_UNIT_CHANGE_OWNER",
        b"function Trig_HNZZ_JIESHU2Conditions takes nothing returns boolean\n"
        b"return(((GetTriggerUnit()==gg_unit_h00T_0616)and(GetOwningPlayer(GetTriggerUnit())==Player(9))))",
    )
    award = re.search(rb"function Trig_HNZZ_JIESHU2Actions takes nothing returns nothing\n(.*?)\nendfunction", script, re.S)
    if any(script.count(witness) != 1 for witness in guards) or not award or b"GetRandomLocInRect(gg_rct_MANILA)" not in award[1]:
        raise ValueError("Manila original ownership witness changed")


def record_original_diplomacy(script: bytes) -> bytes:
    """Mirror only completed commands in the two original diplomacy dialogs."""
    out = script
    if b"set WC3PocOriginalDeclaredWar[" in out:
        raise ValueError("original diplomacy bridge already present")
    origin, other = b"GetTriggerPlayer()", b"ConvertedPlayer(bj_forLoopAIndex)"
    first = b"call SetPlayerAllianceStateBJ(" + origin + b"," + other + b",bj_ALLIANCE_UNALLIED)"
    second = b"call SetPlayerAllianceStateBJ(" + other + b"," + origin + b",bj_ALLIANCE_UNALLIED)"
    war = first + b"\n" + second
    peace = b"call SetPlayerAllianceStateBJ(" + origin + b"," + other + b",bj_ALLIANCE_ALLIED_VISION)"
    key = b"GetPlayerId(" + origin + b") * 16 + GetPlayerId(" + other + b")"
    reverse = b"GetPlayerId(" + other + b") * 16 + GetPlayerId(" + origin + b")"
    write = lambda value: b"set WC3PocOriginalDeclaredWar[" + key + b"] = " + value + b"\nset WC3PocOriginalDeclaredWar[" + reverse + b"] = " + value
    for n in (4, 5):
        pattern = rb"(?ms)^function Trig_WaiJiao" + str(n).encode() + rb"Actions takes nothing returns nothing\n(.*?)^endfunction$"
        matches = list(re.finditer(pattern, out))
        if len(matches) != 1:
            raise ValueError("original diplomacy action changed")
        start, end = matches[0].span(1)
        body = out[start:end]
        if body.count(war) != 1 or body.count(peace) != 1:
            raise ValueError("original diplomacy command witness changed")
        mutual = b"if not IsPlayerEnemy(" + origin + b"," + other + b") and not IsPlayerEnemy(" + other + b"," + origin + b") then"
        body = body.replace(war, war + b"\n" + write(b"true"))
        body = body.replace(peace, peace + b"\n" + mutual + b"\n" + write(b"false") + b"\nendif")
        out = out[:start] + body + out[end:]
    return out


def record_original_promotions(script: bytes) -> bytes:
    """Observe the original one-shot committed rank actions, not mutable player names."""
    if b"set WC3PocOriginalRank[" in script:
        raise ValueError("original rank bridge already present")
    anchor = b"call DestroyTrigger(GetTriggeringTrigger())"
    out = script
    for slot in range(6):
        for tier, suffix in enumerate(RANK_STEPS, 1):
            name = f"Trig_WANJIA{slot + 1}_{suffix}Actions".encode("ascii")
            sponsor = (7, 7, 10, 10, 11, 11)[slot]
            condition = name.removesuffix(b"Actions") + b"Conditions"
            witness = (b"function " + condition + b" takes nothing returns boolean\n"
                       + f"return((IsPlayerEnemy(GetOwningPlayer(GetTriggerUnit()),Player({sponsor}))==false))\n".encode()
                       + b"endfunction")
            if out.count(witness) != 1:
                raise ValueError("original rank sponsor witness changed")
            pattern = rb"(?ms)^function " + name + rb" takes nothing returns nothing\n(.*?)^endfunction$"
            matches = list(re.finditer(pattern, out))
            if len(matches) != 1:
                raise ValueError("expected exactly one original rank action")
            start, end = matches[0].span(1)
            body = out[start:end]
            if body.count(anchor) != 1 or body.count(b"call SetPlayerName(") != 1 or body.index(b"call SetPlayerName(") > body.index(anchor):
                raise ValueError("original rank commit witness changed")
            capture = f"set WC3PocOriginalRank[{slot}] = IMaxBJ(WC3PocOriginalRank[{slot}], {tier})".encode("ascii")
            out = out[:start] + body.replace(anchor, capture + b"\n" + anchor, 1) + out[end:]
    return out


def record_legacy_market_sale(script: bytes, item_guard=()) -> bytes:
    """Observe the settled native pawn transaction without changing its payout or item."""
    expected = (
        (b"Trig_MaiChuShangPingConditions", "36f610cafececc8f823a4a9bd5e1390b575354c7d956747be6335190e8dde76d"),
        (b"Trig_MaiChuShangPingActions", "23261b9c1f760ec74b9fc794f0c20ef745a4459be474fdc2831064accf342c38"),
        (b"InitTrig_MaiChuShangPing", "b6f13d0aa8995e0e6a41ed00f92252de673b0e3f400035d9d228922d9c4275ef"),
    )
    for name, expected_hash in expected:
        matches = list(re.finditer(rb"(?ms)^function " + name + rb" takes[^\n]*\n.*?^endfunction$", script))
        if len(matches) != 1:
            raise ValueError("original market receipt witness changed")
        witness = matches[0][0]
        if item_guard and name == b"Trig_MaiChuShangPingActions":
            first_line, body = witness.split(b"\n", 1)
            expected_guard = fixture_guard(item_guard, b"GetSoldItem")
            if not body.startswith(expected_guard):
                raise ValueError("original market item guard changed")
            witness = first_line + b"\n" + body[len(expected_guard):]
        if digest(witness) != expected_hash:
            raise ValueError("original market receipt witness changed")
    marker = b"\nendfunction\nfunction InitTrig_MaiChuShangPing takes"
    return replace_once(script, marker, (
        b"\ncall WC3Poc_ObserveLegacySale(GetTriggerPlayer(),udg_danwei,udg_i,udg_wuping,udg_j/100)"
        + marker))


def verify_legacy_timber_items(script: bytes, profiles: bytes) -> None:
    """Verify the separate native wine and timber goods before binding a receipt."""
    for good, raw, name in ((1, b"I014", "01红酒"), (2, b"I00H", "02木材")):
        row = b"set udg_WuPingLeiXing[%d]='%s'" % (good, raw)
        if len(re.findall(rb"(?m)^" + re.escape(row) + rb"$", script)) != 1:
            raise ValueError("native wine/timber trade identity changed")
        parts = re.findall(rb"(?ms)^\[" + raw + rb"\]\n(.*?)(?=^\[|\Z)", profiles)
        if len(parts) != 1 or re.findall(rb"(?m)^Name=([^\r\n]+)$",parts[0]) != [name.encode()]:
            raise ValueError("native wine/timber item profile changed")


def record_legacy_wood_delivery(script: bytes) -> bytes:
    """Observe the actual third quest: timber in exchange for a new hull.

    The previous quest legitimately consumes wine and asks for timber in its
    completion dialogue. Do not change its condition, debit or gold reward.
    """
    check = b"GetItemTypeId(YDWEGetItemOfTypeFromUnitBJNull(GetTriggerUnit(),'I00H'))=='I00H'"
    take = b"call RemoveItem(YDWEGetItemOfTypeFromUnitBJNull(GetTriggerUnit(),'I00H'))"
    ship = b"call CreateNUnitsAtLoc(1,'h01B',GetOwningPlayer(GetTriggerUnit()),udg_dian11,bj_UNIT_FACING)"
    item = b"call CreateItemLoc('I05B',udg_dian11)"
    close = b"call DestroyTrigger(GetTriggeringTrigger())"
    note = b"call WC3Poc_ObserveLegacyWood(GetOwningPlayer(GetTriggerUnit()))"
    for suffix in (b"", b"_______u"):
        root = b"Trig_P_XINSHOURENWU3S" + suffix
        conditions = list(re.finditer(rb"(?ms)^function " + root + rb"Conditions takes nothing returns boolean\n(.*?)^endfunction$", script))
        actions = list(re.finditer(rb"(?ms)^function " + root + rb"Actions takes nothing returns nothing\n(.*?)^endfunction$", script))
        if len(conditions) != 1 or conditions[0][1].count(check) != 1 or len(actions) != 1:
            raise ValueError("legacy timber delivery condition witness changed")
        start, end = actions[0].span(1)
        body = script[start:end]
        if any(body.count(seam) != 1 for seam in (take, ship, item, close)) or not body.index(take)<body.index(ship)<body.index(item)<body.index(close) or note in body:
            raise ValueError("legacy timber delivery is not an exact original debit and hull award")
        script = script[:start]+body.replace(close,note+b"\n"+close,1)+script[end:]
    return script


def inject_jass(base: bytes, declarations: bytes, gameplay: bytes) -> bytes:
    if b"WC3Poc_" in base:
        raise ValueError("prototype already present in source map")
    if not re.search(rb"(?m)^function WC3Poc_Init takes nothing returns nothing\s*$", gameplay):
        raise ValueError("prototype initializer is missing")
    if re.search(rb"(?m)^\s*(?:end)?globals\s*$", declarations + b"\n" + gameplay):
        raise ValueError("prototype must use the original map's globals block")
    declarations.decode("ascii")
    gameplay.decode("utf-8")
    out = replace_once(base, b"\nendglobals\n", b"\n" + declarations.strip() + b"\nendglobals\n")
    out = replace_once(out, b"\n" + MAIN + b"\n", b"\n" + gameplay.strip() + b"\n\n" + MAIN + b"\n")
    out = replace_once(out, b"\nendfunction\n" + CONFIG, b"\n" + INIT + b"\nendfunction\n" + CONFIG)
    if out.count(INIT) != 1:
        raise ValueError("initializer was not inserted exactly once")
    p = out.index(CONFIG)
    out2, n = re.subn(rb'(?m)^call SetMapName\("[^"\r\n]*"\)$',
                      b'call SetMapName("' + MAP_NAME + b'")', out[p:], count=1)
    if n != 1:
        raise ValueError("map name was not found in config")
    return out[:p] + out2


def map_info_name(info: bytes) -> bytes:
    # This exact baseline uses the classic W3I 25 layout. Preserve author, description,
    # recommended player text, camera, slots, and every subsequent byte verbatim.
    if len(info) < 16 or struct.unpack_from("<I", info)[0] != 25:
        raise ValueError("unexpected classic map-info version")
    end = info.index(0, 12)
    return info[:12] + MAP_NAME + info[end:]


def _member_index(archive: MpqReader, name: str) -> int:
    match = (_hash(name, 1), _hash(name, 2))
    rows = [r for r in archive.hashes if r[:2] == match and r[4] < len(archive.blocks)]
    if len(rows) != 1 or rows[0][2:4] != (0, 0):
        raise ValueError(f"missing or ambiguous neutral archive member: {name}")
    idx = rows[0][4]
    if sum(row[4] == idx for row in archive.hashes) != 1:
        raise ValueError(f"shared MPQ block not safe to replace: {name}")
    return idx


def replace_members(archive: MpqReader, replacements: dict[str, bytes], *, native_talk_fixture=False, native_service_stock=False) -> bytes:
    localized_profile_members = tuple(n for n in (LEGACY_UPGRADE_TEXT, LEGACY_ITEM_TEXT, LEGACY_NEUTRAL_ABILITY_TEXT) if n in replacements)
    fixture_member = ("war3map.w3t",) if native_talk_fixture or native_service_stock else ()
    if set(replacements).difference(localized_profile_members) not in (set(MEMBERS + fixture_member), set(MEMBERS + (ABILITY_FUNC,) + fixture_member), set(MEMBERS + NATIVE_MEMBERS + fixture_member)):
        raise ValueError("unexpected map replacement member")
    base, data = archive.base, archive.data
    if base != 512 or data[:4] != b"HM3W":
        raise ValueError("expected the classic 512-byte Warcraft map wrapper")
    _, header, length, version, _, hash_at, block_at, hn, bn = struct.unpack_from("<4sIIHHIIII", data, base)
    if (header != 32 or version or base + length != len(data) or
            hash_at + hn * 16 > length or block_at + bn * 16 > length):
        raise ValueError("unsupported archive layout, trailing signature, or truncated tables")
    for name in ("(attributes)", "(signature)"):
        try:
            archive.read(name)
        except KeyError:
            continue
        raise ValueError(f"cannot safely replace files while {name} is present")
    old_title_end = data.index(0, 8, base)
    wrapper_tail = data[old_title_end + 1:base].rstrip(b"\0")
    title = MAP_NAME + ("（交談測試）".encode() if native_talk_fixture else b"")
    wrapper = data[:8] + title + b"\0" + wrapper_tail
    if len(wrapper) > base:
        raise ValueError("new title does not fit in the map wrapper")
    out = bytearray(data)
    out[:base] = wrapper.ljust(base, b"\0")
    blocks = list(archive.blocks)
    for name in MEMBERS + tuple(n for n in NATIVE_MEMBERS if n in replacements) + localized_profile_members + fixture_member:
        payload = replacements[name]
        idx = _member_index(archive, name)
        if not payload or not blocks[idx][3] & FILE_EXISTS:
            raise ValueError(f"invalid replacement: {name}")
        blocks[idx] = (len(out) - base, len(payload), len(payload), FILE_EXISTS | FILE_SINGLE_UNIT)
        out.extend(payload)
    table_at = len(out) - base
    table = b"".join(struct.pack("<IIII", *row) for row in blocks)
    out.extend(_encrypt(table, _hash("(block table)", 3)))
    struct.pack_into("<I", out, base + 8, len(out) - base)
    struct.pack_into("<I", out, base + 20, table_at)
    # Every byte of the original MPQ after its 32-byte header remains exactly
    # where it was. Unnamed assets and offset-encrypted members stay intact.
    if out[base + 32:len(data)] != data[base + 32:]:
        raise ValueError("original map payload unexpectedly changed")
    return bytes(out)


def verify_original_tradition_witness(base_script: bytes) -> None:
    expected = (b"R00F", b"R00E", b"R00C", b"R00D")
    for index, tech in enumerate(expected):
        pattern = rb"(?m)^\s*set udg_KeJiLeiXing\[" + str(index).encode() + rb"\]\s*=\s*'([a-zA-Z0-9]{4})'\s*$"
        if re.findall(pattern, base_script) != [tech]:
            raise ValueError("original combat tradition technology witness changed")


def build(source: Path, output: Path, src: Path = HERE / "src", authored_assets: Path | None = None, *, satchel_fixture=False, world_gear=False, paid_bags=False) -> dict:
    if paid_bags and not world_gear:
        raise ValueError("paid bag development requires world gear mode")
    if world_gear and (satchel_fixture or not output.name.endswith(".world-gear.w3x") or authored_assets is None):
        raise ValueError("world gear requires its own internal candidate filename and authored assets")
    if satchel_fixture and (not output.name.endswith(".satchel-fixture.w3x") or authored_assets is None):
        raise ValueError("satchel experiments require an explicit fixture filename and authored assets")
    if source.resolve() == output.resolve() or output.exists():
        raise ValueError("choose a new output; the base map is never modified")
    original = source.read_bytes()
    if digest(original) != BASE_SHA:
        raise ValueError("base SHA-256 differs from the verified 1.16 input")
    before = MpqReader(source)
    catalog = json.loads((src.parent / "scenario" / "ports.json").read_text(encoding="utf-8"))
    history_data = json.loads((src.parent / "scenario" / "chronicle.json").read_text(encoding="utf-8"))
    crew_data = json.loads((src.parent / "scenario" / "crew.json").read_text(encoding="utf-8"))
    ports = compile_ports(catalog, (src / "ports.j").read_bytes(), (event["id"] for event in history_data), len(crew_data["recruits"]))
    units = before.read("war3map.w3u")
    assets, skins = load_bundle(authored_assets) if authored_assets else ({}, ())
    if authored_assets and not {2,3,4,5,6}.issubset({role for group, role, *_ in skins if group == 5}):
        raise ValueError("world-art manifest is missing a required service model binding")
    if world_gear:
        validate_world_gear_art(assets, skins, supply_art=SUPPLY_ART if paid_bags else ())
    if paid_bags:
        outfitter = r"war3mapImported\HarborTrials\wharf_outfitter.mdx"
        if OUTFITTER_ATLAS not in assets or outfitter in assets:
            raise ValueError("paid world requires the existing civic palette and a unique outfitter")
        assets[outfitter] = build_outfitter()
        skins = [*skins, *build_catalog({"site": {7: outfitter}}, assets)]
    units_rebuilt = append_model_skins(localize_legacy_unit_text(units), skins)
    fixture_w3t = None
    gear_w3t = None
    supply_code = b""
    fixture_ids = IDS
    if world_gear:
        _, inherited_w3t = import_metadata(before, "war3map.w3t")
        occupied = {rid for row in _unit_rows(units_rebuilt) for rid in row[:2] if rid}
        gear = json.loads((src.parent / "scenario" / "harbor-gear.json").read_text(encoding="utf-8"))
        if paid_bags:
            supplies = json.loads((src.parent / "scenario" / "harbor-supplies.json").read_text(encoding="utf-8"))
            gear_w3t, constants = compile_supplies(supplies, gear, assets=assets, occupied_ids=occupied, existing_w3t=inherited_w3t)
            supply_code = constants + b"\n" + (src / "satchel_supplies.j").read_bytes()
            fixture_ids = GEAR_IDS + SUPPLY_IDS
        else:
            gear_w3t = compile_gear(gear, assets=assets, occupied_ids=occupied, existing_w3t=inherited_w3t)
            fixture_ids = GEAR_IDS
    elif satchel_fixture:
        _, inherited_w3t = import_metadata(before, "war3map.w3t")
        doc = json.loads((src.parent / "scenario" / "satchel-items.json").read_text(encoding="utf-8"))
        occupied = {rid for row in _unit_rows(units_rebuilt) for rid in row[:2] if rid}
        gear = None
        if any(key.startswith("war3mapImported\\HarborTrials\\satchel_gear_") for key in assets):
            gear = json.loads((src.parent / "scenario" / "harbor-gear.json").read_text(encoding="utf-8"))
            fixture_ids += GEAR_IDS
        fixture_w3t = compile_fixture(doc, assets=assets, occupied_ids=occupied, existing_w3t=inherited_w3t, gear=gear)
    elif any(key.startswith("war3mapImported\\HarborTrials\\satchel_") for key in assets):
        raise ValueError("experimental satchel artwork must not enter a default build")
    raw = {name: (src / name).read_bytes() for name in ("crew.j","company.j","naval.j")}
    art_sources, art_helper = compile_spawn_bindings(raw, skins)

    verify_tradition_consumers(units, (src / "company.j").read_bytes(), (src / "naval.j").read_bytes())
    verify_native_warships(units, raw["naval.j"])
    verify_native_post_soldiers(units, (src / "garrison.j").read_bytes())
    ports = compile_berths(ports, units)
    market_data = json.loads((src.parent / "scenario" / "markets.json").read_text(encoding="utf-8"))
    markets = compile_markets(market_data, (src / "market.j").read_bytes(), len(catalog["ports"]))
    crews = compile_crews(crew_data, art_sources["crew.j"], catalog["ports"])
    personal_data = json.loads((src.parent / "scenario" / "crew-stories.json").read_text(encoding="utf-8"))
    personal = compile_personal_stories(personal_data, (src / "crew_stories.j").read_bytes(), crew_data["recruits"], catalog["ports"])
    civic_data = json.loads((src.parent / "scenario" / "civic.json").read_text(encoding="utf-8"))
    civic = compile_civic(civic_data, (src / "civic.j").read_bytes(), len(catalog["ports"]), len(market_data["goods"]))
    politics_data = json.loads((src.parent / "scenario" / "politics.json").read_text(encoding="utf-8"))
    marches = compile_marches(json.loads((src.parent / "scenario" / "marches.json").read_text(encoding="utf-8")),
                             (src / "front.j").read_bytes(), politics_data)
    politics = compile_politics(politics_data, (src / "politics.j").read_bytes(), len(catalog["ports"]))
    dispatch_data = json.loads((src.parent / "scenario" / "dispatches.json").read_text(encoding="utf-8"))
    dispatches = compile_dispatches(dispatch_data, (src / "dispatch.j").read_bytes(), market_data)
    if world_gear:
        dispatches = bind_hangzhou_dispatch(dispatches)
    faith_data = json.loads((src.parent / "scenario" / "faith.json").read_text(encoding="utf-8"))
    faith = compile_faith(faith_data, (src / "faith.j").read_bytes(), catalog["ports"])
    gazette_data = json.loads((src.parent / "scenario" / "gazette.json").read_text(encoding="utf-8"))
    gazette = compile_gazette(gazette_data, (src / "gazette.j").read_bytes(), len(catalog["ports"]), len(market_data["goods"]))
    regional_history = json.loads((src.parent.parent / "age-of-sail-world" / "scenario" / "historical-events.json").read_text(encoding="utf-8"))
    history = compile_history(history_data, (src / "history.j").read_bytes(), regional_history, len(catalog["ports"]), len(market_data["goods"]), catalog["stories"])
    relic_data = json.loads((src.parent / "scenario" / "relics.json").read_text(encoding="utf-8"))
    relics = compile_relics(relic_data, (src / "relics.j").read_bytes(), len(catalog["ports"]), len(crew_data["recruits"]), len(catalog["stories"]))
    doctrine_data = json.loads((src.parent / "scenario" / "doctrine.json").read_text(encoding="utf-8"))
    doctrine = compile_doctrine(doctrine_data, (src / "doctrine.j").read_bytes())
    office_data = json.loads((src.parent / "scenario" / "offices.json").read_text(encoding="utf-8"))
    offices = compile_offices(office_data, (src / "offices.j").read_bytes(), len(catalog["ports"]), len(crew_data["recruits"]))
    company_data = json.loads((src.parent / "scenario" / "company-roster.json").read_text(encoding="utf-8"))
    companies = compile_companies(company_data, art_sources["company.j"],
                                  {row["port"] for row in crew_data["recruits"]})
    institution_data = json.loads((src.parent / "scenario" / "branch-research.json").read_text(encoding="utf-8"))
    institutions = compile_institutions(institution_data, (src / "institutions.j").read_bytes(),
                                        {c["id"]: c for c in company_data["companies"]}, dispatch_data.get("licensed", []))
    imports_data = json.loads((src.parent / "scenario" / "imports.json").read_text(encoding="utf-8"))
    imports = compile_imports(imports_data, (src / "imports.j").read_bytes(), market_data)
    gameplay = compile_catalog(src.parent / "scenario" / "contracts.json", (src / "gameplay.j").read_bytes())
    anchor = b"function WC3Poc_Init takes nothing returns nothing"
    commonwealth = compile_polity_forms(json.loads((src.parent / "scenario" / "polity-forms.json").read_text(encoding="utf-8")), (src / "commonwealth.j").read_bytes())
    # Only Harbor Trials UI is routed through nonmodal frames. Keep the
    # original map's native startup/difficulty dialogs untouched.
    panel = (src / "panel.j").read_bytes()
    if GEAR_IDS[-1] in fixture_ids:
        panel = wire_satchel_rewards(panel)
    for native, logical in ((b"DialogDisplay", b"WC3Poc_UiDisplay"),
                             (b"DialogSetMessage", b"WC3Poc_UiDialogTitle"),
                             (b"DialogAddButton", b"WC3Poc_UiDialogButton"),
                             (b"DialogClear", b"WC3Poc_UiDialogClear")):
        panel = panel.replace(native + b"(", logical + b"(")
    sovereignty = (src / "sovereignty.j").read_bytes()
    if world_gear:
        sovereignty = bind_named_residence_lookup(sovereignty)
    world_source = (src / "world_services.j").read_bytes()
    if paid_bags:
        panel = paid_panel(panel)
        world_source = paid_world(world_source)
        verify_acquired_hull_witness(units)
    anchor_order = b"function WC3Poc_WorldServiceOrder takes nothing returns nothing"
    world_source = replace_once(world_source, anchor_order,
        (src / "legacy_market_view.j").read_bytes().strip() + b"\n\n" + anchor_order)
    if world_gear:
        world_source = replace_once(world_source, b"    set WC3PocWorldObject = InitHashtable()",
            b"    set WC3PocWorldMarketInspect = true\n    set WC3PocWorldObject = InitHashtable()")
        world_source = replace_once(world_source,
            b"        call WC3Poc_InspectOriginalBank(p, actor, yard)",
            b"        if not WC3Poc_InspectLegacyMarket(p, actor, yard) then\n"
            b"            call WC3Poc_InspectOriginalBank(p, actor, yard)\n        endif")
    extensions = [art_helper, (src / "service_curve.j").read_bytes(), (src / "loyalty.j").read_bytes(), sovereignty, (src / "country_identity.j").read_bytes(), (src / "accord_keys.j").read_bytes(), (src / "trade_access.j").read_bytes(), ports, (src / "garrison.j").read_bytes(), marches, (src / "alliances.j").read_bytes(), (src / "accords.j").read_bytes(), commonwealth, politics, faith, gazette, history, (src / "merchant.j").read_bytes(), (src / "ship_assignment.j").read_bytes(), (src / "haven.j").read_bytes(), markets, (src / "warehouse.j").read_bytes(), doctrine, (src / "country.j").read_bytes(), art_sources["naval.j"], imports, (src / "captives.j").read_bytes(), (src / "prize.j").read_bytes(),
                  crews, personal, offices, institutions, companies, (src / "landwatch.j").read_bytes(), (src / "progression.j").read_bytes(), (src / "exchange.j").read_bytes(), civic, (src / "survey.j").read_bytes(), (src / "explore.j").read_bytes(), dispatches, (src / "audit.j").read_bytes(), (src / "routes.j").read_bytes(), (src / "recovery.j").read_bytes(), relics, (src / "deeds.j").read_bytes(), (src / "panel_nonmodal.j").read_bytes(), (src / "inventory_adapter.j").read_bytes(), (src / "inventory_view.j").read_bytes(), panel, compile_services(
                      json.loads((src.parent / "scenario" / "service-sites.json").read_text(encoding="utf-8")),
                      json.loads((src.parent / "scenario" / "quest-npcs.json").read_text(encoding="utf-8")),
                      catalog["ports"], patch_service_art(world_source, skins, assets),
                      schools={row["port"] for row in civic_data["ports"] if row["school"] > 0} | {row["port"] for row in institution_data["institutions"]},
                      muster={row["port"] for row in crew_data["recruits"]}, paid_bags=paid_bags)]
    if satchel_fixture or world_gear:
        inv = (src / "inventory_view.j").read_bytes()
        at = extensions.index(inv)
        sheet, satchel = inject_satchel_ui(inv), (src / "satchel_ui.j").read_bytes()
        equipment_files = []
        if GEAR_IDS[-1] in fixture_ids:
            sheet, satchel = wire_satchel_gear(sheet, satchel)
            gear_ui = (src / "satchel_gear_ui.j").read_bytes()
            if world_gear:
                satchel, gear_ui = remove_test_controls(satchel, gear_ui)
            if paid_bags:
                satchel, gear_ui, sheet = paid_inventory_ui(satchel, gear_ui, sheet)
                verify_original_hire_positions(units, before.read(NATIVE_MEMBERS[1]))
                shop_gear = compile_original_hires(before.read("war3map.j"), (src / "legacy_hire.j").read_bytes())
                sheet = shop_gear + b"\n\n" + wire_shop_gear(sheet)
                satchel = paid_supply_ui(satchel)
            equipment_files = [(src / "satchel_rewards.j").read_bytes(), (src / "satchel_gear_effects.j").read_bytes(), gear_ui]
            gameplay = replace_once(gameplay, b"    call WC3Poc_RecoveryInit()", b"    call WC3Poc_RecoveryInit()\n    call WC3Poc_GearEffectsInit()")
        custody = (src / "satchel_custody.j").read_bytes()
        if world_gear:
            custody = remove_test_custody(custody)
        equipment = (src / "satchel_equipment.j").read_bytes()
        if paid_bags:
            custody = paid_custody(custody, (src / "satchel_bags.j").read_bytes(), (src / "satchel_paid_cells.j").read_bytes())
            equipment = paid_equipment(equipment)
            equipment_files[0] = paid_rewards(equipment_files[0])
            equipment_files[1] = paid_gear_effects(equipment_files[1])
        vendor = [(src / "satchel_vendor.j").read_bytes()] if paid_bags else []
        extensions[at:at+1] = [custody, equipment, *([supply_code] if paid_bags else []), *equipment_files, satchel, sheet, *vendor]
        gameplay = replace_once(gameplay, b"    call WC3Poc_PanelInit()", b"    call WC3Poc_SatchelInit()\n    call WC3Poc_PanelInit()")
    if paid_bags:
        gameplay = replace_once(gameplay, b"    call WC3Poc_SatchelInit()", b"    call WC3Poc_SatchelInit()\n    call WC3Poc_SupplyInit()")
    gameplay = replace_once(gameplay, anchor, b"\n\n".join([*extensions, anchor]))
    gameplay = move_school_helpers(move_origin_helpers(gameplay))
    locale = read_catalog(src.parent / "scenario" / "zh-Hant-HK.json")
    if satchel_fixture or world_gear:
        bag_locale = read_catalog(src.parent / "scenario" / (
            "satchel-world-zh-Hant-HK.json" if world_gear else "satchel-zh-Hant-HK.json"))
        if bag_locale.keys() & locale.keys():
            raise ValueError("bag text cannot shadow earlier localization")
        locale.update(bag_locale)
        if GEAR_IDS[-1] in fixture_ids:
            gear_locale = read_catalog(src.parent / "scenario" / "harbor-gear-zh-Hant-HK.json")
            if gear_locale.keys() & locale.keys():
                raise ValueError("authored gear text cannot shadow production localization")
            locale.update(gear_locale)
    if world_gear:
        trade_locale = read_catalog(src.parent / "scenario" / "legacy-market-zh-Hant-HK.json")
        if trade_locale.keys() & locale.keys():
            raise ValueError("original market notice cannot shadow existing localization")
        locale.update(trade_locale)
    gameplay, untranslated = localize(gameplay, locale)
    if world_gear:
        # Keep contextual records, but do not overlay a global launcher on
        # the player. Apply after localization so strict TC coverage checks
        # still validate all source strings, including compatibility builds.
        launcher = re.compile(
            rb'(?ms)^    set WC3PocHarborButton = BlzCreateFrame\([^\n]+\n'
            rb'    if WC3PocHarborButton != null then\n.*?^    endif\n'
        )
        gameplay, count = launcher.subn(b"", gameplay)
        if count != 1:
            raise ValueError("unexpected general-purpose Harbor launcher")
        gameplay = shared_attack_projection(gameplay, (src / "tradition_combat_stats.j").read_bytes(),
                                            (src / "tradition_combat_refresh.j").read_bytes())
        gameplay = segment_startup(bind_original_yard_sites(single_personal_bank(gameplay, locale)))
    if untranslated:
        raise ValueError(f"Traditional Chinese text missing for {len(untranslated)} authored strings: {untranslated[:5]}")
    declarations = b"\n".join((src / name).read_bytes() for name in (
        "globals.j", "port_globals.j", "quest_npc_globals.j", "world_services_globals.j", "market_globals.j", "import_globals.j", "naval_globals.j", "panel_globals.j",
        "crew_globals.j", "progression_globals.j", "civic_globals.j", "explore_globals.j",
        "politic_globals.j", "office_globals.j", "inventory_view_globals.j", "dispatch_globals.j", "faith_globals.j", "company_globals.j", "landwatch_globals.j", "gazette_globals.j", "history_globals.j", "prize_globals.j", "merchant_globals.j", "doctrine_globals.j", "recovery_globals.j", "relic_globals.j",
    ))
    if satchel_fixture or world_gear:
        custody_globals = (src / "satchel_custody_globals.j").read_bytes()
        declarations += b"\n" + (remove_test_declarations(custody_globals) if world_gear else custody_globals)
    if paid_bags:
        declarations += b"\n" + NATIVE_HULL_GLOBALS
        declarations += b"\n    hashtable WC3PocPaidCells = null\n    integer array WC3PocBagTier\n    boolean array WC3PocBagBusy\n    dialog array WC3PocBagMenu\n    button array WC3PocBagButton\n    integer array WC3PocBagQuoteSite\n    unit array WC3PocBagQuoteHero\n    integer array WC3PocBagQuoteBag\n    integer array WC3PocBagQuoteTier\n    integer array WC3PocBagQuotePrice\n    integer array WC3PocBagPage\n    framehandle array WC3PocBagPageButton\n    boolean array WC3PocSupplyBusy\n    boolean array WC3PocSupplyTradeBusy\n    item array WC3PocSupplyQuote\n    integer array WC3PocSupplyQuoteLoc\n    framehandle WC3PocSupplyUseButton = null"
    if world_gear:
        declarations += WORLD_BOOT_GLOBALS + b"\n    unit array WC3PocNamedResidence\n    integer array WC3PocTraditionLastAttack\n    boolean array WC3PocLegacyMarketCredit\n    integer array WC3PocLegacyMarketCount\n    integer array WC3PocLegacyDemandRound\n    boolean array WC3PocLegacyHangzhouOpened\n    boolean array WC3PocOriginalQuestReceipt"
        declarations = replace_once(declarations, b"    integer array WC3PocCivicSavings\n", b"")
    base_script = before.read("war3map.j")
    verify_legacy_timber_items(base_script, before.read(LEGACY_ITEM_TEXT))
    if world_gear:
        verify_original_yard_investment(base_script)
        base_script = align_original_goal_text(capture_named_residences(capture_original_yards(base_script)))
    if paid_bags:
        base_script = bind_starter_hulls(base_script)
    verify_original_sovereign_witness(base_script)
    verify_original_bank_witness(base_script)
    verify_original_tradition_witness(base_script)
    if satchel_fixture or world_gear:
        base_script = guard_fixture(base_script, fixture_ids)
    legacy_observer = (src / "legacy_wood.j").read_bytes()
    combined = record_original_diplomacy(record_original_promotions(add_original_controls(inject_jass(base_script, declarations, gameplay))))
    if world_gear:
        legacy_observer += b"\n" + bind_market_ports(base_script, (src / "legacy_market.j").read_bytes()) + b"\n" + (src / "legacy_hangzhou.j").read_bytes() + b"\n" + (src / "legacy_local_quests.j").read_bytes()
        combined = record_original_local_quests(record_hangzhou_opening(record_legacy_market_sale(combined, fixture_ids)))
    combined = replace_once(combined, b"\nendglobals\n",
                            b"\nendglobals\n\n" + legacy_observer.strip() + b"\n")
    if world_gear:
        combined = original_tradition_hook(combined, (src / "original_tradition_lane.j").read_bytes())
    final_jass = record_legacy_wood_delivery(combined)
    final_jass = share_original_relation_commit(final_jass)
    if world_gear:
        final_jass = localize_original_control_guidance(final_jass)
        if paid_bags:
            final_jass = wire_hull_source(final_jass, (src / "world_native_hulls.j").read_bytes())
            verify_hull_wiring(final_jass)
        verify_order(final_jass)
    replacements = {
        "war3map.j": final_jass,
        "war3map.w3i": map_info_name(before.read("war3map.w3i")),
        "war3map.w3u": units_rebuilt,
    }
    if paid_bags:
        replacements.update(extend_captain_logbook(*(before.read(n) for n in NATIVE_MEMBERS)))
    if world_gear:
        verify_legacy_upgrade_effects(before.read(r"Units\UpgradeData.slk"))
        replacements[LEGACY_UPGRADE_TEXT] = localize_legacy_upgrade_text(before.read(LEGACY_UPGRADE_TEXT))
        ability_before = replacements.get(ABILITY_FUNC, before.read(ABILITY_FUNC))
        replacements[ABILITY_FUNC] = localize_legacy_extended_ability_text(ability_before)
        verify_item_profile_scope(ability_before, replacements[ABILITY_FUNC])
        original_items = before.read(LEGACY_ITEM_TEXT)
        replacements[LEGACY_ITEM_TEXT] = localize_legacy_item_text(original_items)
        verify_item_profile_scope(original_items, replacements[LEGACY_ITEM_TEXT])
        neutral_before = before.read(LEGACY_NEUTRAL_ABILITY_TEXT)
        replacements[LEGACY_NEUTRAL_ABILITY_TEXT] = localize_legacy_extended_ability_text(neutral_before)
        verify_item_profile_scope(neutral_before, replacements[LEGACY_NEUTRAL_ABILITY_TEXT])
    payload = replace_members(before, replacements)
    output.parent.mkdir(parents=True, exist_ok=True)
    imports_receipt = None
    metadata_changes = set()
    if assets:
        for meta in ("(listfile)", "war3map.imp"):
            ix, _ = import_metadata(before, meta)
            if ix is not None:
                metadata_changes.add(ix)
        with tempfile.TemporaryDirectory(prefix="harbor-asset-") as d:
            intermediate = Path(d) / "pre-art.w3x"
            intermediate.write_bytes(payload)
            payload, imports_receipt = append_imports(MpqReader(intermediate), assets, fixture_w3t=fixture_w3t, gear_w3t=gear_w3t, paid_supplies=paid_bags)
    with output.open("xb") as f:
        f.write(payload)
    try:
        after = MpqReader(output)
        if world_gear:
            verify_original_bank_witness(after.read("war3map.j"), item_guard=fixture_ids)
        if (not assets and (before.hashes != after.hashes or len(before.blocks) != len(after.blocks))
                or assets and (len(before.hashes) != len(after.hashes)
                  or any(row[4] not in (0xffffffff,0xfffffffe) and after.hashes[i]!=row
                         for i,row in enumerate(before.hashes)))):
            raise ValueError("original archive member lookup changed")
        expected = {_member_index(before, name) for name in replacements} | metadata_changes
        changed = {i for i, (a, b) in enumerate(zip(before.blocks, after.blocks)) if a != b}
        if expected != changed:
            raise ValueError("unexpected archive blocks changed")
        for name, value in replacements.items():
            if after.read(name) != value:
                raise ValueError(f"verified readback failed: {name}")
        for name, expected_bytes in assets.items():
            if after.read(name) != expected_bytes:
                raise ValueError(f"authored art readback failed: {name}")
        item_w3t = gear_w3t if world_gear else fixture_w3t
        if item_w3t is not None and after.read("war3map.w3t") != item_w3t:
            raise ValueError("cannot read back the exact authored item member")
        if world_gear and re.search(rb"(?:'ZI0[1-3]'|WC3Poc_SatchelIssue|WC3PocSatchelUiIssue|Collect fixture item)", after.read("war3map.j")):
            raise ValueError("fixture-only item code entered the world gear map")
        for name in ("war3map.w3e", "war3map.w3a", "war3map.doo", "war3map.wpm"):
            if after.read(name) != before.read(name):
                raise ValueError(f"unrelated map content changed: {name}")
        if source.read_bytes() != original:
            raise ValueError("source changed")
    except Exception:
        output.unlink()
        raise
    return {"baseSha256": BASE_SHA, "mapSha256": digest(payload), "bytes": len(payload),
            "changedMembers": list(replacements), "preservedArchiveBlockRecords": len(before.blocks) - len(changed),
            "authoredImports": imports_receipt, "authoredSkins": len(skins),
            "language": "zh-Hant-HK", "untranslatedStrings": len(untranslated),
            "nativeReforged": "not_run", **({"paidBagsInternal": True} if paid_bags else {}), **({"fixtureOnly": True} if satchel_fixture else {}),
            **({"worldGearCandidate": True, "authoredEquipmentTypes": len(GEAR_IDS)} if world_gear else {})}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--authored-assets", type=Path, help="World-integrated original art bundle manifest")
    p.add_argument("--satchel-fixture", action="store_true", help="Experimental private satchel object/custody fixture only")
    p.add_argument("--world-gear", action="store_true", help="Integrated real gear candidate, no developer items")
    p.add_argument("--paid-bags", action="store_true", help="Private internal paid bag development, no handoff")
    a = p.parse_args()
    print(json.dumps(build(a.base, a.output, authored_assets=a.authored_assets, satchel_fixture=a.satchel_fixture, world_gear=a.world_gear, paid_bags=a.paid_bags), indent=2))
