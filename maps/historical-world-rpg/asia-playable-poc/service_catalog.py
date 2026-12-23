"""Compile authored logical service locations without copying base objects."""
import json

MARKER = b"    // @WORLD_SERVICE_SITE_CATALOG@"
# Existing early arrivals at Hangzhou and Hue get a physical outfitter too;
# these anchors passed the same dry 3x3 terrain/berth readback as other shops.
OUTFITTERS = ((1, -6224, -7264), (2, -480, -7904), (4, 784, -2352),
              (6, 10016, -4960), (7, -9712, -17424))

ROLES = {1: "Harbor quest contact", 2: "Wharf and customs", 3: "Local shipyard", 4: "Harbor council", 5: "Harbor school", 6: "Harbor muster post"}


def compile_services(data, contacts, ports, source, *, schools, muster, paid_bags=False):
    if set(data) != {"schema", "sites"} or data["schema"] != 1 or source.count(MARKER) != 1:
        raise ValueError("invalid world service manifest")
    if not isinstance(ports, list) or len(ports) != 11:
        raise ValueError("expected Harbor Trials port catalog")
    names = {row["port"]: row["name"] for row in contacts["npcs"]}
    if set(names) != set(range(1, len(ports) + 1)) or len(set(names.values())) != len(ports):
        raise ValueError("missing distinct contact at a harbor")
    seen, coordinates, rows = set(), set(), []
    for site in data["sites"]:
        if type(site) is not dict or set(site) != {"port", "role", "x", "y", "facing"}:
            raise ValueError("unexpected site data")
        p, r, x, y, f = (site[k] for k in ("port", "role", "x", "y", "facing"))
        if any(type(v) is not int for v in (p,r,x,y,f)):
            raise ValueError("site values must be trusted integers")
        if p < 1 or p > len(ports) or r not in ROLES or (p, r) in seen or (x, y) in coordinates:
            raise ValueError("duplicate or unknown site")
        if not (-32768 < x < 32768 and -32768 < y < 32768 and 0 <= f < 360):
            raise ValueError("site outside native coordinate bounds")
        a = ports[p-1]
        if (a["x"] - x)**2 + (a["y"] - y)**2 > 392**2:
            raise ValueError("site outside exact land service range")
        if min((a["berthX"] - x)**2 + (a["berthY"] - y)**2,
               (a["roadsteadX"] - x)**2 + (a["roadsteadY"] - y)**2) < 144**2:
            raise ValueError("physical service intrudes on a naval approach")
        if (p,r) == (3,3):
            raise ValueError("no expansion shipyard is authorized at Wenzhou")
        seen.add((p,r))
        coordinates.add((x,y))
        label = f"Harbor contact {p}" if r == 1 else ROLES[r]
        if not label.isascii() or any(c in label for c in ("\\","\"","\n","\r")):
            raise ValueError("invalid runtime label")
        rows.append(f"    call WC3Poc_WorldPlace({p}, {r}, {x}.0, {y}.0, {f}.0, {json.dumps(label)})")
    expected = ({(p,r) for p in range(1, len(ports)+1) for r in range(1,5)} - {(3,3)}) | {(p,5) for p in schools} | {(p,6) for p in muster}
    if seen != expected:
        raise ValueError("world service coverage differs from supported harbor roles")
    if paid_bags:
        if len({p for p, _, _ in OUTFITTERS}) != len(OUTFITTERS):
            raise ValueError("duplicate outfitter port")
        for p, x, y in OUTFITTERS:
            a = ports[p-1]
            if (x, y) in coordinates or (a["x"]-x)**2 + (a["y"]-y)**2 > 352**2:
                raise ValueError("outfitter duplicates another site or is out of its own port")
            if min((a[key+"X"]-x)**2 + (a[key+"Y"]-y)**2 for key in ("berth", "roadstead")) < 144**2:
                raise ValueError("outfitter intrudes on a naval route")
            coordinates.add((x, y))
            rows.append(f'    call WC3Poc_WorldPlace({p}, 7, {x}.0, {y}.0, 270.0, "Wharf outfitter")')
    rows.append(f"    set WC3PocWorldExpected = {len(expected) + (len(OUTFITTERS) if paid_bags else 0)}")
    return source.replace(MARKER, "\n".join(rows).encode("ascii"), 1)
