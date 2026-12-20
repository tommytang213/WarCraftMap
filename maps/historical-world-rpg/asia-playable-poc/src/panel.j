function WC3Poc_PanelInventory takes player p, integer i returns nothing
    local unit selected = WC3PocCivicWoodActor[i]
    local integer c = 1
    local integer port = WC3Poc_LocalPort(p)
    local integer row = WC3Poc_WarehouseRow(i, port)
    local integer kind = 1
    local integer count = 0
    local boolean companion = false
    if WC3PocCivicSelectionCount[i] == 1 and WC3Poc_CrewAlive(selected, p) and not IsUnitHidden(selected) and not IsUnitIllusion(selected) and not IsUnitLoaded(selected) then
        loop
            exitwhen c > WC3PocCrewCount or companion
            if WC3PocCrewUnit[i * 8 + c] == selected then
                call WC3Poc_RelicSlots(p, c)
                set companion = true
            endif
            set c = c + 1
        endloop
        if not companion then
            call WC3Poc_RelicSelectedBag(p)
        endif
    else
        call WC3Poc_Say(p, "Select one living unit to see its bag and equipped gear.")
    endif
    call WC3Poc_Manifest(p)
    if WC3Poc_WarehouseAccess(p, i, port) then
        call WC3Poc_Say(p, WC3PocPortName[port] + " | Private warehouse: " + I2S(WC3PocWarehouseCount[row]) + "/8.")
        loop
            exitwhen kind > WC3PocMarketGoods
            set count = WC3Poc_WarehouseKindCount(row, kind)
            if count > 0 then
                call WC3Poc_Say(p, WC3PocGoodName[kind] + " x" + I2S(count))
            endif
            set kind = kind + 1
        endloop
    endif
    set selected = null
endfunction

function WC3Poc_PanelChartHere takes player p, integer i returns nothing
    local integer port = WC3Poc_LocalPort(p)
    if port > 0 and WC3Poc_FindPortMatching(p, null, port) == port then
        call WC3Poc_ExploreRecord(p, i, port)
    else
        call WC3Poc_Say(p, "Bring a scout to a harbor approach before charting it.")
    endif
endfunction

function WC3Poc_PanelMode takes integer i, dialog clicked, button choice returns integer
    local integer mode = 0
    local integer last = 17
    if i < 0 or i >= 12 or clicked == null or choice == null then
        return -1
    endif
    if clicked == WC3PocLogbookDetails[i] then
        set mode = 9
        set last = 13
    elseif clicked != WC3PocHarborPanel[i] then
        return -1
    endif
    loop
        exitwhen mode > last
        if (mode <= 8 or mode >= 14 or clicked == WC3PocLogbookDetails[i]) and choice == WC3PocHarborPanelOption[i * 24 + mode] then
            return mode
        endif
        set mode = mode + 1
    endloop
    return -1
endfunction

// The button is a single-lot offer, not permission to accept a new price,
// different harbor, or different carrier after the dialog was rendered.
function WC3Poc_MarketMenuCommit takes player p, integer i, integer choice returns boolean
    local integer port = WC3PocMarketMenuPort[i]
    local integer good = 1 + ModuloInteger(choice, 6)
    local integer k = port * 16 + good
    local boolean buy = choice < 6
    local integer price = 0
    local unit previous = WC3PocMarketMenuVisitor[i]
    if choice < 0 or choice > 11 or port <= 0 or previous == null or GetPlayerId(p) != i or (WC3PocCargoUsed[i] > 0 and WC3PocCarrier[i] != previous) or WC3Poc_MarketPeekPort(p) != port or WC3PocPortVisitor[i] != previous or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "The harbor, carrier or trade access changed. No trade made.")
        set previous = null
        return false
    endif
    if buy then
        set price = WC3Poc_BuyPrice(i, port, k)
    else
        set price = WC3Poc_Bid(i, port, k)
    endif
    if price != WC3PocMarketMenuPrice[i * 16 + choice] then
        call WC3Poc_Say(p, "The price changed. Check the new offer before buying or selling.")
        set previous = null
        return false
    endif
    call WC3Poc_Trade(p, port, good, buy)
    set previous = null
    return true
endfunction

function WC3Poc_MarketMenuShow takes player p, integer i, boolean buying returns nothing
    local dialog page = WC3PocMarketMenu[i]
    local integer port = WC3Poc_MarketPeekPort(p)
    local integer offset = i * 16
    local integer g = 1
    local integer post = 0
    local integer buy = 0
    local integer sell = 0
    local unit visitor = WC3PocPortVisitor[i]
    set WC3PocMarketMenuPort[i] = port
    set WC3PocMarketMenuVisitor[i] = visitor
    call DialogClear(page)
    // Clear the old snapshot as well as its handles before issuing new buttons.
    loop
        exitwhen g > 12
        set WC3PocMarketMenuButton[offset + g - 1] = null
        set WC3PocMarketMenuPrice[offset + g - 1] = 0
        set g = g + 1
    endloop
    if port > 0 and visitor != null and WC3Poc_PoliticalTradeOpen(p, port) then
        if buying then
            call DialogSetMessage(page, WC3PocPortName[port] + " | Buy 1 lot")
        else
            call DialogSetMessage(page, WC3PocPortName[port] + " | Sell 1 lot")
        endif
        set g = 1
        loop
            exitwhen g > WC3PocMarketGoods
            set post = port * 16 + g
            if buying and WC3PocMarketOffer[post] > 0 then
                set buy = WC3Poc_BuyPrice(i, port, post)
                set WC3PocMarketMenuPrice[offset + g - 1] = buy
                set WC3PocMarketMenuButton[offset + g - 1] = DialogAddButton(page, "Buy: " + WC3PocGoodName[g] + " | " + I2S(buy) + " gold", 0)
            endif
            if not buying and WC3PocCargo[i * 16 + g] > 0 and WC3PocMarketDemand[post] > 0 then
                set sell = WC3Poc_Bid(i, port, post)
                set WC3PocMarketMenuPrice[offset + g + 5] = sell
                set WC3PocMarketMenuButton[offset + g + 5] = DialogAddButton(page, "Sell: " + WC3PocGoodName[g] + " | " + I2S(sell) + " gold", 0)
            endif
            set g = g + 1
        endloop
    else
        call DialogSetMessage(page, "Trade needs a carrier at an open harbor.")
    endif
    set WC3PocMarketMenuBack[i] = DialogAddButton(page, "Back to the logbook", 27)
    call DialogDisplay(p, page, true)
    set visitor = null
    set page = null
endfunction

function WC3Poc_MarketMenuClick takes player p, integer i, button clicked returns nothing
    local integer n = 0
    if clicked == null then
        return
    endif
    if clicked == WC3PocMarketMenuBack[i] then
        call DialogDisplay(p, WC3PocMarketMenu[i], false)
        call DialogDisplay(p, WC3PocHarborPanel[i], true)
        return
    endif
    loop
        exitwhen n >= 12
        if clicked == WC3PocMarketMenuButton[i * 16 + n] then
            set WC3PocMarketMenuButton[i * 16 + n] = null
            call WC3Poc_MarketMenuCommit(p, i, n)
            call WC3Poc_MarketMenuShow(p, i, n < 6)
            return
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_PanelClick takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer mode = 0
    if i < 0 or i >= 12 then
        set p = null
        return
    endif
    if GetClickedDialog() != null and GetClickedDialog() == WC3PocMarketMenu[i] then
        call WC3Poc_MarketMenuClick(p, i, GetClickedButton())
        set p = null
        return
    endif
    set mode = WC3Poc_PanelMode(i, GetClickedDialog(), GetClickedButton())
    if mode >= 0 then
        call DialogDisplay(p, GetClickedDialog(), false)
        if mode < 4 then
            call WC3Poc_Logbook(p, mode)
        elseif mode == 4 then
            call WC3Poc_NextAction(p, WC3Poc_LocalPort(p))
        elseif mode == 6 then
            call WC3Poc_PortBoard(p, i)
        elseif mode == 7 then
            call WC3Poc_DispatchBoard(p, i)
        elseif mode == 8 then
            call DialogDisplay(p, WC3PocLogbookDetails[i], true)
        elseif mode == 9 then
            call WC3Poc_FinanceStatement(p)
        elseif mode == 10 then
            call WC3Poc_HistoryPage(p, 1)
        elseif mode == 11 then
            call WC3Poc_PortJournal(p, i, 1)
        elseif mode == 12 then
            call DialogDisplay(p, WC3PocHarborPanel[i], true)
        elseif mode == 14 then
            call WC3Poc_PanelInventory(p, i)
        elseif mode == 15 then
            call WC3Poc_PanelChartHere(p, i)
        elseif mode == 16 or mode == 17 then
            call WC3Poc_MarketMenuShow(p, i, mode == 16)
        endif
    endif
    set p = null
endfunction

function WC3Poc_PanelOpen takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    if i >= 0 and i < 12 and WC3PocHarborPanel[i] != null then
        call DialogDisplay(p, WC3PocHarborPanel[i], true)
    endif
    set p = null
endfunction

function WC3Poc_HarborButtonClick takes nothing returns nothing
    if WC3PocHarborButton != null and BlzGetTriggerFrame() == WC3PocHarborButton then
        call WC3Poc_PanelOpen()
    endif
endfunction

function WC3Poc_PanelInit takes nothing returns nothing
    local trigger click = CreateTrigger()
    local trigger chat = CreateTrigger()
    local trigger buttonClick = null
    local dialog picker = null
    local dialog details = null
    local dialog market = null
    local integer i = 0
    local integer key = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            set key = i * 24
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
            set WC3PocHarborPanelOption[key + 8] = DialogAddButton(picker, "History, accounts and journal", 72)
            set WC3PocHarborPanelOption[key + 14] = DialogAddButton(picker, "My inventory and cargo", 73)
            set WC3PocHarborPanelOption[key + 16] = DialogAddButton(picker, "Buy from market", 66)
            set WC3PocHarborPanelOption[key + 17] = DialogAddButton(picker, "Sell to market", 83)
            set WC3PocHarborPanelOption[key + 15] = DialogAddButton(picker, "Chart this harbor", 65)
            set WC3PocHarborPanelOption[key + 5] = DialogAddButton(picker, "Back to the map", 27)
            set details = DialogCreate()
            set WC3PocLogbookDetails[i] = details
            call DialogSetMessage(details, "Harbor Trials | Personal records")
            set WC3PocHarborPanelOption[key + 9] = DialogAddButton(details, "Bank and treasury statement", 66)
            set WC3PocHarborPanelOption[key + 10] = DialogAddButton(details, "Dated chronicle", 72)
            set WC3PocHarborPanelOption[key + 11] = DialogAddButton(details, "My completed stories", 74)
            set WC3PocHarborPanelOption[key + 12] = DialogAddButton(details, "Back to the logbook", 76)
            set WC3PocHarborPanelOption[key + 13] = DialogAddButton(details, "Back to the map", 27)
            call TriggerRegisterDialogEvent(click, details)
            call TriggerRegisterDialogEvent(click, picker)
            set market = DialogCreate()
            set WC3PocMarketMenu[i] = market
            call TriggerRegisterDialogEvent(click, market)
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-harbor menu", true)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(click, function WC3Poc_PanelClick)
    call TriggerAddAction(chat, function WC3Poc_PanelOpen)
    set WC3PocHarborButton = BlzCreateFrame("ScriptDialogButton", BlzGetOriginFrame(ORIGIN_FRAME_GAME_UI, 0), 0, 0)
    if WC3PocHarborButton != null then
        call BlzFrameSetAbsPoint(WC3PocHarborButton, FRAMEPOINT_TOPRIGHT, 0.789, 0.542)
        call BlzFrameSetSize(WC3PocHarborButton, 0.105, 0.035)
        call BlzFrameSetText(WC3PocHarborButton, "Harbor menu")
        set buttonClick = CreateTrigger()
        call BlzTriggerRegisterFrameEvent(buttonClick, WC3PocHarborButton, FRAMEEVENT_CONTROL_CLICK)
        call TriggerAddAction(buttonClick, function WC3Poc_HarborButtonClick)
    endif
    set buttonClick = null
    set picker = null
    set details = null
    set market = null
    set click = null
    set chat = null
endfunction
