"""Draw and pack 3 original Classic-facing inventory icons; requires Pillow."""
from pathlib import Path
import argparse
import struct
from PIL import Image, ImageDraw

PALETTE=((27,38,36),(48,65,55),(129,120,79),(227,208,154),(106,72,53),
         (156,103,64),(219,155,89),(111,52,38),(189,77,51),(39,89,93),
         (90,145,135),(249,219,168),(119,81,61),(18,27,28))


def icon(variant):
    im=Image.new("RGB",(512,512),PALETTE[0])
    d=ImageDraw.Draw(im)
    def poly(points, color):
        d.polygon([(x*4,y*4) for x,y in points], fill=PALETTE[color])
    def line(points,color,w):
        d.line([(x*4,y*4) for x,y in points],fill=PALETTE[color],width=w*4,joint="curve")
    def roundrect(x,y,w,h,r,c):
        d.rounded_rectangle((x*4,y*4,(x+w)*4,(y+h)*4),r*4,fill=PALETTE[c])

    roundrect(3,3,121,121,15,2);roundrect(6,6,115,115,13,13);roundrect(10,10,107,107,10,1)
    if variant=="document":
        poly([(21,37),(80,26),(109,49),(109,91),(48,106),(21,81)],13)
        poly([(19,78),(75,65),(101,84),(45,100),(19,92)],3)
        poly([(19,35),(76,21),(101,42),(101,82),(44,96),(19,78)],9)
        poly([(19,35),(76,21),(101,42),(44,58)],10)
        line([(23,37),(44,56),(44,92)],13,4)
        poly([(61,60),(77,56),(86,63),(70,67)],11)
        roundrect(64,74,10,8,1,8);roundrect(78,70,10,8,1,8)
        line([(27,56),(38,65)],3,2);line([(27,66),(38,73)],3,2)
    elif variant=="writ":
        poly([(16,48),(72,19),(110,41),(104,78),(48,111),(17,91)],13)
        poly([(13,42),(68,15),(107,32),(104,71),(47,105),(13,85)],3)
        poly([(68,15),(85,25),(106,31),(88,40)],11)
        for s in (0,9,18):
            line([(25,60+s),(44,51+s),(67,41+s),(83,39+s)],2,2)
        line([(85,53),(92,68),(87,77)],7,5)
        roundrect(74,66,23,20,8,7);roundrect(77,68,15,13,5,8)
    else:
        line([(77,20),(76,13),(83,9),(92,15),(91,30),(84,41)],11,4)
        poly([(36,24),(87,39),(95,50),(82,106),(66,113),(19,97),(30,33)],13)
        poly([(33,24),(84,39),(91,48),(78,103),(64,109),(18,92),(29,32)],4)
        poly([(36,28),(79,42),(84,50),(72,97),(64,103),(24,89)],5)
        line([(32,51),(73,64)],12,3);line([(29,63),(66,75)],12,3)
        roundrect(73,43,10,10,5,13)
        line([(81,47),(90,29),(90,18),(83,12)],3,3)
        poly([(42,73),(53,77),(49,89),(38,85)],8)
    return im.resize((128,128), Image.Resampling.LANCZOS)


def blp(im):
    indexed=im.quantize(colors=192)
    colors=indexed.getpalette()
    colors=colors+[0]*(768-len(colors))
    palette=bytes(c for n in range(0,768,3) for c in (colors[n+2],colors[n+1],colors[n],255))
    mips=[indexed.tobytes()]
    for side in (64,32,16,8,4,2,1):
        mips.append(im.resize((side,side),Image.Resampling.BOX).quantize(palette=indexed,dither=Image.Dither.NONE).tobytes())
    i=1180
    offsets=[]
    for b in mips:
        offsets.append(i);i+=len(b)
    return struct.pack("<4s38I",b"BLP1",1,0,128,128,5,1,*(offsets+[0]*8),*([len(b) for b in mips]+[0]*8))+palette+b"".join(mips)


def build(out):
    out.mkdir(exist_ok=True,parents=True)
    for name in ("document","writ","token"):
        dst=out/f"satchel_{name}.blp"
        dst.write_bytes(blp(icon(name)))
        with Image.open(dst) as rendered:
            assert rendered.size==(128,128)
            rendered.load()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("output",type=Path)
    build(p.parse_args().output)
