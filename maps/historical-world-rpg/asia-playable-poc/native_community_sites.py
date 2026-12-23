"""Exact private terrain audit for community and local grant contacts."""
from collections import deque
import json, math, re, struct
from pathlib import Path
from native_market_sites import MARKETS, WAREHOUSES
from native_commission_sites import SHIPWRIGHTS

HERE=Path(__file__).resolve().parent
HOSTS=(1,2,5,6,9,11)
ROLES=tuple((p,4) for p in HOSTS)+tuple((p,5) for p in range(1,12))
CONTACTS=((1, 4, -6288, -7184), (2, 4, -752, -7856), (5, 4, 1648, -8944), (6, 4, 10224, -4816), (9, 4, -4656, -9808), (11, 4, 13776, 432), (1, 5, -6096, -7056), (2, 5, -752, -7760), (3, 5, 1360, -5040), (4, 5, 560, -2544), (5, 5, 1744, -8944), (6, 5, 10320, -5008), (7, 5, -9968, -17392), (8, 5, 1744, -21456), (9, 5, -4656, -9680), (10, 5, 3440, -16368), (11, 5, 13776, 304))

def _audit(jass,w3e,wpm,rows=None,roles=ROLES,extra=()):
    if w3e[:8]!=b"W3E!"+struct.pack("<I",11) or wpm[:8]!=b"MP3W"+bytes(4):
        raise ValueError("community terrain header")
    ground,=struct.unpack_from("<I",w3e,13)
    if not 1<=ground<=16:raise ValueError("terrain palette")
    off=17+ground*4
    cliffs,=struct.unpack_from("<I",w3e,off)
    if cliffs>16:raise ValueError("terrain cliff palette")
    off+=4+cliffs*4
    tw,th,ox,oy=struct.unpack_from("<IIff",w3e,off)
    pw,ph=struct.unpack_from("<II",wpm,8);tiles=off+16
    if not (math.isfinite(ox) and math.isfinite(oy) and (pw,ph)==((tw-1)*4,(th-1)*4) and len(wpm)==16+pw*ph and len(w3e)==tiles+tw*th*7):
        raise ValueError("community terrain grid")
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
    if len(static)<1000 or len(existing)!=56:raise ValueError("community baseline changed")
    if rows is not None and tuple((n,m) for n,m,_,_ in rows)!=roles:raise ValueError("community coverage")
    result=[]
    for pid,mode in roles:
        p=ports[pid-1];harbor=(p["x"],p["y"]);berth=(p["berthX"],p["berthY"]);road=(p["roadsteadX"],p["roadsteadY"])
        town=[(x,y) for n,r,x,y in existing if pid==n]
        councils=[(x,y) for n,r,x,y in existing if pid==n and r==4]
        if len(councils)!=1:raise ValueError("missing council")
        anchor=councils[0] if mode not in (6,7) else next((x,y) for n,x,y in SHIPWRIGHTS if n==pid)
        for group in (MARKETS,WAREHOUSES):
            _,a,b,c,d=group[pid-1];town.extend([(a,b),(c,d)])
        town.extend((x,y) for n,x,y in SHIPWRIGHTS if n==pid)
        town.extend((x,y) for n,m,x,y in extra if n==pid)
        town.extend((x,y) for n,m,x,y in result if n==pid)
        nearby=[q for q in static if math.dist(q,harbor)<600]
        def valid(pt):
            return (math.dist(pt,harbor)<=400 and
                min(math.dist(pt,berth),math.dist(pt,road))>=144 and
                all(math.dist(pt,q)>=80 for q in town) and all(math.dist(pt,q)>=72 for q in nearby)
                and dry(*cell(*pt)) and reachable([cell(*q) for q in town],cell(*pt)))
        if rows is None:
            cx,cy=cell(*harbor)
            candidates=[(int(ox+(x+.5)*32),int(oy+(y+.5)*32)) for x in range(cx-15,cx+16) for y in range(cy-15,cy+16)]
            candidates.sort(key=lambda pt:(math.dist(pt,anchor),math.dist(pt,harbor),pt))
            pt=next((pt for pt in candidates if valid(pt)),None)
        else:
            pt=next((x,y) for n,m,x,y in rows if (pid,mode)==(n,m))
            if not valid(pt):pt=None
        if pt is None:raise ValueError(f"port {pid}: no audited community placement")
        result.append((pid,mode,*pt))
    return tuple(result)

def validate_community_sites(jass,w3e,wpm,rows=None):
    return _audit(jass,w3e,wpm,CONTACTS if rows is None else rows)

def community_placement_calls():
    lines=[f"    call WC3Poc_NativeMarketPlace({p}, {mode}, {x}.0, {y}.0)" for p,mode,x,y in CONTACTS]
    lines.append("    set WC3PocWorldExpected = 130")
    return "\n".join(lines).encode()

REFIT_ROLES=((1,6),(2,6),(5,6))
REFIT_CONTACTS=((1, 6, -6000, -7152), (2, 6, -848, -7888), (5, 6, 1712, -8784))

def validate_refit_sites(jass,w3e,wpm,rows=None):
    return _audit(jass,w3e,wpm,REFIT_CONTACTS if rows is None else rows,REFIT_ROLES,CONTACTS)

def refit_placement_calls():
    lines=[f"    call WC3Poc_NativeMarketPlace({p}, {mode}, {x}.0, {y}.0)" for p,mode,x,y in REFIT_CONTACTS]
    lines.append("    set WC3PocWorldExpected = 133")
    return "\n".join(lines).encode()

SURVEY_ROLES=((6,7),)
SURVEY_CONTACTS=((6, 7, 10448, -4784),)

def validate_survey_sites(jass,w3e,wpm,rows=None):
    return _audit(jass,w3e,wpm,SURVEY_CONTACTS if rows is None else rows,SURVEY_ROLES,CONTACTS+REFIT_CONTACTS)

def survey_placement_calls():
    lines=[f"    call WC3Poc_NativeMarketPlace({p}, {mode}, {x}.0, {y}.0)" for p,mode,x,y in SURVEY_CONTACTS]
    lines.append("    set WC3PocWorldExpected = 134")
    return "\n".join(lines).encode()

RECOVERY_ROLES=tuple((i,8) for i in range(1,12))
RECOVERY_CONTACTS=((1, 8, -6000, -7056), (2, 8, -848, -7792), (3, 8, 1296, -5104), (4, 8, 560, -2672), (5, 8, 1776, -8848), (6, 8, 10224, -5072), (7, 8, -10032, -17488), (8, 8, 1776, -21552), (9, 8, -4560, -9648), (10, 8, 3312, -16208), (11, 8, 13904, 432))

def validate_recovery_sites(jass,w3e,wpm,rows=None):
    return _audit(jass,w3e,wpm,RECOVERY_CONTACTS if rows is None else rows,RECOVERY_ROLES,CONTACTS+REFIT_CONTACTS+SURVEY_CONTACTS)

def recovery_placement_calls():
    lines=[f"    call WC3Poc_NativeMarketPlace({p}, {mode}, {x}.0, {y}.0)" for p,mode,x,y in RECOVERY_CONTACTS]
    lines.append("    set WC3PocWorldExpected = 145")
    return "\n".join(lines).encode()
