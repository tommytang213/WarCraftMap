// On the same sheet as the native quick bar and the physical satchel.
function WC3Poc_GearUiClear takes integer i returns nothing
    set WC3PocGearUiBag[i] = -1
    set WC3PocGearUiSlot[i] = -1
    set WC3PocGearUiPort[i] = 0
    set WC3PocGearUiItem[i] = null
    set WC3PocGearUiWorn[i] = null
endfunction

function WC3Poc_GearUiInput takes player p, integer i, unit hero, integer bag, integer slot returns boolean
    local integer port = 0
    local integer staged = 0
    local integer expectedPort = WC3PocGearUiPort[i]
    local item it = WC3PocGearUiItem[i]
    local item worn = WC3PocGearUiWorn[i]
    local item shown = null
    local boolean handled = false
    if i < 0 or i >= 12 or i != GetPlayerId(p) or not WC3PocInvViewVisible[i] or hero == null or hero != WC3PocInvViewHeroToken[i] or hero != WC3Poc_InvSelectedHero(p) or bag >= 24 or slot >= 6 or (bag >= 0 and slot >= 0) then
        set it = null
        set worn = null
        return false
    endif
    set port = WC3Poc_FindPort(p, hero)
    if slot >= 0 then
        set handled = true
        if expectedPort == port and WC3PocGearUiBag[i] >= 0 and WC3PocGearUiSlot[i] == slot and it != null then
            set staged = WC3PocGearUiBag[i]
            call WC3Poc_GearUiClear(i)
            call WC3Poc_SatchelChangeGear(p, hero, port, staged, slot, it, worn)
        else
            call WC3Poc_GearUiClear(i)
            set shown = WC3PocGearUiShown[i * 6 + slot]
            if port > 0 and WC3Poc_PoliticalTradeOpen(p, port) and shown != null and shown == WC3Poc_SatchelGearItem(p, hero, slot) then
                set WC3PocGearUiSlot[i] = slot
                set WC3PocGearUiPort[i] = port
                set WC3PocGearUiWorn[i] = shown
            endif
        endif
    elseif bag >= 0 then
        set shown = WC3PocSatchelUiShown[i * 24 + bag]
        if WC3PocGearUiBag[i] == bag and it != null and it == shown then
            // Second click lets the existing bag route move this exact item to quick access.
            call WC3Poc_GearUiClear(i)
        elseif worn != null and it == null then
            set staged = WC3PocGearUiSlot[i]
            call WC3Poc_GearUiClear(i)
            set handled = true
            if expectedPort == port and shown == null then
                call WC3Poc_SatchelChangeGear(p, hero, port, bag, staged, null, worn)
            endif
        else
            call WC3Poc_GearUiClear(i)
            if WC3PocSatchelUiQuick[i] == null and port > 0 and WC3Poc_PoliticalTradeOpen(p, port) and shown != null and shown == WC3Poc_SatchelItem(p, hero, bag) then
                set staged = WC3Poc_SatchelGearSlot(shown)
                if staged >= 0 then
                    set WC3PocGearUiBag[i] = bag
                    set WC3PocGearUiSlot[i] = staged
                    set WC3PocGearUiPort[i] = port
                    set WC3PocGearUiItem[i] = shown
                    set WC3PocGearUiWorn[i] = WC3Poc_SatchelGearItem(p, hero, staged)
                    set handled = true
                endif
            endif
        endif
    endif
    set it = null
    set worn = null
    set shown = null
    return handled
endfunction

function WC3Poc_GearUiLabel takes integer n returns string
    if n == 0 then
        return "Head slot"
    elseif n == 1 then
        return "Hands slot"
    elseif n == 2 then
        return "Feet slot"
    elseif n == 3 then
        return "Off-hand slot"
    elseif n == 4 then
        return "Weapon slot"
    endif
    return "Belt slot"
endfunction

function WC3Poc_GearUiHint takes integer i returns string
    if WC3PocGearUiItem[i] != null then
        return "Equip " + GetItemName(WC3PocGearUiItem[i]) + " in its matching slot, or click it again to take it out."
    elseif WC3PocGearUiWorn[i] != null then
        return "Click an empty bag slot to store " + GetItemName(WC3PocGearUiWorn[i]) + "."
    endif
    return ""
endfunction

// Compact comparison uses the same typed effects as the damage/rest handlers.
// It never moves a piece and never claims a generic stat increase.
function WC3Poc_GearUiEffect takes item it returns string
    local integer raw = 0
    if it == null then
        return "Empty gear slot comparison"
    endif
    set raw = GetItemTypeId(it)
    if raw == 'ZE01' then
        return "Received normal ranged damage -10%"
    elseif raw == 'ZE02' then
        return "Normal melee +2 against nonbuildings"
    elseif raw == 'ZE03' then
        return "Received normal damage while moving -6%"
    elseif raw == 'ZE04' then
        return "Received normal melee damage -12%"
    elseif raw == 'ZE05' then
        return "Normal melee +8% capped at 6 against nonbuildings"
    elseif raw == 'ZE06' then
        return "Open port out-of-combat rest: health +2 per 4s"
    elseif raw == 'ZE07' then
        return "Own health below 40%: received normal melee -10%"
    elseif raw == 'ZE08' then
        return "Normal ranged +2 against nonbuildings"
    elseif raw == 'ZE09' then
        return "Received normal ranged damage -6% while idle"
    elseif raw == 'ZE0A' then
        return "Received normal ranged damage -10%"
    elseif raw == 'ZE0B' then
        return "Normal melee +1 or +6 below enemy 40% health against nonbuildings"
    elseif raw == 'ZE0C' then
        return "Open port out-of-combat rest: mana +3 per 4s"
    endif
    return ""
endfunction

function WC3Poc_GearUiComparison takes player p, integer i, unit hero returns string
    local integer slot = WC3PocGearUiSlot[i]
    local integer bag = WC3PocGearUiBag[i]
    local item incoming = WC3PocGearUiItem[i]
    local item worn = WC3PocGearUiWorn[i]
    local string comparison = ""
    if hero != null and slot >= 0 and slot < 6 and WC3PocGearUiPort[i] > 0 and WC3Poc_SatchelGearItem(p, hero, slot) == worn then
        if incoming != null and bag >= 0 and WC3Poc_SatchelItem(p, hero, bag) == incoming and WC3Poc_SatchelGearSlot(incoming) == slot then
            set comparison = "Incoming gear: " + WC3Poc_GearUiEffect(incoming) + " / Current gear: " + WC3Poc_GearUiEffect(worn)
        elseif incoming == null and worn != null then
            set comparison = "Current gear effect: " + WC3Poc_GearUiEffect(worn)
        endif
    endif
    set incoming = null
    set worn = null
    return comparison
endfunction

function WC3Poc_GearUiDraw takes player p, integer i, unit hero returns nothing
    local integer n = 0
    local string art = ""
    local string comparison = ""
    local item it = null
    local boolean near = false
    local integer port = 0
    if not WC3PocGearUiReady then
        return
    endif
    if hero != null then
        set port = WC3Poc_FindPort(p, hero)
        set near = port > 0 and WC3Poc_PoliticalTradeOpen(p, port)
    endif
    if WC3PocGearUiPort[i] != 0 and (not near or port != WC3PocGearUiPort[i]) then
        call WC3Poc_GearUiClear(i)
    endif
    loop
        exitwhen n >= 6
        set it = WC3Poc_SatchelGearItem(p, hero, n)
        set WC3PocGearUiShown[i * 6 + n] = it
        set art = ""
        if it != null then
            set art = BlzGetItemIconPath(it)
        endif
        if GetLocalPlayer() == p then
            if art != "" then
                call BlzFrameSetTexture(WC3PocGearUiIcon[n], art, 0, true)
            endif
            call BlzFrameSetVisible(WC3PocGearUiIcon[n], art != "")
            call BlzFrameSetEnable(WC3PocGearUiButton[n], near and (it != null or WC3PocGearUiSlot[i] == n))
        endif
        set n = n + 1
    endloop
    if near then
        set comparison = WC3Poc_GearUiComparison(p, i, hero)
        if comparison != "" then
            if GetLocalPlayer() == p then
                call BlzFrameSetText(WC3PocInvViewDetail, comparison)
            endif
        elseif WC3PocGearUiPort[i] != 0 then
            call WC3Poc_GearUiClear(i)
        endif
    endif
    set it = null
endfunction

function WC3Poc_GearUiClick takes player p, integer i, framehandle f, unit hero returns boolean
    local integer n = 0
    if not WC3PocGearUiReady or f == null then
        return false
    endif
    loop
        exitwhen n >= 6
        if f == WC3PocGearUiButton[n] then
            set WC3PocSatchelUiQuick[i] = null
            set WC3PocSatchelUiQuickSlot[i] = -1
            return WC3Poc_GearUiInput(p, i, hero, -1, n)
        endif
        set n = n + 1
    endloop
    set n = 0
    loop
        exitwhen n >= 24
        if f == WC3PocSatchelUiCell[n] then
            return WC3Poc_GearUiInput(p, i, hero, n, -1)
        endif
        set n = n + 1
    endloop
    return false
endfunction

function WC3Poc_GearUiInit takes trigger click returns nothing
    local integer n = 0
    local real x = 0.
    local real y = 0.
    local framehandle root = WC3PocInvViewRoot
    loop
        exitwhen n >= 6
        set x = 0.174 + 0.064 * I2R(ModuloInteger(n, 3))
        set y = 0.335 - 0.047 * I2R(n / 3)
        set WC3PocGearUiButton[n] = BlzCreateFrame("ScriptDialogButton", root, 0, 6900 + n)
        set WC3PocGearUiIcon[n] = BlzCreateFrameByType("BACKDROP", "HarborGearArt" + I2S(n), root, "", 0)
        if WC3PocGearUiButton[n] == null or WC3PocGearUiIcon[n] == null then
            set root = null
            return
        endif
        call BlzFrameSetAbsPoint(WC3PocGearUiIcon[n], FRAMEPOINT_TOPLEFT, x, y)
        call BlzFrameSetSize(WC3PocGearUiIcon[n], 0.024, 0.024)
        call BlzFrameSetEnable(WC3PocGearUiIcon[n], false)
        call BlzFrameSetVisible(WC3PocGearUiIcon[n], false)
        call BlzFrameSetLevel(WC3PocGearUiIcon[n], 6)
        call BlzFrameSetAbsPoint(WC3PocGearUiButton[n], FRAMEPOINT_TOPLEFT, x + 0.024, y)
        call BlzFrameSetSize(WC3PocGearUiButton[n], 0.035, 0.024)
        call BlzFrameSetText(WC3PocGearUiButton[n], WC3Poc_GearUiLabel(n))
        call BlzFrameSetLevel(WC3PocGearUiButton[n], 6)
        call WC3Poc_InvViewBindFrame(click, WC3PocGearUiButton[n])
        set n = n + 1
    endloop
    call BlzFrameSetVisible(WC3PocSatchelUiIssue, false)
    set WC3PocGearUiReady = true
    set root = null
endfunction
