"""Add a native equipment action inside the inherited captain's logbook."""
import re

ABILITY_DATA = "Units\\AbilityData.slk"
ABILITY_FUNC = "Units\\HumanAbilityFunc.txt"
NATIVE_MEMBERS = (ABILITY_DATA, ABILITY_FUNC)
BOOK_ABILITIES = b'A03L,A05Q,A079,A05K,A054,A03F'
ALT_BOOK_ABILITIES = b"A03L,A05Q,A079,A05K,A054,A01X"
ACTION = b"ZQ01"


def extend_captain_logbook(data, profiles):
    """Preserve every existing order, spellbook item and slot, then add one action."""
    if any(action in data or b"[" + action + b"]" in profiles for action in (ACTION, b"ZQ02")):
        raise ValueError("captain equipment action already exists")
    header = re.search(rb"(?m)^B;X87;Y([0-9]+);D0$", data)
    if not header or not data.endswith(b"\nE"):
        raise ValueError("unexpected inherited ability table")
    for raw, previous in ((b"A03Z", BOOK_ABILITIES), (b"A07O", ALT_BOOK_ABILITIES)):
        book = re.search(rb'(?m)^C;X1;Y[0-9]+;K"' + raw + rb'"\n(?:(?!C;X1;Y)[^\n]*\n)+', data)
        if not book or book[0].count(b'C;X16;K"' + previous + b'"') != 1 or b'C;X2;K"Aspb"' not in book[0]:
            raise ValueError("inherited captain logbook witness changed")
        profile = list(re.finditer(rb"(?ms)^\[" + raw + rb"\]\n.*?(?=^\[|\Z)", profiles))
        if len(profile) != 1:
            raise ValueError("inherited captain logbook profile missing")
        profile = profile[0]
        # The existing spellbook is still in the same native button and keeps
        # its original key. Give the first selection a truthful visible clue.
        old_tip = "Tip=航海日志(|cffffcc00C|r)".encode()
        part = profile[0]
        if part.count(old_tip) != 1:
            raise ValueError("inherited logbook tooltip witness changed")
        part = part.replace(old_tip, "Tip=航海日誌與行裝(|cffffcc00C|r)".encode(), 1)
        part, n = re.subn(rb"(?m)^Ubertip=[^\r\n]+$", "Ubertip=原有的船長技能照常使用；也可在此查看物品、背包和裝備。".encode(), part)
        if n != 1:
            raise ValueError("inherited logbook help witness changed")
        profiles = profiles[:profile.start()] + part + profiles[profile.end():]
        data = data[:book.start()] + book[0].replace(previous, previous+b","+ACTION,1) + data[book.end():]
    # Append a level-1 visible, instant, no-target Channel order. Data fields
    # are the optimized classic SLK columns; no inherited row is repurposed.
    rows = int(header[1])
    last = max(map(int,re.findall(rb"(?m)^C;X1;Y(\d+);", data)))
    if last != rows:
        raise ValueError("ability table row extent does not match occupied rows")
    data = data[:header.start(1)] + str(rows+2).encode() + data[header.end(1):]
    row = (b'C;X1;Y%d;K"ZQ01"\n' % (rows+1) +
           b'C;X2;K"ANcl"\nC;X4;K1\nC;X8;K"_"\nC;X16;K0\n'
           b'C;X17;K0\nC;X18;K1\nC;X19;K0\nC;X20;K0\nC;X21;K"channel"\n'
           b'C;X28;K"_"\nC;X48;K"_"\nC;X68;K"_"\n')
    hull = row.replace(b'Y%d;K"ZQ01"' % (rows+1), b'Y%d;K"ZQ02"' % (rows+2), 1)
    data = data[:-1] + row + hull + b"E"
    new_profile = ('\n[ZQ01]\nName=行裝與裝備\nButtonpos=3,1\n'
                   'Art=ReplaceableTextures\\CommandButtons\\BTNPackBeast.blp\n'
                   'Tip=查看船長的行裝與裝備\n'
                   'Ubertip=查看這位船長的物品、背包及已穿戴的裝備。\n').encode("utf-8")
    ship_profile = ('\n[ZQ02]\nName=船況與載貨\nButtonpos=3,2\n'
                    'Art=ReplaceableTextures\\CommandButtons\\BTNSpy.blp\n'
                    'Tip=查看本船的船況與載貨\n'
                    'Ubertip=查看這艘船的船身和實際載貨。靠泊後，可使用本船的船塢服務。\n').encode("utf-8")
    return {ABILITY_DATA: data, ABILITY_FUNC: profiles + new_profile + ship_profile}


def verify_starter_actions(data, profiles, units):
    """Audit packed native action data; this does not exercise the game UI."""
    from original_vessels import _unit_rows

    def profile(raw):
        blocks = re.findall(rb"(?ms)^\[" + raw + rb"\]\n(.*?)(?=^\[|\Z)", profiles)
        if len(blocks) != 1:
            raise ValueError("missing or ambiguous starter action profile")
        return blocks[0]

    for raw, pos in ((b"ZQ01", b"3,1"), (b"ZQ02", b"3,2")):
        rows = re.findall(rb'(?m)^C;X1;Y[0-9]+;K"' + raw + rb'"\n((?:C;X(?!1;)[^\n]*\n)+)', data)
        expected = {b"2": b'"ANcl"', b"4": b"1", b"16": b"0", b"17": b"0",
                    b"18": b"1", b"19": b"0", b"20": b"0", b"21": b'"channel"'}
        if len(rows) != 1 or any(re.findall(rb"(?m)^C;X" + key + rb";K([^\r\n]+)$", rows[0]) != [value]
                                  for key, value in expected.items()):
            raise ValueError("starter action is not the expected visible no-target order")
        if re.findall(rb"(?m)^Buttonpos=([^\r\n]+)$", profile(raw)) != [pos]:
            raise ValueError("starter action moved from its reviewed slot")
    for book, actions in ((b"A03Z", BOOK_ABILITIES), (b"A07O", ALT_BOOK_ABILITIES)):
        book_rows = re.findall(rb'(?m)^C;X1;Y[0-9]+;K"' + book + rb'"\n((?:C;X(?!1;)[^\n]*\n)+)', data)
        if len(book_rows) != 1 or (b'C;X16;K"' + actions + b',ZQ01"') not in book_rows[0].splitlines():
            raise ValueError("inherited logbook actions no longer match")
        for previous in actions.split(b","):
            if b"Buttonpos=3,1" in profile(previous).splitlines():
                raise ValueError("new equipment action would cover an inherited logbook action")

    bodies = {raw: props for raw, _, props in _unit_rows(units, {b"uabi"}) if raw in (b"o005", b"h003")}
    if len(bodies) != 2 or any(props.get(b"uabi") != b"A029,A008,S000,Slo3,Sdro" for props in bodies.values()):
        raise ValueError("original hull ability list changed")
    if any(b"Buttonpos=3,2" in profile(a).splitlines() for a in (b"A029", b"A008", b"S000", b"Slo3", b"Sdro")):
        raise ValueError("new hull action would cover an inherited ship action")
    return {"captainLogbookTypes": 2, "starterHullTypes": 2, "checkedNativeActionDefinitions": 2}
