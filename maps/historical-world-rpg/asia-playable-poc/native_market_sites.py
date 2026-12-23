"""Fixture-only authored market placements; verify against exact packed terrain."""
from collections import deque
import json, math, re, struct
from pathlib import Path

HERE=Path(__file__).resolve().parent
# Supply and purchase contacts, both close to the existing working wharf.
MARKETS=(
    (1,-5936,-7248,-6320,-7344),(2,-528,-8016,-560,-7824),
    (3,1584,-4784,1488,-4848),(4,848,-2544,752,-2608),
    (5,1456,-8848,1520,-8752),(6,10128,-4784,10224,-4720),
    (7,-9776,-17552,-9840,-17456),(8,1456,-21232,1584,-21232),
    (9,-4400,-9936,-4528,-10064),(10,3408,-16208,3344,-16112),
    (11,13488,560,13584,624),
)

WAREHOUSES=(
    (1,-6320,-7440,-5840,-7248),(2,-560,-7728,-688,-7600),
    (3,1552,-4944,1392,-4752),(4,848,-2448,944,-2288),
    (5,1616,-8752,1584,-8624),(6,10320,-4752,10384,-4656),
    (7,-9808,-17648,-9712,-17712),(8,1648,-21456,1520,-21168),
    (9,-4496,-9808,-4656,-9936),(10,3568,-16304,3248,-16144),
    (11,13616,784,13392,496),
)

def validate_market_sites(jass,w3e,wpm,rows=MARKETS,*, warehouse=False):
    if w3e[:8]!=b"W3E!"+struct.pack("<I",11) or wpm[:8]!=b"MP3W"+bytes(4):
        raise ValueError("market terrain header")
    ground,=struct.unpack_from("<I",w3e,13)
    if not 1<=ground<=16:raise ValueError("terrain palette")
    off=17+ground*4
    cliffs,=struct.unpack_from("<I",w3e,off)
    if cliffs>16:raise ValueError("terrain cliff palette")
    off+=4+cliffs*4
    tw,th,ox,oy=struct.unpack_from("<IIff",w3e,off)
    pw,ph=struct.unpack_from("<II",wpm,8);tiles=off+16
    if not (math.isfinite(ox) and math.isfinite(oy) and tw>=3 and th>=3 and (pw,ph)==((tw-1)*4,(th-1)*4) and len(wpm)==16+pw*ph and len(w3e)==tiles+tw*th*7):
        raise ValueError("market terrain grid")
    def cell(x,y):return math.floor((x-ox)/32),math.floor((y-oy)/32)
    def dry(x,y):
        return 1<=x<pw-1 and 1<=y<ph-1 and all(
            not wpm[16+yy*pw+xx]&2 and not w3e[tiles+7*((yy//4)*tw+xx//4)+4]&64
            for xx in range(x-1,x+2) for yy in range(y-1,y+2))
    def reachable(seeds,target):
        queue=deque((p,0) for p in seeds if dry(*p));seen={p for p,_ in queue}
        while queue:
            (x,y),d=queue.popleft()
            if (x,y)==target:return True
            if d>=32:continue
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if q not in seen and dry(*q):seen.add(q);queue.append((q,d+1))
        return False
    script=jass.decode("utf8","strict")
    existing=[(int(p),int(r),int(x),int(y)) for p,r,x,y in re.findall(
        r'call WC3Poc_WorldPlace\((\d+), (\d+), (-?\d+)\.0, (-?\d+)\.0',script)]
    # Exclude physical original units as well as authored contacts.
    static=[(float(x),float(y)) for x,y in re.findall(
        r"CreateUnit\([^,\n]+,\s*'[^']{4}',\s*(-?\d+(?:\.\d*)?),\s*(-?\d+(?:\.\d*)?),",script)]
    ports=json.loads((HERE/"scenario/ports.json").read_text())["ports"]
    if len(rows)!=11 or [r[0] for r in rows]!=list(range(1,12)) or len(static)<1000 or len(existing)!=56:
        raise ValueError("market site baseline coverage changed")
    results=[]
    for pid,x1,y1,x2,y2 in rows:
        p=ports[pid-1];harbor=(p["x"],p["y"]);berth=(p["berthX"],p["berthY"]);road=(p["roadsteadX"],p["roadsteadY"])
        town=[(x,y) for n,r,x,y in existing if pid==n]
        wharf=[(x,y) for n,r,x,y in existing if pid==n and r==2]
        if len(wharf)!=1 or math.dist((x1,y1),(x2,y2))<(96 if warehouse else 112):
            raise ValueError(f"port {pid}: market overlap or wharf missing")
        nearby=[q for q in static if math.dist(q,harbor)<500]
        if warehouse:
            _,a,b,c,d=MARKETS[pid-1]
            town += [(a,b),(c,d)]
        for mode,pt in (((2 if warehouse else 1),(x1,y1)),((-2 if warehouse else -1),(x2,y2))):
            if math.dist(pt,harbor)>392 or math.dist(pt,berth)>420 or min(math.dist(pt,berth),math.dist(pt,road))<144:
                raise ValueError(f"port {pid}: market outside land service or naval clearance")
            if any(math.dist(pt,q)<(80 if warehouse else 96) for q in town) or any(math.dist(pt,q)<72 for q in nearby):
                raise ValueError(f"port {pid}: market overlaps existing contact or original unit")
            if not dry(*cell(*pt)) or not reachable([cell(*q) for q in town],cell(*pt)):
                raise ValueError(f"port {pid}: market lacks walkable approach")
            results.append((pid,mode,*pt))
    return results

def market_placement_calls(rows=MARKETS):
    lines=[]
    for p,x1,y1,x2,y2 in rows:
        lines.append(f"    call WC3Poc_NativeMarketPlace({p}, 1, {x1}.0, {y1}.0)")
        lines.append(f"    call WC3Poc_NativeMarketPlace({p}, -1, {x2}.0, {y2}.0)")
    lines.append("    set WC3PocWorldExpected = 81")
    return ("\n".join(lines)).encode()


def warehouse_placement_calls(rows=WAREHOUSES):
    lines=[]
    for p,x1,y1,x2,y2 in rows:
        lines.append(f"    call WC3Poc_NativeMarketPlace({p}, 2, {x1}.0, {y1}.0)")
        lines.append(f"    call WC3Poc_NativeMarketPlace({p}, -2, {x2}.0, {y2}.0)")
    lines.append("    set WC3PocWorldExpected = 103")
    return ("\n".join(lines)).encode()
