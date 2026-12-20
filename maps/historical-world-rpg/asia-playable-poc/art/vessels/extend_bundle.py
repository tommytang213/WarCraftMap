"""Extend a private authored-art bundle with the 3 commissioned hulls."""
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
import sys

HULLS = {1: "coastal_packet", 2: "harbor_escort", 3: "ocean_merchant_junk"}

def extend(existing: Path, generated: Path, target: Path) -> Path:
    from authored_art import load_bundle
    load_bundle(existing)
    manifest = json.loads(existing.read_text(encoding="utf-8"))
    names = {row["file"] for row in manifest["files"]}
    ship = manifest["bindings"]["ship"]
    if any(str(slot) in ship for slot in HULLS):
        raise ValueError("the input bundle already defines the commissioned hulls")
    target.mkdir()
    assets = target / "assets"
    assets.mkdir()
    for name in names:
        copyfile(existing.parent / "assets" / name, assets / name)
    for slot, stem in HULLS.items():
        for ext in (".mdx", ".blp"):
            name = stem + ext
            if name in names:
                raise ValueError("refusing to replace a preexisting original art asset")
            data = (generated / name).read_bytes()
            (assets / name).write_bytes(data)
            manifest["files"].append({"file": name, "sha256": sha256(data).hexdigest()})
        ship[str(slot)] = "war3mapImported\\HarborTrials\\" + stem + ".mdx"
    manifest["files"].sort(key=lambda row: row["file"])
    manifest["bindings"]["ship"] = dict(sorted(ship.items()))
    result = target / "manifest.json"
    result.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    loaded = load_bundle(result)
    if {role for group, role, *_ in loaded[1] if group == 3} != set(range(1, 7)):
        raise ValueError("commissioned fleet does not have all 6 model bindings")
    return result

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if len(sys.argv) != 4:
        raise SystemExit("usage: extend_bundle.py prior/manifest.json generated-hulls-directory new-bundle-directory")
    print(extend(*(Path(arg) for arg in sys.argv[1:])))
