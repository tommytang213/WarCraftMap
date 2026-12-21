"""Small period outfitter stall: visible cloth roof, counters, packs and baskets."""
from .make_landmarks import Mesh, ATLAS_PATH, mdx


def build_outfitter():
    mesh = Mesh("HarborOutfitter")
    mesh.box((-40,40,-29,25,0,3), "stone", "plinth")
    for x in (-34,34):
        for y in (-22,19):
            mesh.box((x-2,x+2,y-2,y+2,3,47), "woodedge")
    mesh.box((-35,35,16,21,3,41), "reed")
    mesh.box((-36,36,-24,-11,3,18), "wood", "woodedge")
    for a in range(-42,42,12):
        b=a+12
        mesh.poly(((a,-29,40),(b,-29,40),(b,25,49),(a,25,49)),
                  "jute" if a%24 == 6 else "redtile", (0,0,1))
        mesh.poly(((a,-29,34),(b,-29,34),(b,-29,40),(a,-29,40)),
                  "jute" if a%24 == 6 else "redtile", (0,-1,0))
    for x,y,z in ((-24,-17,18),(-9,-18,18),(8,-16,18)):
        mesh.box((x-5,x+5,y-4,y+4,z,z+7), "door", "jute")
        mesh.box((x-1,x+1,y-4,y+4,z+7,z+8), "tie")
    for x in (22,30):
        mesh.octagon(x,-16,[(18,4,4),(24,5,5),(27,4,4)],"reed","straw")
    return mdx(mesh)
