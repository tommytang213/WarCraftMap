"""Exact native harbor spatial verification; no model-rendering claim.
Run against the final packed map after all integrated source/asset fixes.
Uses original terrain WPM/W3E, placement DOO, original scripted fixed and
rect-centered units, and projected imported original model rectangles.
Unknown stock structure extents use an explicitly conservative 86-unit
half-width estimate; no claim that stock Reforged models were rendered.
"""
import math, struct, re, itertools
from collections import deque
from harbor_layout import LAYOUT,REGIONS,CENTERS,SITE,PORT_KIND,inside,verify_layout_catalog,witnesses

WALLS={"D001","D002","D003","D004","D005","D006","D007","D008","D009","D00A","D00B","D00C","D00I","D00J"}
STOCK_STRUCTURES={"hbar","hars","haro","hctw","ngwr","nefm","nheb"}
ROLE_NAMES={"W":{1:"quest clerk",2:"wharf",3:"local yard",4:"council",5:"school",6:"muster",7:"outfitter"},
            "M":{1:"buy", -1:"sell",2:"warehouse deposit",-2:"warehouse withdrawal",3:"commission",4:"faith",5:"aid/grants/recovery",6:"refit",7:"survey"}}

def object_table(data,extended):
    if len(data)<12 or struct.unpack_from("<I",data)[0]!=2:raise ValueError("object table version")
    cursor=4;out={}
    for tab in range(2):
        n,=struct.unpack_from("<I",data,cursor);cursor+=4
        if n>4096:raise ValueError("object table count")
        for _ in range(n):
            old,new,fields=struct.unpack_from("<4s4sI",data,cursor);cursor+=12
            if fields>512:raise ValueError("object field count")
            row={}
            for _ in range(fields):
                key,typ=struct.unpack_from("<4sI",data,cursor);cursor+=8+8*int(extended)
                if typ==3:
                    end=data.index(b"\0",cursor);value=data[cursor:end].decode("utf8","replace");cursor=end+1
                elif typ in (0,1,2):
                    value=struct.unpack_from("<f" if typ else "<i",data,cursor)[0];cursor+=4
                else:raise ValueError("object field type")
                if data[cursor:cursor+4] not in (old,new,b"\0"*4):raise ValueError("object end marker")
                cursor+=4;row[key.decode("ascii")]=value
            raw=(new if tab else old).decode("ascii")
            if raw in out:raise ValueError("duplicate object")
            out[raw]=(old.decode("ascii"),row)
    if cursor!=len(data):raise ValueError("object table trailing data")
    return out

def mdx_bounds(data,scale):
    if data[:4]!=b"MDLX" or not math.isfinite(scale) or not 0<scale<=10:raise ValueError("model header or scale")
    cursor=4;box=None
    while cursor<len(data):
        tag,size=struct.unpack_from("<4sI",data,cursor);cursor+=8
        if cursor+size>len(data):raise ValueError("model chunk")
        if tag==b"MODL":
            if box is not None or size<368:raise ValueError("model bounds")
            values=struct.unpack_from("<7f",data,cursor+340)
            box=tuple(values[k]*scale for k in (1,2,4,5))
            if not all(map(math.isfinite,box)) or box[0]>box[2] or box[1]>box[3]:raise ValueError("model extents")
        cursor+=size
    if box is None or cursor!=len(data):raise ValueError("missing model extents")
    return box

def model_rect(archive,name,scale):
    if not isinstance(name,str) or not name.lower().endswith((".mdx",".mdl")):return None
    try:data=archive.read(name[:-4]+".mdx")
    except KeyError:return None
    return mdx_bounds(data,scale)

def originals(archive,script):
    units=object_table(archive.read("war3map.w3u"),False)
    doodads=object_table(archive.read("war3map.w3d"),True)
    original=[]
    def add(raw,x,y,facing):
        parent,fields=units.get(raw,(raw,{}))
        structure=str(fields.get("upat","")).lower().endswith(".tga") or parent in STOCK_STRUCTURES
        box=model_rect(archive,fields.get("umdl",""),fields.get("usca",1.0)) if structure else None
        if structure and box is None:box=(-86,-86,86,86)
        original.append((raw,x,y,math.radians(facing),box,112))
    for raw,x,y,f in re.findall(r"CreateUnit\([^,\n]+,\s*'([^']{4})',\s*(-?\d+(?:\.\d*)?),\s*(-?\d+(?:\.\d*)?),\s*(-?\d+(?:\.\d*)?)\)",script):
        add(raw,*map(float,(x,y,f)))
    if len(original)<1023:raise ValueError("original static unit witness changed")
    rects={raw:tuple(map(float,(a,b,c,d))) for raw,a,b,c,d in re.findall(r"gg_rct_(\w+)=Rect\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)",script)}
    for raw,rect in re.findall(r"CreateNUnitsAtLoc\(\d+,'([^']{4})',[^\n]+?,GetRectCenter\(gg_rct_(\w+)\),",script):
        if rect in rects:
            a,b,c,d=rects[rect];add(raw,(a+c)/2,(b+d)/2,270.)
    if len(original)<1059:raise ValueError("original fixed rect spawn witness changed")
    data=archive.read("war3map.doo")
    if data[:12]!=b"W3do"+struct.pack("<II",8,11):raise ValueError("doo version")
    n,=struct.unpack_from("<I",data,12);cursor=16;props=[]
    if n!=2043:raise ValueError("original doodad count drift")
    for _ in range(n):
        raw,var,x,y,z,rot,sx,sy,sz,flags,life,table,sets,eid=struct.unpack_from("<4sI7fBBIII",data,cursor);cursor+=50
        if sets or not all(map(math.isfinite,(x,y,rot,sx,sy,sz))) or not (0<sx<=10 and 0<sy<=10):raise ValueError("doo record drift")
        raw=raw.decode("ascii")
        if raw=="YTpc":continue # invisible pathing blockers already represented by WPM
        if raw=="B000":props.append((raw,x,y,rot,None,40));continue
        _,fields=doodads.get(raw,(raw,{}))
        if raw in WALLS:
            box=model_rect(archive,fields.get("dfil",""),fields.get("ddes",1.)*max(sx,sy))
            if box is None:raise ValueError("original wall model witness missing")
            props.append((raw,x,y,rot,box,0))
        else:props.append((raw,x,y,rot,None,math.ceil(72*max(1.,sx,sy))))
    # Four original special terrain/cliff doodads are represented in the WPM.
    version,count=struct.unpack_from("<II",data,cursor)
    if version!=0 or count!=4 or cursor+8+16*count!=len(data):raise ValueError("special terrain doodad witness changed")
    return original,props

def clear(pt,records,margin):
    for _,x,y,rot,box,center in records:
        dx,dy=pt[0]-x,pt[1]-y
        if center and math.hypot(dx,dy)<center:return False
        if box:
            xx=dx*math.cos(rot)+dy*math.sin(rot)
            yy=-dx*math.sin(rot)+dy*math.cos(rot)
            xx=max(box[0]-xx,0,xx-box[2]);yy=max(box[1]-yy,0,yy-box[3])
            if math.hypot(xx,yy)<margin:return False
    return True

def verify_geometry(archive,script=None):
    script=(archive.read("war3map.j") if script is None else script).decode("utf8")
    verify_layout_catalog();witnesses(script)
    expected={(kind,pid,role):(x,y) for pid,rows in LAYOUT.items() for kind,role,x,y in rows}
    actual={(PORT_KIND[m[1]],int(m[2]),int(m[3])):(int(m[4]),int(m[5])) for m in SITE.finditer(script)}
    if actual!=expected or len(list(SITE.finditer(script)))!=137:raise ValueError("packed service layout drift")
    if script.count("    set WC3PocWorldExpected = 140\n")!=1:raise ValueError("site count witness")
    w=archive.read("war3map.w3e");m=archive.read("war3map.wpm")
    if w[:8]!=b"W3E!"+struct.pack("<I",11) or m[:8]!=b"MP3W"+bytes(4):raise ValueError("terrain/pathing header")
    ground,=struct.unpack_from("<I",w,13)
    if not 1<=ground<=16:raise ValueError("ground palette")
    off=17+ground*4;cliffs,=struct.unpack_from("<I",w,off)
    if not 1<=cliffs<=16:raise ValueError("cliff palette")
    off+=4+4*cliffs
    tw,th,ox,oy=struct.unpack_from("<IIff",w,off);pw,ph=struct.unpack_from("<II",m,8);tiles=off+16
    if (pw,ph)!=((tw-1)*4,(th-1)*4) or len(w)!=tiles+tw*th*7 or len(m)!=16+pw*ph:raise ValueError("terrain grid")
    def cell(x,y):return math.floor((x-ox)/32),math.floor((y-oy)/32)
    def point(x,y):return int(ox+(x+.5)*32),int(oy+(y+.5)*32)
    def walk(x,y):return 1<=x<pw-1 and 1<=y<ph-1 and not m[16+y*pw+x]&2 and not w[tiles+7*((y//4)*tw+x//4)+4]&64
    def dry(x,y):return all(walk(xx,yy) for xx in range(x-1,x+2) for yy in range(y-1,y+2))
    orig,props=originals(archive,script);receipt=[]
    for pid,rows in LAYOUT.items():
        center=CENTERS[pid-1];name,rect=REGIONS[pid-1];l,b,r,t=rect
        def vector(kind):
            pair=[]
            for axis in ("X","Y"):
                hits=re.findall(r"(?m)^    set WC3PocPort"+kind+axis+r"\["+str(pid)+r"\] = ([-\d.]+)$",script)
                if len(hits)!=1:raise ValueError("naval clearance anchor witness")
                pair.append(float(hits[0]))
            return tuple(pair)
        berth=vector("Berth");road=vector("Roadstead")
        left=min(l,center[0]-600)-128;right=max(r,center[0]+600)+128;bottom=min(b,center[1]-600)-128;top=max(t,center[1]+600)+128
        os=[z for z in orig if left-400<=z[1]<=right+400 and bottom-400<=z[2]<=top+400]
        ds=[z for z in props if left-400<=z[1]<=right+400 and bottom-400<=z[2]<=top+400]
        barriers=[(raw,x,y,rot,box,0) for raw,x,y,rot,box,d in os if box]
        ll,bb=cell(left,bottom);rr,tt=cell(right,top)
        # Original wall/gate navigation is defined by actual WPM, not the
        # visual gate bounding box, which includes its real opening.
        grid={(x,y) for x in range(ll,rr+1) for y in range(bb,tt+1) if walk(x,y) and clear(point(x,y),barriers,16)}
        wharf=expected["W",pid,2];seed=cell(*wharf)
        if seed not in grid:raise ValueError("wharf not on navigable land")
        queue=deque([seed]);seen={seed}
        while queue:
            x,y=queue.popleft()
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if q in grid and q not in seen:seen.add(q);queue.append(q)
        points=[(x,y) for kind,role,x,y in rows]
        def allowed(pt):return inside(rect,*pt) or math.dist(pt,center)<=400
        approaches=[point(*q) for q in seen if dry(*q) and allowed(point(*q)) and clear(point(*q),os,24) and clear(point(*q),ds,24)]
        records=[]
        for kind,role,x,y in rows:
            pt=(x,y);q=cell(x,y)
            if point(*q)!=pt or q not in seen or not dry(*q):raise ValueError(f"{name} {kind}{role}: dry connected terrain")
            if min(math.dist(pt,berth),math.dist(pt,road))<148 or not clear(pt,os,50) or not clear(pt,ds,50):
                raise ValueError(f"{name} {kind}{role}: original prop/structure/naval clearance")
            civic=(kind=="W" and role in (4,5,6,7) or kind=="M" and role in (4,5))
            if civic and not inside(rect,*pt):raise ValueError(f"{name} {kind}{role}: civic site outside actual named city")
            # Real visitor can walk to an open cell <=144 from contact
            # inside exact matching land region; no standing inside station.
            pp=[z for z in approaches if 48<=math.dist(z,pt)<=144 and all(math.dist(z,k)>=38 for k in points)]
            if not pp:raise ValueError(f"{name} {kind}{role}: no accessible visitor approach")
            approach=min(pp,key=lambda z:(math.dist(z,pt),z))
            records.append({"role":ROLE_NAMES[kind][role],"key":kind+str(role),"site":[x,y],"approach":list(approach),"inside_city":inside(rect,*pt)})
        receipt.append({"port":pid,"region":name,"count":len(rows),"minimum_spacing":min(math.dist(a,b) for a,b in itertools.combinations(points,2)),"connected_walk_cells":len(seen),"contacts":records})
    return receipt
