// Three compact separate global controls; ordinary transactions remain native.
function WC3Poc_GlobalUiClick takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local framehandle f = BlzGetTriggerFrame()
    if i >= 0 and i < 12 then
        call WC3Poc_InvViewClose(p)
        if f == WC3PocHarborButton then
            if WC3PocUiPage[i] == WC3PocHarborPanel[i] then
                call WC3Poc_UiDismiss(p)
            else
                call WC3Poc_UiDismiss(p)
                call WC3Poc_PanelOpen()
            endif
        elseif f == WC3PocGlobalDiplomacyButton then
            if WC3PocUiPage[i] == WC3PocDiplomacyMenu[i] and WC3PocDiplomacyView[i] >= 66 and WC3PocDiplomacyView[i] <= 73 then
                call WC3Poc_UiDismiss(p)
            else
                call WC3Poc_UiDismiss(p)
                set WC3PocGlobalDiplomacyPortVisit[i] = false
                call WC3Poc_GlobalDiplomacyShow(p, i, 66)
            endif
        elseif f == WC3PocGlobalResearchButton then
            if WC3PocUiPage[i] == WC3PocRecordsMenu[i] and WC3PocRecordsView[i] == 4 then
                call WC3Poc_UiDismiss(p)
            else
                call WC3Poc_UiDismiss(p)
                call WC3Poc_RecordsShow(p, i, 4, 1)
            endif
        endif
    endif
    set p = null
    set f = null
endfunction

function WC3Poc_GlobalUiInit takes nothing returns nothing
    local framehandle origin = BlzGetOriginFrame(ORIGIN_FRAME_GAME_UI, 0)
    local trigger pressed = CreateTrigger()
    if origin != null and pressed != null then
        set WC3PocHarborButton = BlzCreateFrame("ScriptDialogButton", origin, 0, 19010)
        set WC3PocGlobalDiplomacyButton = BlzCreateFrame("ScriptDialogButton", origin, 0, 19011)
        set WC3PocGlobalResearchButton = BlzCreateFrame("ScriptDialogButton", origin, 0, 19012)
        if WC3PocHarborButton != null and WC3PocGlobalDiplomacyButton != null and WC3PocGlobalResearchButton != null then
            call BlzFrameSetAbsPoint(WC3PocHarborButton, FRAMEPOINT_TOPRIGHT, 0.789, 0.542)
            call BlzFrameSetSize(WC3PocHarborButton, 0.105, 0.035)
            call BlzFrameSetText(WC3PocHarborButton, "船長日誌")
            call BlzFrameSetLevel(WC3PocHarborButton, 10)
            call BlzFrameSetAbsPoint(WC3PocGlobalDiplomacyButton, FRAMEPOINT_TOPRIGHT, 0.679, 0.542)
            call BlzFrameSetSize(WC3PocGlobalDiplomacyButton, 0.095, 0.035)
            call BlzFrameSetText(WC3PocGlobalDiplomacyButton, "外交與勢力")
            call BlzFrameSetLevel(WC3PocGlobalDiplomacyButton, 10)
            call BlzFrameSetAbsPoint(WC3PocGlobalResearchButton, FRAMEPOINT_TOPRIGHT, 0.579, 0.542)
            call BlzFrameSetSize(WC3PocGlobalResearchButton, 0.095, 0.035)
            call BlzFrameSetText(WC3PocGlobalResearchButton, "研習與傳統")
            call BlzFrameSetLevel(WC3PocGlobalResearchButton, 10)
            if BlzTriggerRegisterFrameEvent(pressed, WC3PocHarborButton, FRAMEEVENT_CONTROL_CLICK) != null and BlzTriggerRegisterFrameEvent(pressed, WC3PocGlobalDiplomacyButton, FRAMEEVENT_CONTROL_CLICK) != null and BlzTriggerRegisterFrameEvent(pressed, WC3PocGlobalResearchButton, FRAMEEVENT_CONTROL_CLICK) != null and TriggerAddAction(pressed, function WC3Poc_GlobalUiClick) != null then
                set origin = null
                set pressed = null
                return
            endif
        endif
    endif
    if WC3PocHarborButton != null then
        call BlzDestroyFrame(WC3PocHarborButton)
        set WC3PocHarborButton = null
    endif
    if WC3PocGlobalDiplomacyButton != null then
        call BlzDestroyFrame(WC3PocGlobalDiplomacyButton)
        set WC3PocGlobalDiplomacyButton = null
    endif
    if WC3PocGlobalResearchButton != null then
        call BlzDestroyFrame(WC3PocGlobalResearchButton)
        set WC3PocGlobalResearchButton = null
    endif
    if pressed != null then
        call DestroyTrigger(pressed)
    endif
    set origin = null
    set pressed = null
endfunction
