"""Correct witnessed local terminology in a private derivative, never the base archive."""
from __future__ import annotations


def localize_legacy_unit_text(units: bytes) -> bytes:
    # Anchor the unit extended tooltip string field. Both renderings
    # occupy the same byte width; metadata, rawcodes, terminators all stay put.
    old = b"utub\x03\0\0\0" + "可以治愈".encode()
    new = old.replace("治愈".encode(), "治癒".encode())
    if len(old) != len(new) or units.count(old) != 1:
        raise ValueError("original unit description boundary/witness changed")
    return units.replace(old, new, 1)


LEGACY_UPGRADE_TEXT = r"Units\HumanUpgradeFunc.txt"

# These catalog IDs are the exact original paid research and military-tradition
# tracks. Do not change data, requirements, stock abilities, or button positions.
_UPGRADE_HK = {
    "R000": ("步卒武器", "提高步卒的攻擊力。"),
    "R001": ("射手武器", "提高射手的攻擊力。"),
    "R002": ("虎賁護甲", "提高適用部隊的護甲。"),
    "R003": ("騎兵武器", "提高近戰騎兵的攻擊力。"),
    "R004": ("戰艦裝甲", "加固適用戰艦並提高其生命值。"),
    "R007": ("建築工藝", "加固適用建築。"),
    "R008": ("補給強化", "提高適用士兵的生命值。另可令不足 5 份口糧的部隊從每批米糧取得 6 份口糧，上限仍為 10 份。"),
    "R009": ("火炮鑄造", "提高佛郎機炮和投石車的攻擊力。"),
    "R00A": ("箭塔火力", "提高適用防禦塔的攻擊力。"),
    "R00B": ("戰艦炮手", "縮短適用戰艦的攻擊間隔。"),
    "R00C": ("精銳騎兵", "軍事傳統：提高適用騎兵的作戰能力。"),
    "R00D": ("精銳射手", "軍事傳統：提高適用射手的作戰能力。"),
    "R00E": ("精銳步兵", "軍事傳統：提高適用步兵的作戰能力。"),
    "R00F": ("精銳戰艦", "軍事傳統：提高適用戰艦的作戰能力。"),
}


def localize_legacy_upgrade_text(data: bytes) -> bytes:
    """Localize only the scoped name and tooltip entries in the pinned base."""
    result = []
    section = None
    seen = set()
    for line in data.decode("utf-8").splitlines(keepends=True):
        content = line.rstrip("\r\n")
        if content.startswith("[") and content.endswith("]"):
            section = content[1:-1]
        if "=" in content:
            key, original = content.split("=", 1)
            if section in _UPGRADE_HK and key in {"Name", "Tip", "Ubertip"}:
                pair = section, key
                if pair in seen or len(original.split(",")) != 8 or not all(original.split(",")):
                    raise ValueError("original research text field or level count changed")
                seen.add(pair)
                label, description = _UPGRADE_HK[section]
                if key == "Ubertip":
                    localized = [description] * 8
                else:
                    prefix = "研究" if key == "Tip" and int(section[-1], 16) < 12 else ""
                    localized = [f"{prefix}{label}（第 {level} 級）" for level in range(1, 9)]
                line = key + "=" + ",".join(localized) + line[len(content):]
        result.append(line)
    if seen != {(code, field) for code in _UPGRADE_HK for field in ("Name", "Tip", "Ubertip")}:
        raise ValueError("missing original research text fields")
    return "".join(result).encode("utf-8")
