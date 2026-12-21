"""Bind equipment only to exact 1.16 native shop purchases."""
import re

from original_vessels import RAW, _unit_rows

STOCK = (
    (b"H02M", b"h000_0148"), (b"H01V", b"h000_0175"), (b"H01F", b"h000_0173"),
    (b"H029", b"h000_0177"), (b"H03K", b"h03G_0176"), (b"H04C", b"h000_0236"),
    (b"H02Z", b"h03G_0479"), (b"H024", b"h000_0174"), (b"H021", b"h000_0170"),
    (b"H03E", b"h000_0172"), (b"H047", b"h000_0024"), (b"H01Z", b"h00Y_0660"),
)


def verify_original_hire_positions(unit_data, profiles, *, roster=STOCK, requested=(3, 1)):
    """Fail closed if a native command would occupy the new gear button slot."""
    fields = frozenset({b"uabi", b"uhab"})
    definitions = {raw: props for raw, _, props in _unit_rows(unit_data, fields)}
    for hero, _ in roster:
        props = definitions.get(hero, {})
        if fields.difference(props):
            raise ValueError("original hero ability fields missing")
        for aid in (props[b"uabi"] + b"," + props[b"uhab"]).split(b","):
            if not RAW.fullmatch(aid):
                raise ValueError("unnamed original hire ability")
            boxes = list(re.finditer(rb"(?ms)^\[" + aid + rb"\]\n.*?(?=^\[|\Z)", profiles))
            if len(boxes) != 1:
                raise ValueError("original hire ability profile changed")
            for position in re.findall(rb"(?m)^(?:Buttonpos|UnButtonpos)=([^\r\n]*)$", boxes[0][0]):
                if not re.fullmatch(rb"[0-3]?(?:,[0-2]?)?", position):
                    raise ValueError("unrecognized original hire button position")
                axes = (position.split(b",") + [b"0"])[:2]
                if tuple(int(axis or b"0") for axis in axes) == requested:
                    raise ValueError("original hire equipment button slot is occupied")


def compile_original_hires(base, template):
    rows = tuple(re.findall(rb"(?m)^call AddUnitToStockBJ\('([A-Z][A-Za-z0-9]{3})',gg_unit_(\w+),1,1\)$", base))
    if rows != STOCK:
        raise ValueError("original hero shop roster changed")
    marker = b"    // @NATIVE_HIRE_MATCH@"
    if template.count(marker) != 1:
        raise ValueError("original hero shop seam changed")
    cases = [b"    if raw == '%s' and seller == gg_unit_%s then\n        return true\n    endif" % row
             for row in STOCK]
    return template.replace(marker, b"\n".join(cases), 1)


def wire_shop_gear(sheet):
    captain = b"(GetUnitTypeId(captain) == 'H00U' or GetUnitTypeId(captain) == 'H001')"
    marker = b"    call TriggerAddAction(captainAction, function WC3Poc_OriginalCaptainAction)"
    if sheet.count(captain) != 1 or sheet.count(marker) != 1:
        raise ValueError("native hero equipment action seam changed")
    sheet = sheet.replace(captain, b"(" + captain + b" or GetUnitAbilityLevel(captain, 'ZQ01') > 0)", 1)
    return sheet.replace(marker, marker + b"\n    call WC3Poc_OriginalShopGearInit()", 1)
