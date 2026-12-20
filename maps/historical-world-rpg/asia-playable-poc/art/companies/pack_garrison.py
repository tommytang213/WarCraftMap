"""Encode the original garrison companies and check their binary readback."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

from PIL import Image

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parents[1] / "vessels")]
from classic_model import blp1, mdx
from extend_bundle import extend
from skin_bindings import texture_paths

COMPANIES = {1: "TownGuard", 2: "HarborBowmen", 3: "RoadLancers"}


def encode(root: Path) -> dict:
    result = {}
    for role, key in COMPANIES.items():
        stem = key.lower()
        source = json.loads((root / (key + ".json")).read_text(encoding="utf-8"))
        data = mdx(source)
        tex = blp1(root / (key + ".ppm"))
        assert texture_paths(data) == ("war3mapImported\\HarborTrials\\" + stem + ".blp",)
        tags = {}
        start = 4
        while start < len(data):
            tag, count = struct.unpack_from("<4sI", data, start)
            assert tag not in tags and 0 < count <= len(data) - start - 8
            tags[tag] = data[start+8:start+8+count]
            start += 8 + count
        assert start == len(data) and list(tags) == [
            b"VERS", b"MODL", b"SEQS", b"MTLS", b"TEXS", b"GEOS", b"BONE", b"ATCH", b"PIVT"]
        assert len(tags[b"SEQS"]) == 5 * 132
        assert [tags[b"SEQS"][pos:pos+80].split(b"\0", 1)[0] for pos in range(0, 5*132, 132)] == [
            b"Stand", b"Walk", b"Attack", b"Spell", b"Death"]
        bones = 14 if role == 3 else 8
        assert len(tags[b"PIVT"]) == (bones + 6) * 12 and len(tags[b"ATCH"]) == 6 * 364
        assert len(source["bones"]) == bones
        for ext, body in ((".mdx", data), (".blp", tex)):
            (root / (stem + ext)).write_bytes(body)
        with Image.open(root / (stem + ".blp")) as coded, Image.open(root / (key + ".ppm")) as ppm:
            assert coded.convert("RGB").tobytes() == ppm.convert("RGB").tobytes()
        assert (root / (stem + ".mdx")).read_bytes() == mdx(source)
        result[stem] = {"triangles": len(source["geosets"][0]["triangles"]), "bones": bones, "mdx":sha256(data).hexdigest(), "blp":sha256(tex).hexdigest()}
    assert len({r["mdx"] for r in result.values()}) == len(COMPANIES)
    assert len({r["blp"] for r in result.values()}) == len(COMPANIES)
    return result


if __name__ == "__main__":
    old, root, out = map(Path, sys.argv[1:])
    print(json.dumps(encode(root), indent=2))
    print(extend(old, root, out, family="company", additions={k:v.lower() for k,v in COMPANIES.items()}, expected=range(1,10)))
