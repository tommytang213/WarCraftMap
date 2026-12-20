// Pure projection and synchronized equipment adapter. No new item custody.
function WC3Poc_InvSelectedHero takes player p returns unit
    local integer i = GetPlayerId(p)
    local unit u = null
    if i < 0 or i >= 12 or WC3PocCivicSelectionCount[i] != 1 then
        return null
    endif
    set u = WC3PocCivicWoodActor[i]
    if not WC3Poc_CrewAlive(u, p) or not IsUnitType(u, UNIT_TYPE_HERO) or IsUnitHidden(u) or IsUnitIllusion(u) or IsUnitLoaded(u) then
        set u = null
        return null
    endif
    set u = null
    return WC3PocCivicWoodActor[i]
endfunction

function WC3Poc_InvBagSize takes player p, unit u returns integer
    if u == null or u != WC3Poc_InvSelectedHero(p) then
        return 0
    endif
    return IMaxBJ(0, IMinBJ(6, UnitInventorySize(u)))
endfunction

function WC3Poc_InvBagItem takes player p, unit u, integer slot returns item
    if slot < 0 or slot >= WC3Poc_InvBagSize(p, u) then
        return null
    endif
    return UnitItemInSlot(u, slot)
endfunction

function WC3Poc_InvBagIcon takes player p, unit u, integer slot returns string
    local item it = WC3Poc_InvBagItem(p, u, slot)
    local string icon = ""
    if it != null then
        set icon = BlzGetItemIconPath(it)
    endif
    set it = null
    return icon
endfunction

function WC3Poc_InvCrewId takes player p, unit u returns integer
    local integer i = GetPlayerId(p)
    local integer c = 1
    if u == null or u != WC3Poc_InvSelectedHero(p) then
        return 0
    endif
    loop
        exitwhen c > WC3PocCrewCount
        if WC3PocCrewUnit[i * 8 + c] == u then
            return c
        endif
        set c = c + 1
    endloop
    return 0
endfunction

// -1 means not owned or the existing two-way custody record disagrees.
// 0 means stored; a positive integer is the exact currently registered wearer.
function WC3Poc_InvRelicWearer takes integer i, integer id returns integer
    local integer c = 1
    local integer found = 0
    if i < 0 or i >= 12 or id < 1 or id > WC3PocRelicCount or not WC3PocRelicOwned[i * 32 + id] then
        return -1
    endif
    loop
        exitwhen c > WC3PocCrewCount
        if WC3PocRelicAtCrew[i * 8 + c] == id then
            if found != 0 then
                return -1
            endif
            set found = c
        endif
        set c = c + 1
    endloop
    if WC3PocRelicWearer[i * 32 + id] != found then
        return -1
    endif
    return found
endfunction

// Slots 1 coat, 2 kit, 3 accessory (-1 absent, 0 empty, otherwise existing ID).
function WC3Poc_InvGearId takes player p, unit u, integer slot returns integer
    local integer i = GetPlayerId(p)
    local integer c = WC3Poc_InvCrewId(p, u)
    local integer row = i * 8 + c
    local integer id = 0
    if c == 0 or slot < 1 or slot > 3 then
        return -1
    endif
    if slot == 3 then
        set id = WC3PocRelicAtCrew[row]
        if id != 0 and WC3Poc_InvRelicWearer(i, id) != c then
            return -1
        endif
        return id
    elseif slot == 1 then
        set id = WC3PocCrewCoat[row]
    else
        set id = WC3PocCrewKit[row]
    endif
    if id < 0 or id > 2 or (id != 0 and not WC3PocCrewGearOwned[WC3Poc_GearKey(row, id, slot == 1)]) then
        return -1
    endif
    return id
endfunction

function WC3Poc_InvGearName takes integer slot, integer id returns string
    if id <= 0 then
        return ""
    elseif slot == 3 then
        return WC3PocRelicName[id]
    elseif id == 1 then
        return "Marine"
    endif
    return "Pilot"
endfunction

function WC3Poc_InvGearLabel takes player p, unit u, integer slot returns string
    return WC3Poc_InvGearName(slot, WC3Poc_InvGearId(p, u, slot))
endfunction

function WC3Poc_InvNextGear takes player p, unit u, integer port, integer slot, integer current, integer after returns integer
    local integer i = GetPlayerId(p)
    local integer c = WC3Poc_InvCrewId(p, u)
    local integer candidate = after + 1
    local integer limit = 2
    if c == 0 or slot < 1 or slot > 3 or current < 0 or WC3Poc_InvGearId(p, u, slot) != current or port <= 0 or WC3Poc_FindPort(p, u) != port or not WC3Poc_PoliticalTradeOpen(p, port) then
        return -1
    endif
    if slot == 3 then
        set limit = WC3PocRelicCount
    elseif port != WC3PocCrewPort[c] then
        return -1
    endif
    loop
        exitwhen candidate < 0 or candidate > limit
        if candidate != current then
            if candidate == 0 then
                return candidate
            elseif slot == 3 and WC3Poc_InvRelicWearer(i, candidate) == 0 and GetHeroLevel(u) >= WC3PocRelicLevel[candidate] then
                return candidate
            elseif slot != 3 and WC3PocCrewGearOwned[WC3Poc_GearKey(i * 8 + c, candidate, slot == 1)] then
                return candidate
            endif
        endif
        set candidate = candidate + 1
    endloop
    return -1
endfunction

// Synchronised button handlers only. A local-only frame must not call this
// directly. The shown actor, port and current slot must all still match.
// This does not buy new gear, move native items or transfer another wearer's relic.
function WC3Poc_InvApplyGear takes player p, unit u, integer port, integer slot, integer expected, integer desired returns boolean
    local integer i = GetPlayerId(p)
    local integer c = WC3Poc_InvCrewId(p, u)
    local integer row = i * 8 + c
    if c == 0 or slot < 1 or slot > 3 or expected < 0 or desired < 0 or desired == expected or WC3Poc_InvGearId(p, u, slot) != expected then
        return false
    endif
    if port <= 0 or WC3Poc_FindPort(p, u) != port or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    if slot == 3 then
        if desired == 0 then
            call WC3Poc_RelicUnequip(p, i, expected)
        elseif WC3Poc_InvRelicWearer(i, desired) == 0 and GetHeroLevel(u) >= WC3PocRelicLevel[desired] then
            call WC3Poc_RelicEquip(p, i, desired, c)
        else
            return false
        endif
    elseif port == WC3PocCrewPort[c] and desired <= 2 and (desired == 0 or WC3PocCrewGearOwned[WC3Poc_GearKey(row, desired, slot == 1)]) then
        call WC3Poc_CrewEquip(p, c, row, desired, slot == 1)
    else
        return false
    endif
    return WC3Poc_InvGearId(p, u, slot) == desired
endfunction
