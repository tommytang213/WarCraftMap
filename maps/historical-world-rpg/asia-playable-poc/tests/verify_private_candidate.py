#!/usr/bin/env python3
"""Read-only developer smoke: verify the exact private W3X, not native gameplay."""
import argparse
from array import array
from collections import deque
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / "_shared" / "tooling"))
from warcraft_campaign import MpqReader

sys.path.insert(0, str(HERE))
from original_captain import NATIVE_MEMBERS, verify_starter_actions
from legacy_locale_hk import (LEGACY_ITEM_TEXT, LEGACY_NEUTRAL_ABILITY_TEXT,
                             localize_legacy_ability_text, localize_legacy_item_text,
                             verify_item_profile_scope)
from original_vessels import _unit_rows
from authored_art import PREFIX
from art.civic.make_outfitter import build_outfitter
from skin_bindings import build_catalog
from service_catalog import OUTFITTERS
from original_yards import YARDS
from build import BASE_SHA, MAP_NAME, verify_legacy_timber_items, record_legacy_wood_delivery
from supplies_codegen import compile_supplies
from jass_order import verify_order
from satchel_item_catalog import read_gear_catalog


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def terrain(w3e, wpm):
    require(w3e[:8] == b"W3E!" + struct.pack("<I", 11), "unsupported W3E header")
    require(wpm[:8] == b"MP3W" + bytes(4), "unsupported WPM header")
    ground, = struct.unpack_from("<I", w3e, 13)
    require(1 <= ground <= 16, "invalid W3E ground palette")
    offset = 17 + ground * 4
    cliffs, = struct.unpack_from("<I", w3e, offset)
    require(cliffs <= 16, "invalid W3E cliff palette")
    offset += 4 + cliffs * 4
    tw, th, ox, oy = struct.unpack_from("<IIff", w3e, offset)
    pw, ph = struct.unpack_from("<II", wpm, 8)
    require(tw >= 3 and th >= 3 and len(w3e) == offset + 16 + tw * th * 7,
            "invalid W3E grid")
    require(math.isfinite(ox) and math.isfinite(oy), "invalid W3E origin")
    require((pw, ph) == ((tw - 1) * 4, (th - 1) * 4) and len(wpm) == 16 + pw * ph,
            "WPM grid doesn't match W3E")
    return pw, ph, ox, oy, tw, offset+16


def water_corridor(width, height, pathing, water_center):
    """Build the conservative 3-cell-wide static water mask."""
    width3 = lambda x: pathing[x-1] | pathing[x] | pathing[x+1]
    clear = bytearray(width * height)
    for y in range(1, height-1):
        for x in range(1, width-1):
            k = y * width + x
            if (width3(k-width) | width3(k) | width3(k+width)) & 0x40 == 0 and water_center(x, y):
                clear[k] = 1
    return clear


def water_steps(width, clear, source, target):
    """Find an orthogonal static corridor length, not a Warcraft path estimate."""
    if not clear[source] or not clear[target]:
        return None
    distance = array("i", [-1]) * len(clear)
    distance[source] = 0
    work = deque([source])
    while work:
        current = work.popleft()
        if current == target:
            return distance[current]
        for neighbor in (current-width, current-1, current+1, current+width):
            if clear[neighbor] and distance[neighbor] < 0:
                distance[neighbor] = distance[current] + 1
                work.append(neighbor)
    return None


def connected_moorings(width, height, pathing, water_center, points, *, corridor=None):
    """Count destinations reachable by a 3-cell-wide, orthogonal static water route."""
    clear = corridor if corridor is not None else water_corridor(width, height, pathing, water_center)
    targets = {y*width + x for x, y in points}
    if not targets:
        return 0
    root = min(targets)
    if not clear[root]:
        return 0
    seen = bytearray(len(clear))
    seen[root] = 1
    work = deque([root])
    hits = 0
    while work and hits < len(targets):
        k = work.popleft()
        hits += k in targets
        for neighbor in (k-width, k-1, k+1, k+width):
            if clear[neighbor] and not seen[neighbor]:
                seen[neighbor] = 1
                work.append(neighbor)
    return hits


def land_front_reachable(start, post, clear, max_steps=15):
    """Short orthogonal route on clear dry cells; no diagonal corner cuts."""
    if not clear(*start) or not clear(*post):
        return False
    work = deque([(start, 0)])
    seen = {start}
    while work:
        (x, y), step = work.popleft()
        if (x, y) == post:
            return True
        if step >= max_steps:
            continue
        for cell in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if cell not in seen and clear(*cell):
                seen.add(cell)
                work.append((cell, step+1))
    return False


def verify_no_expansion_modal(war3map_j: bytes):
    """Reject native modal display reachable from any Harbor Trials function."""
    source = war3map_j.decode("utf-8-sig", errors="replace")
    functions = dict(re.findall(r"(?m)^function\s+(\w+)\s+takes[^\n]*\n(.*?)^endfunction\b",
                                source, flags=re.S))
    if "WC3Poc_UiDisplay" not in functions or "WC3Poc_HarborButtonClick" not in functions:
        raise ValueError("missing nonmodal Harbor Trials panel")
    native = {"DialogDisplay", "DialogDisplayBJ", "DialogDisplayForPlayer", "DialogDisplayForPlayerBJ"}
    calls = {}
    for name, body in functions.items():
        body = re.sub(r'"(?:[^"\\]|\\.)*"|//[^\n]*', "", body)
        calls[name] = set(re.findall(r'\b(\w+)\s*\(', body)) | set(re.findall(r"\bfunction\s+(\w+)", body))
    # This adapter is still used by the inherited original entry point.
    # It is never a root for the expansion, but following an expansion
    # control into it will still fail the check below.
    inherited = {"WC3Poc_OpenOriginalDiplomacy"}
    queue = [name for name in functions if name.startswith("WC3Poc_") and name not in inherited]
    seen = set(queue)
    for name in queue:
        if calls[name] & native:
            raise ValueError(f"expansion native modal path: {name}")
        for dependency in calls[name] & functions.keys() - seen:
            seen.add(dependency)
            queue.append(dependency)


def verify_world_entry_points(jass):
    """Check the actual world-gear archive; do not infer rendered controls."""
    require(not re.search(rb"(?m)^\s*set\s+WC3PocHarborButton\s*=\s*(?!null\b)\w", jass)
            and not re.search(rb"\bfunction\s+WC3Poc_HarborButtonClick\s*\)", jass),
            "global Harbor launcher is still installed")
    require(b"WC3Poc_NativeServiceSetup" not in jass,
            "unverified native shop fixture is installed")
    functions = dict(re.findall(rb"(?ms)^function\s+(\w+)\s+takes[^\n]*\n(.*?)^endfunction\b", jass))
    witnesses = {
        b"WorldServicesInit": (b"function WC3Poc_WorldPromptClick", b"EVENT_PLAYER_UNIT_SELECTED"),
        b"WorldPromptClick": (b"WC3Poc_WorldSiteAt", b"WC3Poc_WorldOpen"),
        b"WorldOpen": (b"WC3Poc_WorldActorAllowed", b"WC3Poc_QuestNpcInteract", b"WC3Poc_WorldSiteView"),
        b"WorldAction": (b"WC3Poc_WorldActorAllowed", b"WC3Poc_FreightMenuShow"),
        b"FreightFollowupLead": (b"WC3Poc_QuestNpcNear", b"PingMinimapForPlayer"),
    }
    for name, needed in witnesses.items():
        body = functions.get(b"WC3Poc_"+name, b"")
        require(all(token in body for token in needed),
                f"packed local entry point incomplete: {name.decode('ascii')}")
    clean = lambda body: re.sub(rb'"(?:[^"\\]|\\.)*"|//[^\n]*', b"", body)
    prompt = clean(functions.get(b"WC3Poc_WorldUpdatePrompt", b""))
    click = clean(functions.get(b"WC3Poc_WorldPromptClick", b""))
    clear = prompt.find(b"set WC3PocWorldPromptActor[i] = null")
    offer = prompt.find(b"set WC3PocWorldPromptActor[i] = actor")
    draw = prompt.find(b"if GetLocalPlayer() == p then")
    actor_guard = click.find(b"WC3PocWorldPromptActor[i] == WC3PocCivicWoodActor[i]")
    guard = next((line for line in click.splitlines()
                  if b"WC3PocWorldPromptActor[i] == WC3PocCivicWoodActor[i]" in line), b"")
    dispatches = [click.find(b"WC3Poc_" + call + b"(")
                  for call in (b"WorldSiteAt", b"WorldOpen", b"OldClueShow",
                               b"WorldHelmOpen", b"WorldCompanyOpen")]
    require(0 <= clear < offer < draw and actor_guard >= 0
            and all(at > actor_guard for at in dispatches)
            and guard.strip().startswith(b"if ") and guard.rstrip().endswith(b" then")
            and b"WC3PocCivicSelectionCount[i] == 1" in guard
            and b"BlzGetTriggerFrame() == WC3PocWorldPrompt" in guard,
            "packed world prompt has no synchronized actor guard")
    route = functions.get(b"WC3Poc_WorldRoute", b"")
    route = re.sub(rb'"(?:[^"\\]|\\.)*"|//[^\n]*', b"", route)
    live = route.find(b"WC3PocUiPage[i] == WC3PocWorldContextPage[i]")
    consume = route.find(b"set WC3PocWorldContextAction[i * 16 + sibling] = null")
    close = route.find(b"call WC3Poc_UiDisplay(p, WC3PocWorldContextPage[i], false)")
    site = route.find(b"WC3PocWorldContextSite[i] != WC3PocWorldBoundSite[i]")
    actor = route.find(b"WC3PocWorldContextActor[i] != WC3PocWorldBoundActor[i]")
    action = route.find(b"WC3Poc_WorldAction(p, i, n)")
    selection = route.find(b"WC3PocCivicSelectionCount[i] != 1")
    selected_visitor = route.find(b"WC3PocCivicWoodActor[i] != WC3PocWorldContextActor[i]")
    visitor = route.find(b"not WC3Poc_WorldActorAllowed(p, WC3PocWorldContextSite[i], WC3PocWorldContextActor[i])")
    require(0 <= live < consume < close < selection < selected_visitor < site < actor < visitor < action,
            "packed local entry point has no current one-visit dispatch guard")
    return {"globalHarborLauncher": "absent", "localServiceBindings": "present",
            "localDispatchGuard": "present", "promptActorGuard": "present",
            "nativeShopFixture": "absent",
            "renderedControls": "not_run"}


def calendar_pacing(jass):
    """Measure authored dates against the verified original daily tick."""
    timers = re.findall(rb"(?m)^\s*call TriggerRegisterTimerEventPeriodic\(gg_trg_MeiGuoYiTian,([0-9.]+)\)\s*$", jass)
    require(timers == [b"8."], "original daily timer changed")
    for pattern in (rb"(?m)^set udg_Date\[0\]=1591$", rb"(?m)^if\(\(udg_Date\[2\]==31\)\)then$",
                    rb"(?m)^if\(\(udg_Date\[1\]==13\)\)then$"):
        require(len(re.findall(pattern, jass)) == 1, "original calendar boundary changed")
    dates = [int(value) for value in re.findall(rb"(?m)^\s*set WC3PocHistoryStartDate\[\d+\] = (\d{8})\s*$", jass)]
    dates = sorted(date for date in dates if date >= 15910101)
    require(dates, "authored campaign dates not found")

    def days(date):
        return (date // 10000 - 1591) * 360 + (date // 100 % 100 - 1) * 30 + date % 100 - 1

    intervals = list(zip([15910101, *dates], dates))
    a,b=max(intervals,key=lambda pair:days(pair[1])-days(pair[0]))
    return {"originalSecondsPerCampaignDay": 8, "latestAuthoredDate": dates[-1],
            "unpausedHoursToLatestAuthoredDate": round(days(dates[-1])*8/3600,2),
            "longestDatedGap": [a,b],
            "longestDatedGapUnpausedHours": round((days(b)-days(a))*8/3600,2)}


def verify_original_goal_bindings(jass):
    """Check the startup seam and the exact original goal references in the packed script."""
    functions = dict(re.findall(rb"(?ms)^function (\w+)[^\r\n]*\r?\n(.*?)^endfunction\b", jass))
    root, init, deeds = (b"main", b"WC3Poc_Init", b"WC3Poc_DeedsInit")
    for name, chain in (
        (root, (b"InitCustomTriggers", b"RunInitializationTriggers", init)),
        (init, (deeds,)),
    ):
        calls = re.findall(rb"(?m)^\s*call\s+(\w+)\(", functions.get(name, b""))
        require([call for call in calls if call in chain] == list(chain),
                "original goal initialization order changed")

    goals = (
        (b"SHENGLITIAOJIAN1", b"DragonDeed"),
        (b"SHENGLITOAOJIAN2", b"PalaceDeed"),
        (b"SHENGLITOAOJIAN3", b"TreasuryDeed"),
    )
    for goal, action in goals:
        handle, old = b"gg_trg_" + goal, b"Trig_" + goal + b"Actions"
        original_init = b"InitTrig_" + goal
        users = {name for name, body in functions.items() if re.search(rb"\b" + handle + rb"\b", body)}
        require(users == {original_init, deeds}, "unexpected original goal trigger caller")
        original_calls = re.findall(rb"(?m)^\s*call\s+(\w+)\(\s*" + handle + rb"\b", functions[original_init])
        require(original_calls.count(b"TriggerAddCondition") == 1 and
                any(call.startswith(b"TriggerRegister") for call in original_calls),
                "original goal event or condition missing")
        refs = {name for name, body in functions.items() if re.search(rb"\b" + old + rb"\b", body)}
        require(refs == {original_init}, "original terminal action directly referenced")
        calls = re.findall(rb"(?m)^\s*call\s+(\w+\(\s*" + handle + rb"\b[^\r\n]*)", functions[deeds])
        expected = [b"TriggerClearActions(" + handle + b")",
                    b"TriggerAddAction(" + handle + b", function WC3Poc_" + action + b")"]
        require([call.strip() for call in calls] == expected, "incorrect or duplicate original goal rebind")
    finale = b"gg_trg_SHENGLITIAOJIAN9"
    users = {name for name, body in functions.items() if re.search(rb"\b" + finale + rb"\b", body)}
    require(users == {b"Trig_SHENGLITIAOJIAN1Actions", b"Trig_SHENGLITOAOJIAN3Actions",
                      b"InitTrig_SHENGLITIAOJIAN9", deeds}, "unexpected original finale trigger caller")
    finale_calls = re.findall(rb"(?m)^\s*call\s+(\w+\(\s*" + finale + rb"\b[^\r\n]*)", functions[deeds])
    require([call.strip() for call in finale_calls] == [b"DisableTrigger(" + finale + b")"],
            "original finale not kept disabled")
    return len(goals)


def verify_starter_captain_arrival(body, player, loc, raw):
    captain = b"gg_unit_" + raw
    original = b"call SetUnitPositionLoc(%s,udg_dian%d)\n" % (captain, loc)
    capture = b"set WC3PocStarterCaptain[%d]=%s" % (player, captain)
    require(body.count(original) == 1 and body.count(capture) == 1 and original + capture + b"\n" in body,
            "starter lead does not use the relocated original captain")


def starting_water_lanes(jass, width, corridor, berths, cell_at):
    """The exact inherited spawn rects lead to live service ports by static water."""
    routes = []
    origins = (
        (b"KAIFENG", 2, 4, ((0, b"1C", b"o005", b"H00U_0015"), (1, b"2C", b"o005", b"H00U_0014"))),
        (b"SHUNHUA", 9, 7, ((2, b"3P", b"h003", b"H001_0012"), (3, b"4P", b"h003", b"H001_0013"))),
        (b"SHENGLONG", 15, 7, ((4, b"5N", b"o005", b"H00U_0016"), (5, b"6N", b"o005", b"H00U_0017"))),
    )
    for rect, loc, port, players in origins:
        matches = re.findall(rb"(?m)^set gg_rct_"+rect+rb"_GK=Rect\((-?[0-9]+\.),(-?[0-9]+\.),(-?[0-9]+\.),(-?[0-9]+\.)\)$", jass)
        require(len(matches) == 1, "missing exact starter berth rectangle")
        for player, hero, raw, captain in players:
            body = re.findall(rb"(?ms)^function Trig_HERO"+hero+rb"Actions takes nothing returns nothing\n(.*?)^endfunction\b", jass)
            require(len(body) == 1 and b"set udg_dian%d=GetRectCenter(gg_rct_%s_GK)" % (loc, rect) in body[0]
                    and b"call CreateNUnitsAtLoc(1,'%s',Player(%d),udg_dian%d,bj_UNIT_FACING)\nset WC3PocStarterHull[%d]=GetLastCreatedUnit()\ncall UnitAddAbility(WC3PocStarterHull[%d],'ZQ02')" % (raw, player, loc, player, player) in body[0],
                    "starter lead lacks exact inherited hull binding")
            verify_starter_captain_arrival(body[0], player, loc, captain)
        x1,y1,x2,y2=map(float,matches[0])
        x,y=cell_at((x1+x2)/2,(y1+y2)/2)
        steps = water_steps(width,corridor,y*width+x,berths[port])
        require(steps is not None and steps > 0, "starter lead lacks static berth corridor")
        require(re.search(rb"(?m)^    call WC3Poc_WorldPlace\(%d, 2, " % port,jass), "starter lead has no packed wharf")
        routes.append({"origin":rect.decode(), "wharf":port, "staticOrthogonalTiles":steps})
    return routes


def verify_packed_boot(jass):
    """Verify archived startup call order and fail-closed timer wiring, not native execution."""
    match = re.search(rb"(?ms)^function WC3Poc_BootStep takes nothing returns nothing\n(.*?)^endfunction\b", jass)
    require(match is not None, "packed boot dispatcher is missing")
    stages = re.findall(rb"(?m)^    (?:if|elseif) WC3PocBootStage == (\d+) then\n"
                        rb"((?:        call WC3Poc_\w+\(\)\n)+)        set WC3PocBootStage = (\d+)$", match[1])
    require(stages and [(int(n), int(next_n)) for n, _, next_n in stages]
            == [(i, i+1) for i in range(len(stages))], "packed boot phases are not contiguous")
    names = [n for _, rows, _ in stages for n in re.findall(rb"call (WC3Poc_\w+)\(\)", rows)]
    require(len(names) == len(set(names)) and names[-1] == b"WC3Poc_BootHooks",
            "packed boot repeats initialization or hooks are not last")
    for family, owner in ((b"PortRows", b"PortsInit"), (b"HistoryRows", b"HistoryInit"),
                          (b"WorldSites", b"WorldServicesInit")):
        pattern = rb"WC3Poc_Load" + family + rb"(\d+)"
        defined = sorted(map(int, re.findall(rb"(?m)^function " + pattern + rb" takes nothing returns nothing$", jass)))
        scheduled = [(i, int(n[len(b"WC3Poc_Load" + family):]))
                     for i, n in enumerate(names) if re.fullmatch(pattern, n)]
        require(defined and defined == list(range(1,len(defined)+1))
                and [n for _, n in scheduled] == defined
                and b"WC3Poc_"+owner in names
                and scheduled[-1][0] < names.index(b"WC3Poc_"+owner),
                "packed " + family.decode() + " do not all load before their consumers")
    require(jass.count(b"call TimerStart(WC3PocBootTimer, 0.010, true, function WC3Poc_BootStep)") == 1,
            "packed boot timer not uniquely registered")
    periodic = set(re.findall(rb"TimerStart\(CreateTimer\(\), [0-9.]+, true, function (WC3Poc_\w+)\)", jass))
    require(bool(periodic), "packed world periodic callbacks are missing")
    for name in periodic:
        require(re.search(rb"(?m)^function "+name+rb" takes nothing returns nothing\n(?:    local [^\n]+\n)*"
                          rb"    if not WC3PocBootComplete then\n        return\n    endif\n", jass),
                "packed periodic callback can run before boot completes: " + name.decode())
    return {"startupPhases": len(stages), "guardedPeriodicCallbacks": len(periodic), "nativeBoot": "not_run"}


def verify_packed_art(read_member, jass, manifest, *, paid=False):
    """Resolve reviewed assets and exact skin wiring in the archive."""
    assets = {}
    for row in manifest["files"]:
        name = PREFIX + row["file"]
        data = read_member(name)
        require(name not in assets and hashlib.sha256(data).hexdigest() == row["sha256"],
                f"packed art does not match reviewed manifest: {row['file']}")
        assets[name] = data
    bindings = {family:{int(role):path for role,path in rows.items()}
                for family,rows in manifest["bindings"].items()}
    if paid:
        name = PREFIX + "wharf_outfitter.mdx"
        data = read_member(name)
        require(name not in assets and data == build_outfitter(),
                "packed outfitter differs from deterministic model")
        assets[name] = data
        bindings.setdefault("site", {})[7] = name
    catalog = build_catalog(bindings, assets)
    units = {raw:(parent, fields) for raw,parent,fields
             in _unit_rows(read_member("war3map.w3u"), {b"umdl"})}
    for group, role, parent, raw, path in catalog:
        require(units.get(raw.encode()) == (parent.encode(), {b"umdl":path.encode()}),
                f"packed skin object does not match reviewed binding: {raw}")
        if group in (4, 5):
            prefix = b"WC3PocWorldNpcSkin" if group == 4 else b"WC3PocWorldSkin"
            expression = rb"(?m)^    set " + prefix + rb"\[%d\] = '([A-Za-z0-9]{4})'$" % role
        else:
            expression = (rb"(?m)^    if group == %d and role == %d and base == '%s' then\n"
                          rb"        set chosen = '([A-Za-z0-9]{4})'$") % (group, role, parent.encode())
        require(re.findall(expression, jass) == [raw.encode()],
                f"packed JASS skin binding is missing, incorrect or duplicated: {raw}")
    return {"authoredMembers":len(assets), "skinBindings":len(catalog), "nativeRendering":"not_run"}


def verify_opening_locale(jass, locale):
    """Catch untranslated text at the real starter interactions."""
    witnesses = (
        (b"StarterSailingLead", "Moor at the marked berth, then select the wharf to inspect local freight."),
        (b"StarterCaptainLead", "Bring your captain to the marked contact for local work."),
        (b"WorldHullReport", "Hull condition "),
        (b"WorldHullReport", "This ship has no freight on its manifest."),
        (b"RouteStartingHarbor", "Guangzhou's ship berth is marked. Open Local stories once you arrive."),
        (b"RouteStartingHarbor", "Take a land unit to the marked approach, then open Local stories."),
        (b"NextAction", ". Open Local stories to track or finish it."),
        (b"NextAction", ". Open Freight offers to mark or deliver it."),

    )
    for name, source in witnesses:
        match = re.search(rb"(?ms)^function WC3Poc_" + name + rb" takes[^\n]*\n(.*?)^endfunction\b", jass)
        translated = locale.get(source, "").encode("utf-8")
        require(match and translated and translated != source.encode()
                and b'"' + translated + b'"' in match[1] and source.encode() not in match[1],
                f"packed Traditional Chinese opening message missing: {name.decode()}: {source}")
    return len(witnesses)


def verify_packed_service_sites(jass, expected, dry_center, *, native_yards=None):
    rows = re.findall(rb"(?m)^    call WC3Poc_WorldPlace\((\d+), (\d+), (-?\d+)\.0, "
                      rb"(-?\d+)\.0, (\d+)\.0, |^    call WC3Poc_WorldAttachYard\((\d+)\)$", jass)
    actual = [tuple(map(int, row[:5])) if not row[5] else (int(row[5]),3,None,None,None)
              for row in rows]
    native_yards = native_yards or {}
    packed_expected = [(p,r,None,None,None) if r == 3 and p in native_yards else (p,r,x,y,f)
                       for p,r,x,y,f in expected]
    require(actual == packed_expected, "packed service location differs from the authored site catalog")
    require(re.findall(rb"(?m)^    set WC3PocWorldExpected = (\d+)$", jass)
            == [str(len(expected)).encode()], "packed service count differs from the authored sites")
    for port, role, x, y, _ in actual:
        if x is None:
            function, handle, native_x, native_y = native_yards[port]
            initializer = re.findall(rb"(?ms)^function " + function + rb" takes[^\n]*\n(.*?)^endfunction\b", jass)
            capture = b"set %s=CreateUnit(p,'h00Y',%d.,%d.,270.)\nset WC3PocOriginalYard[%d]=%s" % (
                handle,native_x,native_y,port,handle)
            require(len(initializer) == 1 and initializer[0].count(capture) == 1,
                    f"port {port}: bound original yard handle changed")
        else:
            require(dry_center(x, y), f"port {port}, role {role}: service anchor is not on walkable land")
    return len(actual)


def verify_lobby_identity(jass, info, base_info=None):
    """One title in both startup surfaces; optionally compare all base lobby bytes."""
    require(len(info) >= 16 and struct.unpack_from("<I",info)[0] == 25,
            "packed lobby metadata is not in the reviewed classic format")
    y = info.find(b"\0",12)
    require(y > 12 and info[12:y] == MAP_NAME,
            "packed lobby title does not identify Harbor Trials")
    config = re.findall(rb"(?ms)^function config takes nothing returns nothing\n(.*?)^endfunction\b",jass)
    require(len(config) == 1 and re.findall(rb'(?m)^\s*call SetMapName\("([^"\r\n]*)"\)\s*$',config[0]) == [MAP_NAME],
            "packed JASS lobby title does not match the map metadata")
    if base_info is not None:
        old_end = base_info.find(b"\0",12)
        require(old_end > 12 and info[:12] == base_info[:12] and info[y:] == base_info[old_end:],
                "packed lobby modifies inherited slots, forces, or metadata outside the title")
    return {"mapTitle": MAP_NAME.decode(), "inheritedLobbyBytes": "preserved" if base_info is not None else "not_checked"}



def verify_paid_supply_binding(read_member, jass, gear, supplies):
    """Compare exact item records and their displayed/use price/effect code."""
    icons = {row[b"iico"] for row in read_gear_catalog(gear).values()}
    icons.update(PREFIX + row["icon"] for row in supplies["supplies"])
    expected_w3t, expected_rules = compile_supplies(supplies,gear,
        assets={icon:read_member(icon) for icon in icons},occupied_ids=set(),existing_w3t=None)
    require(read_member("war3map.w3t")==expected_w3t,
            "packed paid supplies or passive-free gear differ from reviewed item records")
    for name in (b"StackLimit",b"Gold",b"Health",b"Mana"):
        pattern=rb"(?ms)^function WC3Poc_Supply"+name+rb" takes[^\n]*\n.*?^endfunction\n"
        audited=re.findall(pattern,expected_rules)
        require(len(audited)==1 and re.findall(pattern,jass)==audited,
                "packed supplies changed the reviewed " + name.decode() + " rule")
    return {"equipmentTypes":len(gear["gearItems"]),"stackableSupplies":len(supplies["supplies"])}

@dataclass(frozen=True)
class PrivateArchiveSnapshot:
    payload: bytes

    def read_bytes(self):
        return self.payload


def verify_bound_archive(path, expected_sha, failure):
    data = PrivateArchiveSnapshot(path.read_bytes())
    actual = hashlib.sha256(data.payload).hexdigest()
    require(actual == expected_sha, failure)
    return MpqReader(data), actual


def verify(candidate, expected_sha, ports, recruits=(), fronts=(), marches=(), factions=(), imports=(), *, base=None):
    mpq, actual_sha = verify_bound_archive(candidate, expected_sha, "candidate SHA-256 mismatch")
    jass, w3e, wpm = (mpq.read(name) for name in
                      ("war3map.j", "war3map.w3e", "war3map.wpm"))
    script_order = verify_order(jass)
    base_archive = None
    legacy_locale = None
    if base is not None:
        base_archive, _ = verify_bound_archive(base, BASE_SHA, "base map SHA-256 mismatch")
        require(base_archive.read("war3map.w3e") == w3e and base_archive.read("war3map.wpm") == wpm,
                "packed terrain or pathing differs from the exact inherited map")
        if b"function WC3Poc_BootStep " in jass:
            original_script = base_archive.read("war3map.j")
            verify_legacy_timber_items(original_script, base_archive.read(LEGACY_ITEM_TEXT))
            expected_script = record_legacy_wood_delivery(original_script)
            for quest in (b"2", b"3"):
                for tail in (b"", b"_______u"):
                    for suffix in (b"Conditions", b"Actions"):
                        name = b"Trig_P_XINSHOURENWU" + quest + b"S" + tail + suffix
                        pattern = rb"(?ms)^function " + name + rb" takes[^\n]*\n.*?^endfunction$"
                        expected = re.findall(pattern, expected_script)
                        actual = re.findall(pattern, jass)
                        require(len(expected)==1 and expected==actual,"packed original wine/timber quest changed outside the receipt")
        if b"function WC3Poc_BagVendorShow " in jass:
            base_items, packed_items_text = base_archive.read(LEGACY_ITEM_TEXT), mpq.read(LEGACY_ITEM_TEXT)
            base_neutral, packed_neutral = base_archive.read(LEGACY_NEUTRAL_ABILITY_TEXT), mpq.read(LEGACY_NEUTRAL_ABILITY_TEXT)
            require(packed_items_text == localize_legacy_item_text(base_items) and
                    packed_neutral == localize_legacy_ability_text(base_neutral),
                    "packed inherited profile text differs from scoped localization")
            legacy_locale = {"itemFieldsChanged": verify_item_profile_scope(base_items, packed_items_text),
                             "neutralAbilityFieldsChanged": verify_item_profile_scope(base_neutral, packed_neutral)}
    lobby=verify_lobby_identity(jass,mpq.read("war3map.w3i"),base_archive.read("war3map.w3i") if base_archive else None)
    goals = verify_original_goal_bindings(jass)
    if b"function WC3Poc_BootStep " in jass:
        require(b"WC3PocCivicSavings" not in jass, "private personal savings must use the original bank only")
        require(b"call WC3Poc_InspectOriginalBank(p, actor, yard)" in jass, "original shop inspection action is missing")
        legacy_goods = re.findall(rb"(?m)^set udg_WuPingLeiXing\[(\d+)\]='([A-Za-z0-9]{4})'$", jass)
        require([int(n) for n, _ in legacy_goods] == list(range(27))
                and len({raw for _, raw in legacy_goods}) == 27,
                "original trade good witnesses changed")
    pw, ph, ox, oy, tw, tiles = terrain(w3e, wpm)
    require(len(re.findall(rb"(?m)^\s*call WC3Poc_Init\(\)\s*$", jass)) == 1,
            "JASS initializer call missing or duplicated")
    points = set()
    naval_points = set()
    berths = {}
    for port in ports:
        index = port["id"]
        x, y = port["x"], port["y"]
        ix, iy = math.floor((x - ox) / 32), math.floor((y - oy) / 32)
        require(0 <= ix < pw and 0 <= iy < ph, f"port {index}: outside pathing")
        require((ix, iy) not in points, f"port {index}: duplicate pathing cell")
        points.add((ix, iy))
        require(not wpm[16 + iy * pw + ix] & 0x02, f"port {index}: static walk blocked")
        for axis, value in (("X", x), ("Y", y)):
            expr = fr"(?m)^\s*set\s+WC3PocPort{axis}\[{index}\]\s*=\s*{value}\.0\s*$"
            require(re.search(expr.encode(), jass), f"port {index}: baked JASS {axis} differs")
        for marker in ("berth", "roadstead"):
            x, y = port[marker+"X"], port[marker+"Y"]
            ix, iy = math.floor((x - ox) / 32), math.floor((y - oy) / 32)
            require(1 <= ix < pw-1 and 1 <= iy < ph-1, f"port {index}: {marker} outside water grid")
            require((ix, iy) not in naval_points, f"port {index}: overlapping naval mooring")
            naval_points.add((ix, iy))
            if marker == "berth":
                berths[index] = iy * pw + ix
            for yy in range(iy-1, iy+2):
                for xx in range(ix-1, ix+2):
                    require(w3e[tiles + 7*((yy//4)*tw + xx//4) + 4] & 0x40
                            and not wpm[16 + yy*pw + xx] & 0x40,
                            f"port {index}: {marker} lacks a 3 by 3 static floatable water area")
            for axis, value in (("X", x), ("Y", y)):
                expr = fr"(?m)^\s*set\s+WC3PocPort{marker.title()}{axis}\[{index}\]\s*=\s*{value}\.0\s*$"
                require(re.search(expr.encode(), jass), f"port {index}: baked {marker} {axis} differs")
    for recruit in recruits:
        index = recruit["id"]
        for axis, value in (("X", recruit["landX"]), ("Y", recruit["landY"])):
            expr = fr"(?m)^\s*set\s+WC3PocCrewLand{axis}\[{index}\]\s*=\s*{value}\.0\s*$"
            require(re.search(expr.encode(), jass), f"recruit {index}: baked JASS {axis} differs")
        ix = math.floor((recruit["landX"] - ox) / 32)
        iy = math.floor((recruit["landY"] - oy) / 32)
        require(1 <= ix < pw - 1 and 1 <= iy < ph - 1, f"recruit {index}: outside pathing")
        require(all(not wpm[16 + (iy + dy) * pw + ix + dx] & 0x42
                    for dx in (-1, 0, 1) for dy in (-1, 0, 1)),
                f"recruit {index}: no clear 3 by 3 land landing")
    def front_cell(x, y):
        return math.floor((x - ox) / 32), math.floor((y - oy) / 32)

    def clear_dry(x, y):
        return 1 <= x < pw-1 and 1 <= y < ph-1 and all(
            not wpm[16+yy*pw+xx] & 0x02
            and not w3e[tiles+7*((yy//4)*tw+xx//4)+4] & 0x40
            for xx in range(x-1, x+2) for yy in range(y-1, y+2))

    service_sites = None
    if b"function WC3Poc_BootStep " in jass:
        site_data = json.loads((HERE / "scenario/service-sites.json").read_text(encoding="utf-8"))
        expected_sites = [tuple(row[key] for key in ("port","role","x","y","facing"))
                          for row in site_data["sites"]]
        if b"function WC3Poc_BagVendorShow " in jass:
            expected_sites.extend((p,7,x,y,270) for p,x,y in OUTFITTERS)

        def dry_center(x, y):
            ix, iy = front_cell(x, y)
            return (0 <= ix < pw and 0 <= iy < ph
                    and not wpm[16 + iy*pw + ix] & 0x02
                    and not w3e[tiles + 7*((iy//4)*tw + ix//4) + 4] & 0x40)

        service_sites = verify_packed_service_sites(jass, expected_sites, dry_center, native_yards=YARDS)

    vendor_points = re.findall(rb"(?m)^\s*call WC3Poc_WorldPlace\((\d+), 7, (-?\d+)\.0, (-?\d+)\.0, ", jass)
    if b"function WC3Poc_BagVendorShow " in jass:
        require(sorted(int(port) for port, _, _ in vendor_points) == [1, 2, 4, 6, 7], "paid world lacks 5 actual outfitter sites, including both opening ports")
        require(b"set WC3PocWorldSkin[7] = 'ZHB7'" in jass, "outfitter skin not bound")
        model = mpq.read(r"war3mapImported\HarborTrials\wharf_outfitter.mdx")
        require(model.startswith(b"MDLX") and b"HarborOutfitter\0" in model, "outfitter model is absent or misnamed")
        clerk_points = {row["port"]: (row["x"], row["y"]) for row in site_data["sites"] if row["role"] == 1}
        for port, x, y in vendor_points:
            number = int(port)
            target = front_cell(int(x), int(y))
            require(clear_dry(*target), f"outfitter at port {number} lacks clear dry approach")
            # The two actual early voyage arrivals must have a short, clear
            # 3-by-3 dry corridor from their verified quest contact, not
            # merely a valid isolated placement. Other shops retain their
            # existing local dry approach checks.
            if number in (4, 7):
                require(land_front_reachable(front_cell(*clerk_points[number]), target, clear_dry, max_steps=32),
                        f"opening outfitter at port {number} lacks a walkable corridor from its clerk")
    else:
        require(not vendor_points, "outfitter without paid inventory authority")

    for front in fronts:
        index = front["id"]
        x, y, gx, gy = front["front"]
        p = ports[index-1]
        require(math.dist((gx, gy), (p["x"], p["y"])) <= 352,
                f"front {index}: post is too far from the port approach")
        for symbol, val in zip(("LandingX", "LandingY", "PostX", "PostY"), (x, y, gx, gy)):
            expr = fr"(?m)^\s*set\s+WC3PocFront{symbol}\[{index}\]\s*=\s*{val}\.0\s*$"
            require(re.search(expr.encode(), jass), f"front {index}: baked {symbol} differs")
        require(land_front_reachable(front_cell(x, y), front_cell(gx, gy), clear_dry),
                f"front {index}: no short 3-cell dry march route")
    seats = {f["id"]: f["seat"] for f in factions}
    for march in marches:
        faction, goal = march["faction"], march["port"]
        key = (faction-1)*32+goal
        nodes = march["points"]
        capital = ports[seats[faction]-1]
        require(math.dist(nodes[0], (capital["x"], capital["y"])) <= 160,
                f"march {faction}/{goal}: start does not lie near its faction's seat")
        for n, (x, y) in enumerate(nodes):
            for axis, value in (("X", x), ("Y", y)):
                expr = fr"(?m)^\s*set\s+WC3PocMarch{axis}\[{key*16+n}\]\s*=\s*{value}\.0\s*$"
                require(re.search(expr.encode(), jass), f"march {faction}/{goal}: baked {axis} differs")
            if n:
                require(land_front_reachable(front_cell(*nodes[n-1]), front_cell(x, y), clear_dry, 42),
                        f"march {faction}/{goal}: disconnected dry segment {n}")
    require(points, "empty port catalogue")
    wet = lambda x, y: w3e[tiles+7*((y//4)*tw+x//4)+4] & 0x40
    corridor = water_corridor(pw, ph, wpm[16:], wet)
    reachable = connected_moorings(pw, ph, wpm[16:], wet, naval_points, corridor=corridor)
    starts = starting_water_lanes(jass, pw, corridor, berths, front_cell) if b"function WC3Poc_BagVendorShow " in jass else []
    corridors = []
    step_cache = {}
    for route in imports:
        rid, source, target = route["id"], route["source"], route["target"]
        for field, value in (("Source", source), ("Target", target)):
            expr = fr"(?m)^\s*set\s+WC3PocImport{field}\[{rid}\]\s*=\s*{value}\s*$"
            require(re.search(expr.encode(), jass), f"convoy {rid}: baked {field} differs")
        edge = tuple(sorted((source, target)))
        if edge not in step_cache:
            step_cache[edge] = water_steps(pw, corridor, berths[source], berths[target])
        steps = step_cache[edge]
        require(steps is not None and steps > 0, f"convoy {rid}: no static berth corridor")
        corridors.append({"route": rid, "source": source, "target": target,
                          "staticOrthogonalTiles": steps, "staticOrthogonalUnits": steps * 32})
    surveys = []
    for source, target in ((6, 5), (6, 8), (6, 11), (11, 2), (2, 6)):
        edge = tuple(sorted((source, target)))
        if edge not in step_cache:
            step_cache[edge] = water_steps(pw, corridor, berths[source], berths[target])
        steps = step_cache[edge]
        require(steps is not None and steps > 0, f"survey {source}–{target}: no static berth corridor")
        surveys.append({"source": source, "target": target, "staticOrthogonalUnits": steps * 32})
    open_freight = []
    for contract, origin, target in ((27, 4, 3), (28, 7, 9)):
        if b"function WC3Poc_BagVendorShow " not in jass:
            continue
        for field, value in (("From", origin), ("To", target), ("Lots", 1), ("Opening", "true")):
            expression = fr"(?m)^\s*set WC3PocDispatch{field}\[{contract}\] = {value}\s*$"
            require(re.search(expression.encode(), jass), f"opening freight {contract}: packed quote differs")
        steps = water_steps(pw, corridor, berths[origin], berths[target])
        require(steps is not None and steps > 0, "opening freight lacks a water corridor")
        open_freight.append({"order":contract, "origin":origin, "destination":target, "staticOrthogonalTiles":steps})
    require(reachable == len(naval_points),
            f"only {reachable} of {len(naval_points)} moorings share a 3-cell water route")
    verify_no_expansion_modal(jass)
    world_entry_points = None
    packed_boot = None
    packed_art = None
    packed_items = None
    localized_opening = None
    if b"function WC3Poc_BootStep " in jass:
        world_entry_points = verify_world_entry_points(jass)
        packed_boot = verify_packed_boot(jass)
        locale = json.loads((HERE / "scenario/zh-Hant-HK.json").read_text(encoding="utf-8"))
        localized_opening = verify_opening_locale(jass, locale)
        if b"function WC3Poc_SkinSpawn " in jass and b"function WC3Poc_BagVendorShow " in jass:
            manifest = json.loads((HERE / "art/paid-supplies-manifest.json").read_text(encoding="utf-8"))
            packed_art = verify_packed_art(mpq.read, jass, manifest, paid=True)
            from native_hull_controls import verify_hull_wiring, verify_acquired_hull_witness
            verify_hull_wiring(jass)
            verify_acquired_hull_witness(mpq.read("war3map.w3u"))
            world_entry_points["acquiredHullNativeCommand"] = "six witnessed classes; native not run"
            gear = json.loads((HERE / "scenario/harbor-gear.json").read_text(encoding="utf-8"))
            supplies = json.loads((HERE / "scenario/harbor-supplies.json").read_text(encoding="utf-8"))
            packed_items = verify_paid_supply_binding(mpq.read,jass,gear,supplies)
    starter_cards = None
    if starts:
        starter_cards = verify_starter_actions(*(mpq.read(n) for n in NATIVE_MEMBERS), mpq.read("war3map.w3u"))
    return {"candidateSha256": actual_sha, "lobbyIdentity": lobby, "portPointsChecked": len(points), "recruitSpawnsChecked": len(recruits), "landFrontsChecked": len(fronts), "overlandMarchesChecked": len(marches),
            "navalMooringsChecked": len(naval_points), "connectedMoorings": reachable, "startingWaterLanes": starts, "starterCommandCards": starter_cards, "worldEntryPoints": world_entry_points, "packedBoot": packed_boot, "packedArt": packed_art, "packedItems": packed_items, "serviceSitesChecked": service_sites, "localizedOpeningMessages": localized_opening, "openingFreightCorridors":open_freight, "convoyStaticCorridors": corridors, "surveyStaticCorridors": surveys, "archiveJassTerrainPathing": "pass", "mapScriptOrder": script_order, "originalNonTerminalGoalsChecked": goals, "calendarPacing": calendar_pacing(jass), "legacyProfileLocale": legacy_locale, "nativeReforged": "not_run"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("sha256", help="Expected exact artifact hash from the build receipt")
    parser.add_argument("--base", type=Path, help="Optional exact private original for byte comparison")
    parser.add_argument("--ports", type=Path, default=HERE / "scenario" / "ports.json")
    parser.add_argument("--crews", type=Path, default=HERE / "scenario" / "crew.json")
    parser.add_argument("--politics", type=Path, default=HERE / "scenario" / "politics.json")
    parser.add_argument("--marches", type=Path, default=HERE / "scenario" / "marches.json")
    parser.add_argument("--imports", type=Path, default=HERE / "scenario" / "imports.json")
    args = parser.parse_args()
    try:
        politics = json.loads(args.politics.read_text())
        print(json.dumps(verify(args.candidate, args.sha256,
                                json.loads(args.ports.read_text())["ports"],
                                json.loads(args.crews.read_text())["recruits"],
                                [p for p in politics["ports"] if "front" in p],
                                json.loads(args.marches.read_text()), politics["factions"],
                                json.loads(args.imports.read_text()), base=args.base)))
    except (ValueError, RuntimeError, OSError, KeyError, struct.error) as error:
        parser.exit(1, f"private candidate smoke failed: {error}\n")
