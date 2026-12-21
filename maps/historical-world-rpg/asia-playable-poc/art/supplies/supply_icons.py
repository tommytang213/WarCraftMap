#!/usr/bin/env python3
"""Harbor Trials: hand-drawn vector-style Asian travel supplies for Classic BLP."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import math
from pathlib import Path
import struct
from PIL import Image, ImageDraw

NAME={"dressing":("ZP01","Rolled herbal dressing"), "citrus":("ZP02","Preserved citrus-peel travel pouch")}
PREFIX="war3mapImported\\HarborTrials\\"
SCALE=4
MENU=(128,128)


class Tile:
    def __init__(self):
        self.im=Image.new("RGB",(128*SCALE,128*SCALE),"#182222")
        self.d=ImageDraw.Draw(self.im)
        self.rounded((5,5,123,123),13,"#8d785c")
        self.rounded((8,8,120,120),10,"#192420")
        self.rounded((10,10,118,118),9,"#34423b")
        self.polygon([(12,96),(45,89),(117,76),(117,108),(109,116),(19,116),(12,108)],"#2a3832")
        self.line([(14,30),(14,18),(20,14),(37,14)],"#4d6250",1.25)
        self.line([(114,96),(114,109),(109,114),(94,114)],"#3d5143",1.25)

    @staticmethod
    def points(points):
        return [(round(x*SCALE),round(y*SCALE)) for x,y in points]

    @staticmethod
    def box(box):
        return tuple(round(x*SCALE) for x in box)

    def rounded(self,box,r,fill):
        self.d.rounded_rectangle(self.box(box),radius=round(r*SCALE),fill=fill)

    def polygon(self,points,fill):
        self.d.polygon(self.points(points),fill=fill)

    def ellipse(self,box,fill):
        self.d.ellipse(self.box(box),fill=fill)

    def line(self,points,fill,width,round_ends=True):
        self.d.line(self.points(points),fill=fill,width=round(width*SCALE),joint="curve")
        if round_ends:
            for x,y in (points[0],points[-1]):
                r=width/2
                self.ellipse((x-r,y-r,x+r,y+r),fill)

    def finish(self):
        return self.im.resize(MENU,Image.Resampling.LANCZOS)


def roll_disk(cx,cy,rx,ry,angle):
    def point(t,scale=1):
        x,y=rx*math.cos(t)*scale,ry*math.sin(t)*scale
        return cx+x*math.cos(angle)-y*math.sin(angle), cy+x*math.sin(angle)+y*math.cos(angle)
    return point


def leaves(tile):
    tile.line([(73,106),(83,98),(91,86),(101,81)],"#324a30",5)
    tile.polygon([(86,97),(84,86),(87,77),(97,69),(101,81),(99,89),(93,96)],"#344533")
    tile.polygon([(87,94),(87,85),(90,78),(96,74),(99,80),(97,87),(92,94)],"#708a49")
    tile.polygon([(88,91),(90,82),(97,75),(93,85)],"#9cab5c")
    tile.polygon([(80,100),(89,92),(100,91),(110,96),(103,103),(94,106),(85,106)],"#3c5639")
    tile.polygon([(83,100),(91,95),(101,94),(107,97),(102,101),(94,103)],"#80975a")
    tile.line([(85,101),(98,98)],"#adad69",1.9)
    tile.polygon([(73,107),(72,98),(76,92),(82,85),(86,94),(84,101),(79,107)],"#536947")
    tile.line([(75,103),(81,94)],"#a1a35f",1.7)


def dressing():
    t=Tile()
    t.ellipse((17,77,110,108),"#202b23")
    # Tucked pale cloth tail beneath the cylinder, not gauze patterned after a modern bandage.
    t.polygon([(24,78),(42,71),(72,74),(85,87),(74,100),(53,108),(28,104),(22,93)],"#3c3829")
    t.polygon([(28,81),(46,76),(69,79),(79,86),(69,96),(53,102),(30,101),(25,91)],"#b09469")
    t.polygon([(29,81),(46,76),(69,79),(76,86),(55,91),(28,94)],"#e1cda1")
    t.line([(31,98),(52,95),(65,91)],"#f5e0b9",2.5)
    # Pale roll silhouette; the lighter facets communicate wound dressings, not a parchment scroll.
    t.polygon([(25,63),(69,25),(78,20),(91,20),(104,27),(110,39),(105,51),(62,91),(45,98),(30,94),(22,84),(20,71)],"#252a25")
    t.polygon([(29,62),(73,24),(82,22),(93,24),(104,32),(105,42),(61,84),(45,95),(30,89)],"#a88d6c")
    t.polygon([(30,63),(73,26),(82,24),(94,27),(101,33),(56,70),(49,82),(37,83)],"#e5d1a5")
    t.polygon([(34,64),(77,27),(84,26),(94,29),(55,63),(42,74)],"#fff2c8")
    t.line([(58,82),(96,49),(102,42)],"#b18658",2.7)
    t.line([(66,68),(100,38)],"#f4ddb0",2.05)
    # Sage binding around the roll. Strong color is retained at the 64 px inventory size.
    t.polygon([(45,49),(54,41),(72,43),(84,56),(78,64),(71,70),(67,57),(58,52)],"#314838")
    t.polygon([(47,47),(54,43),(68,45),(80,56),(73,61),(66,51),(55,48)],"#718453")
    t.line([(53,44),(64,48),(74,57)],"#a8a76f",1.8)
    t.polygon([(68,48),(74,44),(80,45),(83,51),(76,55),(72,52)],"#7e8d56")
    t.line([(77,47),(83,52),(86,55),(83,61)],"#485f40",3.0)
    # Helical visible end, analytically drawn as shallow nested turns.
    point=roll_disk(40,77,19,14,math.radians(48))
    t.polygon([point(x*math.tau/28) for x in range(28)],"#c09f73")
    t.polygon([point(x*math.tau/28,.88) for x in range(28)],"#eee0b5")
    spiral=[point(theta,(.80-(.67*j/49))) for j,theta in enumerate([-0.45+j*math.tau*1.66/49 for j in range(50)])]
    t.line(spiral,"#966b47",3.0)
    t.line([point(-2.9+k*.12,.86) for k in range(13)],"#fff1c7",2.3)
    leaves(t)
    return t.finish()


def citrus():
    t=Tile()
    t.ellipse((18,88,111,108),"#1f2b24")
    # The coarse linen sack and distinct cinched lip; no modern zipper or writing.
    t.polygon([(36,38),(39,27),(33,18),(48,20),(56,17),(67,23),(80,20),(79,30),(74,40),(84,47),(91,60),(92,82),(84,95),(68,105),(45,106),(27,99),(19,85),(21,67),(28,53)],"#282b26")
    t.polygon([(37,38),(41,29),(37,22),(49,23),(56,20),(65,25),(77,23),(75,31),(70,41),(80,49),(88,62),(89,80),(81,93),(66,101),(44,102),(30,95),(23,83),(25,68),(32,53)],"#a46d4b")
    t.polygon([(40,40),(45,31),(41,25),(50,25),(56,22),(63,27),(72,25),(69,34),(66,40),(76,49),(81,62),(77,80),(64,89),(45,91),(29,84),(28,70),(34,56)],"#d4a96e")
    t.polygon([(35,55),(44,48),(58,46),(70,53),(74,64),(67,69),(54,67),(50,82),(38,83),(30,76)],"#e6bc7b")
    t.polygon([(70,52),(78,60),(86,74),(84,87),(74,96),(63,100),(46,100),(37,94),(65,90),(76,80),(80,68)],"#8d543c")
    t.line([(33,90),(45,95),(58,95),(70,92)],"#f0bd80",2.9)
    t.line([(47,24),(49,30),(49,37)],"#9a684d",2.4)
    t.line([(57,25),(57,32),(59,38)],"#946b4f",2.4)
    t.line([(68,28),(63,36),(63,39)],"#976d50",2.4)
    t.line([(35,40),(47,43),(61,43),(72,39)],"#354b42",6.4)
    t.line([(36,38),(47,41),(61,41),(72,38)],"#678177",2.3)
    t.line([(62,40),(73,38),(79,41),(80,47),(74,49),(69,44)],"#5a6e62",3.5)
    t.line([(67,43),(75,51),(82,53)],"#405e53",4.0)
    # Visible orange dried peel, as curled strips rather than a modern sliced fruit badge.
    # Use warm orange contrasts that separate from the burlap and remain distinguishable at 64 px.
    t.polygon([(75,77),(84,71),(97,71),(105,78),(105,87),(100,92),(91,92),(87,88),(91,81),(98,83),(98,79),(91,78),(85,82),(82,89),(84,95),(92,99),(103,97),(108,92),(113,95),(110,103),(103,108),(91,110),(78,105),(73,98),(71,88)],"#61362a")
    t.polygon([(76,79),(84,73),(97,73),(103,78),(103,86),(98,90),(91,90),(89,87),(92,82),(98,84),(99,80),(95,77),(89,78),(83,84),(81,91),(84,97),(94,101),(104,99),(109,94),(111,96),(108,102),(101,106),(91,108),(81,103),(76,97),(73,88)],"#d97837")
    t.line([(76,89),(79,82),(85,77),(93,75),(99,77)],"#f9b450",3.4)
    t.line([(85,99),(94,103),(103,102),(107,99)],"#f5a64a",3.3)
    t.polygon([(58,96),(65,89),(73,88),(80,93),(80,99),(75,104),(69,104),(67,100),(73,98),(73,95),(68,95),(64,100),(69,109),(65,112),(59,107)],"#7c4533")
    t.polygon([(60,97),(66,91),(73,90),(78,94),(77,99),(73,102),(70,101),(75,98),(74,95),(69,94),(65,99),(67,106),(64,109),(61,106)],"#e58b42")
    t.line([(61,101),(65,94),(72,92)],"#ffc15b",2.35)
    return t.finish()


def blp(im):
    """Opaque BLP1 / palette storage. 8 mips: 128 to 1, deterministic indices."""
    if im.mode!="RGB" or im.size!=MENU:
        raise ValueError("Supply art must be opaque, 128px square")
    index=im.quantize(colors=192,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    table=index.getpalette()
    table+=bytes(768-len(table))
    palette=bytes(k for r,g,b in zip(table[::3],table[1::3],table[2::3]) for k in (b,g,r,255))
    mips=[index.tobytes()]
    for size in (64,32,16,8,4,2,1):
        mips.append(im.resize((size,size),Image.Resampling.BOX).quantize(palette=index,dither=Image.Dither.NONE).tobytes())
    sizes,offsets=[],[]
    pointer=1180
    for data in mips:
        sizes.append(len(data))
        offsets.append(pointer)
        pointer+=len(data)
    return struct.pack("<4s38I",b"BLP1",1,0,128,128,5,1,*(offsets+[0]*8),*(sizes+[0]*8))+palette+b"".join(mips)


def read_baked(data,mip=1):
    """Read actual packed mip, not a PNG made from the vector master."""
    assert struct.unpack_from("<4s6I",data)==(b"BLP1",1,0,128,128,5,1)
    offsets=struct.unpack_from("<16I",data,28)
    sizes=struct.unpack_from("<16I",data,92)
    start=1180
    for off,size,side in zip(offsets,sizes,(128,64,32,16,8,4,2,1)):
        assert off==start and size==side*side
        start+=size
    assert start==len(data) and offsets[8:]==sizes[8:]==(0,)*8
    side=128>>mip
    pal=data[156:1180]
    code=data[offsets[mip]:offsets[mip]+sizes[mip]]
    im=Image.frombytes("P",(side,side),code)
    im.putpalette(bytes(k for at in range(0,len(pal),4) for k in (pal[at+2],pal[at+1],pal[at])))
    return im.convert("RGB")


def build(out):
    out.mkdir(exist_ok=True,parents=True)
    rows=[]
    preview=Image.new("RGB",(2*64,64),"#182222")
    for slot,(name,painter) in enumerate((("dressing",dressing),("citrus",citrus))):
        filename=f"satchel_supply_{name}.blp"
        data=blp(painter())
        path=out/filename
        path.write_bytes(data)
        with Image.open(path) as parsed:
            assert parsed.size==MENU and parsed.convert("RGB").tobytes()==read_baked(data,0).tobytes()
        played=read_baked(data,1)
        assert played.size==(64,64) and len(played.getcolors(4096) or ())>24
        played.save(out/f"{path.stem}_64.png")
        preview.paste(played,(slot*64,0))
        raw,label=NAME[name]
        rows.append(dict(raw=raw,design=label,file=filename,archivePath=PREFIX+filename,size=len(data),sha256=sha256(data).hexdigest(),
                         storedDimensions=[128,128],previewMipDimensions=[64,64],format="opaque Classic BLP1 palette, 8 mip levels"))
    preview.save(out/"satchel_supply_64.png")
    preview.resize((2*256,256),Image.Resampling.NEAREST).save(out/"satchel_supply_mip_contact.png")
    (out/"supply-icon-manifest.json").write_text(json.dumps({"schema":1,"assets":rows},indent=2)+"\n")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    build(parser.parse_args().output)
