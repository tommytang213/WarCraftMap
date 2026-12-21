// Native dialog and button handles remain controller tokens. Harbor Trials
// never displays them: the native modal can grab input without rendering.
function WC3Poc_UiDialogClear takes dialog which returns nothing
    call DialogClear(which)
    call FlushChildHashtable(WC3PocUiMetadata, GetHandleId(which))
endfunction

function WC3Poc_UiDialogTitle takes dialog which, string title returns nothing
    call SaveStr(WC3PocUiMetadata, GetHandleId(which), -1, title)
endfunction

function WC3Poc_UiDialogButton takes dialog which, string label, integer hotkey returns button
    local integer key = GetHandleId(which)
    local integer n = LoadInteger(WC3PocUiMetadata, key, 0) + 1
    local button b = DialogAddButton(which, label, hotkey)
    if b == null then
        return null
    endif
    call SaveInteger(WC3PocUiMetadata, key, 0, n)
    call SaveButtonHandle(WC3PocUiMetadata, key, n, b)
    call SaveStr(WC3PocUiMetadata, key, n + 1000, label)
    return b
endfunction

function WC3Poc_UiRender takes player p, integer i returns nothing
    local dialog current = WC3PocUiPage[i]
    local integer key = 0
    local integer count = 0
    local integer offset = WC3PocUiOffset[i]
    local integer bank = 1 - WC3PocUiBank[i]
    local integer n = 0
    local string label = ""
    local string title = ""
    if current != null then
        set key = GetHandleId(current)
        set count = LoadInteger(WC3PocUiMetadata, key, 0)
        set title = LoadStr(WC3PocUiMetadata, key, -1)
    endif
    set WC3PocUiBank[i] = bank
    loop
        exitwhen n >= 10
        if current != null and offset + n < count then
            set WC3PocUiAssigned[i * 16 + n] = LoadButtonHandle(WC3PocUiMetadata, key, offset + n + 1)
            set label = LoadStr(WC3PocUiMetadata, key, offset + n + 1001)
        else
            set WC3PocUiAssigned[i * 16 + n] = null
            set label = ""
        endif
        // Local-only changes draw controls; no game state changes here.
        if GetLocalPlayer() == p then
            call BlzFrameSetVisible(WC3PocUiButton[(1 - bank) * 16 + n], false)
            call BlzFrameSetText(WC3PocUiButton[bank * 16 + n], label)
            call BlzFrameSetVisible(WC3PocUiButton[bank * 16 + n], WC3PocUiAssigned[i * 16 + n] != null)
        endif
        set n = n + 1
    endloop
    if GetLocalPlayer() == p then
        call BlzFrameSetText(WC3PocUiHeading, title)
        call BlzFrameSetVisible(WC3PocUiHeading, current != null)
        call BlzFrameSetVisible(WC3PocUiCover, current != null)
        call BlzFrameSetVisible(WC3PocUiButton[(1 - bank) * 16 + 10], false)
        call BlzFrameSetVisible(WC3PocUiButton[(1 - bank) * 16 + 11], false)
        call BlzFrameSetVisible(WC3PocUiButton[(1 - bank) * 16 + 12], false)
        call BlzFrameSetVisible(WC3PocUiButton[bank * 16 + 10], current != null and offset > 0)
        call BlzFrameSetVisible(WC3PocUiButton[bank * 16 + 11], current != null and offset + 10 < count)
        call BlzFrameSetVisible(WC3PocUiButton[bank * 16 + 12], current != null)
    endif
    set current = null
endfunction

function WC3Poc_UiDisplay takes player p, dialog which, boolean visible returns nothing
    local integer i = GetPlayerId(p)
    if i < 0 or i >= 12 or which == null then
        return
    endif
    if WC3PocUiHeading == null then
        if visible then
            call WC3Poc_Say(p, "Harbor options could not open. Your original controls still work.")
        endif
        return
    endif
    if visible then
        // Never cover part of the map with an unbuilt/cleared page.
        if LoadInteger(WC3PocUiMetadata, GetHandleId(which), 0) == 0 and LoadStr(WC3PocUiMetadata, GetHandleId(which), -1) == null then
            if WC3PocUiPage[i] == which then
                set WC3PocUiPage[i] = null
                set WC3PocUiOffset[i] = 0
                call WC3Poc_UiRender(p, i)
            endif
            return
        endif
        set WC3PocUiPage[i] = which
        set WC3PocUiOffset[i] = 0
        call WC3Poc_UiRender(p, i)
    elseif WC3PocUiPage[i] == which then
        set WC3PocUiPage[i] = null
        set WC3PocUiOffset[i] = 0
        call WC3Poc_UiRender(p, i)
    endif
endfunction

function WC3Poc_UiDismiss takes player p returns nothing
    local integer i = GetPlayerId(p)
    if i >= 0 and i < 12 then
        call WC3Poc_UiDisplay(p, WC3PocUiPage[i], false)
    endif
endfunction

function WC3Poc_UiFindButton takes integer i, framehandle clicked returns integer
    local integer n = 0
    if i < 0 or i >= 12 or clicked == null or WC3PocUiPage[i] == null then
        return -1
    endif
    loop
        exitwhen n >= 13
        if clicked == WC3PocUiButton[WC3PocUiBank[i] * 16 + n] then
            return n
        endif
        set n = n + 1
    endloop
    return -1
endfunction


// All character-sheet controls share one registration result. A partial
// sheet must not open even when its frame tree was created successfully.
function WC3Poc_InvViewBindFrame takes trigger click, framehandle source returns nothing
    if WC3PocInvInputReady and (click == null or source == null or BlzTriggerRegisterFrameEvent(click, source, FRAMEEVENT_CONTROL_CLICK) == null) then
        set WC3PocInvInputReady = false
    endif
endfunction
