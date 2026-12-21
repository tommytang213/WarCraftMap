"""Validated player-use stack definitions, shared by W3T and JASS."""
from satchel_item_catalog import CJK, FIELDS, read_gear_catalog, pack_objects

ITEMS = {b"ZP01": "satchel_supply_dressing.blp", b"ZP02": "satchel_supply_citrus.blp"}
SUPPLY_IDS = tuple(ITEMS)
PREFIX = "war3mapImported\\HarborTrials\\"
SUPPLY_ART = frozenset(PREFIX + value for value in ITEMS.values())

def read_supplies(doc):
    if type(doc) is not dict or set(doc) != {"schema", "supplies"} or type(doc["schema"]) is not int or doc["schema"] != 1 or type(doc["supplies"]) is not list or len(doc["supplies"]) != len(ITEMS):
        raise ValueError("unexpected supplies schema")
    rows = {}
    for row in doc["supplies"]:
        keys = {"raw","name","description","icon","stackLimit","gold","health","mana"}
        if type(row) is not dict or set(row) != keys or not all(type(row[k]) is str for k in ("raw","name","description","icon")):
            raise ValueError("incorrect supply fields")
        raw = row["raw"].encode("ascii")
        if raw not in ITEMS or raw in rows or ITEMS[raw] != row["icon"]:
            raise ValueError("unknown supply identity")
        for field, low, high in (("stackLimit",2,10),("gold",1,40),("health",0,100),("mana",0,80)):
            v = row[field]
            if type(v) is not int or not low <= v <= high:
                raise ValueError("bad stack, price or effect")
        if (row["health"] > 0) == (row["mana"] > 0):
            raise ValueError("each supply must have one clear effect")
        for field in ("name","description"):
            v = row[field]
            if not CJK.search(v) or len(v.encode()) > 300 or any(ord(c) < 32 or c == "|" for c in v):
                raise ValueError("invalid supply localization")
        rows[raw] = row
    return rows

def compile_supplies(doc, gear, *, assets, occupied_ids, existing_w3t):
    data = read_supplies(doc)
    objects = read_gear_catalog(gear)
    for raw,row in data.items():
        objects[raw] = {**FIELDS, b"unam":row["name"], b"utip":row["name"],
            b"utub":row["description"], b"iico":PREFIX+row["icon"], b"iuse":1}
    constants=[]
    for field,func in (("stackLimit","StackLimit"),("gold","Gold"),("health","Health"),("mana","Mana")):
        constants.append(f"function WC3Poc_Supply{func} takes integer raw returns integer")
        for raw,row in sorted(data.items()):
            constants.append(f"    if raw == '{raw.decode()}' then\n        return {row[field]}\n    endif")
        constants.append("    return 0\nendfunction\n")
    return pack_objects(objects,assets=assets,occupied_ids=occupied_ids,existing_w3t=existing_w3t), "\n".join(constants).encode()
