"""Package only verified original art from a declared, sealed local bundle."""
import json
from pathlib import Path
import re

from import_pack import PATH, digest
from skin_bindings import build_catalog, texture_paths

PREFIX = "war3mapImported\\HarborTrials\\"
LEAF = re.compile(r"[a-z0-9_-]{1,40}\.(mdx|blp)\Z")


def load_bundle(manifest: Path):
    root = manifest.resolve().parent
    doc = json.loads(manifest.read_text(encoding="utf-8"))
    if set(doc) != {"schema", "files", "bindings"} or doc["schema"] != 1:
        raise ValueError("invalid authored asset manifest")
    assets = {}
    for row in doc["files"]:
        if set(row) != {"file", "sha256"} or not LEAF.fullmatch(row["file"]):
            raise ValueError("unexpected authored asset path")
        path = root / "assets" / row["file"]
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError("asset paths must be real authored files")
        data = path.read_bytes()
        internal = PREFIX + row["file"]
        if internal in assets or len(data) > 8*1024**2 or digest(data) != row["sha256"]:
            raise ValueError("duplicate or incorrectly pinned art")
        assets[internal] = data
    for name, data in assets.items():
        if name.endswith(".mdx"):
            for texture in texture_paths(data):
                if (not PATH.fullmatch(texture) or texture not in assets
                        or assets[texture][:4] not in (b"BLP1",b"BLP2")):
                    raise ValueError(f"model depends on absent imported texture: {name}")
    catalog = build_catalog({k:{int(i):v for i,v in b.items()}
                             for k,b in doc["bindings"].items()}, assets)
    return assets, catalog


def patch_service_art(source, skins, assets):
    marker = b"    // @WORLD_SERVICE_ART@"
    if source.count(marker) != 1:
        raise ValueError("world service art insertion is ambiguous")
    rows = []
    if all(PREFIX + name in assets for name in ("pearl_river_granary.mdx", "night_register_signal_station.mdx")):
        rows.append("    set WC3PocWorldLandmarkArt = true")
    for group, role, _, raw, _ in skins:
        if group == 4:
            rows.append(f"    set WC3PocWorldNpcSkin[{role}] = '{raw}'")
        elif group == 5:
            rows.append(f"    set WC3PocWorldSkin[{role}] = '{raw}'")
    return source.replace(marker, "\n".join(rows).encode("ascii"), 1)
