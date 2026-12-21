"""Strict first world-integration bundle. Developer fixture controls never enter it."""
from authored_art import PREFIX
from satchel_item_catalog import GEAR

GEAR_ART = frozenset(PREFIX + "satchel_gear_" + art + ".blp" for _, art in GEAR.values())
SKINS = {1:set(range(1,5)), 2:set(range(1,10)), 3:set(range(1,7)), 4:set(range(1,12)), 5:set(range(2,7))}


def validate_art(assets, skins, *, supply_art=()):
    from collections import defaultdict
    roles = defaultdict(set)
    for group, role, _, _, _ in skins:
        roles[group].add(role)
    found = {key for key in assets if key.startswith(PREFIX+"satchel_")}
    if roles != SKINS or found != GEAR_ART.union(supply_art):
        raise ValueError("world gear needs a full world art build with only the twelve authored gear icons")


def omit(source, start, end, replacement=b""):
    if source.count(start) != 1 or source.count(end) != 1:
        raise ValueError("developer control exclusion witness changed")
    a=source.index(start)
    b=source.index(end)
    if b <= a:
        raise ValueError("developer control exclusion order changed")
    return source[:a]+replacement+source[b:]


def remove_test_custody(source):
    return omit(source, b"// Fixture-only issuance.", b"function WC3Poc_SatchelInit takes")


def remove_test_declarations(source):
    return omit(source, b"    integer array WC3PocSatchelIssued\n", b"    framehandle WC3PocSatchelUiRecover", b"    boolean WC3PocSatchelUiReady = false\n")


def remove_test_controls(satchel, gear):
    satchel=omit(satchel,
        b"    if source == WC3PocSatchelUiIssue",
        b'        if not WC3Poc_SatchelRecover',
        b"    if source == WC3PocSatchelUiRecover then\n")
    issue_create=b'    set WC3PocSatchelUiIssue = BlzCreateFrame("ScriptDialogButton", root, 0, 6800)\n'
    issue_check=b"WC3PocSatchelUiIssue == null or "
    issue_hide=b"    call BlzFrameSetVisible(WC3PocSatchelUiIssue, false)\n"
    if satchel.count(issue_create) != 1 or satchel.count(issue_check) != 1 or gear.count(issue_hide) != 1:
        raise ValueError("developer button initialization witness changed")
    satchel=omit(satchel.replace(issue_create,b"").replace(issue_check,b""),
        b"    call BlzFrameSetAbsPoint(WC3PocSatchelUiIssue",
        b"    call BlzFrameSetAbsPoint(WC3PocSatchelUiRecover")
    satchel=satchel.replace(b'"Recover fixture item"',b'"Recover an abandoned piece"')
    return satchel, gear.replace(issue_hide,b"")
