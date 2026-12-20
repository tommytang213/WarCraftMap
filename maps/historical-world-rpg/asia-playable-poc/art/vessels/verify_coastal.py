"""Read back original vessel outputs (structural subset; not a native client)."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from struct import unpack_from
from hashlib import sha256
import json, sys
from classic_model import mdx,blp1
out=Path(sys.argv[1])
stems=['coastal_packet','harbor_escort','ocean_merchant_junk']
labels=['Coastal packet','Harbor escort','Ocean merchant junk']
expected=['VERS','MODL','SEQS','MTLS','TEXS','GEOS','BONE','ATCH','PIVT']
def ui(data,offset):return unpack_from('<I',data,offset)[0]
def ascii_field(b):return b.split(b'\0',1)[0].decode('ascii')
def verify_mdx(path):
    b=path.read_bytes(); assert b[:4]==b'MDLX'
    offset=4; chunks={}
    while offset<len(b):
        tag=b[offset:offset+4].decode('ascii'); n=ui(b,offset+4)
        assert tag not in chunks and 0<n<=len(b)-offset-8
        chunks[tag]=b[offset+8:offset+8+n];offset+=n+8
    assert offset==len(b) and list(chunks)==expected and ui(chunks['VERS'],0)==800
    assert len(chunks['MODL'])==372
    assert len(chunks['SEQS'])==528
    assert [ascii_field(chunks['SEQS'][i:i+80]) for i in range(0,528,132)]==['Stand','Walk','Attack','Death']
    assert len(chunks['TEXS'])==268 and ascii_field(chunks['TEXS'][4:264])=='war3mapImported\\HarborTrials\\'+path.stem+'.blp'
    bone=chunks['BONE']; n=0;p=0
    while p<len(bone):
        size=ui(bone,p); assert size>=96 and ui(bone,p+84)==n
        assert b'KGRT' in bone[p+96:p+size]
        p+=size+8;n+=1
    assert p==len(bone) and n in (2,3,4)
    att=chunks['ATCH']; count=0; p=0
    names=[]
    while p<len(att):
        sz=ui(att,p); assert sz==364 and ui(att,p+88)==count+n
        names.append(ascii_field(att[p+8:p+88]))
        assert ui(att,p+360)==count
        count+=1;p+=sz
    assert p==len(att) and count==6 and len(chunks['PIVT'])==(count+n)*12
    assert {'Origin Ref','Overhead Ref','Weapon Ref'}.issubset(names)
    g=chunks['GEOS']; p=0; gs=0; tris=0; used=set()
    for mat in (0,1):
        end=p+ui(g,p);p+=4;lengths={}
        for tag,step in [('VRTX',12),('NRMS',12),('PTYP',4),('PCNT',4),('PVTX',2),('GNDX',1),('MTGC',4),('MATS',4)]:
            assert g[p:p+4]==tag.encode()
            k=ui(g,p+4);start=p+8;lengths[tag]=k
            if tag=='PTYP': assert k==1 and ui(g,start)==4
            if tag=='PVTX': assert all(q<lengths['VRTX'] for q in unpack_from('<'+'H'*k,g,start))
            if tag=='MATS':
                ids=unpack_from('<'+'I'*k,g,start); assert all(q<n for q in ids);used.update(ids)
            p=start+k*step
        assert lengths['VRTX']==lengths['NRMS']==lengths['GNDX'] and lengths['PVTX']%3==0
        tris+=lengths['PVTX']//3
        assert ui(g,p)==mat;p+=40
        assert ui(g,p)==4;p+=4+4*28
        assert g[p:p+12]==b'UVAS\1\0\0\0UVBS'
        assert ui(g,p+12)==lengths['VRTX'];p+=16+lengths['VRTX']*8
        assert p==end;gs+=1
    assert p==len(g) and gs==2 and used==set(range(n))
    return {"triangles":tris,"bones":n,"attachments":count,"sequences":4,"bytes":len(b)}
def verify_blp(path):
    b=path.read_bytes()
    assert b[:4]==b'BLP1' and unpack_from('<6I',b,4)==(1,0,64,64,5,0)
    ofs=unpack_from('<16I',b,28); sizes=unpack_from('<16I',b,92)
    assert sizes[:7]==(4096,1024,256,64,16,4,1) and not any(sizes[7:])
    assert ofs[0]==1180 and all(ofs[i]+sizes[i]==ofs[i+1] for i in range(6)) and ofs[6]+1==len(b)
    with Image.open(path) as decoded,Image.open(path.with_suffix('.ppm')) as source:
        decoded.load(); assert decoded.convert('RGB').tobytes()==source.convert('RGB').tobytes()
    return {"size":[64,64],"mips":7,"bytes":len(b)}
expected_bones=dict(zip(stems,(2,3,4)))
results={}
for stem in stems:
    f=out/stem
    model=f.with_suffix('.mdx'); texture=f.with_suffix('.blp')
    assert model.read_bytes()==mdx(json.loads(f.with_suffix('.json').read_text()))
    assert texture.read_bytes()==blp1(f.with_suffix('.ppm'))
    results[stem]={"model":verify_mdx(model),"texture":verify_blp(texture),
                   "model_sha256":sha256(model.read_bytes()).hexdigest(),
                   "texture_sha256":sha256(texture.read_bytes()).hexdigest()}
    assert results[stem]['model']['bones']==expected_bones[stem]
assert len({r['model_sha256'] for r in results.values()})==len(stems)
print(json.dumps(results,indent=2))
(out/'verification.json').write_text(json.dumps(results,indent=2)+'\n')

if not all((out/(stem+'-bow.png')).is_file() for stem in stems):
    sys.exit(0)

sheet=Image.new('RGB',(1070,708),(27,38,38)); draw=ImageDraw.Draw(sheet)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
title=ImageFont.truetype(font,27); normal=ImageFont.truetype(font,16)
draw.text((28,13),'Harbor Trials  |  Commissioned fleet studies',font=title,fill=(237,228,196))
for j,text in enumerate(['Bow-quarter','Stern-quarter','Top-down','At 64 px']):
    draw.text((28+265*j,54),text,font=normal,fill=(215,222,203))
for i,(stem,label) in enumerate(zip(stems,labels)):
    y=80+i*197
    draw.text((28,y),label,font=normal,fill=(237,228,196))
    for j,tag in enumerate(('bow','stern','top')):
        with Image.open(out/(stem+'-'+tag+'.png')) as view:
            tile=view.convert('RGB').resize((166,166),Image.Resampling.LANCZOS);sheet.paste(tile,(28+j*265,y+24))
            small=view.convert('RGB').resize((64,64),Image.Resampling.LANCZOS);sheet.paste(small,(824+j*75,y+66))
draw.text((28,680),'Blender CPU preview · not a Warcraft client capture',font=normal,fill=(211,218,190))
sheet.save(out/'commissioned-fleet-preview.png')
