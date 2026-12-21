"""Pin original shipyard handles without moving or rewriting their native shops."""
import re

# Audited distinct original placements. Geometry is in the base map, not an
# additional world service object. Port identity cannot fall back to proximity.
YARDS = {
    1: (b"CreateBuildingsForPlayer7", b"u", -6208, -7680),
    2: (b"CreateNeutralPassiveBuildings", b"gg_unit_h00Y_0660", -320, -7680),
    5: (b"CreateBuildingsForPlayer7", b"u", 1216, -8832),
}


def verify_original_yard_investment(base):
    witnesses = (
        (b"Conditions", b"return((GetItemTypeId(GetSoldItem())=='I06O'))"),
        (b"Actions", b"call IncUnitAbilityLevelSwapped('A07N',GetSellingUnit())"),
    )
    for suffix, expected in witnesses:
        match = re.findall(rb"(?ms)^function Trig_GONGYETOUZI" + suffix
                           + rb" takes[^\n]+\n(.*?)^endfunction\b", base)
        if len(match) != 1 or match[0].splitlines().count(expected) != 1:
            raise ValueError("original shipyard investment witness changed")


def capture_original_yards(base):
    for port, (function, handle, x, y) in YARDS.items():
        witness = rb"(?ms)^function " + function + rb" takes nothing returns nothing\r?\n(.*?)^endfunction\b"
        matches = list(re.finditer(witness, base))
        if len(matches) != 1:
            raise ValueError(f"original yard initializer missing at port {port}")
        m = matches[0]
        body = m[1]
        old = b"set " + handle + b"=CreateUnit(p,'h00Y',%d.,%d.,270.)" % (x, y)
        lines = re.findall(rb"(?m)^" + re.escape(old) + rb"$", body)
        if len(lines) != 1:
            raise ValueError(f"original yard placement changed at port {port}")
        record = b"\nset WC3PocOriginalYard[%d]=" % port + handle
        base = base[:m.start(1)] + body.replace(old, old + record, 1) + base[m.end(1):]
    return base


def bind_original_yard_sites(source):
    for port in YARDS:
        pattern = rb"(?m)^    call WC3Poc_WorldPlace\(" + str(port).encode() + rb", 3, [^\r\n]+\)$"
        source, count = re.subn(pattern, b"    call WC3Poc_WorldAttachYard(%d)" % port, source)
        if count != 1:
            raise ValueError(f"original yard service slot changed at port {port}")
    return source
