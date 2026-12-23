import re,struct,math,json,hashlib,sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.ndimage import label,binary_erosion
from build import MpqReader
M=MpqReader(Path('harbor-evidence/Harbor-Trials-global-ui.native-review.w3x'))
base=Path('harbor-evidence/war3map.j').read_text()
tags=re.findall(r'CreateTextTagLocBJ\("([^"\n]+)",GetRectCenter\(gg_rct_([A-Za-z0-9_]+)\)',base)
assert len(tags)==99
rects={n:tuple(map(float,xy))for n,*xy in re.findall(r'(?m)^set gg_rct_(\w+)=Rect\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)$',base)}
urban=set([24,25,26,27,28,29,30,31,32,33,35,36,40,41,42,43,44,46,47,48,49,50,51,52,53,55,56,57,58,59,60,61,62,63,64,67,68,69,70,71,72,73,78,79,80,81,82,83,84,85,86,87,94])
mil=set([12,13,14,15,16,17,18,19,20,21,22,23,54]); islands=set([65,66,75,77,91,95,96]); ports={34:1,37:2,38:3,39:4,45:5,76:6,88:7,89:8,92:9,93:10,74:11}
assert len(urban)==53 and len(ports)==11
fac=set(['h00T','h02Q','h028','h000','h032','h00X','h00Y','h010','n000','n001','n002','n003','n00M','n013','n014','h02I','h03U'])
def readobjs(raw,level):
 o=4;out={}
 for tab in range(2):
  n,=struct.unpack_from('<I',raw,o);o+=4
  for j in range(n):
   p,c,nf=struct.unpack_from('<4s4sI',raw,o);o+=12;props={}
   for k in range(nf):
    key,kind=struct.unpack_from('<4sI',raw,o);o+=8
    if level:o+=8
    if kind==3:
      z=raw.index(b'\0',o);val=raw[o:z];o=z+1
    elif kind==0:val,=struct.unpack_from('<i',raw,o);o+=4
    else:val,=struct.unpack_from('<f',raw,o);o+=4
    o+=4;props[key]=val
   out[(c if tab else p).decode()]={k.decode():v for k,v in props.items()}
 assert o==len(raw)
 return out
u=readobjs(M.read('war3map.w3u'),False);d=readobjs(M.read('war3map.w3d'),True)
w3e=M.read('war3map.w3e');wpm=M.read('war3map.wpm');ground,=struct.unpack_from('<I',w3e,13);off=17+ground*4;cliffs,=struct.unpack_from('<I',w3e,off);off+=4+cliffs*4
tw,th,ox,oy=struct.unpack_from('<IIff',w3e,off);pw,ph=struct.unpack_from('<II',wpm,8);tiles=off+16
wet=np.frombuffer(w3e[tiles:],dtype='uint8').reshape(th,tw,7)[:th-1,:tw-1,4]&64
dry=(np.frombuffer(wpm[16:],dtype='uint8').reshape(ph,pw)&2==0)&(wet.repeat(4,0).repeat(4,1)==0)
Y,X=np.ogrid[:ph,:pw]
def cell(x,y):return math.floor((x-ox)/32),math.floor((y-oy)/32)
def xy(cx,cy):return ox+(cx+.5)*32,oy+(cy+.5)*32
blocked=np.zeros((ph,pw),dtype='bool'); obstacles=np.zeros((ph,pw),dtype='bool')
@lru_cache(None)
def bounds(model):
 if not model:return None
 model=model.decode('latin1')
 if model.lower().endswith('.mdl'):model=model[:-4]+'.mdx'
 try:b=M.read(model);o=b.index(b'MODL');size,=struct.unpack_from('<I',b,o+4);assert size>=368;ex=struct.unpack_from('<7f',b,o+8+340);return ex[1],ex[2],ex[4],ex[5]
 except (ValueError,KeyError,AssertionError):return None
def mark(x,y,ang,sx,sy,ext=None,fallback=72):
 if ext:
  x1,y1,x2,y2=ext
  if max(abs(x1),abs(x2))*sx>1600 or max(abs(y1),abs(y2))*sy>1600:ext=None
 if ext:
  local=[(x1*sx,y1*sy),(x1*sx,y2*sy),(x2*sx,y1*sy),(x2*sx,y2*sy)]
  ca,sa=math.cos(ang),math.sin(ang);p=[(a*ca-b*sa+x,a*sa+b*ca+y)for a,b in local]
  lo,hi=min(p0 for p0,p1 in p)-38,max(p0 for p0,p1 in p)+38
  ly,hy=min(p1 for p0,p1 in p)-38,max(p1 for p0,p1 in p)+38
 else:
  gap=fallback+38;lo,hi=x-gap,x+gap;ly,hy=y-gap,y+gap
 x0,y0=cell(lo,ly);x1,y1=cell(hi,hy);blocked[max(0,y0):min(ph,y1+1),max(0,x0):min(pw,x1+1)]=True
 x0,y0=cell(lo+38,ly+38);x1,y1=cell(hi-38,hy-38);obstacles[max(0,y0):min(ph,y1+1),max(0,x0):min(pw,x1+1)]=True
# Original CreateUnit coordinates, including preplaced residences, merchants, infantry, and shipyards.
static=[]
for r in re.finditer(r"(?m)^set (?:u|gg_unit_\w+)=CreateUnit\([^,\n]+,'([^']{4})',([-\d.]+),([-\d.]+),([-\d.]+)\)$",base):
 raw=r[1];x,y,angle=map(float,r.groups()[1:]);props=u.get(raw,{});scale=props.get('usca',1.0);e=bounds(props.get('umdl'))
 mark(x,y,math.radians(angle),scale,scale,e,112 if 'upat'in props or raw in fac else 74);static.append((raw,x,y))
markets=[]
for n in re.finditer(r"call CreateNUnitsAtLoc\(1,'h03U',Player\([^)]+\),GetRectCenter\(gg_rct_(\w+)\),bj_UNIT_FACING\)\nset udg_MaiMaiChang\[(\d+)\]=GetLastCreatedUnit\(\)",base):
 rr=rects[n[1]];xx=(rr[0]+rr[2])/2;yy=(rr[1]+rr[3])/2;props=u['h03U'];scale=props.get('usca',1);mark(xx,yy,math.radians(270),scale,scale,bounds(props.get('umdl')),112);markets.append((int(n[2]),xx,yy))
# Terrain doodads: custom wall/model bounding boxes and conservative other prop exclusion.
doo=M.read('war3map.doo');assert doo[:12]==b'W3do'+struct.pack('<II',8,11)
nd,=struct.unpack_from('<I',doo,12);rsize=struct.calcsize('<4sI7fBBIII');at=16
for j in range(nd):
 raw,var,x,y,z,ang,sx,sy,sz,flags,life,dropid,dropcount,idx=struct.unpack_from('<4sI7fBBIII',doo,at);at+=rsize;assert dropcount==0
 props=d.get(raw.decode(),{});e=bounds(props.get('dfil'))
 factor=props.get('ddes',1.0);mark(x,y,ang,sx*factor,sy*factor,e,40 if raw==b'B000' else 66*max(sx,sy)*factor)
# Existing managed ports' placements should not be affected by the new regions.
for x,y in re.findall(r"call WC3Poc_(?:WorldPlace|NativeMarketPlace)\(\d+, -?\d+, (-?\d+)\.0, (-?\d+)\.0",M.read('war3map.j').decode(errors='strict')):
 mark(float(x),float(y),0,1,1,None,90)
# Region placement candidates require a dry 3x3 area, no visual footprint overlap, and
# a sizable connected walkable component. Existing blocked placement map is conservative.
safe=binary_erosion(dry,structure=np.ones((3,3),dtype='bool'))&~blocked
walk=dry&~obstacles # conservative actual model footprint + authoritative WPM
components,ncomponents=label(walk)
counts=np.bincount(components.ravel())
chosen=[];rows=[];blockers=[]
for i,(name,key) in enumerate(tags[:96],1):
 lo,ly,hi,hy=rects[key]
 units=[(raw,x,y)for raw,x,y in static if lo<=x<=hi and ly<=y<=hy and raw in fac]
 native=[(mt,x,y)for mt,x,y in markets if lo<=x<=hi and ly<=y<=hy]
 seats=[(x,y)for raw,x,y in units if raw=='h00T']
 trade=[(x,y)for raw,x,y in units if raw in {'h02Q','h028','h000','h03U','n000','n001','n002','n003','n00M','n013','n014','h02I'}]+[(x,y)for m,x,y in native]
 row={'id':i,'region':key,'name':name,'class':'urban' if i in urban else 'military' if i in mil else 'holding' if i in islands else 'port' if i in ports else 'landmark','legacy_port':ports.get(i,0),'original':dict(Counter(raw for raw,x,y in units)),'markets':[x for x,_,_ in native],'seats':seats,'sites':[]}
 rows.append(row)
 if i in ports or not(i in urban or ((i in mil or i in islands) and (units or native))):continue
 roles=['outfitter','market','warehouse'] if i in urban else ['outfitter','warehouse']
 if seats:roles+=['council']
 a,b=cell(lo-256,ly-256);c,e=cell(hi+256,hy+256); a=max(a,1);b=max(b,1);c=min(c,pw-2);e=min(e,ph-2)
 local=safe[b:e+1,a:c+1].copy()
 # Region approach components: choose component with an actual adjacent city facility
 # or (if none) the largest connected dry component; never select isolated islets.
 practical=[]
 for yy,xx in np.argwhere(local):
  cx,cy=int(xx+a),int(yy+b); x,y=xy(cx,cy);cid=components[cy,cx]
  border=math.hypot(max(lo-x,0,x-hi),max(ly-y,0,y-hy))
  if border>224:continue
  if any(o!=key and k2 not in {'WUPIN'} and a2<=x<=c2 and b2<=y<=d2 for _,o in tags[:96] for k2 in [o] for a2,b2,c2,d2 in [rects[o]]):continue
  if cid>0 and counts[cid]>=20:practical.append((x,y,cx,cy,int(cid)))
 if not practical:blockers.append((i,key,'no walkable candidate'));continue
 anchors=trade or seats or [(0.5*(lo+hi),0.5*(ly+hy))]
 # choose region component by proximity to authoritative service anchor, with
 # minimum reachable area. Terrain pathing component can span the world.
 inside=[p for p in practical if lo<=p[0]<=hi and ly<=p[1]<=hy]
 # Require underlying region walk connection around actual city centers. A tiny
 # island cannot borrow a mainland service across water.
 ax,ay=cell(lo,ly);bx,by=cell(hi,hy)
 anchor_comps=set(components[max(0,ay):min(by+1,ph),max(0,ax):min(bx+1,pw)].ravel())-{0}
 valid=[p for p in practical if p[4] in anchor_comps]
 if not valid:blockers.append((i,key,'unconnected terrain'));continue
 comp=min(valid,key=lambda z:min(math.hypot(z[0]-x,z[1]-y) for x,y in anchors))[4]
 candidates=[p for p in practical if p[4]==comp]
 if i==69:
  specific=[(16560,2288),(16688,2288),(16816,2288)]
  for role,pt in zip(roles,specific):
   assert any(z[:2]==pt for z in candidates) and all(math.hypot(pt[0]-x,pt[1]-y)>=128 for x,y in chosen)
   row['sites'].append((role,*pt));chosen.append(pt)
  continue
 for role in roles:
  centers=seats if role=='council' else trade or seats or anchors
  # avoid congesting one corner; role-specific target and 128+ spacing.
  # A 32-unit grid gives exact coordinates and a safe maximum footprint radius.
  options=[p for p in candidates if all(math.hypot(p[0]-x,p[1]-y)>=128 for x,y in chosen)]
  if not options:blockers.append((i,key,role));continue
  pick=min(options,key=lambda z:min(math.hypot(z[0]-tx,z[1]-ty) for tx,ty in centers)+0.07*math.hypot(z[0]-(lo+hi)/2,z[1]-(ly+hy)/2))
  pp=(int(pick[0]),int(pick[1]));chosen.append(pp);row['sites'].append((role,*pp))
for row in rows:
 i=row['id'];key=row['region'];lo,ly,hi,hy=rects[key]
 row['rect']=[lo,ly,hi,hy]
 # capture exact anchors (residences first; otherwise established local service/defense building)
 auth=[]
 listed=[(raw,x,y) for raw,x,y in static if lo<=x<=hi and ly<=y<=hy and raw in fac]
 if row['sites']:
  auth=[q for q in listed if q[0]=='h00T']
  if not auth:
   for raw in ('h00Y','h00X','h010','h000','h02Q','h028','h032','n000','n001','n002','n003','n00M','n013','n014','h02I'):
    found=[q for q in listed if q[0]==raw]
    if found:
     auth=[min(found,key=lambda q:math.hypot(q[1]-(lo+hi)/2,q[2]-(ly+hy)/2))];break
 assert len(auth)<=3
 row['authority']=auth
 row['profile']=3 if 59<=i<=77 else 4 if i>=78 else 5 if i in (47,48,49,50,51,52,53,55,56,57,58) else 2 if i in (26,31,34,37,38,39,40,41,42,43,44,45,46) else 1
 row['kind']={'landmark':0,'port':1,'urban':2,'military':3,'holding':4}[row['class']]
 row['service_gap']=[x[2] for x in blockers if x[0]==i]
 assert len(row['sites'])==len({v[0]for v in row['sites']})
print(json.dumps({'schema':1,'baseline_native_sha256':'44681a9157e26b6c0f05905a9a48e1ff8ab13e67749e95d70661c03cd77f44b9','geometry_reference_sha256':'a9b0c030e284913624f95b566c354e69f2be16e3e8f49188e4637ea2c5776355','rows':rows,'blockers':blockers,'placed':len(chosen),'native_markets':len(markets),'static':len(static),'doo':nd},ensure_ascii=False))

