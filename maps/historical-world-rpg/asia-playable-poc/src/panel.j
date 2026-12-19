function WC3Poc_PanelMode takes integer i, dialog clicked, button choice returns integer
    local integer mode = 0
    if i < 0 or i >= 12 or clicked == null or clicked != WC3PocHarborPanel[i] or choice == null then
        return -1
    endif
    loop
        exitwhen mode > 7
        if choice == WC3PocHarborPanelOption[i * 8 + mode] then
            return mode
        endif
        set mode = mode + 1
    endloop
    return -1
endfunction

function WC3Poc_PanelClick takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer mode = WC3Poc_PanelMode(i, GetClickedDialog(), GetClickedButton())
    if mode >= 0 then
        call DialogDisplay(p, WC3PocHarborPanel[i], false)
        if mode < 4 then
            call WC3Poc_Logbook(p, mode)
        elseif mode == 4 then
            call WC3Poc_NextAction(p, WC3Poc_LocalPort(p))
        elseif mode == 6 then
            call WC3Poc_PortBoard(p, i)
        elseif mode == 7 then
            call WC3Poc_DispatchBoard(p, i)
        endif
    endif
    set p = null
endfunction

function WC3Poc_PanelOpen takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    if WC3PocHarborPanel[i] != null then
        call DialogDisplay(p, WC3PocHarborPanel[i], true)
    endif
    set p = null
endfunction

function WC3Poc_PanelInit takes nothing returns nothing
    local trigger click = CreateTrigger()
    local trigger chat = CreateTrigger()
    local dialog picker = null
    local integer i = 0
    local integer key = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            set key = i * 8
            set picker = DialogCreate()
            set WC3PocHarborPanel[i] = picker
            call DialogSetMessage(picker, "Harbor Trials | Read-only logbook")
            set WC3PocHarborPanelOption[key] = DialogAddButton(picker, "Harbor overview", 79)
            set WC3PocHarborPanelOption[key + 1] = DialogAddButton(picker, "Fleet and companies", 70)
            set WC3PocHarborPanelOption[key + 2] = DialogAddButton(picker, "Ports and charters", 80)
            set WC3PocHarborPanelOption[key + 3] = DialogAddButton(picker, "Companions and gear", 67)
            set WC3PocHarborPanelOption[key + 4] = DialogAddButton(picker, "What can I do here?", 78)
            set WC3PocHarborPanelOption[key + 6] = DialogAddButton(picker, "Local stories", 81)
            set WC3PocHarborPanelOption[key + 7] = DialogAddButton(picker, "Freight offers", 84)
            set WC3PocHarborPanelOption[key + 5] = DialogAddButton(picker, "Back to the map", 27)
            call TriggerRegisterDialogEvent(click, picker)
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-harbor menu", true)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(click, function WC3Poc_PanelClick)
    call TriggerAddAction(chat, function WC3Poc_PanelOpen)
    set picker = null
    set click = null
    set chat = null
endfunction
