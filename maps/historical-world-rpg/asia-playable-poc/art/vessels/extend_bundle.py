"""Extend a private authored-art bundle with verified authored models."""
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
import sys

HULLS = {1: "coastal_packet", 2: "harbor_escort", 3: "ocean_merchant_junk"}

def extend(existing: Path, generated: Path, target: Path, *, family="ship", additions=HULLS, expected=range(1, 7)) -> Path:
    from authored_art import load_bundle
    load_bundle(existing)
    manifest = json.loads(existing.read_text(encoding="utf-8"))
    names = {row["file"] for row in manifest["files"]}
    bound = manifest["bindings"][family]
    if any(str(slot) in bound for slot in additions):
        raise ValueError("the input bundle already defines one of the new art roles")
    target.mkdir()
    assets = target / "assets"
    assets.mkdir()
    for name in names:
        copyfile(existing.parent / "assets" / name, assets / name)
    for slot, stem in additions.items():
        for ext in (".mdx", ".blp"):
            name = stem + ext
            if name in names:
                raise ValueError("refusing to replace a preexisting original art asset")
            data = (generated / name).read_bytes()
            (assets / name).write_bytes(data)
            manifest["files"].append({"file": name, "sha256": sha256(data).hexdigest()})
        bound[str(slot)] = "war3mapImported\\HarborTrials\\" + stem + ".mdx"
    manifest["files"].sort(key=lambda row: row["file"])
    manifest["bindings"][family] = dict(sorted(bound.items()))
    result = target / "manifest.json"
    result.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    loaded = load_bundle(result)
    from skin_bindings import GROUPS
    if {role for group, role, *_ in loaded[1] if group == GROUPS[family][0]} != set(expected):
        raise ValueError("the role group does not have the expected model bindings")
    return result

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    if len(sys.argv) != 4:
        raise SystemExit("usage: extend_bundle.py prior/manifest.json generated-hulls-directory new-bundle-directory")
    print(extend(*(Path(arg) for arg in sys.argv[1:])))
