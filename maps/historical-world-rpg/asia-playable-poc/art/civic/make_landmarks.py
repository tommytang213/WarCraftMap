#!/usr/bin/env python3
"""Build original Harbor Trials civic landmark meshes, MDL, MDX v800 and BLP1."""
import argparse
from itertools import chain
import json
import math
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent
IMPORT_PREFIX = r"war3mapImported\HarborTrials" + "\\"
ATLAS_PATH = IMPORT_PREFIX + "civic_palette.blp"
ARCHIVE_MODELS = {"PearlRiverGranary": "pearl_river_granary.mdx",
                  "NightRegisterSignalStation": "night_register_signal_station.mdx"}
COLORS = {
    "stone": (100, 108, 103), "plinth": (124, 129, 116), "slate": (62, 77, 79),
    "tile": (81, 100, 100), "ridge": (116, 139, 133), "wall": (188, 184, 157),
    "wood": (99, 69, 48), "woodedge": (132, 95, 59), "door": (117, 91, 61),
    "jute": (181, 147, 90), "tie": (105, 75, 39), "ink": (42, 45, 34),
    "brick": (154, 71, 56), "brickedge": (117, 56, 48), "redtile": (133, 72, 57),
    "redridge": (178, 104, 73), "frame": (75, 68, 58), "light": (255, 189, 73),
    "reed": (160, 116, 76), "straw": (207, 162, 91),
}
POSITIONS = tuple(COLORS)
ATLAS_SIDE = 128
GRID = 8


def norm(v):
    length = math.sqrt(sum(c*c for c in v))
    if length < 1e-8:
        raise ValueError("degenerate face")
    return tuple(c / length for c in v)


def normal(a, b, c):
    u = [j-i for i,j in zip(a,b)]
    v = [j-i for i,j in zip(a,c)]
    return norm((u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]))


class Mesh:
    def __init__(self, name):
        self.name = name
        self.points, self.normals, self.uvs, self.faces, self.coats = [], [], [], [], []

    def poly(self, points, paint, towards=None):
        points = list(points)
        normal0 = normal(*points[:3])
        if towards is not None and sum(a*b for a,b in zip(normal0, towards)) < 0:
            points.reverse()
            normal0 = normal(*points[:3])
        if len(points)==4:
            normal1=normal(points[0],points[2],points[3])
            if sum(a*b for a,b in zip(normal0,normal1))<.999:
                self.poly(points[:3],paint,towards)
                self.poly([points[j] for j in (0,2,3)],paint,towards)
                return
        i = len(self.points)
        slot = POSITIONS.index(paint)
        uv = ((slot % GRID + 0.5)/GRID, (slot // GRID + 0.5)/GRID)
        self.points.extend(points)
        self.normals.extend([normal0]*len(points))
        self.uvs.extend([uv]*len(points))
        for n in range(1,len(points)-1):
            self.faces.append((i,i+n,i+n+1))
            self.coats.append(paint)

    def box(self, bounds, tint, cap=None):
        x0,x1,y0,y1,z0,z1 = bounds
        coords = [(x,y,z) for z in (z0,z1) for y in (y0,y1) for x in (x0,x1)]
        for p,face in enumerate(((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5))):
            self.poly((coords[n] for n in face), cap if p==1 and cap else tint)

    def beam(self, a, b, wide, paint):
        d = tuple(q-p for p,q in zip(a,b))
        basis = (0,0,1) if abs(d[2]) <= max(abs(d[0]),abs(d[1])) else (0,1,0)
        left = normal((0,0,0),d,basis)
        up = normal((0,0,0),d,left)
        def corner(p,f,g):return tuple(value+(m*f+n*g)*wide*.5 for value,m,n in zip(p,left,up))
        near = [corner(a,i,j) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        far = [corner(b,i,j) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.poly(near, paint, tuple(-v for v in d))
        self.poly(far, paint, d)
        for i,j in ((0,1),(1,2),(2,3),(3,0)):
            face=[near[i],near[j],far[j],far[i]]
            outward=[sum(p[k] for p in face)/4-(a[k]+b[k])/2 for k in range(3)]
            self.poly(face,paint,outward)

    def octagon(self,x,y,levels,body,cap=None):
        rings = [[(x+rx*math.cos((j+.5)*math.pi/4), y+ry*math.sin((j+.5)*math.pi/4), z) for j in range(8)] for z,rx,ry in levels]
        for lower,upper in zip(rings,rings[1:]):
            for i in range(8):
                j=(i+1)%8
                a=[lower[i],lower[j],upper[j],upper[i]]
                self.poly(a,body,(a[0][0]+a[1][0]-2*x,a[0][1]+a[1][1]-2*y,0))
        self.poly(rings[0],body,(0,0,-1))
        self.poly(rings[-1],cap or body,(0,0,1))

    def extent(self):
        return (max(math.sqrt(sum(x*x for x in p)) for p in self.points),
                tuple(min(a) for a in zip(*self.points)),
                tuple(max(a) for a in zip(*self.points)))


def eaved_roof(mesh, xhalf, profile, base, trim, ridge, uplift=0, rafters=7):
    # One side from ridge to eave. Segmented slopes give an actually curved silhouette.
    xs=(-xhalf,-xhalf+7,xhalf-7,xhalf)
    def point(x, section, side, drop=0):
        y,z=profile[section]
        lift=(1 if abs(x)==xhalf else 0) * uplift * (1 if section in (0,len(profile)-1) else .4)
        return (x,side*y,z+lift-drop)
    for side in (-1,1):
        for a,b in zip(xs,xs[1:]):
            for j in range(len(profile)-1):
                mesh.poly((point(a,j,side),point(b,j,side),point(b,j+1,side),point(a,j+1,side)),
                          base if j%2==0 else trim,(0,0,1))
            edge=len(profile)-1
            mesh.poly((point(a,edge,side),point(b,edge,side),point(b,edge,side,3.2),point(a,edge,side,3.2)),
                      trim,(0,side,0))
        for x,sgn in ((xs[0],-1),(xs[-1],1)):
            for j in range(len(profile)-1):
                mesh.poly((point(x,j,side),point(x,j+1,side),point(x,j+1,side,3.2),point(x,j,side,3.2)),
                          ridge,(sgn,0,0))
        for index in range(rafters):
            x=(index/(rafters-1)*2-1)*(xhalf-7)
            # Geometry rather than fine-texture noise keeps tile detail visible at zoom.
            for j in range(len(profile)-1):
                a,b=point(x,j,side,-.45),point(x,j+1,side,-.45)
                section=(
                    (a[0]-.63,a[1],a[2]), (a[0]+.63,a[1],a[2]),
                    (b[0]+.63,b[1],b[2]), (b[0]-.63,b[1],b[2]),
                )
                mesh.poly(section,base if j==1 else trim,(0,0,1))
    for a,b in zip(xs,xs[1:]):
        mesh.beam(point(a,0,1,-.5),point(b,0,1,-.5),3,ridge)


def granary():
    m=Mesh("PearlRiverGranary")
    m.box((-58,58,-37,32,0,5),"stone","plinth")
    m.box((-52,52,-31,29,5,11),"plinth")
    for x in (-46,0,46):
        for y in (-23,23):
            m.box((x-4,x+4,y-4,y+4,10,18),"stone")
    m.box((-51,51,-29,28,17,22),"woodedge")
    m.box((-48,48,-24,25,22,56),"wall")
    # False double doors, vent slats and dry threshold; all fa\u00e7ade, no traversable entry.
    m.box((-12,12,-26,-23.8,22,47),"ink")
    for side in (-1,1):
        gap=(2,11) if side>0 else (-11,-2)
        m.box((*gap,-27,-25.8,23,46),"door")
        handle=(3,5) if side>0 else (-5,-3)
        m.box((*handle,-28,-27,31,34),"tie")
        x=side*30
        m.box((x-9,x+9,-25,-23.8,35,47),"ink")
        for y in range(36,47,3):
            m.box((x-8,x+8,-26,-25, y,y+1.4),"woodedge")
    m.box((-15,15,-30,-26,48,52),"woodedge")
    m.box((-13,13,-37,-27,12,18),"stone","plinth")
    m.box((-15,15,-41,-31,5,12),"stone","plinth")
    # Muted Lingnan end parapets with mildly raised rounded shoulders.
    for x in (-49,49):
        for lo,hi,bottom,top in ((-27,-17,53,59),(-18,-9,53,64),(-10,10,53,69),(9,18,53,64),(17,27,53,59)):
            m.box((x-2.2,x+2.2,lo,hi,bottom,top),"wall","ridge")
    eaved_roof(m,61,((0,68),(11,62),(24,56),(37,53)),"slate","tile","ridge",2,7)
    # Small settled rice sacks on the platform, not free stock or collectible items.
    for x,y,z in ((34,-30,6),(24,-33,6),(30,-33,12)):
        m.octagon(x,y,((z,4.3,3.5),(z+3.5,6.4,4.6),(z+7.4,4.8,3.8),(z+9,2.3,1.8)),"jute","straw")
        m.octagon(x,y,((z+8.5,2.4,1.8),(z+10,2.2,1.7)),"tie")
    return m


def signal_station():
    m=Mesh("NightRegisterSignalStation")
    m.box((-32,32,-29,25,0,5),"stone","plinth")
    m.box((-29,29,-26,22,5,9),"plinth")
    m.box((-28,28,-11,21,9,47),"brick","brickedge")
    m.box((-28,28,20,22,12,16),"brickedge")
    for x in (-28,25):
        m.box((x,x+3,-22,22,9,48),"frame")
    # A service counter and shutter, not a civilian/spawn trigger.
    m.box((-29,29,-23,-10,9,20),"brick","plinth")
    m.box((-25,25,-13,-10,20,43),"ink")
    m.box((-25,25,-17,-12,22,25),"woodedge")
    m.box((-25,25,-13,-11,44,48),"frame")
    for x in range(-23,25,4):
        m.box((x,x+1.3,-13,-12,29,42),"reed")
    eaved_roof(m,35,((0,62),(8,58),(20,52),(29,49)),"redtile","redridge","redridge",5,5)
    # Dual lantern brackets at the dry sea-facing forecourt, distinct at gameplay scale.
    for x in (-19,19):
        m.beam((x,-24,26),(x,-24,63),2.6,"frame")
        m.beam((x,-24,62),(x,-34,62),2.45,"frame")
        m.beam((x,-33,62),(x,-33,58),1.15,"frame")
        m.octagon(x,-33,((44,3,3),(46,5,5),(55,5,5),(57,3,3)),"light","wood")
        m.octagon(x,-33,((55.6,5.4,5.4),(57.9,3.4,3.4)),"frame")
        m.octagon(x,-33,((43.8,3.0,3.0),(45.2,4.3,4.3)),"frame")
    return m


def pack(fmt,*values):
    return struct.pack("<"+fmt,*values)


def counted(tag, fmt, values, count=None):
    return tag.encode("ascii")+pack("I",len(values) if count is None else count)+pack(fmt*len(values),*values)


def chunk(tag,payload):
    return tag.encode("ascii")+pack("I",len(payload))+payload


def sized(payload):
    return pack("I",len(payload)+4)+payload


def flat(vectors):
    return tuple(chain.from_iterable(vectors))


def mdx(mesh):
    r,mins,maxs=mesh.extent()
    extent=pack("7f",r,*mins,*maxs)
    n=len(mesh.points)
    f=flat(mesh.faces)
    geo=(counted("VRTX","f",flat(mesh.points),n)+counted("NRMS","f",flat(mesh.normals),n)+
         counted("PTYP","I",(4,))+counted("PCNT","I",(len(f),))+counted("PVTX","H",f)+
         counted("GNDX","B",(0,)*n)+counted("MTGC","I",(1,))+counted("MATS","I",(0,))+
         pack("3I",0,0,4)+extent+pack("I",1)+extent+pack("4sI",b"UVAS",1)+
         counted("UVBS","f",flat(mesh.uvs),n))
    material=sized(pack("iI4sI",0,0,b"LAYS",1)+sized(pack("IIiiIf",0,0,0,-1,0,1)))
    bone=sized(pack("80siiI",b"Root",0,-1,256))+pack("ii",0,-1)
    return (b"MDLX"+chunk("VERS",pack("I",800))+
            chunk("MODL",pack("80s260s",mesh.name.encode(),b"")+extent+pack("I",150))+
            chunk("SEQS",pack("80s2IfIfI",b"Stand",0,1000,0,0,0,0)+extent)+
            chunk("MTLS",material)+chunk("TEXS",pack("I260sI",0,ATLAS_PATH.encode(),0))+
            chunk("GEOS",sized(geo))+chunk("BONE",bone)+chunk("PIVT",pack("3f",0,0,0)))


def mdl(mesh):
    def vect(s):return "{ "+", ".join(f"{v:.7g}" for v in s)+" }"
    radius,mins,maxs=mesh.extent()
    extent=f"MinimumExtent {vect(mins)}, MaximumExtent {vect(maxs)}, BoundsRadius {radius:.7g},"
    n=len(mesh.points)
    def block(name, seq):
        return f"{name} {len(seq)} {{\n"+"\n".join(f"    {vect(v)}," for v in seq)+"\n}"
    return ('Version { FormatVersion 800, }\n'
            f'Model "{mesh.name}" {{ NumGeosets 1, NumBones 1, BlendTime 150, {extent} }}\n'
            f'Sequences 1 {{ Anim "Stand" {{ Interval {{ 0, 1000 }}, {extent} }} }}\n'
            f'Textures 1 {{ Bitmap {{ Image "{ATLAS_PATH}", }} }}\n'
            'Materials 1 { Material { Layer { FilterMode None, static TextureID 0, static Alpha 1, } } }\n'
            'Geoset {\n'+block("Vertices",mesh.points)+"\n"+block("Normals",mesh.normals)+"\n"+block("TVertices",mesh.uvs)+"\n"+
            "VertexGroup {\n"+"    0,\n"*n+"}\n"+
            f"Faces {len(mesh.faces)} {len(mesh.faces)*3} {{ Triangles {{\n"+
            "\n".join(f"    {vect(face)}," for face in mesh.faces)+"\n} }\n"+
            f"Groups 1 1 {{ Matrices {{ 0 }}, }}\n{extent}\nAnim {{ {extent} }}\n"+
            "MaterialID 0, SelectionGroup 0, Unselectable,\n}\n"+
            'Bone "Root" { ObjectId 0, GeosetId 0, GeosetAnimId None, }\n'
            'PivotPoints 1 { { 0, 0, 0 }, }\n')


def atlas():
    palette=list(COLORS.values())
    fallback=palette.index(COLORS["wood"])
    pixels=[(x//(ATLAS_SIDE//GRID))+(y//(ATLAS_SIDE//GRID))*GRID
            for y in range(ATLAS_SIDE) for x in range(ATLAS_SIDE)]
    pixels=[v if v<len(palette) else fallback for v in pixels]
    side=ATLAS_SIDE
    levels=[]
    while True:
        levels.append(bytes(pixels))
        if side==1:break
        reduced=[]
        for y in range(0,side,2):
            for x in range(0,side,2):
                sq=[pixels[(y+dy)*side+x+dx] for dy in (0,1) for dx in (0,1)]
                if len(set(sq))==1:
                    reduced.append(sq[0])
                    continue
                color=tuple((sum(palette[i][c] for i in sq)+2)//4 for c in range(3))
                if color not in palette:
                    palette.append(color)
                reduced.append(palette.index(color))
        pixels=reduced
        side//=2
    start=156+1024
    offsets=[start+sum(len(a) for a in levels[:i]) for i in range(len(levels))]
    sizes=[len(a) for a in levels]
    assert len(palette)<=256
    colors=bytes(chain.from_iterable((b,g,r,0) for r,g,b in palette))+bytes((256-len(palette))*4)
    header=(b"BLP1"+pack("6I",1,0,ATLAS_SIDE,ATLAS_SIDE,5,1)+
            pack("16I",*(offsets+[0]*(16-len(offsets))))+pack("16I",*(sizes+[0]*(16-len(sizes)))))
    assert len(header)==156
    return header+colors+b"".join(levels)


def build(out):
    (out/"models").mkdir(parents=True,exist_ok=True)
    (out/"textures").mkdir(parents=True,exist_ok=True)
    from hashlib import sha256
    assets=[]
    for mesh in (granary(),signal_station()):
        for ext,body in (("mdx",mdx(mesh)),("mdl",mdl(mesh).encode("ascii"))):
            name=f"models/{mesh.name}.{ext}"
            (out/name).write_bytes(body)
            entry=dict(source=name,bytes=len(body),sha256=sha256(body).hexdigest(),
                       vertices=len(mesh.points),triangles=len(mesh.faces),extent=mesh.extent()[1:])
            if ext=="mdx":
                entry["archivePath"]=IMPORT_PREFIX + ARCHIVE_MODELS[mesh.name]
            assets.append(entry)
    data=atlas()
    name="textures/CivicPalette.blp"
    (out/name).write_bytes(data)
    assets.append(dict(source=name,archivePath=ATLAS_PATH,bytes=len(data),sha256=sha256(data).hexdigest()))
    (out/"assets.json").write_text(json.dumps({"schema":1,"assets":assets},indent=2)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT)
    build(parser.parse_args().out)
