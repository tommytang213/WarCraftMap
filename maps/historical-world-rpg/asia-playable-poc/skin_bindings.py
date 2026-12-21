"""Opt-in model-only custom W3U rows and exact spawn patches (source prototype)."""
from __future__ import annotations

import re
import struct

from original_vessels import _unit_rows

PARENTS = {
    "crew": {1:"Hpal", 2:"Hamg", 3:"Hmkg", 4:"Hblm"},
    "company": {1:"hfoo", 2:"earc", 3:"hkni", 4:"hfoo", 5:"earc", 6:"hkni",
                7:"hfoo", 8:"earc", 9:"hkni"},
    "ship": {1:"hbot", 2:"hbsh", 3:"hbot", 4:"hbot", 5:"hbsh", 6:"hbsh"},
    "npc": {n:"nvil" for n in range(1,12)},
    "site": {2:"nvil", 3:"nvil", 4:"nvil", 5:"nvil", 6:"nvil", 7:"nvil"},
}
GROUPS = {"crew": (1,"C"), "company": (2,"L"), "ship": (3,"S"), "npc": (4,"N"), "site": (5,"B")}

def skin_id(letter, role):
    return "ZH" + letter + "0123456789ABCDEFGH"[role]
PATH = re.compile(r"war3mapImported\\HarborTrials\\(?:[a-z0-9_-]{1,40}\\){0,3}[a-z0-9_-]{1,40}\.(mdx|blp)\Z")
SPAWNS = {
    "crew.j": (b"WC3Poc_CrewRecruit",
       b"set u = CreateUnit(p, WC3PocCrewType[n], WC3PocCrewLandX[n], WC3PocCrewLandY[n], 270.0)",
       b"set u = WC3Poc_SkinSpawn(1, n, p, WC3PocCrewType[n], WC3PocCrewLandX[n], WC3PocCrewLandY[n], 270.0)"),
    "company.j": (b"WC3Poc_CompanyHire",
       b"set u = CreateUnit(p, raw, WC3PocCrewLandX[n], WC3PocCrewLandY[n], 270.0)",
       b"set u = WC3Poc_SkinSpawn(2, offer, p, raw, WC3PocCrewLandX[n], WC3PocCrewLandY[n], 270.0)"),
    "naval.j": (b"WC3Poc_ShipCommission",
       b"set ship = CreateUnit(p, raw, WC3PocPortBerthX[port], WC3PocPortBerthY[port], 270.0)",
       b"set ship = WC3Poc_SkinSpawn(3, IMaxBJ(hullClass, variant), p, raw, WC3PocPortBerthX[port], WC3PocPortBerthY[port], 270.0)"),
}


def texture_paths(model: bytes) -> tuple[str, ...]:
    if not isinstance(model, bytes) or model[:4] != b"MDLX":
        raise ValueError("model is not MDX")
    cursor, textures = 4, None
    while cursor < len(model):
        if len(model)-cursor < 8:
            raise ValueError("truncated MDX chunk header")
        tag, size = struct.unpack_from("<4sI", model, cursor)
        cursor += 8
        if size > len(model)-cursor:
            raise ValueError("truncated MDX chunk")
        if tag == b"TEXS":
            if textures is not None or size % 268:
                raise ValueError("duplicate or malformed MDX texture chunk")
            textures = []
            for i in range(cursor, cursor+size, 268):
                replaceable = struct.unpack_from("<I",model,i)[0]
                field = model[i+4:i+264]
                name, sep, _ = field.partition(b"\0")
                if not sep or (not name and replaceable == 0):
                    raise ValueError("missing explicit MDX texture path")
                if name:
                    textures.append(name.decode("ascii"))
        cursor += size
    if not textures:
        raise ValueError("no authored texture reference")
    return tuple(textures)


def build_catalog(mapping, assets):
    if not isinstance(mapping, dict) or set(mapping)-set(PARENTS):
        raise ValueError("unknown skin group")
    catalog = []
    for group in sorted(mapping):
        group_id, letter = GROUPS[group]
        if not isinstance(mapping[group],dict):
            raise ValueError("skin group must map role IDs")
        for role,path in sorted(mapping[group].items()):
            if type(role) is not int or role not in PARENTS[group]:
                raise ValueError("invalid skin role ID")
            if not isinstance(path,str) or not PATH.fullmatch(path) or not path.endswith(".mdx") or path not in assets:
                raise ValueError("missing or noncanonical model member")
            for tex in texture_paths(assets[path]):
                if not PATH.fullmatch(tex) or not tex.endswith(".blp") or assets.get(tex,b"")[:4] not in (b"BLP1",b"BLP2"):
                    raise ValueError("unresolved or noncanonical model texture reference")
            catalog.append((group_id,role,PARENTS[group][role],skin_id(letter, role),path))
    return tuple(catalog)


def check_catalog(catalog):
    groups = {i: (key, code) for key, (i, code) in GROUPS.items()}
    seen = set()
    for group, role, parent, raw, path in catalog:
        family, code = groups[group]
        if (type(role) is not int or PARENTS[family].get(role) != parent
                or raw != skin_id(code, role) or (group,role) in seen
                or not isinstance(path,str) or not PATH.fullmatch(path) or not path.endswith(".mdx")):
            raise ValueError("unapproved skin catalog row")
        seen.add((group, role))


def _custom_count_offset(data):
    # _unit_rows strictly validates the entire file first. This cursor finds
    # the version-2 boundary without reserializing any inherited record.
    cursor = 8
    for _ in range(struct.unpack_from("<I",data,4)[0]):
        fields = struct.unpack_from("<I",data,cursor+8)[0]
        cursor += 12
        for _ in range(fields):
            kind = struct.unpack_from("<I",data,cursor+4)[0]
            cursor += 8
            cursor = data.index(0,cursor)+1 if kind == 3 else cursor+4
            cursor += 4
    return cursor


def append_model_skins(units, catalog, *, reserved=()):
    check_catalog(catalog)
    old = list(_unit_rows(units))
    seen = {i for i,_,_ in old} | {p for _,p,_ in old} | set(reserved)
    index = _custom_count_offset(units)
    count = struct.unpack_from("<I",units,index)[0]
    new = bytearray()
    for _,_,parent,raw,path in catalog:
        raw_id, parent_id = raw.encode("ascii"), parent.encode("ascii")
        if not re.fullmatch(rb"ZH[CLSBN][1-9AB]",raw_id) or raw_id in seen:
            raise ValueError("custom skin ID collision or invalid reservation")
        seen.add(raw_id)
        new += parent_id+raw_id+struct.pack("<I",1)
        new += b"umdl"+struct.pack("<I",3)+path.encode("ascii")+b"\0"+raw_id
    if count+len(catalog)>4096:
        raise ValueError("too many custom unit definitions")
    result = units[:index]+struct.pack("<I", count+len(catalog))+units[index+4:]+new
    decoded = list(_unit_rows(result))
    expected=[(raw.encode("ascii"),parent.encode("ascii")) for _,_,parent,raw,_ in catalog]
    if decoded[:len(old)] != old or [(raw,parent) for raw,parent,_ in decoded[len(old):]] != expected:
        raise ValueError("W3U readback mismatch")
    if result[:index] != units[:index] or result[index+4:len(units)] != units[index+4:]:
        raise ValueError("original W3U bytes changed")
    return result


def compile_spawn_bindings(sources, catalog):
    """Return three source fragments and their helper; emit no changes without opt-ins."""
    if not catalog:
        return dict(sources), b""
    check_catalog(catalog)
    patched=dict(sources)
    bound={g for g,*_ in catalog}
    for group,(name,value) in enumerate(SPAWNS.items(),1):
        if group not in bound:
            continue
        function,old,new=value
        # Keep the rewrite within the exact original transaction.
        original=sources[name]
        pattern=rb"(?ms)^function "+function+rb" takes[^\n]*\n(.*?)^endfunction$"
        match=list(re.finditer(pattern, original))
        if len(match)!=1 or match[0][1].count(old)!=1:
            raise ValueError(f"original spawn witness changed: {name}")
        start,end=match[0].span(1)
        patched[name]=original[:start]+original[start:end].replace(old,new,1)+original[end:]
    branches="".join(
        f"    if group == {group} and role == {role} and base == '{parent}' then\n"
        f"        set chosen = '{raw}'\n    endif\n" for group,role,parent,raw,_ in catalog
    )
    helper=(
        "function WC3Poc_SkinSpawn takes integer group, integer role, player p, integer base, real x, real y, real facing returns unit\n"
        "    local integer chosen = 0\n    local unit u = null\n"+branches+
        "    if chosen == 0 then\n        return CreateUnit(p, base, x, y, facing)\n    endif\n"
        "    set u = BlzCreateUnitWithSkin(p, base, x, y, facing, chosen)\n"
        "    if u != null and (GetUnitTypeId(u) != base or BlzGetUnitSkin(u) != chosen) then\n"
        "        call RemoveUnit(u)\n        set u = null\n    endif\n    return u\nendfunction\n"
    )
    return patched,helper.encode("ascii")
