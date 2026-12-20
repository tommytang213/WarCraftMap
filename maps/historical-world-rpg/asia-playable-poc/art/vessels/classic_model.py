"""Deterministic original WC3 classic v800 model + opaque BLP1 encoder."""
from pathlib import Path
import struct,json,math,sys,re

def p(fmt,*vs): return struct.pack("<"+fmt,*vs)
def a(fmt,vs): return p(str(len(vs))+fmt,*vs)
def flat(xs): return [x for v in xs for x in v]
def fixed(s,n):
    b=s.encode("ascii")
    if not b or len(b)>=n or b'\0' in b: raise ValueError(s)
    return b.ljust(n,b'\0')
def chunk(t,b): return t+p("I",len(b))+b
def rec(b): return p("I",len(b)+4)+b
def bounds(vs,pad):
    lo=[min(v[i] for v in vs)-pad for i in range(3)]
    hi=[max(v[i] for v in vs)+pad for i in range(3)]
    return p("7f",max(math.dist(v,(0,0,0)) for v in vs)+pad,*lo,*hi)
def track(t,ks,dim,fs):
    if not ks: return b""
    ts=[k[0] for k in ks]
    assert ts==sorted(set(ts)) and all(any(s<=i<=e for s,e in fs) for i in ts), "invalid key time"
    assert all(len(k)==1+dim and all(math.isfinite(v) for v in k) for k in ks)
    if dim==4: assert all(abs(math.sqrt(sum(x*x for x in k[1:]))-1)<0.002 for k in ks)
    return t+p("IIi",len(ks),1,-1)+b"".join(p("I"+str(dim)+"f",*k) for k in ks)
def node(n,i,flags,fs,bones):
    parent=n.get('parent',-1)
    assert -1<=parent<min(i,bones)
    return rec(fixed(n["name"],80)+p("iiI",i,parent,flags)+track(b"KGTR",n.get("translation",[]),3,fs)+track(b"KGRT",n.get("rotation",[]),4,fs))
def series(t,count,fmt,vs): return t+p("I",count)+a(fmt,vs)
def geoset(g,nb,ns,pad):
    v,n,u,f,ids=(g[k] for k in ('vertices','normals','uv','triangles','bones'))
    vc=len(v); faces=flat(f)
    assert 3<=vc<=65535 and len(n)==len(u)==len(ids)==vc and faces
    assert all(len(x)==3 and len(set(x))==3 for x in f) and all(type(i)==int and 0<=i<vc for i in faces)
    assert all(len(x)==3 for x in v+n) and all(len(x)==2 for x in u)
    assert all(type(i)==int and 0<=i<nb for i in ids)
    assert all(math.isfinite(k) for k in flat(v+n+u))
    bs=sorted(set(ids)); remap={j:i for i,j in enumerate(bs)}; b=bounds(v,pad)
    return rec(series(b"VRTX",vc,"f",flat(v))+series(b"NRMS",vc,"f",flat(n))
               +series(b"PTYP",1,"I",[4])+series(b"PCNT",1,"I",[len(faces)])+series(b"PVTX",len(faces),"H",faces)
               +series(b"GNDX",vc,"B",[remap[i] for i in ids])+series(b"MTGC",len(bs),"I",[1]*len(bs))
               +series(b"MATS",len(bs),"I",bs)+p("3I",int(bool(g.get("two_sided"))),0,0)
               +b+p("I",ns)+b*ns+b"UVAS"+p("I",1)+series(b"UVBS",vc,"f",flat(u)))

def mdx(d):
    bs,at,gs,ss=d["bones"],d.get("attachments",[]),d["geosets"],d["sequences"]
    fs=[(s["start"],s["end"]) for s in ss]
    assert 1<=len(bs)<=255 and gs and fs and all(0<=i<j<2**32 for i,j in fs)
    assert all(x[1]<y[0] for x,y in zip(fs,fs[1:]))
    assert len(set(n["name"].lower() for n in bs+at))==len(bs+at)
    path=d["texture"]
    assert re.fullmatch(r"(?:[\w-]+\\)+[\w-]+\.blp",path,re.I),path
    pad=max(d.get("animation_padding",8),0); b=bounds([q for g in gs for q in g["vertices"]],pad)
    seq=b"".join(fixed(s["name"],80)+p("IIfIfI",i,j,s.get("speed",0),int(bool(s.get("non_looping"))),0,0)+b for s,(i,j) in zip(ss,fs))
    mats=b"".join(rec(p("iI",0,0)+b"LAYS"+p("I",1)+rec(p("IIiiIf",0,flags,0,-1,0,1.0))) for flags in (0,16))
    att=b"".join(rec(node(n,len(bs)+i,0x800,fs,len(bs))+bytes(260)+p("I",i)) for i,n in enumerate(at))
    return (b"MDLX"+chunk(b"VERS",p("I",800))+chunk(b"MODL",fixed(d["name"],80)+bytes(260)+b+p("I",150))
            +chunk(b"SEQS",seq)+chunk(b"MTLS",mats)+chunk(b"TEXS",p("I",0)+fixed(path,260)+p("I",0))
            +chunk(b"GEOS",b"".join(geoset(g,len(bs),len(ss),pad) for g in gs))
            +chunk(b"BONE",b"".join(node(n,i,0x100,fs,len(bs))+p("ii",-1,-1) for i,n in enumerate(bs)))
            +(chunk(b"ATCH",att) if att else b"")+chunk(b"PIVT",b"".join(p("3f",*n["pivot"]) for n in bs+at)))

def blp1(image):
    from PIL import Image
    with Image.open(image) as f: rgba=f.convert("RGBA")
    assert rgba.getchannel("A").getextrema()==(255,255)
    src=rgba.convert("RGB"); w,h=src.size
    assert all(1<=k<=1024 and k & (k-1)==0 for k in (w,h))
    indexed=src.quantize(colors=256,dither=Image.Dither.NONE)
    rgb=indexed.getpalette(); rgb=(rgb+[0]*768)[:768]
    pal=b"".join(bytes((b,g,r,0)) for r,g,b in zip(rgb[::3],rgb[1::3],rgb[2::3]))
    levels=[indexed.tobytes()]; x,y=w,h
    while (x,y)!=(1,1):
        x,y=max(1,x//2),max(1,y//2)
        levels.append(src.resize((x,y),Image.Resampling.BOX).quantize(palette=indexed,dither=Image.Dither.NONE).tobytes())
    offset=156+len(pal); ofs=[]
    for level in levels:
        ofs.append(offset); offset+=len(level)
    lens=list(map(len,levels))
    return b"BLP1"+p("6I",1,0,w,h,5,0)+a("I",ofs+[0]*(16-len(ofs)))+a("I",lens+[0]*(16-len(lens)))+pal+b"".join(levels)

if __name__=="__main__":
    src,out=map(Path,sys.argv[1:])
    if out.suffix.lower()==".mdx": data=mdx(json.loads(src.read_text()))
    elif out.suffix.lower()==".blp": data=blp1(src)
    else: raise SystemExit("Expected output: .mdx or .blp")
    out.write_bytes(data)
