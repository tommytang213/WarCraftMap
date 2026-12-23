"""Exact private terrain audit for commissioned-new-hull shipwrights."""
from collections import deque
import json, math, re, struct
from pathlib import Path
from native_market_sites import MARKETS, WAREHOUSES

HERE=Path(__file__).resolve().parent
PORTS=(1,2,4,5,6,7,8,9,10,11)
SHIPWRIGHTS=((1,-6096,-7152),(2,-560,-7920),(4,848,-2288),(5,1648,-8848),(6,10384,-4848),(7,-9904,-17744),(8,1680,-21264),(9,-4464,-9680),(10,3280,-16368),(11,13296,592))

def _audit(jass,w3e,wpm,rows=None):
    if w3e[:8]!=b"W3E!"+struct.pack("<I",11) or wpm[:8]!=b"MP3W"+bytes(4):
        raise ValueError("shipwright terrain header")
    ground,=struct.unpack_from("<I",w3e,13)
    if not 1<=ground<=16:raise ValueError("terrain palette")
    off=17+ground*4
    cliffs,=struct.unpack_from("<I",w3e,off)
    if cliffs>16:raise ValueError("terrain cliff palette")
    off+=4+cliffs*4
    tw,th,ox,oy=struct.unpack_from("<IIff",w3e,off)
    pw,ph=struct.unpack_from("<II",wpm,8);tiles=off+16
    if not (math.isfinite(ox) and math.isfinite(oy) and (pw,ph)==((tw-1)*4,(th-1)*4) and len(wpm)==16+pw*ph and len(w3e)==tiles+tw*th*7):
        raise ValueError("shipwright terrain grid")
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
    static=[(float(x),float(y)) for x,y in re.findall(
        r"CreateUnit\([^,\n]+,\s*'[^']{4}',\s*(-?\d+(?:\.\d*)?),\s*(-?\d+(?:\.\d*)?),",script)]
    ports=json.loads((HERE/"scenario/ports.json").read_text())["ports"]
    if len(static)<1000 or len(existing)!=56:raise ValueError("shipwright baseline changed")
    if rows is not None and tuple(n for n,_,_ in rows)!=PORTS:raise ValueError("shipwright coverage")
    result=[]
    for pid in PORTS:
        p=ports[pid-1];harbor=(p["x"],p["y"]);berth=(p["berthX"],p["berthY"]);road=(p["roadsteadX"],p["roadsteadY"])
        town=[(x,y) for n,r,x,y in existing if pid==n]
        yards=[(x,y) for n,r,x,y in existing if pid==n and r==3]
        wharf=[(x,y) for n,r,x,y in existing if pid==n and r==2]
        if len(wharf)!=1:raise ValueError("missing wharf")
        anchor=yards[0] if yards else wharf[0]
        for group in (MARKETS,WAREHOUSES):
            _,a,b,c,d=group[pid-1];town.extend([(a,b),(c,d)])
        nearby=[q for q in static if math.dist(q,harbor)<600]
        def valid(pt):
            return (math.dist(pt,harbor)<=440 and math.dist(pt,berth)<=470 and
                min(math.dist(pt,berth),math.dist(pt,road))>=144 and
                all(math.dist(pt,q)>=80 for q in town) and all(math.dist(pt,q)>=72 for q in nearby)
                and dry(*cell(*pt)) and reachable([cell(*q) for q in town],cell(*pt)))
        if rows is None:
            cx,cy=cell(*harbor)
            candidates=[(int(ox+(x+.5)*32),int(oy+(y+.5)*32)) for x in range(cx-15,cx+16) for y in range(cy-15,cy+16)]
            candidates.sort(key=lambda pt:(math.dist(pt,anchor),math.dist(pt,harbor),pt))
            pt=next((pt for pt in candidates if valid(pt)),None)
        else:
            pt=next((x,y) for n,x,y in rows if pid==n)
            if not valid(pt):pt=None
        if pt is None:raise ValueError(f"port {pid}: no audited shipwright placement")
        result.append((pid,*pt))
    return tuple(result)

def validate_commission_sites(jass,w3e,wpm,rows=None):
    return _audit(jass,w3e,wpm,SHIPWRIGHTS if rows is None else rows)

def commission_placement_calls(rows=None):
    lines=[f"    call WC3Poc_NativeMarketPlace({p}, 3, {x}.0, {y}.0)" for p,x,y in (SHIPWRIGHTS if rows is None else rows)]
    lines.append("    set WC3PocWorldExpected = 113")
    return "\n".join(lines).encode()
