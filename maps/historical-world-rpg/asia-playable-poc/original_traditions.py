"""Use the one original death listener and original XP/technology calculation."""
from hashlib import sha256
import re

ACTION_SHA = "7a7985fb25521bc73be9fd04f40b0d7196c2595065f7f64bde49247c1145693b"
CONDITION_SHA = "bc45c5d8af5cc712cd67360b4f128478e2b10a900eb176d864eda501ca43610f"


def original_tradition_hook(script, early_helper):
    rows = {}
    for kind, exact in ((b"Actions", ACTION_SHA), (b"Conditions", CONDITION_SHA)):
        matches = list(re.finditer(rb"(?ms)^function Trig_GetChuangTong" + kind +
                                   rb" takes[^\n]*\n(.*?)^endfunction$", script))
        if len(matches) != 1 or sha256(matches[0][0]).hexdigest() != exact:
            raise ValueError("original military tradition witness changed")
        rows[kind] = matches[0]
    action = rows[b"Actions"]
    body = action[1]
    prefix = b"set udg_j=(udg_i*5)\nset udg_k=GetUnitLevel(GetTriggerUnit())\n"
    suffix = b"if((udg_j>=0))then\nset udg_JunShiChuangTong5_12[udg_j]="
    if body.count(prefix) != 1 or body.count(suffix) != 1:
        raise ValueError("tradition classification seam changed")
    head, middle = body.split(prefix, 1)
    classifier, tail = middle.split(suffix, 1)
    # Retain the original eligibility condition, kill XP, level, AI difficulty,
    # research update and multiboard refresh. Only recognize exact new handles
    # the original melee/point-value heuristics could not identify.
    hooked = (b"local integer wc3pocLane = -1\n" + head + prefix +
              b"set wc3pocLane=WC3Poc_TraditionLane(udg_danwei,udg_i)\n"
              b"if wc3pocLane >= 0 then\nset udg_j=udg_j+wc3pocLane\nelse\n" +
              classifier + b"endif\n" + suffix + tail)
    altered = script[:action.start(1)] + hooked + script[action.end(1):]
    marker = b"\nendglobals\n"
    if altered.count(marker) != 1 or b"function WC3Poc_TraditionLane " not in early_helper:
        raise ValueError("tradition helper declaration seam changed")
    return altered.replace(marker, marker + b"\n" + early_helper.strip() + b"\n", 1)


def shared_attack_projection(script, stats, refresh):
    """Replace command-wide parallel damage and armour without merging kits/XP."""
    def exactly(before, after):
        nonlocal script
        if script.count(before) != 1:
            raise ValueError("military projection seam changed")
        script = script.replace(before, after, 1)

    start = b"function WC3Poc_DoctrineLandApply takes"
    exactly(start, stats.strip() + b"\n\n" + start)
    exactly(b"    local real service = WC3Poc_EffectiveService(WC3PocLandDrills[i])\n", b"")
    old = (b"    if WC3PocCompanyRations[key] <= 0 then\n"
           b"        set service = 0.0\n    endif\n"
           b"    if role == 1 then\n        set armor = armor + service * WC3PocGuardArmorPerService\n"
           b"    elseif role == 3 then\n        set armor = armor + service * WC3PocGuardArmorPerService * 0.5\n"
           b"    else\n        set damage = damage + R2I(service * WC3PocBowDamagePerService)\n    endif\n")
    exactly(old, (b"    if u == null or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then\n"
                  b"        set u = null\n        return\n    endif\n"
                  b"    if GetOwningPlayer(u) == Player(i) then\n"
                  b"        set damage = damage + WC3Poc_TraditionAttack(Player(i), WC3Poc_CompanyTradition(role))\n    endif\n"))
    exactly(b"    if role == 2 or kit > 0 then\n        call BlzSetUnitBaseDamage(u, damage, 0)\n    endif",
            b"    call BlzSetUnitBaseDamage(u, damage, 0)")
    exactly(b"set damage = damage + R2I(WC3Poc_EffectiveService(WC3PocSeaDrills[key / 8]) * WC3PocEscortDamagePerService)",
            b"set damage = damage + WC3Poc_TraditionAttack(Player(key / 8), 0)")
    # Keep achievements for gates, not for a second skill tree. Native
    # tradition tiers explain the resulting attack value; supply and kits
    # still control effects that belong to each fielded company.
    a = script.index(b"function WC3Poc_DoctrineRead takes player")
    b = script.index(b"    loop\n", a)
    old_report = script[a:b]
    if b"WC3Poc_EffectiveService(land)" not in old_report or b"WC3Poc_EffectiveService(sea)" not in old_report:
        raise ValueError("parallel tradition report witness changed")
    report = ('''function WC3Poc_DoctrineRead takes player p returns nothing
    local integer f = 1
    call WC3Poc_LegacyTraditionView(p)
    call WC3Poc_Say(p, "步兵、騎兵、弓兵與護航船的攻擊，取決於原有的軍事傳統。軍糧、裝備及船隻的個別戰績另計。")
''').encode()
    script = script[:a]+report+script[b:]
    marker = b"function WC3Poc_Init takes nothing returns nothing"
    exactly(marker, refresh.strip() + b"\n\n" + marker)
    tick = b"    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_Tick)"
    exactly(tick, tick + b"\n    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_TraditionRefresh)")
    return script
