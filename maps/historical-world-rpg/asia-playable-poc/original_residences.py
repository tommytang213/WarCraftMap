"""Capture exact original residences in named, unambiguous city regions."""
import re

# Port, original region label, original map player-building initializer, and
# exact center of the only residence in that named city. No nearest-unit rule.
RESIDENCES = (
    (7, b"SHUNHUA", "順化", 10, b"-10496.", b"-17152."),
    (9, b"HAO_JING", "濠鏡", 10, b"-4544.", b"-9024."),
    (10, b"PASALUN", "帕薩輪", 9, b"3520.", b"-17024."),
)
PLACEMENT = re.compile(rb"(?m)^set (?:u|gg_unit_\w+)=CreateUnit\(p,'h00T',([-\d.]+),([-\d.]+),[-\d.]+\)$")


def capture_named_residences(script):
    placements = list(PLACEMENT.finditer(script))
    for port, region, label, player, x, y in RESIDENCES:
        tag = b'call CreateTextTagLocBJ("' + label.encode() + b'",GetRectCenter(gg_rct_' + region + b'),'
        rects = re.findall(rb"(?m)^set gg_rct_" + region + rb"=Rect\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)$", script)
        if script.count(tag) != 1 or len(rects) != 1:
            raise ValueError("original named city region changed")
        left, bottom, right, top = map(float, rects[0])
        seats = [m for m in placements if left <= float(m[1]) <= right and bottom <= float(m[2]) <= top]
        if len(seats) != 1 or seats[0].groups() != (x, y):
            raise ValueError("original named city residence changed or is ambiguous")
        raw = seats[0][0]
        unit = raw.split(b"=", 1)[0].removeprefix(b"set ")
        funcs = re.findall(rb"(?ms)^function CreateBuildingsForPlayer" + str(player).encode()
                           + rb" takes nothing returns nothing\n(.*?)^endfunction$", script)
        if len(funcs) != 1 or funcs[0].count(raw) != 1 or script.count(raw) != 1:
            raise ValueError("original named residence initializer changed")
        marker = raw + b"\n"
        binding = b"set WC3PocNamedResidence[%d]=%s\n" % (port, unit)
        if script.count(marker) != 1 or binding in script:
            raise ValueError("duplicate or missing named residence binding")
        script = script.replace(marker, marker + binding, 1)
    return script


def bind_named_residence_lookup(source):
    tail = b"    return null\nendfunction\n\nfunction WC3Poc_OriginalSovereign"
    if source.count(tail) != 1:
        raise ValueError("original residence lookup seam changed")
    allowed = b" or ".join(b"port == %d" % row[0] for row in RESIDENCES)
    return source.replace(tail, b"    if " + allowed + b" then\n        return WC3PocNamedResidence[port]\n    endif\n" + tail, 1)
