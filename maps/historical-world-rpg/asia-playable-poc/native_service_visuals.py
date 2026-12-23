"""Original Harbor Trials role art, generated deterministically for native WC3 service units.
No vendor meshes, textures, or original-map bytes are used as design inputs.
"""
from __future__ import annotations
import io
import math
import re
import struct
from hashlib import sha256
from PIL import Image,ImageDraw
from art.civic import make_landmarks as shp
from art.vessels.classic_model import mdx,blp1
from original_vessels import _unit_rows
from skin_bindings import _custom_count_offset,texture_paths

PREFIX="war3mapImported\\HarborTrials\\"
ATLAS=PREFIX+"service_atlas_v1.blp"
# Kinds 2..7 are base site roles. Added market modes map to 8..16.
MODE_KIND={-2:8,-1:9,1:10,2:11,3:12,4:13,5:14,6:15,7:16}
KINDS={2:"customs",3:"yard",4:"council",5:"academy",6:"muster",7:"outfitter",
       8:"collection",9:"buyer",10:"seller",11:"warehouse",12:"commission",13:"faith",
       14:"relief",15:"refit",16:"charts"}
REGIONS={"A":"mainland","B":"island","C":"southern"}
# Material swatches textured at face scale; controlled palette and readable shapes.
PALETTE={**shp.COLORS,
         "navy":(43,68,89),"indigo":(62,80,113),"ochre":(177,116,62),
         "saffron":(193,128,55),"ivory":(221,210,176),"teal":(72,119,111),
         "green":(76,91,63),"skin":(183,127,91),"skinlight":(212,158,116),
         "hair":(36,31,30),"bronze":(151,119,62),"paper":(224,211,173),
         "metal":(92,103,106),"redcloth":(151,57,48),"plum":(105,70,91),
         "browncloth":(122,83,67),"sea":(77,117,140),"ash":(147,145,128),
         "strawlight":(221,185,119),"rope":(169,135,90),"jade":(77,139,113)}
SLOTS=tuple(PALETTE)
def skin(kind,region):
    if kind not in KINDS or region not in REGIONS:raise ValueError("unknown role/region")
    return "ZV"+chr(65+kind-2)+region
def model_path(kind,region):
    return PREFIX+"svc_"+KINDS[kind]+"_"+region.lower()+".mdx"
def palette_texture():
    # Hand-painted material atlas, fully original deterministic texels.
    # 64px swatches with diffuse painted grains, weave, roof grooves and
    # gentle edge highlights; opaque BLP1 with complete mip chain.
    image=Image.new("RGB",(512,512))
    wood={"wood","woodedge","door","tie","frame"}
    tile={"slate","tile","ridge","brick","brickedge","redtile","redridge"}
    fabric={"navy","indigo","ochre","saffron","ivory","teal","green","redcloth","plum","browncloth","sea","ash","jade"}
    woven={"reed","straw","jute","rope","strawlight"}
    stony={"stone","plinth","wall"}
    for j,(name,rgb) in enumerate(PALETTE.items()):
        x0=(j%8)*64;y0=(j//8)*64
        for y in range(64):
            for x in range(64):
                n=((x*19+y*23+j*31+x*y*7)%17)-8
                light=6*math.sin((x+y*.7+j)*.11)+4*math.cos((x*.4-y+j)*.18)
                if name in wood:
                    warp=4*math.sin(y*.11+j)+1.3*math.cos(y*.32+j)
                    groove=-12 if int((x+warp)%12)<2 else 2
                    knots=4*math.sin(math.sqrt((x-35)**2+(y-25)**2)*.6)
                    light+=groove+knots
                elif name in tile:
                    yband=y%17;xband=(x+8*(y//17%2))%16
                    light+=-16 if yband in (0,1) else (7 if yband in (2,3) else 0)
                    if xband in (0,1):light-=7
                    elif xband in (2,3):light+=4
                    light+=5*math.cos(xband*math.pi/16)
                elif name in fabric:
                    light+=2.7*math.sin(x*.95)+2.4*math.cos(y*.69)
                    # Brocade weave in regions of brighter garment fabric;
                    # tiny painted strokes rather than synthetic checkerboards.
                    if name in ("indigo","redcloth","jade","plum","saffron") and (x+2*y)%17<2 and y%11<2:light+=12
                elif name in woven:
                    light+=6*math.sin((x+3*y)*.4)+4*math.sin((x-2*y)*.46)
                    if y%8==0:light-=8
                elif name in stony:
                    light+=4*math.sin((x+y)**.5*2)
                    if (x+int(3*math.sin(y*.09)))%31 in (0,1) and y%7<4:light-=7
                elif name in ("skin","skinlight","hair"):
                    light=4*math.sin((x+y*.75)*.08)+2*math.cos(y*.17)+n*.2
                elif name in ("bronze","metal"):
                    light+=11*math.cos((x+y*.4)*.09)-5*math.sin(y*.32)
                shade=round(n*.4+light)
                image.putpixel((x0+x,y0+y),tuple(max(0,min(255,c+shade)) for c in rgb))
    for j in range(len(PALETTE),64):
        ImageDraw.Draw(image).rectangle((j%8*64,j//8*64,j%8*64+63,j//8*64+63),fill=PALETTE["wood"])
    buffer=io.BytesIO()
    image.save(buffer,format="PNG");buffer.seek(0)
    return blp1(buffer)
class Model(shp.Mesh):
    def poly(self,points,paint,towards=None):
        points=list(points);n=shp.normal(*points[:3])
        if towards is not None and sum(a*b for a,b in zip(n,towards))<0:
            points.reverse();n=shp.normal(*points[:3])
        if len(points)==4:
            if sum(a*b for a,b in zip(n,shp.normal(points[0],points[2],points[3])))<.999:
                self.poly(points[:3],paint,towards);self.poly([points[j] for j in (0,2,3)],paint,towards);return
        i=len(self.points);k=SLOTS.index(paint)
        # Face UVs stay in the interior 20px of a swatch, away from atlas bleed.
        u=(k%8)/8;v=(k//8)/8
        coords=[(u+(0.5+.29*math.cos(2*math.pi*j/len(points)))/8,
                 v+(0.5+.29*math.sin(2*math.pi*j/len(points)))/8) for j in range(len(points))]
        self.points.extend(points);self.normals.extend([n]*len(points));self.uvs.extend(coords)
        for a in range(1,len(points)-1):
            self.faces.append((i,i+a,i+a+1));self.coats.append(paint)


def smooth_face(m,points,normals,paint):
    # Ring surfaces share analytic normal directions, eliminating hard cube
    # shading faceting on faces, wrists, rounded garments and ceramic ware.
    k=SLOTS.index(paint);u=(k%8)/8;v=(k//8)/8
    coords=[(u+(.5+.35*math.cos(2*math.pi*j/len(points)))/8,
             v+(.5+.35*math.sin(2*math.pi*j/len(points)))/8) for j in range(len(points))]
    idx=len(m.points);m.points.extend(points);m.normals.extend(normals);m.uvs.extend(coords)
    for i in range(1,len(points)-1):
        m.faces.append((idx,idx+i,idx+i+1));m.coats.append(paint)
def rounded_loft(m,x,y,levels,paint,sides=12,cap=True,phase=0,folds=0,arc=(0,2*math.pi)):
    # z,rx,ry, optional centre drift; the ring radial directions are smooth.
    rings=[];ring_norms=[];start,end=arc;closed=abs(end-start-2*math.pi)<1e-5
    sides=min(sides,12)
    n=sides if closed else sides+1
    for i,lv in enumerate(levels):
        z,rx,ry,*shift=lv;dx,dy=shift or (0,0)
        prior=levels[max(0,i-1)];following=levels[min(len(levels)-1,i+1)]
        dz=max(.001,following[0]-prior[0])
        sx=(following[1]-prior[1])/dz;sy=(following[2]-prior[2])/dz
        ring=[];norms=[]
        for j in range(n):
            ang=start+(end-start)*j/sides+phase;c=math.cos(ang);s=math.sin(ang)
            fold=1+folds*math.sin(6*ang+z*.12)
            ring.append((x+dx+rx*c*fold,y+dy+ry*s*fold,z))
            norms.append(shp.norm((c/max(.2,rx),s/max(.2,ry),-(c*c*sx/max(.2,rx)+s*s*sy/max(.2,ry)))))
        rings.append(ring);ring_norms.append(norms)
    k=SLOTS.index(paint);u=(k%8)/8;v=(k//8)/8;offset=len(m.points)
    # Shared indexed rings for efficient MDX; normals/atlas coordinates are
    # per-vertex, no model surface is duplicated just for a face normal.
    for i,ring in enumerate(rings):
        for j,point in enumerate(ring):
            theta=(j/sides)*2*math.pi
            m.points.append(point);m.normals.append(ring_norms[i][j])
            m.uvs.append((u+(.5+.33*math.cos(theta))/8,
                          v+(.12+.76*i/max(1,len(rings)-1))/8))
    for i in range(len(rings)-1):
        for k in range(sides):
            j=(k+1)%n;a=offset+i*n+k;b=offset+i*n+j;c=offset+(i+1)*n+j;d=offset+(i+1)*n+k
            m.faces.extend(((a,b,c),(a,c,d)));m.coats.extend((paint,paint))
    if cap and closed:
        m.poly(rings[0],paint,(0,0,-1));m.poly(rings[-1],paint,(0,0,1))
def oval(m,x,y,z,rx,ry,rz,paint,sides=12):
    # The small nonzero poles avoid degenerate triangles in classic MDX.
    levels=[]
    detail=4 if max(rx,ry,rz)<1.5 else 5
    sides=min(sides,6 if detail==4 else 10)
    for i in range(detail):
        t=-math.pi/2+.05+(math.pi-.10)*i/(detail-1)
        q=math.cos(t)
        levels.append((z+rz*math.sin(t),max(.04,rx*q),max(.04,ry*q)))
    rounded_loft(m,x,y,levels,paint,sides)
def tube(m,a,b,r0,r1,paint,sides=8):
    sides=min(sides,7 if max(r0,r1)>=.9 else 5)
    delta=tuple(v-u for u,v in zip(a,b));length=math.sqrt(sum(t*t for t in delta))
    if length<.0001:raise ValueError("zero-length tube")
    axis=tuple(t/length for t in delta);basis=(0,0,1) if abs(axis[2])<.8 else (0,1,0)
    left=shp.normal((0,0,0),axis,basis);top=shp.normal((0,0,0),axis,left)
    def ring(p,r):
        pts=[];ns=[]
        for j in range(sides):
            theta=2*math.pi*j/sides;c=math.cos(theta);s=math.sin(theta)
            d=tuple(c*u+s*v for u,v in zip(left,top))
            pts.append(tuple(v+r*w for v,w in zip(p,d)))
            ns.append(shp.norm(tuple(v-(r1-r0)/length*w for v,w in zip(d,axis))))
        return pts,ns
    ar,an=ring(a,r0);br,bn=ring(b,r1)
    k=SLOTS.index(paint);u=(k%8)/8;v=(k//8)/8;offset=len(m.points)
    for h,(pts,normals) in enumerate(((ar,an),(br,bn))):
        for j,pt in enumerate(pts):
            m.points.append(pt);m.normals.append(normals[j])
            m.uvs.append((u+(.18+.64*j/(sides-1))/8,v+(.15+.7*h)/8))
    for i in range(sides):
        j=(i+1)%sides
        f=(offset+i,offset+j,offset+sides+j,offset+sides+i)
        check=sum(u*v for u,v in zip(shp.normal(*[m.points[k] for k in f[:3]]),an[i]))
        if check<0:f=tuple(reversed(f))
        m.faces.extend(((f[0],f[1],f[2]),(f[0],f[2],f[3])));m.coats.extend((paint,paint))
    if max(r0,r1)>=.65:
        m.poly(ar,paint,tuple(-v for v in axis));m.poly(br,paint,axis)
def curved_roof(m,xhalf,profile,base,trim,ridge,uplift=0,rafters=7):
    """Smooth concave tiled slopes, modeled ridge rolls and raised double eaves."""
    # Interpolate piecewise between measured role heights, then upturn the
    # outer bay and eave corners; the whole model is normalized later.
    profile=list(profile);total=profile[-1][0];ny=6
    xs=[-xhalf+2*xhalf*i/6 for i in range(7)]
    def surface(x,t,side,drop=0):
        y=t*total
        for (ya,za),(yb,zb) in zip(profile,profile[1:]):
            if y<=yb+.00001:
                q=(y-ya)/(yb-ya);q=max(0,min(1,q))
                # Smooth local curvature without overshooting the intended height.
                z=za+(zb-za)*(q*q*(3-2*q));break
        else:z=profile[-1][1]
        corner=max(0,(abs(x)/xhalf-.65)/.35)**2
        lift=(uplift+1.25)*corner*(.2+.8*t*t)
        # slight last eave lift gives a recognisable upturned silhouette
        z+=lift+1.25*max(0,(t-.78)/.22)**2
        return (x,side*y,z+drop)
    for side in (-1,1):
        for xa,xb in zip(xs,xs[1:]):
            for j in range(ny):
                qa,qb=j/ny,(j+1)/ny
                m.poly((surface(xa,qa,side),surface(xb,qa,side),surface(xb,qb,side),surface(xa,qb,side)),base if j%2 else trim,(0,0,1))
        # Continuous roof tile channels with staggered upper lap bands.
        count=max(5,min(9,rafters+1))
        for i in range(count):
            x=(i/(count-1)*2-1)*(xhalf-1.8)
            for j in range(ny):
                a,b=j/ny,(j+1)/ny
                width=.6
                # Three raised tile strips create cylinder-like highlight.
                for lo,hi,za,zb,color in ((-width,0,.25,1.05,trim),(0,width,1.05,.25,ridge)):
                    m.poly((surface(x+lo,a,side,za),surface(x+hi,a,side,zb),
                            surface(x+hi,b,side,zb),surface(x+lo,b,side,za)),color,(0,0,1))
        for j in (2,4,6):
            t=j/ny
            for xa,xb in zip(xs,xs[1:]):
                m.poly((surface(xa,max(0,t-.025),side,.25),surface(xb,max(0,t-.025),side,.25),
                        surface(xb,t,side,.75),surface(xa,t,side,.75)),trim,(0,0,1))
        for xa,xb in zip(xs,xs[1:]):
            p,q=surface(xa,1,side),surface(xb,1,side)
            p2,q2=surface(xa,1,side,-2.5),surface(xb,1,side,-2.5)
            m.poly((p,q,q2,p2),"woodedge",(0,side,0))
            # carved lower fascia and continuous drip lip
            tube(m,p2,q2,.6,.6,trim,6)
        for x,sgn in ((-xhalf,-1),(xhalf,1)):
            for j in range(ny):
                a,b=j/ny,(j+1)/ny
                m.poly((surface(x,a,side),surface(x,b,side),surface(x,b,side,-2.5),surface(x,a,side,-2.5)),ridge,(sgn,0,0))
            # Small upward endpiece, not a fantastical gilded dragon sculpture.
            p=surface(x,1,side);q=(p[0],p[1]+side*1.35,p[2]+2.8)
            tube(m,p,q,.95,.45,ridge,7)
    for xa,xb in zip(xs,xs[1:]):
        tube(m,surface(xa,0,1,1.0),surface(xb,0,1,1.0),1.4,1.4,ridge,9)

def base(m,x=27,y=20):
    role=m.name.split("_")[1]
    if role in ("customs","yard","commission","refit","collection"):
        # Planked working yard: narrower boards, exposed ground by the wake.
        for i in range(6):
            xx=-x+2*x*i/6
            m.box((xx+.28,xx+2*x/6-.28,-y*.73,y*.84,.05,1.35),"wood","woodedge")
    elif role in ("council","faith"):
        # Ceremonial stone threshold, stepped and cut into courses.
        m.box((-x*.96,x*.96,-y*.79,y*.91,0,.85),"stone","plinth")
        m.box((-x*.86,x*.86,-y*.68,y*.82,.85,1.75),"slate","plinth")
        for i in range(3):
            w=13-i*2.;m.box((-w,w,-y-i*.7,-y+4-i*.5,.08+i*.35,.45+i*.35),"stone","plinth")
    elif role in ("seller","buyer","outfitter","relief"):
        # Market stalls rest on individual stones; open paving, not a tray.
        for xx in (-x*.83,x*.83):
            for yy in (-y*.70,y*.70):
                m.box((xx-2.5,xx+2.5,yy-2,yy+2,0,1.25),"stone","plinth")
        for k in range(5):
            xx=-x*.58+k*x*.26
            m.box((xx-2.6,xx+2.6,-y*.66,-y*.28,0,.48),"plinth")
    else:
        # Civic buildings use pavers with visible courses, slightly uneven rows.
        for yy in (-.62,-.1,.42):
            for i in range(5):
                xx=-.77*x+i*.385*x
                m.box((xx-x*.17,xx+x*.17,yy*y-y*.23,yy*y+y*.23,0,.7+(i%2)*.15),"stone","plinth")
def posts(m,x,y,z=25,offset=0,material="woodedge"):
    for a in (-x,x):
        for b in (-y,y):
            m.box((a-1.6,a+1.6,b-1.5+offset,b+1.5+offset,2,z),material)
def roof(m,region,x=25,y=18,z=29,theme="normal"):
    # Regional silhouettes, game interpretations rather than literal replicas.
    if theme=="ceremonial":
        top,trim,ridge=("redtile","redridge","redridge")
    elif theme=="store":
        top,trim,ridge=("slate","tile","ridge")
    else:
        top,trim,ridge={"A":("tile","slate","ridge"),"B":("redtile","brickedge","redridge"),"C":("reed","straw","woodedge")}[region]
    lift={"A":3,"B":1.5,"C":0.5}[region]
    curved_roof(m,x,((0,z+13),(y*.33,z+10),(y*.72,z+4),(y,z)),top,trim,ridge,lift,5)
def canopy(m,region,x=25,y=18,z=34,purpose="seller"):
    colors=({"seller":("redcloth","ivory"),"buyer":("teal","paper"),"outfitter":("indigo","strawlight"),
             "relief":("jade","ivory")}[purpose] if region=="A" else
            {"seller":("ochre","ivory"),"buyer":("navy","paper"),"outfitter":("plum","strawlight"),
             "relief":("green","ivory")}[purpose] if region=="B" else
            {"seller":("saffron","paper"),"buyer":("green","ivory"),"outfitter":("sea","strawlight"),
             "relief":("teal","ivory")}[purpose])
    # Front edge stops behind the interactive objects and human face.
    y=min(y,11)
    shift=6
    posts(m,x-3,y-3,z,offset=shift)
    for j in range(6):
        a=-x+(2*x*j/6);b=-x+(2*x*(j+1)/6);t=colors[j%2]
        m.poly(((a,-y+shift,z),(b,-y+shift,z),(b,y+shift,z+5),(a,y+shift,z+5)),t,(0,0,1))
        m.poly(((a,-y+shift,z),(b,-y+shift,z),(b,-y+shift,z-5),(a,-y+shift,z-5)),t,(0,-1,0))
    m.beam((-x,-y+shift,z),(x,-y+shift,z),1.5,"rope")
def crate(m,x,y,z=2,size=8):
    m.box((x-size/2,x+size/2,y-size/2,y+size/2,z,z+size),"wood","woodedge")
    for a in (-size*.35,size*.35):
        m.box((x+a-.46,x+a+.46,y-size/2-.27,y+size/2+.27,z,z+size+.32),"rope")
    for band in (1,2):
        q=z+size*band/3
        m.beam((x-size/2,y-size/2-.08,q),(x+size/2,y-size/2-.08,q),.19,"tie")
        m.beam((x-size/2-.08,y-size/2,q),(x-size/2-.08,y+size/2,q),.19,"tie")
    m.beam((x-size/2,y-size/2-.22,z+.4),(x+size/2,y-size/2-.22,z+size-.4),.63,"woodedge")
def sack(m,x,y,z=2):
    rounded_loft(m,x,y,[(z,2.5,2.3),(z+1,3.8,3.2),(z+3.5,4.6,3.8),(z+6,4.3,3.7),(z+8,3.2,2.6),(z+9,1.7,1.5)],"jute",12,folds=.07)
    rounded_loft(m,x,y,[(z+9,1.85,1.6),(z+9.6,1.85,1.6)],"rope",10)
    oval(m,x+.85,y,z+9.3,.74,.45,.6,"rope",8)
def jar(m,x,y,z=2):
    rounded_loft(m,x,y,[(z,2.2,2.2),(z+1,3.15,3.15),(z+3.5,4.35,4.35),(z+6.5,4.65,4.65),(z+8.5,4.1,4.1),(z+10,2.5,2.5),(z+11,2.2,2.2)],"teal",14)
    rounded_loft(m,x,y,[(z+10.8,2.55,2.55),(z+11.4,2.65,2.65),(z+12,2.21,2.21)],"ivory",14)
    rounded_loft(m,x,y,[(z+5.8,4.67,4.67),(z+6.34,4.69,4.69)],"ivory",14,False)
def counter(m,x=0,y=0,w=22):
    m.box((x-w/2,x+w/2,y-4,y+4,2,10),"wood","woodedge")
    m.box((x-w/2-1,x+w/2+1,y-5,y+5,10,12),"woodedge")
def book(m,x,y,z=12,w=7):
    m.box((x-w/2,x+w/2,y-3,y+3,z,z+1.2),"redcloth")
    m.box((x-w/2+.6,x+w/2-.6,y-2.8,y+2.8,z+1.1,z+1.8),"paper")
    m.beam((x,y-3,z+1.8),(x,y+3,z+1.8),.4,"wood")
def scroll(m,x,y,z=12):
    m.box((x-4,x+4,y-2,y+2,z,z+.6),"paper")
    for a in (-4,4):m.beam((x+a,y-3,z+.7),(x+a,y+3,z+.7),.85,"woodedge")
def pennant(m,x,y,height=37,tint="redcloth"):
    m.beam((x,y,2),(x,y,height),1.4,"woodedge")
    for j in range(3):
        a,b=3*j,3*(j+1)
        # Soft folded pennant, hand-colored corner tabs as visual accent.
        xx=x+a;xx2=x+b;yy=y+math.sin(a*.57)*.9;yy2=y+math.sin(b*.57)*.9
        q=height-9+a*.66;q2=height-9+b*.66
        pts=((xx,yy,height-a*.22),(xx2,yy2,height-b*.22),(xx2,yy2,q2),(xx,yy,q))
        m.poly(pts,tint,(0,-1,0));m.poly(pts,tint,(0,1,0))
def person(m,x,y,role,region,style,prop=None):
    """Custom sculpted low-poly humans with smooth face/limb normals.
    
    Game-camera readable garment silhouettes and occupation-specific props,
    not generic cubic mannequins. Each is a static part of one role object.
    """
    coats={"trade":"ochre","buyer":"navy","porter":"green","craft":"browncloth",
           "official":"indigo","faith":"saffron","relief":"plum","scholar":"teal","guard":"redcloth"}
    service=m.name.split("_")[1]
    # Individualized occupations remain visually consistent as categories,
    # while two services do not share the same character design.
    coat={"customs":"teal","council":"indigo","yard":"browncloth","commission":"ochre",
          "refit":"sea","seller":"redcloth","outfitter":"jade","warehouse":"green",
          "collection":"browncloth","buyer":"navy","academy":"ash","muster":"redcloth",
          "faith":"saffron","relief":"plum","charts":"teal"}.get(service,coats[role])
    belt={"A":"ink","B":"bronze","C":"rope"}[region]
    z=2.0
    # Deliberately varied stance: porters broad, officials narrow, craftsmen
    # asymmetric, guards strongly planted. Curved leather boots and trousers.
    gap={"trade":2.65,"buyer":2.4,"porter":3.3,"craft":3.0,"official":2.0,
         "faith":2.2,"relief":2.1,"scholar":1.9,"guard":3.45}[role]
    for side in (-1,1):
        a=side*gap;by=-.35 if side>0 and role in ("craft","trade","guard") else .6
        oval(m,x+a,y+by-.75,z+1.65,1.6,2.35,1.45,"hair",10)
        rounded_loft(m,x+a,y+by,[(z+2.2,1.2,1.15),(z+5,1.35,1.27),(z+9,1.72,1.5),(z+13,1.6,1.55)],"navy",10,folds=.055)
        # Splashes of different boot tops with a small rolled seam.
        rounded_loft(m,x+a,y+by,[(z+3.6,1.45,1.35),(z+4.25,1.45,1.35)],"rope" if role in ("porter","craft") else "ink",10)
    long=role in ("official","faith","scholar","buyer","relief")
    hem=z+(5 if long else 11)
    hemwidth=5.6 if long else 4.9
    # Sculpted layered robe, narrowed waist and shoulders, curved silhouette
    # with modeled pleats rather than a cuboid torso.
    torso=[(hem,hemwidth,3.45),(hem+2,hemwidth*.98,3.4),(z+14,4.35,3.15),(z+17,4.0,3.1),
           (z+21.8,4.75,3.35),(z+23.7,4.65,3.05),(z+25.3,2.65,2.15)]
    torso=sorted({r[0]:r for r in torso}.values(),key=lambda r:r[0])
    rounded_loft(m,x,y,torso,coat,14,folds=.062)
    rounded_loft(m,x,y,[(hem,hemwidth*1.015,3.5),(hem+.85,hemwidth,3.46)],belt,14,folds=.055)
    rounded_loft(m,x,y,[(z+14.8,4.43,3.29),(z+16.4,4.34,3.31)],belt,14)
    # Curved cross-collar and long folds picked out by a narrow highlights;
    # no geometric human "shirt blocks".
    for a,b,c,d in (
        ((x-2.4,y-2.4,z+25.3),(x-.35,y-3.4,z+21),(x+2.8,y-3.57,z+16),(x+3.1,y-3.3,z+14)),
        ((x+2.4,y-2.4,z+25.3),(x+1.1,y-3.25,z+22),(x-.55,y-3.5,z+20),(x-1.2,y-3.55,z+19))):
        tube(m,a,b,.72,.60,"ivory",6);tube(m,b,c,.60,.45,"ivory",6);tube(m,c,d,.45,.40,"ivory",6)
    if role in ("official","faith","scholar"):
        # Ribbon/cord and tailored side layers, pleats extending to hem.
        for side in (-1,1):
            a=(x+side*2.2,y-3.25,z+14.5)
            b=(x+side*3.4,y-3.2,hem+1.1)
            tube(m,a,b,.30,.55,"rope" if role=="faith" else "ivory",5)
    if role=="guard":
        for side in (-1,1):
            oval(m,x+side*4.15,y,z+22.3,2.1,2.15,2.1,"metal",10)
        rounded_loft(m,x,y,[(z+16.5,4.32,3.38),(z+20.7,4.85,3.47),(z+23,4.18,3.18)],"metal",14,cap=False)
        for h in range(18,23,2):
            rounded_loft(m,x,y,[(z+h,4.72,3.55),(z+h+.35,4.72,3.55)],"bronze",14,cap=False)
    elif role=="craft":
        m.poly(((x-2.8,y-3.65,z+24),(x+2.8,y-3.65,z+24),(x+3.5,y-3.75,z+8),(x-3.5,y-3.75,z+8)),"rope",(0,-1,0))
        tube(m,(x-2.6,y-3.85,z+23),(x-3.3,y-3.95,z+8),.29,.4,"woodedge",5)
    elif role=="porter":
        for side in (-1,1):tube(m,(x+side*2.7,y-3.65,z+25),(x+side*2.7,y-3.8,z+10),.6,.42,"rope",5)
    elif role=="official":
        oval(m,x,y-3.3,z+20.8,2.45,.7,2.5,"bronze",10)
        oval(m,x,y-3.8,z+20.8,1.65,.37,1.5,"ivory",10)
    # Shoulder -> elbow -> cuff, smooth rounded sleeves and articulated palms.
    for side in (-1,1):
        shoulder=(x+side*4.1,y,z+23.2)
        elbow=(x+side*5.1,y-(1.25 if prop else .1),z+(19 if prop else 16.7))
        wrist=(x+side*4.8,y-(4.2 if prop else 1.5),z+(17.9 if prop else 13.6))
        bulk=1.95 if long else 1.60
        oval(m,*shoulder,bulk,bulk*.91,bulk,"ivory" if role=="faith" and side==1 else coat,8)
        tube(m,shoulder,elbow,bulk,bulk*.86,coat,8)
        tube(m,elbow,wrist,bulk*.91,1.26 if not long else 1.6,coat,8)
        tube(m,(wrist[0],wrist[1]+.2,wrist[2]+.35),wrist,1.40,1.40,belt,8)
        oval(m,wrist[0],wrist[1]-.4,wrist[2]-.4,1.02,1.08,1.35,"skinlight",8)
        oval(m,wrist[0]-side*.8,wrist[1]-.9,wrist[2]-.02,.47,.55,.61,"skin",8)
    # Organic face: tapered neck, chin/jaw/cheek/temple/crown surfaces, ear
    # lobes, brows, nose and lips modeled as small rounded features.
    rounded_loft(m,x,y,[(z+24.4,1.55,1.32),(z+26.4,1.6,1.4),(z+27,2.0,1.65)],"skin",12)
    headwidth={"porter":3.28,"trade":3.24,"buyer":2.92,"craft":3.12,"official":2.98,
               "faith":3.10,"relief":2.82,"scholar":2.80,"guard":3.21}[role]
    h=headwidth/3
    rounded_loft(m,x,y,[(z+26.5,1.45*h,1.30),(z+27.6,2.22*h,1.87,-.05,-.09),
                          (z+29.4,2.94*h,2.32,0,-.07),(z+31.5,3.02*h,2.52),
                          (z+33.1,2.78*h,2.4),(z+34.3,1.95*h,1.82),(z+34.9,.7,.7)],"skinlight",16)
    for side in (-1,1):
        oval(m,x+side*headwidth*.91,y+.12,z+29.5,.68,.65,1.10,"skin",10)
        oval(m,x+side*headwidth*.97,y-.12,z+29.55,.38,.32,.62,"skinlight",8)
        # Warm cheek and dark brow bridge without cartoonishly giant eyes.
        oval(m,x+side*1.54*h,y-2.02,z+29.55,.83,.30,.62,"skinlight",9)
        oval(m,x+side*1.28*h,y-2.48,z+31.0,.53,.19,.23,"ivory",8)
        oval(m,x+side*1.27*h,y-2.61,z+31.0,.23,.11,.20,"hair",8)
        tube(m,(x+side*.85*h,y-2.42,z+31.56),(x+side*1.78*h,y-2.31,z+31.67),.105,.13,"hair",6)
    tube(m,(x,y-2.36,z+30.97),(x,y-2.72,z+29.75),.23,.43,"skin",9)
    oval(m,x,y-2.86,z+29.72,.55,.39,.41,"skinlight",9)
    oval(m,x,y-2.24,z+28.36,.63,.19,.13,"browncloth",8)
    if service in ("council","buyer","refit","seller") and region!="C":
        # Individual beard or moustache; the customs clerk is clean-shaven.
        for side in (-1,1):
            tube(m,(x+side*.13,y-2.49,z+28.94),(x+side*.72,y-2.44,z+28.45),.11,.18,"hair",6)
        if service=="council":
            oval(m,x,y-1.93,z+27.82,.72,.52,1.34,"hair",9)
        elif service=="refit":
            oval(m,x,y-1.84,z+27.72,.58,.46,.85,"hair",9)
    # Hair arcs leave the forehead and face exposed. Region and occupation
    # drive hats, bun, shaved crown, braid, and guard's helmet shape.
    if role!="faith" or style!="bare":
        rounded_loft(m,x,y,[(z+28.4,2.87*h,2.42),(z+31.8,3.03*h,2.56),
                              (z+33.3,2.8*h,2.46),(z+34.6,1.98*h,1.89),(z+35.3,.62,.62)],
                        "hair",12,False,arc=(-.18,math.pi+.18))
        rounded_loft(m,x,y,[(z+32.8,2.9*h,2.44),(z+34.3,2.15*h,1.89),(z+35.5,.66,.67)],"hair",14)
    if role=="guard":
        if region=="A":
            rounded_loft(m,x,y,[(z+32.6,3.45,3.18),(z+34.9,3.5,3.1),(z+37.1,2.8,2.68),(z+39.4,1.25,1.09)],"metal",14)
            tube(m,(x,y,z+39.1),(x-.2,y+1,z+44),1.0,.49,"redcloth",9)
        elif region=="B":
            rounded_loft(m,x,y,[(z+32.9,4.65,4.4),(z+34.5,4.75,4.5),(z+36,3.8,3.32),(z+38.8,2.35,2.1)],"metal",14)
            for zz in (29.8,31.1,32.4):
                rounded_loft(m,x,y,[(z+zz,3.01,2.75),(z+zz+.65,3.25,2.9)],"bronze",12,False,arc=(-.12,math.pi+.12))
        else:
            rounded_loft(m,x,y,[(z+32.6,3.5,3.2),(z+34,4.35,3.72),(z+36.8,3,2.7),(z+40,1.15,1.04)],"straw",14)
            tube(m,(x+2,y+.4,z+38.8),(x+3,y+1,z+42),.62,.29,"redcloth",7)
    elif style=="official":
        rounded_loft(m,x,y,[(z+32.6,3.18,2.87),(z+34.5,3.4,3.04),(z+37.5,2.8,2.35)],"hair",14)
        for side in (-1,1):
            tube(m,(x+side*2.65,y,z+35.25),(x+side*5.6,y+.06,z+36.25),.55,.17,"hair",7)
    elif style=="reed":
        rounded_loft(m,x,y,[(z+33.25,5.65,5.2),(z+34.3,5.6,5.06),(z+36.3,3.85,3.55),
                              (z+38.65,1.35,1.21)],"straw",18)
        rounded_loft(m,x,y,[(z+33.15,5.68,5.26),(z+33.70,5.68,5.26)],"rope",18,False)
    elif style=="round":
        rounded_loft(m,x,y,[(z+32.95,3.22,2.94),(z+34.15,4.10,3.8),(z+35.3,3.9,3.58),
                              (z+37.5,2.3,2.07)],belt,14)
    elif style=="cloth":
        rounded_loft(m,x,y,[(z+31.9,3.08,2.86),(z+33.8,3.22,2.89),(z+34.35,3.06,2.8)],"ivory",16,False)
        tube(m,(x+2.7,y+.17,z+33.5),(x+3.2,y+1.6,z+29.85),.59,.20,"ivory",7)
    elif style=="bun":
        oval(m,x,y+.8,z+35.8,1.8,1.65,1.82,"hair",12)
        tube(m,(x-.3,y+.82,z+34.8),(x+.38,y+.75,z+36.3),.25,.18,"redcloth",6)
        if role in ("relief","scholar"):
            for side in (-1,1):
                a=(x+side*2.3,y+.9,z+32.5);b=(x+side*2.6,y+1.6,z+28);c=(x+side*2.1,y+1.9,z+24)
                tube(m,a,b,.48,.45,"hair",8);tube(m,b,c,.45,.27,"hair",8)
    if prop=="ledger":
        book(m,x,y-5.1,z+17,6)
    elif prop=="scroll":
        scroll(m,x,y-5,z+17)
    elif prop=="tool":
        tube(m,(x+5,y-4,z+10),(x+6,y-5,z+24),.65,.54,"woodedge",8)
        oval(m,x+5.5,y-5,z+24,2.35,1.03,.83,"metal",9)
    elif prop=="staff":
        tube(m,(x+6,y-2,z+2),(x+6,y-2,z+35),.59,.46,"woodedge",8)
        oval(m,x+6,y-2,z+36,.94,.94,1.12,"bronze",8)
    elif prop=="bundle":
        sack(m,x,y-4,z+12)
def rolestyle(role,region):
    return {"guard":{"A":"cloth","B":"bun","C":"round"},
            "official":{"A":"official","B":"round","C":"bun"},
            "trade":{"A":"reed","B":"bun","C":"round"},
            "buyer":{"A":"bun","B":"round","C":"cloth"},
            "porter":{"A":"reed","B":"cloth","C":"round"},
            "craft":{"A":"cloth","B":"reed","C":"round"},
            "faith":{"A":"bare","B":"bun","C":"cloth"},
            "relief":{"A":"bun","B":"round","C":"cloth"},
            "scholar":{"A":"official","B":"bun","C":"reed"}}[role][region]
def human(m,x,y,role,region,prop=None):
    # The clerk stands in front of the eave, never through the roof.
    a=min(x,17);b=min(y,-23);i=len(m.points)
    service=m.name.split("_")[1]
    style=rolestyle(role,region)
    # Distinct period clothing headdresses between nearby functional roles,
    # with region-specific variants retained for consistent world identity.
    choices={
        "customs":{"A":"round","B":"cloth","C":"bun"},
        "council":{"A":"official","B":"round","C":"official"},
        "yard":{"A":"reed","B":"round","C":"cloth"},
        "commission":{"A":"cloth","B":"bun","C":"reed"},
        "refit":{"A":"bun","B":"cloth","C":"round"},
        "seller":{"A":"reed","B":"round","C":"cloth"},
        "outfitter":{"A":"cloth","B":"bun","C":"round"},
        "warehouse":{"A":"reed","B":"cloth","C":"bun"},
        "collection":{"A":"cloth","B":"reed","C":"round"},
        "academy":{"A":"bun","B":"official","C":"cloth"},
        "charts":{"A":"official","B":"bun","C":"reed"}
    }
    style=choices.get(service,{}).get(region,style)
    person(m,a,b,role,region,style,prop)
    # Purpose-built occupational body silhouettes; not a cloned villager.
    width,height={"trade":(1.18,.96),"buyer":(.92,1.07),"porter":(1.22,.94),
                  "craft":(1.14,1.03),"official":(.97,1.13),"faith":(1.04,1.01),
                  "relief":(.93,1.02),"scholar":(.89,1.10),"guard":(1.13,1.05)}[role]
    shape={"customs":(1.02,1.03),"council":(.96,1.08),"yard":(1.04,.98),"commission":(1.08,1.06),
           "refit":(.93,1.02),"seller":(1.08,.93),"outfitter":(.94,1.07),"warehouse":(1.07,1.03),
           "collection":(.97,.96),"academy":(.95,1.06),"charts":(1.03,.96)}.get(service,(1.,1.))
    width*=shape[0];height*=shape[1]
    for j in range(i,len(m.points)):
        px,py,pz=m.points[j];m.points[j]=(a+(px-a)*width,b+(py-b)*width,2+(pz-2)*height)
        nx,ny,nz=m.normals[j];m.normals[j]=shp.norm((nx/width,ny/width,nz/height))
def hull(m,x=0,y=0,z=4,length=35):
    # Small keel-like hull mockup on actual construction/repair stand.
    a=[(x-length/2,y,z),(x-length*.3,y-7,z),(x+length*.33,y-6,z),(x+length/2,y,z)]
    b=[(x-length/2,y,z+7),(x-length*.3,y-9,z+7),(x+length*.33,y-8,z+7),(x+length/2,y,z+7)]
    c=[(p[0],2*y-p[1],p[2]) for p in a];d=[(p[0],2*y-p[1],p[2]) for p in b]
    for low,high in ((a,b),(c,d)):
        for i in range(3):
            m.poly((low[i],low[i+1],high[i+1],high[i]),"woodedge")
    for i in (1,2):
        m.beam((b[i][0],b[i][1],b[i][2]),(d[i][0],d[i][1],d[i][2]),1.8,"wood")
    m.beam(b[0],b[-1],1.5,"rope")
def yard(m,region,mode):
    base(m,27,20)
    hull(m,-2,4,5,34 if mode=="commission" else 29)
    for x in (-14,12):
        m.beam((x,-2,2),(x,11,9),1.8,"wood")
        m.beam((x,11,2),(x,-2,9),1.8,"wood")
    if mode=="commission":
        m.beam((-22,13,2),(-22,13,34),3,"woodedge")
        m.beam((-22,13,34),(4,13,27),2.4,"woodedge")
        m.beam((4,13,27),(4,13,16),1,"rope")
        m.beam((1,13,16),(7,13,16),1.3,"metal")
    elif mode=="refit":
        counter(m,13,7,14)
        m.beam((10,4,13),(20,10,13),2,"wood")
        m.box((14,19,3,5,12,15),"metal")
        for i in range(3):m.beam((-21+i*4,-10,4),(-21+i*4,14,4),2.1,"woodedge")
    else:
        # Local yard has separate twin shear legs and visible timber bunks.
        m.beam((-20,11,2),(-12,11,39),2.7,"woodedge")
        m.beam((4,11,2),(-12,11,39),2.7,"woodedge")
        m.beam((-12,11,39),(-12,11,20),1.3,"rope")
        m.box((-24,-6,-13,-9,2,5),"woodedge")
        m.box((-24,-6,-17,-13,2,5),"wood")
    human(m,17,-11,"craft",region,"tool" if mode=="refit" else None)
def warehouse(m,region,outbound):
    base(m,25,20)
    # Enclosed raised loading store rather than a second giant villager.
    m.box((-22,22,-9,19,2,7),"plinth")
    m.box((-20,20,-6,18,7,28),"wall","woodedge")
    m.box((-8,8,-7,-5,8,24),"ink")
    if not outbound:
        m.box((-7,-1,-8,-7,8,23),"door");m.box((1,7,-8,-7,8,23),"door")
        m.box((-9,9,-11,-8,5,7),"plinth")
        for x in (-14,14):crate(m,x,-15,2,8)
    else:
        # Retrieval depot: loading cart with exposed wheels and outbound tray.
        m.box((-19,-2,-19,-8,5,7),"woodedge")
        for x in (-17,-4):
            for y in (-20,-7):
                m.octagon(x,y,[(2,2.9,2.9),(5,2.9,2.9)],"hair","woodedge")
        crate(m,-11,-13,7,7)
        m.beam((-2,-18,6),(5,-18,5),1.5,"wood")
    roof(m,region,24,17,28,"store")
    human(m,17,-13,"porter",region,"bundle" if outbound else None)

def badge(m,x,y,z,role):
    """Physical carved/painted sign, not a floating UI label or invented text."""
    # Thick wood-backed hexagonal/rectangular sign with two sides and
    # gold-ochre edge; each purpose gets a different pictorial mark.
    w,h=8,6
    outline=[(-w,-h+2),(-w+2,-h),(w-2,-h),(w,-h+2),
             (w,h-2),(w-2,h),(-w+2,h),(-w,h-2)]
    front=[(x+a,y-.7,z+b) for a,b in outline];back=[(x+a,y+.7,z+b) for a,b in outline]
    m.poly(front,"woodedge",(0,-1,0));m.poly(back,"woodedge",(0,1,0))
    for i in range(len(outline)):
        j=(i+1)%len(outline)
        m.poly((front[i],front[j],back[j],back[i]),"bronze")
    panel=[(x+a*.86,y-.82,z+b*.85) for a,b in outline]
    m.poly(panel,"navy" if role not in ("seller","faith","relief") else "redcloth",(0,-1,0))
    def line(p,q,w=.66,color="ivory"):
        tube(m,(x+p[0],y-.94,z+p[1]),(x+q[0],y-.94,z+q[1]),w,w,color,5)
    def face(coords,color="ivory"):
        m.poly([(x+a,y-1.02,z+b) for a,b in coords],color,(0,-1,0))
    if role=="buyer":
        line((0,-3.6),(0,3.3),.55,"bronze");line((-5,2.1),(5,2.1),.47,"bronze")
        for q in (-4.5,4.5):
            line((q,2.1),(q,-1.2),.24);face([(q-1.75,-1.0),(q+1.75,-1.0),(q+1.2,-2.6),(q-1.2,-2.6)],"ivory")
    elif role in ("warehouse","collection"):
        face([(-4.7,-3.2),(4.7,-3.2),(4.7,2.5),(0,4.0),(-4.7,2.5)],"rope")
        face([(-2,-3),(2,-3),(2,1.5),(-2,1.5)],"ink")
        if role=="collection":
            line((-3,-3.8),(5,-3.8),.50,"ivory")
            face([(5,-3.8),(2.7,-1.8),(2.7,-5.0)],"ivory")
        else:
            line((5,-3.8),(0,-3.8),.50,"ivory")
            face([(0,-3.8),(2.2,-1.8),(2.2,-5.0)],"ivory")
    elif role in ("seller","outfitter","relief"):
        if role=="seller":
            face([(-4,-3.5),(4,-3.5),(5,-1),(3,2),(2,3.5),(-2,3.5),(-3,2),(-5,-1)],"strawlight")
            line((-2,2.3),(2,2.3),.5,"rope")
        elif role=="outfitter":
            face([(-2,4),(2,4),(4,3),(6,0),(4,-1),(3,1),(3,-4),(-3,-4),(-3,1),(-4,-1),(-6,0),(-4,3)],"ivory")
            line((0,3),(0,-3),.30,"bronze")
        else:
            face([(-5,1.6),(5,1.6),(4,-1),(2.5,-3.2),(-2.5,-3.2),(-4,-1)],"bronze")
            for q in (-2.5,0,2.5):line((q,.8),(q+.5,2.8),.32,"ivory")
    elif role=="council":
        face([(-3.5,-3.7),(3.5,-3.7),(3.5,1.1),(-3.5,1.1)],"redridge")
        line((-2.4,2),(2.4,2),.65,"bronze");line((0,2),(0,4),.70,"bronze")
        line((-2,-2),(2,-2),.36);line((-2,-.9),(-2,-2),.36);line((2,-.9),(2,-2),.36)
    elif role=="academy":
        face([(-5,-3),(-.5,-3),(0,-3.6),(0,2.7),(-.5,3.4),(-5,3.6)],"paper")
        face([(5,-3),(.5,-3),(0,-3.6),(0,2.7),(.5,3.4),(5,3.6)],"ivory")
        for h in (-.5,1.2):
            line((-4,h),(-1,h-.4),.22,"wood");line((1,h-.4),(4,h),.22,"wood")
    elif role=="muster":
        face([(-4.8,3.5),(4.8,3.5),(4.2,-1.5),(0,-4.3),(-4.2,-1.5)],"bronze")
        line((0,-2.4),(0,2.2),.6,"ivory");line((-2.5,1),(2.5,1),.45,"ivory")
    elif role in ("yard","commission","refit","customs"):
        face([(-6,-.2),(6,-.2),(3,-3.3),(-3,-3.3)],"bronze")
        if role=="customs":
            line((-.7,-.4),(-.7,4.4),.46,"ivory")
            face([(-.3,4.2),(4,.6),(-.3,.6)],"paper")
        elif role=="commission":
            line((-4,-.3),(-4,3.4),.52,"ivory")
            line((-4,3.4),(3,3.4),.45,"ivory")
            line((3,3.4),(3,1.2),.35,"ivory")
        elif role=="refit":
            line((-3,-.3),(3,4.2),.6,"ivory")
            line((1.2,4.1),(4.8,4.1),.9,"metal")
        else:
            line((-3,-.2),(0,3.8),.55,"ivory");line((0,3.8),(3,-.2),.55,"ivory")
    elif role=="faith":
        face([(-5,-2.5),(5,-2.5),(3,-4),(-3,-4)],"bronze")
        for q in (-2,0,2):line((q,-1.7),(q+.4,3.9),.28,"ivory")
    elif role=="charts":
        for q in ((0,4.3),(4.9,0),(0,-4.3),(-4.9,0)):
            line((0,0),q,.38,"ivory")
        face([(0,4.5),(-1.6,.7),(1.6,.7)],"redridge")
    else:raise ValueError("unknown physical sign")
def sign_role(m,role):
    # Real signposts beside the contact, with map-safe bounded geometry.
    # Do not put text on the roof or obscure the character's selection.
    x,y=-20,-17;z={"customs":37,"yard":27,"commission":27,"refit":27,
      "warehouse":38,"collection":38,"seller":34,"buyer":34,"outfitter":34,
      "council":36,"academy":38,"muster":39,"faith":36,"relief":35,"charts":35}[role]
    tube(m,(x,y,1.4),(x,y,z-4),.82,.65,"woodedge",7)
    badge(m,x,y,z,role)

def make(kind,region):
    label=KINDS[kind];m=Model("Harbor_"+label+"_"+region)
    if label in ("yard","commission","refit"):yard(m,region,label)
    elif label in ("warehouse","collection"):warehouse(m,region,label=="collection")
    elif label in ("seller","buyer","outfitter"):
        base(m,25,23);canopy(m,region,24,16,32,purpose=label)
        counter(m,0,-12,28)
        if label=="seller":
            for x in (-10,0,10):sack(m,x,-12,12)
            jar(m,-17,-20);crate(m,-4,-23,2,7)
            human(m,16,-10,"trade",region,None)
        elif label=="buyer":
            # Broad balance/scale silhouette and account book.
            m.beam((-8,-13,12),(-8,-13,30),1.7,"bronze")
            m.beam((-19,-13,30),(3,-13,30),1.5,"bronze")
            for x in (-18,2):
                m.beam((x,-13,30),(x,-13,17),.9,"rope")
                m.octagon(x,-13,[(16.4,4.0,4),(18.2,4.5,4.5)],"bronze")
            book(m,10,-12);human(m,15,-10,"buyer",region,"ledger")
        else:
            # Open garment rack and tied satchels; readable even from top-down.
            m.beam((-18,-15,12),(-18,-15,30),1.4,"wood")
            m.beam((10,-15,12),(10,-15,30),1.4,"wood")
            m.beam((-18,-15,30),(10,-15,30),1.4,"wood")
            for x,tint in ((-13,"redcloth"),(-4,"navy"),(5,"jade")):
                m.poly(((x-3,-15.3,27),(x+3,-15.3,27),(x+4,-15.3,16),(x-4,-15.3,16)),tint,(0,-1,0))
                m.poly(((x-3,-15,27),(x+3,-15,27),(x+4,-15,16),(x-4,-15,16)),tint,(0,1,0))
            for x in (-8,3):sack(m,x,-12,12)
            human(m,17,-10,"trade",region,"bundle")
    elif label=="customs":
        base(m,25,23)
        # Tall two-mast dock registry sign, entirely open work area.
        for x in (-19,19):m.beam((x,9,2),(x,9,43),2.6,"woodedge")
        m.beam((-19,9,41),(19,9,41),3,"woodedge")
        m.box((-11,11,8,10,35,40),"sea","ivory")
        m.beam((-7,7.8,37),(-1,7.8,38),1,"ivory")
        m.beam((1,7.8,37),(7,7.8,38),1,"ivory")
        counter(m,-7,-8,20);book(m,-7,-8)
        pennant(m,18,9,52,"sea");pennant(m,-23,9,40,"ivory")
        crate(m,-18,-20,2,7);human(m,13,-10,"official",region,"ledger")
    elif label=="council":
        base(m,25,20)
        m.box((-19,19,-6,16,3,30),"wall","wood")
        m.box((-9,9,-7,-5,4,25),"ink")
        for x in (-18,18):
            m.box((x-2,x+2,-10,-7,3,32),"redtile")
        roof(m,region,25,19,30,"ceremonial")
        # Court ridge pavilion with a different two-tier formal silhouette.
        m.box((-9,9,-4,6,36,43),"wall","woodedge")
        curved_roof(m,13,((0,52),(5,47),(9,42)),"redtile","redridge","bronze",2,3)
        # Twin entrance plaques, large formal eaves and an official.
        m.box((-19,-12,-11,-10,17,29),"ink","bronze")
        m.box((12,19,-11,-10,17,29),"ink","bronze")
        m.box((-5,5,-12,-10,26,30),"bronze")
        human(m,15,-14,"official",region,"scroll")
    elif label=="academy":
        base(m,25,23)
        # Low rear archive shed leaves a visible open-air study desk.
        m.box((-19,19,10,19,2,26),"wall")
        m.box((-19,19,10,20,25,27),"wood")
        curved_roof(m,22,((0,40),(4,35),(9,29)),"tile","slate","ridge",1,5)
        m.box((-16,16,13,16,2,28),"wall")
        for x in (-12,12):
            m.box((x-6,x+6,8,13,2,20),"woodedge")
            for j in range(3):book(m,x,9,6+5*j,10)
        counter(m,-7,-13,20);book(m,-7,-13,12,11);scroll(m,1,-13)
        # Upright open-book study sign, not written fake Chinese.
        m.beam((-18,8,2),(-18,8,47),1.8,"woodedge")
        m.box((-26,-10,7,9,36,45),"ink")
        m.poly(((-24,6.8,38),(-18,6.8,37),(-18,6.8,43),(-24,6.8,44)),"paper",(0,-1,0))
        m.poly(((-18,6.8,37),(-12,6.8,38),(-12,6.8,44),(-18,6.8,43)),"ivory",(0,-1,0))
        human(m,14,-11,"scholar",region,"scroll")
    elif label=="muster":
        base(m,26,23)
        # Two-level guard watchtower at rear, exposed training rack front.
        for x in (-13,13):
            for y in (3,15):m.box((x-2,x+2,y-2,y+2,2,32),"woodedge")
        m.box((-17,17,0,18,28,31),"wood")
        m.box((-17,-13,0,18,31,37),"wall")
        m.box((13,17,0,18,31,37),"wall")
        m.box((-17,17,15,18,31,37),"wall")
        curved_roof(m,19,((0,53),(7,45),(12,39)),"slate","tile","ridge",1,3)
        pennant(m,18,-5,48,"redcloth")
        for x in (-17,-11,-5):
            m.beam((x,9,3),(x,9,34),1.2,"woodedge")
            m.poly(((x-1.7,8.9,30),(x+1.7,8.9,30),(x,8.9,35)),"metal",(0,-1,0))
        m.octagon(-11,-7,[(2,5,4),(8,5,4)],"wood","bronze")
        human(m,15,-11,"guard",region,"staff")
    elif label=="faith":
        base(m,24,20)
        m.box((-12,12,-6,14,3,20),"brick","plinth")
        posts(m,19,15,30);# Open raised offering altar and tall bell pavilion rather than generic store.
        curved_roof(m,23,((0,48),(9,41),(18,33)),"redtile","redridge","bronze",4,5)
        m.box((-16,16,-8,12,21,23),"woodedge")
        m.octagon(0,-11,[(34,7,7),(37,5,5),(41,4,4),(43,2,2)],"bronze","ivory")
        m.octagon(0,-4,[(24,5,5),(26,6,6),(29,4,4)],"bronze")
        for x in (-2,0,2):m.beam((x,-4,29),(x,-4,35),.5,"strawlight")
        for x in (-17,17):
            m.octagon(x,-10,[(13,2,2),(15,3.8,3.8),(22,3.8,3.8),(24,2,2)],"light","bronze")
        human(m,12,-14,"faith",region,None)
    elif label=="relief":
        base(m,26,23);canopy(m,region,24,16,35,purpose="relief")
        m.box((-23,23,15,18,2,30),"wall")
        counter(m,-7,-9,18);book(m,-7,-9)
        for x,y in ((-17,-12),(-8,-12),(-14,0)):sack(m,x,y,2)
        jar(m,1,-11)
        # Large open hall, rice sacks and relief registrar.
        # Relief symbol is a wide rice bowl with contents above service desk.
        m.beam((-17,10,2),(-17,10,42),1.7,"woodedge")
        m.octagon(-17,10,[(41,2.8,2.8),(44,6.5,5),(47,7,5.4)],"bronze","ivory")
        m.octagon(-17,10,[(47,6,4.9),(49,3.4,3.2)],"strawlight")
        human(m,15,-11,"relief",region,"ledger")
    elif label=="charts":
        base(m,25,23)
        # Freestanding chart board and oversized navigational compass.
        m.beam((-20,8,2),(-20,8,38),2,"woodedge")
        m.beam((1,8,2),(1,8,38),2,"woodedge")
        m.box((-22,3,7,10,23,41),"woodedge")
        m.box((-20,1,6.5,7,25,39),"paper")
        m.beam((-18,6.3,28),(-3,6.3,34),1.4,"sea")
        m.beam((-14,6.3,26),(-13,6.3,36),1.3,"sea")
        counter(m,-6,-11,21)
        m.box((-17,4,-17,-6,12,12.7),"paper")
        m.beam((-14,-13,13),(1,-9,13),.85,"sea")
        m.beam((-9,-7,13),(-8,-16,13),.85,"sea")
        m.octagon(13,10,[(27,8.0,8.0),(29,8.0,8.0)],"bronze","ivory")
        m.beam((13,2,29.4),(13,18,29.4),1.3,"redcloth")
        m.beam((5,10,29.4),(21,10,29.4),1.3,"navy")
        m.beam((13,10,2),(13,10,27),2,"woodedge")
        human(m,15,-11,"scholar",region,"scroll")
    else:raise AssertionError(label)
    sign_role(m,label)
    # Explicit footprint bounds are used by the map-wide placement solver.
    radius=max(math.hypot(x,y) for x,y,z in m.points)
    height=max(z for x,y,z in m.points)
    scale=min(1,38/radius,55/height)
    m.points=[(x*scale,y*scale,z*scale) for x,y,z in m.points]
    return m
def model_bytes(mesh):
    # Unlike legacy scenery-only site geosets, classic_model produces a
    # selectable geoset (selection flags 0) and exact vertex/sequence extents.
    return mdx({"name":mesh.name,"texture":ATLAS,"animation_padding":0,
                "bones":[{"name":"Root","pivot":[0,0,0]}],
                "sequences":[{"name":"Stand","start":0,"end":1000}],
                "geosets":[{"vertices":mesh.points,"normals":mesh.normals,"uv":mesh.uvs,
                             "triangles":mesh.faces,"bones":[0]*len(mesh.points)}]})
def assets_and_receipt():
    assets={ATLAS:palette_texture()};rows=[]
    for kind in KINDS:
        for region in REGIONS:
            mesh=make(kind,region);raw=skin(kind,region);path=model_path(kind,region)
            data=model_bytes(mesh);assets[path]=data
            rows.append({"kind":kind,"role":KINDS[kind],"region":region,"raw":raw,"path":path,
                         "sha256":sha256(data).hexdigest(),"vertices":len(mesh.points),
                         "triangles":len(mesh.faces),"horizontalRadius":round(max(math.hypot(x,y) for x,y,z in mesh.points),3),
                         "height":round(max(z for x,y,z in mesh.points),3)})
    if len(set(assets.values()))!=len(assets):raise ValueError("duplicate authored role art")
    for path,data in assets.items():
        if path.endswith(".mdx") and texture_paths(data)!=(ATLAS,):raise ValueError("unresolved role texture")
    return assets,rows
def append_service_skins(units,rows,*,reserved=()):
    old=list(_unit_rows(units));seen={r for u in old for r in u[:2]}|set(reserved)
    offset=_custom_count_offset(units);count=struct.unpack_from("<I",units,offset)[0];new=bytearray()
    for row in rows:
        raw=row["raw"].encode("ascii");path=row["path"]
        if raw in seen or not re.fullmatch(rb"ZV[A-O][ABC]",raw) or raw.decode()!=skin(row["kind"],row["region"]) or path!=model_path(row["kind"],row["region"]):
            raise ValueError("duplicate or invalid service skin")
        seen.add(raw)
        # Explicit model and visual fields; gameplay type remains nvil.
        new+=b"nvil"+raw+struct.pack("<I",3)
        new+=b"umdl"+struct.pack("<I",3)+path.encode("ascii")+b"\0"+raw
        new+=b"usca"+struct.pack("<If",1,1.0)+raw
        new+=b"ussc"+struct.pack("<If",1,.80)+raw
    if count+len(rows)>4096:raise ValueError("service object capacity")
    result=units[:offset]+struct.pack("<I",count+len(rows))+units[offset+4:]+new
    decoded=list(_unit_rows(result,frozenset({b"umdl"})))
    if [(x[0],x[1]) for x in decoded[:len(old)]]!=[(x[0],x[1]) for x in old] or result[offset+4:len(units)]!=units[offset+4:]:
        raise ValueError("inherited unit bytes modified")
    if [(r,p,props.get(b"umdl")) for r,p,props in decoded[len(old):]]!=[(r["raw"].encode(),b"nvil",r["path"].encode()) for r in rows]:
        raise ValueError("service model object readback mismatch")
    return result
def bind_service_art(script,rows):
    # This transformation is independent of placement and command-card work;
    # use after fixture_script() and before JASS order/arity verification.
    helper=["function WC3Poc_ServiceSkin takes integer port, integer kind returns integer",
            "    local integer skin = 0"]
    for kind in KINDS:
        helper += [f"    if kind == {kind} then",
                   "        if port == 6 or port == 11 then",f"            set skin = '{skin(kind,'B')}'",
                   "        elseif port == 7 or port == 8 or port == 9 or port == 10 then",f"            set skin = '{skin(kind,'C')}'",
                   "        else",f"            set skin = '{skin(kind,'A')}'","        endif","    endif"]
    helper += ["    return skin","endfunction",""]
    blob=("\n".join(helper)+"\n").encode("ascii")
    if set(r["raw"] for r in rows)!={skin(k,r) for k in KINDS for r in REGIONS}:raise ValueError("service skin inventory mismatch")
    if any(r["raw"].encode() in script for r in rows):raise ValueError("authored service skin shadows preexisting script identifier")
    if b"function WC3Poc_ServiceSkin takes" in script:raise ValueError("role art already bound")
    # Insert helper before both spawners: direct calls must follow definition.
    starts=[script.index(b"function "+name+b" takes") for name in (b"WC3Poc_WorldPlace",b"WC3Poc_NativeMarketPlace")]
    at=min(starts);script=script[:at]+blob+script[at:]
    def edit(name,fn):
        nonlocal script
        pattern=rb"(?ms)^function "+name+rb" takes[^\n]*\n.*?^endfunction\n"
        found=list(re.finditer(pattern,script))
        if len(found)!=1:raise ValueError("service art function witness: "+name.decode())
        a,b=found[0].span();script=script[:a]+fn(script[a:b])+script[b:]
    def once(data,before,after):
        if data.count(before)!=1:raise ValueError("service art patch marker drift")
        return data.replace(before,after,1)
    def world(data):
        old=b"    local boolean fallback = false\n    if role == WC3PocWorldQuest then"
        new=b"    local boolean fallback = false\n    if role != WC3PocWorldQuest then\n        set art = WC3Poc_ServiceSkin(port, role)\n    endif\n    if role == WC3PocWorldQuest then"
        data=once(data,old,new)
        old=b"        call SetUnitPathing(contact, false)"
        scale=b"""        if fallback then
            call SetUnitScale(contact, 0.60, 0.60, 0.60)
            call BlzSetUnitRealField(contact, UNIT_RF_SELECTION_SCALE, 0.65)
        elseif role == WC3PocWorldQuest then
            call BlzSetUnitRealField(contact, UNIT_RF_SCALING_VALUE, 0.85)
            call SetUnitScale(contact, 0.85, 0.85, 0.85)
            call BlzSetUnitRealField(contact, UNIT_RF_SELECTION_SCALE, 0.75)
        else
            call BlzSetUnitRealField(contact, UNIT_RF_SCALING_VALUE, 1.00)
            call SetUnitScale(contact, 1.00, 1.00, 1.00)
            call BlzSetUnitRealField(contact, UNIT_RF_SELECTION_SCALE, 0.80)
        endif
"""
        return once(data,old,scale+old)
    def market(data):
        data=once(data,b'    local string label = ""',b'    local string label = ""\n    local integer visualKind = 0\n    local integer art = 0\n    local boolean fallback = false')
        selector=b""
        for mode,kind in MODE_KIND.items():selector+=f"    if mode == {mode} then\n        set visualKind = {kind}\n    endif\n".encode("ascii")
        # The existing mode8 has been merged into mode5 by the geometry lane.
        # Keep diagnostic compatibility while avoiding a generic model.
        selector+=b"    if mode == 8 then\n        set visualKind = 14\n    endif\n"
        old=b"    set contact = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'nvil', x, y, 270.0)"
        new=selector+b"""    set art = WC3Poc_ServiceSkin(port, visualKind)
    if art > 0 then
        set contact = BlzCreateUnitWithSkin(Player(PLAYER_NEUTRAL_PASSIVE), 'nvil', x, y, 270.0, art)
        if contact != null and (GetUnitTypeId(contact) != 'nvil' or BlzGetUnitSkin(contact) != art) then
            call RemoveUnit(contact)
            set contact = null
        endif
    endif
    if contact == null then
        set contact = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'nvil', x, y, 270.0)
        set fallback = true
    endif"""
        data=once(data,old,new)
        # Vertex colors were the only distinction in old generic services.
        # Preserve them solely on explicit visual failure so the actual
        # authored palettes/figures are never tinted by mode.
        start=data.index(b"        if mode == 1 then\n            call SetUnitVertexColor")
        end=data.index(b"        endif",start)+len(b"        endif")
        oldcolors=data[start:end]
        replacement=b"""        if fallback then
            set WC3PocWorldFallbackSites = WC3PocWorldFallbackSites + 1
            call SetUnitScale(contact, 0.60, 0.60, 0.60)
            call BlzSetUnitRealField(contact, UNIT_RF_SELECTION_SCALE, 0.65)
"""+b"\n".join(b"    "+line for line in oldcolors.splitlines())+b"""
        else
            call BlzSetUnitRealField(contact, UNIT_RF_SCALING_VALUE, 1.00)
            call SetUnitScale(contact, 1.00, 1.00, 1.00)
            call BlzSetUnitRealField(contact, UNIT_RF_SELECTION_SCALE, 0.80)
        endif"""
        return data[:start]+replacement+data[end:]
    edit(b"WC3Poc_WorldPlace",world)
    edit(b"WC3Poc_NativeMarketPlace",market)
    return script


def preview_sheet(region="A",cell=(260,196)):
    """Z-buffer render of actual generated mesh+decoded BLP texture.

    This is a private orthographic/game-camera proof; never native Warcraft
    engine evidence. Approximate viewport footprints are 130–170 pixels.
    """
    import numpy as np
    texture=np.asarray(Image.open(io.BytesIO(palette_texture())).convert("RGB"),dtype=float)
    width,height=cell
    if region not in REGIONS:raise ValueError("invalid regional preview")
    img=Image.new("RGB",(width*3,height*5),(30,36,39));draw=ImageDraw.Draw(img)
    right=np.array([.94,-.36,0.0]);right/=np.linalg.norm(right)
    up=np.array([.28,.51,.88]);up-=right*np.dot(up,right);up/=np.linalg.norm(up)
    camera=np.cross(right,up);camera/=np.linalg.norm(camera)
    lamp=np.array([-.30,-.48,.82]);lamp/=np.linalg.norm(lamp)
    scale=min(width/92,height/70)*.90
    for idx,kind in enumerate(KINDS):
        mesh=make(kind,region);pts=np.array(mesh.points,dtype=float)
        normals=np.array(mesh.normals,dtype=float);uvs=np.array(mesh.uvs,dtype=float)
        cx=width/2;cy=height-34
        screen=np.stack([cx+scale*(pts@right),cy-scale*(pts@up)],axis=1)
        zvals=pts@camera
        yy,xx=np.mgrid[0:height,0:width]
        soil=1+0.035*np.sin(xx*.34+yy*.21)+0.025*np.sin(xx*.68-yy*.43)
        shadow=np.exp(-((xx-cx)/(scale*28))**2-((yy-cy)/(scale*14))**2)
        ground=(soil*(1-.22*shadow))[...,None]*np.array([75,87,61])[None,None,:]
        canvas=ground.copy();depth=np.full((height,width),-1e12)
        for tri in mesh.faces:
            idxs=list(tri);a,b,c=screen[idxs]
            area=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if abs(area)<1e-9:continue
            # Native material is single-sided; do not make backward faces
            # visible merely for the preview.
            normal=np.cross(pts[idxs[1]]-pts[idxs[0]],pts[idxs[2]]-pts[idxs[0]])
            if np.dot(normal,camera)<=0:continue
            lo=np.maximum(0,np.floor(np.minimum(np.minimum(a,b),c))).astype(int)
            hi=np.minimum((width-1,height-1),np.ceil(np.maximum(np.maximum(a,b),c))).astype(int)
            if np.any(hi<lo):continue
            qx,qy=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5)
            aa=((b[0]-qx)*(c[1]-qy)-(b[1]-qy)*(c[0]-qx))/area
            bb=((c[0]-qx)*(a[1]-qy)-(c[1]-qy)*(a[0]-qx))/area
            cc=1-aa-bb
            mask=(aa>=-1e-7)&(bb>=-1e-7)&(cc>=-1e-7)
            z=aa*zvals[idxs[0]]+bb*zvals[idxs[1]]+cc*zvals[idxs[2]]
            db=depth[lo[1]:hi[1]+1,lo[0]:hi[0]+1];mask&=(z>db)
            if not np.any(mask):continue
            tex=aa[...,None]*uvs[idxs[0]]+bb[...,None]*uvs[idxs[1]]+cc[...,None]*uvs[idxs[2]]
            tx=np.clip((tex[...,0]*texture.shape[1]).astype(int),0,texture.shape[1]-1)
            ty=np.clip((tex[...,1]*texture.shape[0]).astype(int),0,texture.shape[0]-1)
            n=aa[...,None]*normals[idxs[0]]+bb[...,None]*normals[idxs[1]]+cc[...,None]*normals[idxs[2]]
            n/=np.maximum(1e-7,np.linalg.norm(n,axis=-1))[...,None]
            diffuse=np.maximum(0,n@lamp)
            color=texture[ty,tx]*(.58+.50*diffuse[...,None])
            color=np.clip(color,0,255)
            view=canvas[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
            view[mask]=color[mask];db[mask]=z[mask]
        tile=Image.fromarray(np.clip(canvas,0,255).astype("uint8"),"RGB")
        ox=(idx%3)*width;oy=(idx//3)*height
        img.paste(tile,(ox,oy));draw.rectangle((ox+2,oy+2,ox+width-3,oy+height-3),outline=(126,112,79),width=2)
        draw.rectangle((ox+4,oy+4,ox+width-5,oy+23),fill=(41,50,46))
        draw.text((ox+9,oy+8),KINDS[kind].replace("_"," ").upper(),fill=(245,228,195))
    return img
