"""Localize authored JASS text without translating command or native-order tokens."""
import json
import re
from pathlib import Path

TOKEN = re.compile(r'"((?:[^"\\\r\n]|\\.)*)"')
COMMAND = re.compile(r"(?:^|\s)(?:if|elseif|exitwhen)\s")
PRIVATE_BUILD_TOKENS = frozenset({"@@ORIGINAL_DISCOVERY_2@@", "@@ORIGINAL_DISCOVERY_3@@", ".blp"} |
                                 {f"@@ORIGINAL_QUEST_{n}@@" for n in range(4, 10)})
COMMAND_FRAGMENTS = frozenset({"assault", "relief"})  # Appended to -company in help text.
NATIVE = re.compile(r"\b(?:TriggerRegisterPlayerChatEvent|Issue\w*Order|OrderId|ExecuteFunc|Preload|BlzCreateFrame(?:ByType)?|BlzFrameSetTexture|WC3Poc_InvViewArt|DialogSetMessageInternal)\s*\(")


def read_catalog(path: Path):
    def pairs(entries):
        unique = dict(entries)
        if len(unique) != len(entries):
            raise ValueError("duplicate TC translation key")
        return unique

    translations = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)
    if not isinstance(translations, dict):
        raise ValueError("TC catalog must be an object")
    for key, value in translations.items():
        if (not key or not isinstance(value, str) or
                any(ord(c) < 32 or c in '"\\' for c in value) or
                len(value.encode("utf-8")) > 950 or not re.search(r"[\u3400-\u9fff]", value)):
            raise ValueError(f"invalid localized text for {key!r}")
        if key.count("|") != value.count("|"):
            raise ValueError(f"JASS display separators differ for {key!r}")
    return translations


def localize(authored_jass: bytes, translations: dict[str, str]):
    source = authored_jass.decode("ascii")
    used, visible = set(), set()
    protected = set(COMMAND_FRAGMENTS | PRIVATE_BUILD_TOKENS)
    for line in source.splitlines():
        code = line.lstrip()
        if code.startswith("//"):
            continue
        token = re.search(r'WC3Poc_InvViewText\("([A-Za-z0-9_-]+)"', code)
        if token:
            protected.add(token[1])
        outside_text = TOKEN.sub('""', code)
        if COMMAND.search(outside_text) or NATIVE.search(outside_text):
            protected.update(TOKEN.findall(code))
    overlap = protected.intersection(translations)
    if overlap:
        raise ValueError(f"attempt to translate runtime tokens: {sorted(overlap)}")

    def rewrite(m):
        key = m[1]
        if "\\" in key:
            return m[0]
        if key not in protected and re.search(r"[A-Za-z]", key):
            visible.add(key)
        if key not in translations:
            return m[0]
        used.add(key)
        return f'"{translations[key]}"'

    localized = []
    for line in source.splitlines(keepends=True):
        localized.append(line if line.lstrip().startswith("//") else TOKEN.sub(rewrite, line))
    if used != translations.keys():
        raise ValueError(f"TC translation keys not found: {sorted(translations.keys() - used)}")
    return "".join(localized).encode("utf-8"), sorted(visible - used)
