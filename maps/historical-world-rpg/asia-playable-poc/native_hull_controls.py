"""Exact acquired-hull native command adapter shared by normal and proof builds."""
from original_vessels import _unit_rows, floating_types

HULLS_WITH_INVENTORY = frozenset((b"o001", b"o002"))
HULLS_WITHOUT_INVENTORY = frozenset((b"o003", b"o004", b"o008", b"h01T"))


def verify_acquired_hull_witness(units):
    # Relative to the starter's already installed native command. Exact
    # packed lists must match; an inherited default position remains unknown.
    allowed = HULLS_WITH_INVENTORY | HULLS_WITHOUT_INVENTORY
    rows = {raw: props for raw, _, props in _unit_rows(units, {b"uabi"}) if raw in allowed}
    if set(rows) != allowed or not allowed <= floating_types(units):
        raise ValueError("acquired hull class drift")
    for raw, props in rows.items():
        expected = b"A029,A008,S000,Slo3,Sdro" if raw in HULLS_WITH_INVENTORY else b"A029,S000,Slo3,Sdro"
        if props.get(b"uabi") != expected:
            raise ValueError("acquired hull ability list drift")


GLOBALS = b"    hashtable WC3PocNativeHullRegistry = null\n"

def wire_hull_source(script, adapter):
    def once(old, new):
        nonlocal script
        if script.count(old) != 1:
            raise ValueError("acquired hull insertion marker drift")
        script = script.replace(old, new, 1)
    hull_anchor = b"function WC3Poc_StarterHullCast takes nothing returns nothing"
    once(hull_anchor, adapter + b"\n" + hull_anchor)
    cast = b"        call WC3Poc_StarterHullAction(p, GetPlayerId(p), GetTriggerUnit())"
    once(cast, b"        if not WC3Poc_StarterHullAction(p, GetPlayerId(p), GetTriggerUnit()) then\n            call WC3Poc_NativeHullAction(p, GetPlayerId(p), GetTriggerUnit())\n        endif")
    select = b"                call WC3Poc_StarterSelectionLead(p, i, target)"
    once(select, select + b"\n                call WC3Poc_NativeHullAttach(p, i, target)")
    init = b"    set WC3PocWorldObject = InitHashtable()"
    once(init, init + b"\n    set WC3PocNativeHullRegistry = InitHashtable()")
    return script

def verify_hull_wiring(script):
    for marker in (GLOBALS.rstrip(), b"function WC3Poc_NativeHullCompatible takes",
                   b"function WC3Poc_NativeHullAttach takes", b"function WC3Poc_NativeHullAction takes",
                   b"call WC3Poc_NativeHullAction(p, GetPlayerId(p), GetTriggerUnit())",
                   b"call WC3Poc_NativeHullAttach(p, i, target)",
                   b"set WC3PocNativeHullRegistry = InitHashtable()"):
        if script.count(marker) != 1:
            raise ValueError("incomplete or duplicated acquired hull hook")
