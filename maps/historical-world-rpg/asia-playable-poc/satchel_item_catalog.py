"""Serialize a narrowly typed W3T fixture; do not expose an arbitrary object editor.

Classic v2 format: https://github.com/inwc3/wc3libs/wiki/ObjMods
Item field semantics: https://github.com/Deaod/ODE
Neither source validates Reforged runtime effects of a particular object.
"""
import re
import struct


FIELDS = {
    b"iabi": "", b"icla": "Campaign", b"idrp": 0, b"idro": 1,
    b"iper": 0, b"ipow": 0, b"iusa": 0, b"iuse": 0,
    b"iprn": 0, b"isel": 0, b"ipaw": 0, b"imor": 0,
    b"igol": 0, b"ilum": 0, b"isto": 0, b"isst": 0,
}
PARENT = b"phea"
IDS = (b"ZI01", b"ZI02", b"ZI03")
CJK = re.compile(r"[\u3400-\u9fff]")
ART = re.compile(r"war3mapImported\\HarborTrials\\satchel_(?:document|writ|token)\.blp\Z")


def read_catalog(doc):
    if type(doc) is not dict or set(doc) != {"schema", "fixtureItems"} or doc["schema"] != 1:
        raise ValueError("invalid satchel fixture schema")
    rows = doc["fixtureItems"]
    if type(rows) is not list or len(rows) != len(IDS):
        raise ValueError("unexpected fixture item count")
    objects = {}
    for row in rows:
        if type(row) is not dict or set(row) != {"raw", "name", "description", "icon"}:
            raise ValueError("wrong fixture item keys")
        if not all(type(row[k]) is str for k in row):
            raise ValueError("fixture attributes must be strings")
        raw = row["raw"].encode("ascii")
        if raw not in IDS or raw in objects or not ART.fullmatch(row["icon"]):
            raise ValueError("unreviewed fixture identity or icon")
        for field in ("name","description"):
            v = row[field]
            if not CJK.search(v) or len(v.encode()) > 300 or any(c in v for c in "|\0\r\n"):
                raise ValueError("expected plain in-game Traditional Chinese fixture labels")
        objects[raw] = {**FIELDS, b"unam": row["name"], b"utip": row["name"], b"utub": row["description"], b"iico": row["icon"]}
    if len({v[b"iico"] for v in objects.values()}) != len(IDS):
        raise ValueError("fixture icons must resolve to distinct resources")
    return objects


GEAR = {
    b"ZE01": ("head", "cap"),
    b"ZE02": ("hands", "gloves"),
    b"ZE03": ("boots", "shoes"),
    b"ZE04": ("offhand", "shield"),
    b"ZE05": ("weapon", "blade"),
    b"ZE06": ("belt", "belt"),
    b"ZE07": ("head", "trailcap"),
    b"ZE08": ("hands", "thumbguard"),
    b"ZE09": ("boots", "watchboots"),
    b"ZE0A": ("offhand", "hidebuckler"),
    b"ZE0B": ("weapon", "convoyblade"),
    b"ZE0C": ("belt", "physicbelt"),
}
GEAR_IDS = tuple(GEAR)


def read_gear_catalog(doc):
    if type(doc) is not dict or set(doc) != {"schema", "gearItems"} or type(doc["schema"]) is not int or doc["schema"] != 1:
        raise ValueError("invalid authored gear schema")
    rows = doc["gearItems"]
    if type(rows) is not list or len(rows) != len(GEAR):
        raise ValueError("unexpected authored gear count")
    objects = {}
    for row in rows:
        if type(row) is not dict or set(row) != {"raw", "name", "description", "icon", "slot"} or any(type(x) is not str for x in row.values()):
            raise ValueError("unexpected gear field")
        raw = row["raw"].encode("ascii")
        if raw not in GEAR or raw in objects:
            raise ValueError("unknown or repeated authored gear ID")
        slot, art = GEAR[raw]
        if row["slot"] != slot or row["icon"] != f"war3mapImported\\HarborTrials\\satchel_gear_{art}.blp":
            raise ValueError("gear slot and icon must match the reviewed raw ID")
        for field in ("name", "description"):
            value = row[field]
            if not CJK.search(value) or len(value.encode()) > 300 or any(ord(c) < 32 or c == "|" for c in value):
                raise ValueError("expected plain Traditional Chinese gear labels")
        objects[raw] = {**FIELDS, b"unam": row["name"], b"utip": row["name"], b"utub": row["description"], b"iico": row["icon"]}
    return objects


def compile_fixture(doc, *, assets, occupied_ids, existing_w3t=None, gear=None):
    rows = read_catalog(doc)
    if gear is not None:
        rows.update(read_gear_catalog(gear))
    return pack_objects(rows, assets=assets, occupied_ids=occupied_ids, existing_w3t=existing_w3t)


def compile_gear(doc, *, assets, occupied_ids, existing_w3t=None):
    return pack_objects(read_gear_catalog(doc), assets=assets, occupied_ids=occupied_ids, existing_w3t=existing_w3t)


def pack_objects(rows, *, assets, occupied_ids, existing_w3t):
    if existing_w3t is not None or set(rows).intersection(occupied_ids):
        raise ValueError("fixture cannot replace or shadow any map item")
    for v in rows.values():
        icon = assets.get(v[b"iico"])
        if type(icon) is not bytes or icon[:4] not in (b"BLP1",b"BLP2"):
            raise ValueError("missing original icon for fixture")
    body = bytearray(struct.pack("<III",2,0,len(rows)))
    for raw, fields in sorted(rows.items()):
        body += struct.pack("<4s4sI",PARENT,raw,len(fields))
        for key, value in sorted(fields.items()):
            if type(value) is int:
                body += struct.pack("<4sII",key,0,value)
            else:
                body += struct.pack("<4sI",key,3) + value.encode() + b"\0"
            body += raw
    return bytes(body)
