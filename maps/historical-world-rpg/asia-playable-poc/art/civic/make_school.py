"""Original harbor school exterior and its Warcraft import model."""
import argparse
import math
from pathlib import Path

import make_landmarks as shape


def academy():
    m = shape.Mesh("HarborSchool")
    m.box((-20,20,-19,19,0,3),"stone","plinth")
    m.box((-18,18,-15,16,3,6),"plinth")
    m.box((-16,16,12,15,6,28),"wall")
    for x in (-15,15):
        m.box((x-1.8,x+1.8,-13,-9,6,27),"woodedge")
        m.box((x-1.5,x+1.5,10,14,6,28),"woodedge")
        m.box((x-2.,x+2.,-14,15,25,28),"wood")
    for x, z in ((-11,13),(11,15)):
        m.box((x-4,x+4,9,12,9,z),"woodedge")
        for y in range(10,z,2):
            m.box((x-3.8,x+3.8,8.5,9.2,y,y+0.9),"reed")
    for x in (-11,11):
        m.box((x-3.5,x+3.5,-3,2,9,10.5),"wood","woodedge")
        m.box((x-2.5,x-1.4,-2,1,6,9),"wood")
        m.box((x+1.4,x+2.5,-2,1,6,9),"wood")
        m.box((x-2.2,x+0.7,-2,0,10.5,11.4),"reed")
    m.box((-8,8,-18,-13,3,5),"stone","plinth")
    m.box((-17,17,-14,15,27,29),"woodedge")
    shape.eaved_roof(m,20,((0,41),(5,38),(12,32),(18,28)),"tile","slate","ridge",0,5)
    # Small tablet under the eave, deliberately without generated text.
    m.box((-5,5,-14,-12.8,19,24),"woodedge")
    m.box((-3.8,3.8,-14.2,-14.01,20,23.2),"wall")
    return m


def build(out_dir):
    mesh = academy()
    _, lo, hi = mesh.extent()
    assert math.hypot(max(abs(lo[0]),abs(hi[0])),max(abs(lo[1]),abs(hi[1]))) <= 30
    out_dir.mkdir(exist_ok=True, parents=True)
    shape.ARCHIVE_MODELS[mesh.name] = "harbor_school.mdx"
    (out_dir/"harbor_school.mdx").write_bytes(shape.mdx(mesh))
    (out_dir/"harbor_school.mdl").write_text(shape.mdl(mesh), encoding="ascii")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    build(p.parse_args().output)
