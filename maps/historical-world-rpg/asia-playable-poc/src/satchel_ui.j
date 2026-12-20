// Fixture-only inventory extension, on the same selected-hero panel.
function WC3Poc_SatchelUiClear takes integer i returns nothing
    set WC3PocSatchelUiQuick[i] = null
    set WC3PocSatchelUiQuickSlot[i] = -1
endfunction

function WC3Poc_SatchelUiPrime takes player p, integer i, unit hero, integer quick returns nothing
    local item it = WC3Poc_InvBagItem(p, hero, quick)
    call WC3Poc_SatchelUiClear(i)
    if WC3Poc_SatchelCanStore(p, hero, it) then
        set WC3PocSatchelUiQuick[i] = it
        set WC3PocSatchelUiQuickSlot[i] = quick
    endif
    set it = null
endfunction

function WC3Poc_SatchelUiAct takes player p, integer i, unit hero, integer slot returns boolean
    local item expected = null
    local item armed = WC3PocSatchelUiQuick[i]
    local integer quick = WC3PocSatchelUiQuickSlot[i]
    local boolean changed = false
    if i >= 0 and i < 12 and i == GetPlayerId(p) and slot >= 0 and slot < 24 and hero != null and WC3PocInvViewVisible[i] and hero == WC3PocInvViewHeroToken[i] and hero == WC3Poc_InvSelectedHero(p) then
        set expected = WC3PocSatchelUiShown[i * 24 + slot]
        if expected == WC3Poc_SatchelItem(p, hero, slot) then
            call WC3Poc_SatchelUiClear(i)
            if armed != null and expected == null then
                set changed = WC3Poc_SatchelStow(p, hero, quick, slot, armed)
            elseif armed == null and expected != null then
                set changed = WC3Poc_SatchelRetrieve(p, hero, slot, expected)
            endif
        endif
    endif
    set expected = null
    set armed = null
    return changed
endfunction

function WC3Poc_SatchelUiRefresh takes player p, integer i, unit hero returns nothing
    local integer n = 0
    local string icon = ""
    local string hint = "Satchel hint"
    local item it = null
    if not WC3PocSatchelUiReady then
        return
    endif
    if WC3PocSatchelUiQuick[i] != null and WC3Poc_InvBagItem(p, hero, WC3PocSatchelUiQuickSlot[i]) != WC3PocSatchelUiQuick[i] then
        call WC3Poc_SatchelUiClear(i)
    endif
    if WC3PocSatchelUiQuick[i] != null then
        set hint = "Stow chosen piece: " + GetItemName(WC3PocSatchelUiQuick[i])
    endif
    loop
        exitwhen n >= 24
        set it = WC3Poc_SatchelItem(p, hero, n)
        set WC3PocSatchelUiShown[i * 24 + n] = it
        set icon = ""
        if it != null then
            set icon = BlzGetItemIconPath(it)
        endif
        if GetLocalPlayer() == p then
            if icon != "" then
                call BlzFrameSetTexture(WC3PocSatchelUiIcon[n], icon, 0, true)
            endif
            call BlzFrameSetVisible(WC3PocSatchelUiIcon[n], icon != "")
            call BlzFrameSetEnable(WC3PocSatchelUiCell[n], hero != null and ((it == null and WC3PocSatchelUiQuick[i] != null) or (it != null and WC3PocSatchelUiQuick[i] == null)))
        endif
        set n = n + 1
    endloop
    if GetLocalPlayer() == p then
        call BlzFrameSetText(WC3PocSatchelUiHint, hint)
    endif
    set it = null
endfunction

function WC3Poc_SatchelUiClick takes player p, integer i, framehandle source, unit hero returns boolean
    local integer n = 0
    if not WC3PocSatchelUiReady or hero == null or hero != WC3PocInvViewHeroToken[i] or hero != WC3Poc_InvSelectedHero(p) then
        return false
    endif
    if source == WC3PocSatchelUiIssue then
        if not WC3Poc_SatchelIssue(p, hero) then
            call WC3Poc_Say(p, "Fixture issue requires Guangzhou, a free quick slot and unclaimed stock.")
        endif
        return true
    elseif source == WC3PocSatchelUiRecover then
        if not WC3Poc_SatchelRecover(p, hero) then
            call WC3Poc_Say(p, "Recovery requires Guangzhou, a free satchel slot and an abandoned piece.")
        endif
        return true
    endif
    loop
        exitwhen n >= 24
        if WC3PocSatchelUiCell[n] == source then
            call WC3Poc_SatchelUiAct(p, i, hero, n)
            return true
        endif
        set n = n + 1
    endloop
    return false
endfunction

function WC3Poc_SatchelUiInit takes trigger click returns nothing
    local integer n = 0
    local real x = 0.
    local real y = 0.
    local framehandle root = WC3PocInvViewRoot
    set WC3PocSatchelUiIssue = BlzCreateFrame("ScriptDialogButton", root, 0, 6800)
    set WC3PocSatchelUiRecover = BlzCreateFrame("ScriptDialogButton", root, 0, 6801)
    set WC3PocSatchelUiHint = BlzCreateFrameByType("TEXT", "TestSatchelHint", root, "", 0)
    if WC3PocSatchelUiIssue == null or WC3PocSatchelUiRecover == null or WC3PocSatchelUiHint == null then
        return
    endif
    call BlzFrameSetAbsPoint(WC3PocSatchelUiIssue, FRAMEPOINT_TOPLEFT, 0.365, 0.240)
    call BlzFrameSetSize(WC3PocSatchelUiIssue, 0.095, 0.020)
    call BlzFrameSetText(WC3PocSatchelUiIssue, "Collect fixture item")
    call BlzFrameSetLevel(WC3PocSatchelUiIssue, 6)
    call BlzTriggerRegisterFrameEvent(click, WC3PocSatchelUiIssue, FRAMEEVENT_CONTROL_CLICK)
    call BlzFrameSetAbsPoint(WC3PocSatchelUiRecover, FRAMEPOINT_TOPLEFT, 0.463, 0.240)
    call BlzFrameSetSize(WC3PocSatchelUiRecover, 0.095, 0.020)
    call BlzFrameSetText(WC3PocSatchelUiRecover, "Recover fixture item")
    call BlzFrameSetLevel(WC3PocSatchelUiRecover, 6)
    call BlzTriggerRegisterFrameEvent(click, WC3PocSatchelUiRecover, FRAMEEVENT_CONTROL_CLICK)
    call BlzFrameSetAbsPoint(WC3PocSatchelUiHint, FRAMEPOINT_TOPLEFT, 0.367, 0.364)
    call BlzFrameSetSize(WC3PocSatchelUiHint, 0.244, 0.020)
    call BlzFrameSetScale(WC3PocSatchelUiHint, 0.76)
    call BlzFrameSetLevel(WC3PocSatchelUiHint, 6)
    loop
        exitwhen n >= 24
        set x = 0.371 + 0.041 * I2R(ModuloInteger(n, 6))
        set y = 0.339 - 0.024 * I2R(n / 6)
        set WC3PocSatchelUiCell[n] = BlzCreateFrame("ScriptDialogButton", root, 0, 6810+n)
        set WC3PocSatchelUiIcon[n] = BlzCreateFrameByType("BACKDROP", "TestSatchelArt" + I2S(n), root, "", 0)
        if WC3PocSatchelUiCell[n] == null or WC3PocSatchelUiIcon[n] == null then
            return
        endif
        call BlzFrameSetAbsPoint(WC3PocSatchelUiIcon[n], FRAMEPOINT_TOPLEFT, x, y)
        call BlzFrameSetSize(WC3PocSatchelUiIcon[n], 0.019, 0.019)
        call BlzFrameSetEnable(WC3PocSatchelUiIcon[n], false)
        call BlzFrameSetVisible(WC3PocSatchelUiIcon[n], false)
        call BlzFrameSetLevel(WC3PocSatchelUiIcon[n], 6)
        call BlzFrameSetAbsPoint(WC3PocSatchelUiCell[n], FRAMEPOINT_TOPLEFT, x + 0.019, y)
        call BlzFrameSetSize(WC3PocSatchelUiCell[n], 0.021, 0.021)
        call BlzFrameSetText(WC3PocSatchelUiCell[n], I2S(n + 7))
        call BlzFrameSetScale(WC3PocSatchelUiCell[n], 0.77)
        call BlzFrameSetLevel(WC3PocSatchelUiCell[n], 6)
        call BlzTriggerRegisterFrameEvent(click, WC3PocSatchelUiCell[n], FRAMEEVENT_CONTROL_CLICK)
        set n = n + 1
    endloop
    set WC3PocSatchelUiReady = true
    set root = null
endfunction
