"""Original compact watch post for company and companion muster."""
import argparse
import math
from pathlib import Path
import make_landmarks as shape


def watch_post():
    mesh=shape.Mesh("HarborMuster")
    mesh.box((-15,15,-13,13,0,2),"stone","plinth")
    mesh.box((-13,13,-11,11,2,4),"plinth")
    mesh.box((-12,4,8,11,4,18),"wall")
    for x in (-11,3,11):
        mesh.box((x-1,x+1,-9,-7,4,21),"woodedge")
        mesh.box((x-1,x+1,8,10,4,21),"woodedge")
    mesh.box((-12,11,-9,11,19,21),"wood")
    shape.eaved_roof(mesh,14,((0,26),(6,23),(12,20)),"reed","woodedge","ridge",0,3)
    mesh.box((-12,-3,-10,-7,8,10),"woodedge")
    for x in (-10,-5):
        mesh.box((x-0.6,x+0.6,-10,-8,4,8),"wood")
    mesh.box((9,10,-13,-12,2,29),"woodedge")
    mesh.poly(((10,-12.4,28),(15,-12.4,25),(10,-12.4,22)),"tie",(0,-1,0))
    mesh.poly(((10,-12.4,22),(15,-12.4,25),(10,-12.4,28)),"tie",(0,1,0))
    return mesh


def build(out_dir):
    mesh=watch_post()
    _,lo,hi=mesh.extent()
    assert math.hypot(max(abs(lo[0]),abs(hi[0])),max(abs(lo[1]),abs(hi[1]))) <=21
    out_dir.mkdir(exist_ok=True,parents=True)
    shape.ARCHIVE_MODELS[mesh.name]="harbor_muster.mdx"
    (out_dir/"harbor_muster.mdx").write_bytes(shape.mdx(mesh))
    (out_dir/"harbor_muster.mdl").write_text(shape.mdl(mesh),encoding="ascii")


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    build(cli.parse_args().output)
