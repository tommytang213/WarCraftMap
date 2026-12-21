// Quote and booking use the same personal surety; it never reopens a
// closed market or modifies the deadline of an already accepted order.
function WC3Poc_DispatchTerms takes player p, integer i, integer n returns integer
    local integer rounds = WC3Poc_DispatchWindow(p, WC3PocDispatchGood[n])
    local integer port = WC3PocDispatchFrom[n]
    if (port == 4 and WC3PocStoryResult[i * 256 + 216] == 432) or (port == 2 and WC3PocStoryResult[i * 256 + 216] == 433) then
        set rounds = rounds + 2
    endif
    if WC3Poc_CoastalHonor(p, 1, port) then
        set rounds = rounds + 2
    endif
    return rounds
endfunction

function WC3Poc_DispatchOffer takes integer n returns boolean
    return WC3PocDispatchOpening[n] or ModuloInteger(n + WC3PocCouncilRounds / 3, 2) == 1
endfunction

function WC3Poc_DispatchRenewable takes integer i, integer n returns boolean
    local integer key = i * 64 + n
    local integer port = WC3PocDispatchFrom[n]
    local integer stock = WC3PocDispatchTo[n] * 16 + WC3PocDispatchGood[n]
    local integer lots = WC3PocDispatchLots[n]
    if WC3PocDispatchStudy[n] > 0 and WC3PocOfferCap[stock] < lots then
        set lots = WC3PocOfferCap[stock]
    endif
    return not WC3PocDispatchOpening[n] and lots > 0 and WC3PocDispatchFulfilled[key] and WC3PocResearchStage[i] >= 1 and WC3PocPortRespect[i * 32 + port] >= 8 and WC3PocDispatchRenewAfter[key] <= WC3PocCouncilRounds and WC3PocMarketOffer[stock] + lots <= WC3PocOfferCap[stock]
endfunction

function WC3Poc_DispatchClose takes player p, integer i, boolean deliver returns nothing
    local integer n = WC3PocDispatchActive[i]
    local integer port = WC3PocDispatchTo[n]
    local integer kind = WC3PocDispatchGood[n]
    local integer lots = WC3PocDispatchLots[n]
    local integer goodsKey = i * 16 + kind
    local integer stock = port * 16 + kind
    local integer released = 0
    local boolean recurring = WC3PocDispatchRenewing[i]
    local unit u = WC3PocDispatchCarrier[i]
    if n == 0 then
        call WC3Poc_Say(p, "No dispatch is active.")
    elseif deliver and WC3PocCouncilRounds >= WC3PocDispatchDeadline[i] then
        set WC3PocDispatchClosed[i * 64 + n] = true
        set WC3PocDispatchActive[i] = 0
        set WC3PocDispatchRenewing[i] = false
        set WC3PocDispatchCarrier[i] = null
        call WC3Poc_Say(p, "Delivery window closed. The sponsor retained the bond.")
    elseif deliver and (u == null or WC3PocCarrier[i] != u or WC3PocCargo[goodsKey] < lots or WC3Poc_FindPortMatching(p, u, port) == 0) then
        call WC3Poc_Say(p, "Bring the named carrier and the reserved goods to " + WC3PocPortName[port] + ".")
    elseif deliver and WC3Poc_HasIllicitPrefix(i, kind, lots) then
        call WC3Poc_Say(p, "The dispatch will not accept marked contraband.")
    elseif deliver and not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Wartime embargo blocks the delivery. Seek a truce while time remains.")
    else
        set WC3PocDispatchClosed[i * 64 + n] = true
        set WC3PocDispatchActive[i] = 0
        set WC3PocDispatchRenewing[i] = false
        set WC3PocDispatchCarrier[i] = null
        if deliver then
            call WC3Poc_LotUse(p, i, kind, lots, 0, 0)
            set WC3PocCargo[goodsKey] = WC3PocCargo[goodsKey] - lots
            set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] - lots
            // The sponsor releases the delivery locally up to warehouse capacity.
            // Excess stays with the consignee; it is not a second seller payout.
            set released = IMaxBJ(0, IMinBJ(lots, WC3PocOfferCap[stock] - WC3PocMarketOffer[stock]))
            if released > 0 then
                set WC3PocMarketOffer[stock] = WC3PocMarketOffer[stock] + released
                call WC3Poc_Say(p, "Lots released to the destination market: " + I2S(released) + ".")
            endif
            if WC3PocCargoUsed[i] == 0 then
                set WC3PocCarrier[i] = null
            endif
            call WC3Poc_VeteranFreight(p, u)
            call WC3Poc_StampCoastalService(p, n, port)
            if recurring then
                call WC3Poc_StoryCost(p, 0 - WC3PocDispatchPay[n] - 2, 0)
                call WC3Poc_Say(p, "Standing order delivered. Paid " + I2S(WC3PocDispatchPay[n] - 8) + " gold plus your 10 gold bond. No bonus trust.")
            else
                call WC3Poc_StoryCost(p, -WC3PocDispatchPay[n] - 10, 0)
                set WC3PocDispatchFulfilled[i * 64 + n] = true
                set WC3PocDispatchRenewAfter[i * 64 + n] = WC3PocCouncilRounds + 6
                set WC3PocPortRespect[i * 32 + port] = WC3PocPortRespect[i * 32 + port] + 2
                call WC3Poc_Say(p, "Delivered: " + WC3PocDispatchTitle[n] + ". Paid " + I2S(WC3PocDispatchPay[n]) + " gold plus your 10 gold bond, and gained 2 local trust.")
            endif
        else
            call WC3Poc_Say(p, "Dispatch closed without delivery. The sponsor retained the bond.")
        endif
    endif
    set u = null
endfunction

// This is cancellation for changed port access, not payment for delivery.
function WC3Poc_DispatchReturn takes player p, integer i returns boolean
    local integer n = WC3PocDispatchActive[i]
    local integer fromPort = WC3PocDispatchFrom[n]
    local integer kind = WC3PocDispatchGood[n]
    local integer lots = WC3PocDispatchLots[n]
    local unit u = WC3PocDispatchCarrier[i]
    local integer refund = 6
    local boolean country = WC3PocCountryBondReady[i] and WC3Poc_SponsorAudience(i, 11)
    local boolean coastal = not country and not WC3PocFujianGuaranteeUsed[i] and WC3Poc_CoastalHonor(p, 2, fromPort)
    local integer key = i * 64 + n
    if country or coastal then
        set refund = 10
    endif
    if n <= 0 or WC3PocCouncilRounds >= WC3PocDispatchDeadline[i] or WC3Poc_PoliticalTradeOpen(p, WC3PocDispatchTo[n]) then
        call WC3Poc_Say(p, "A bond return requires an active order and a destination closed to you before the deadline.")
    elseif not WC3Poc_PoliticalTradeOpen(p, fromPort) or u == null or u != WC3PocCarrier[i] or WC3PocCargo[i * 16 + kind] < lots or WC3Poc_FindPortMatching(p, u, fromPort) != fromPort or WC3Poc_HasIllicitPrefix(i, kind, lots) then
        call WC3Poc_Say(p, "Bring the exact carrier and lawful bonded goods back to the open booking harbor.")
    elseif WC3Poc_StoryCost(p, -refund, 0) then
        // A documented closure pauses a purchased license's first commission,
        // but never reopens an ordinary offer or restores a standing cooldown.
        set WC3PocDispatchClosed[key] = WC3PocDispatchStudy[n] == 0 or WC3PocDispatchFulfilled[key]
        set WC3PocDispatchActive[i] = 0
        set WC3PocDispatchRenewing[i] = false
        set WC3PocDispatchCarrier[i] = null
        if country then
            set WC3PocCountryBondReady[i] = false
            call WC3Poc_Say(p, "Country guarantee redeemed: your full 10 gold bond was returned. You kept the goods.")
        elseif coastal then
            set WC3PocFujianGuaranteeUsed[i] = true
            call WC3Poc_Say(p, "Quanzhou guarantee redeemed: your full 10 gold bond was returned. You kept the goods.")
        else
            call WC3Poc_Say(p, "Order closed after the port closure. The sponsor returned 6 of your 10 gold bond; you kept the goods.")
        endif
        if not WC3PocDispatchClosed[key] then
            call WC3Poc_Say(p, "Your licensed commission can be booked again once trade reopens. A new bond is required.")
        endif
        set u = null
        return true
    endif
    set u = null
    return false
endfunction

function WC3Poc_DispatchBook takes player p, integer i, integer n, boolean recurring returns nothing
    local integer port
    local integer origin
    local integer window = 0
    local unit u
    if n < 1 or n > WC3PocDispatchCount or WC3PocDispatchActive[i] != 0 then
        call WC3Poc_Say(p, "Pick one current offer while you have no active dispatch.")
        return
    endif
    set origin = WC3PocDispatchFrom[n]
    set port = WC3Poc_MarketPort(p)
    set u = WC3PocCarrier[i]
    if port != origin or not WC3Poc_DispatchOffer(n) or (not recurring and WC3PocDispatchClosed[i * 64 + n]) then
        call WC3Poc_Say(p, "That offer is no longer open here. Check the wharf's freight offers.")
    elseif WC3PocDispatchStudy[n] > 0 and not WC3PocBranchStudyDone[i * 32 + WC3PocDispatchStudy[n]] then
        call WC3Poc_Say(p, "Before posting a bond, fund this institution: " + WC3PocBranchStudyName[WC3PocDispatchStudy[n]])
    elseif not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "The local board cannot engage an enemy commission.")
    elseif not WC3Poc_PoliticalTradeOpen(p, WC3PocDispatchTo[n]) then
        call WC3Poc_Say(p, "Dispatch destination closed to you. No bond taken.")
    elseif u == null or WC3PocCargo[i * 16 + WC3PocDispatchGood[n]] < WC3PocDispatchLots[n] then
        call WC3Poc_Say(p, "Load the requested goods before posting a dispatch bond.")
    elseif WC3Poc_HasIllicitPrefix(i, WC3PocDispatchGood[n], WC3PocDispatchLots[n]) then
        call WC3Poc_Say(p, "A bonded dispatch requires unmarked cargo first in the hold.")
    elseif recurring and not WC3Poc_DispatchRenewable(i, n) then
        call WC3Poc_Say(p, "Standing freight needs a completed first delivery, Warehouse Accounts, 8 origin trust, an elapsed cooldown and room at the destination.")
    elseif not WC3Poc_StoryCost(p, 10, 0) then
        call WC3Poc_Say(p, "A dispatch requires a refundable 10 gold delivery bond.")
    else
        set WC3PocDispatchActive[i] = n
        set WC3PocDispatchRenewing[i] = recurring
        if recurring then
            set WC3PocDispatchRenewAfter[i * 64 + n] = WC3PocCouncilRounds + 18
        endif
        set WC3PocDispatchCarrier[i] = u
        set window = WC3Poc_DispatchTerms(p, i, n)
        set WC3PocDispatchDeadline[i] = WC3PocCouncilRounds + window
        call WC3Poc_Say(p, "Booked on " + GetUnitName(u) + ". Keep the cargo aboard and deliver it at the wharf in " + WC3PocPortName[WC3PocDispatchTo[n]] + " before the deadline. Time allowed in council rounds: " + I2S(window) + ".")
    endif
    set u = null
endfunction

function WC3Poc_DispatchStart takes player p, integer i, integer n returns nothing
    call WC3Poc_DispatchBook(p, i, n, false)
endfunction

function WC3Poc_DispatchTick takes nothing returns nothing
    local integer i = 0
    local unit u = null
    loop
        exitwhen i >= 12
        if WC3PocDispatchActive[i] != 0 then
            set u = WC3PocDispatchCarrier[i]
            if WC3PocCouncilRounds >= WC3PocDispatchDeadline[i] or u == null or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or GetOwningPlayer(u) != Player(i) or u != WC3PocCarrier[i] then
                call WC3Poc_DispatchClose(Player(i), i, false)
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function WC3Poc_DispatchBoard takes player p, integer i returns nothing
    local integer port = WC3Poc_MarketPeekPort(p)
    local integer n = WC3PocDispatchActive[i]
    local integer shown = 0
    local integer good = 0
    local integer quote = 0
    local string status = ""
    if n != 0 then
        call WC3Poc_Say(p, "Active: " + WC3PocDispatchTitle[n] + " | destination: " + WC3PocPortName[WC3PocDispatchTo[n]] + ". Use the wharf's freight offers to deliver or abandon it.")
        call WC3Poc_Say(p, "Council rounds remaining: " + I2S(IMaxBJ(0, WC3PocDispatchDeadline[i] - WC3PocCouncilRounds)) + ".")
        if WC3PocCouncilRounds < WC3PocDispatchDeadline[i] and not WC3Poc_PoliticalTradeOpen(p, WC3PocDispatchTo[n]) then
            call WC3Poc_Say(p, "The destination closed after booking. The deadline is unchanged. Mark the return harbor from the wharf's freight offers.")
            if WC3PocCountryBondReady[i] and WC3Poc_SponsorAudience(i, 11) then
                call WC3Poc_Say(p, "Before the deadline, take the same loaded carrier back to " + WC3PocPortName[WC3PocDispatchFrom[n]] + " and reclaim the full 10 gold bond at the wharf.")
            elseif not WC3PocFujianGuaranteeUsed[i] and WC3Poc_CoastalHonor(p, 2, WC3PocDispatchFrom[n]) then
                call WC3Poc_Say(p, "Quanzhou guarantee available for this qualifying bond return: 10 gold.")
            else
                call WC3Poc_Say(p, "Before the deadline, take the same loaded carrier back to " + WC3PocPortName[WC3PocDispatchFrom[n]] + " and reclaim 6 gold of the bond at the wharf.")
            endif
        endif
        return
    endif
    if port == 0 then
        call WC3Poc_Say(p, "Visit a harbor with your carrier, or start from a local berth.")
        return
    endif
    if not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "This harbor's freight board is closed to your commission.")
        return
    endif
    set n = 1
    loop
        exitwhen n > WC3PocDispatchCount
        if WC3PocDispatchFrom[n] == port and WC3Poc_DispatchOffer(n) and WC3PocDispatchStudy[n] > 0 and not WC3PocBranchStudyDone[i * 32 + WC3PocDispatchStudy[n]] then
            set shown = shown + 1
            call WC3Poc_Say(p, WC3PocDispatchTitle[n] + " | requires: " + WC3PocBranchStudyName[WC3PocDispatchStudy[n]])
        elseif WC3PocDispatchFrom[n] == port and WC3Poc_DispatchOffer(n) and not WC3PocDispatchClosed[i * 64 + n] then
            set shown = shown + 1
            set good = WC3PocDispatchGood[n]
            set status = ""
            if not WC3Poc_PoliticalTradeOpen(p, WC3PocDispatchTo[n]) then
                set status = " [destination closed]"
            endif
            call WC3Poc_Say(p, I2S(n) + ". " + WC3PocDispatchTitle[n] + ": " + WC3PocDispatchBrief[n])
            call WC3Poc_Say(p, "-dispatch take " + I2S(n) + " | " + I2S(WC3PocDispatchLots[n]) + " " + WC3PocGoodName[WC3PocDispatchGood[n]] + " lots to " + WC3PocPortName[WC3PocDispatchTo[n]] + " | payout: " + I2S(WC3PocDispatchPay[n]) + " gold and 2 destination trust." + " Council rounds allowed: " + I2S(WC3Poc_DispatchTerms(p, i, n)) + "." + status)
            if status == "" then
                set quote = WC3Poc_MarketLotEstimate(i, port, good, WC3PocDispatchLots[n])
                if quote < 0 then
                    call WC3Poc_Say(p, "Local stock cannot fill the whole order. Bring your own lawful cargo or wait for restocking.")
                else
                    call WC3Poc_Say(p, "Buying the entire order here now: " + I2S(quote) + " gold for cargo, plus a refundable 10 gold bond. Net after cargo: " + I2S(WC3PocDispatchPay[n] - quote) + " gold before travel costs.")
                endif
            endif
        elseif WC3PocDispatchFrom[n] == port and WC3Poc_DispatchOffer(n) and WC3Poc_DispatchRenewable(i, n) and WC3Poc_PoliticalTradeOpen(p, WC3PocDispatchTo[n]) then
            set shown = shown + 1
            set quote = WC3Poc_MarketLotEstimate(i, port, WC3PocDispatchGood[n], WC3PocDispatchLots[n])
            call WC3Poc_Say(p, "-dispatch charter " + I2S(n) + " | " + I2S(WC3PocDispatchLots[n]) + " " + WC3PocGoodName[WC3PocDispatchGood[n]] + " lots to " + WC3PocPortName[WC3PocDispatchTo[n]] + " | standing payout: " + I2S(WC3PocDispatchPay[n] - 8) + ".")
            if quote >= 0 then
                call WC3Poc_Say(p, "Net after purchasing all lots locally: " + I2S(WC3PocDispatchPay[n] - 8 - quote) + " gold before travel. Refundable bond: 10 gold.")
            endif
        endif
        set n = n + 1
    endloop
    if shown == 0 then
        call WC3Poc_Say(p, "No open offers at this harbor. Board listings rotate every 3 minutes.")
    endif
endfunction

function WC3Poc_DispatchChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string cmd = GetEventPlayerChatString()
    local integer n = 0
    if cmd == "-dispatch" then
        call WC3Poc_DispatchBoard(p, i)
    elseif cmd == "-dispatch deliver" then
        call WC3Poc_DispatchClose(p, i, true)
    elseif cmd == "-dispatch return" then
        call WC3Poc_DispatchReturn(p, i)
    elseif cmd == "-dispatch abandon" then
        call WC3Poc_DispatchClose(p, i, false)
    elseif SubString(cmd, 0, 18) == "-dispatch charter " then
        set n = S2I(SubString(cmd, 18, StringLength(cmd)))
        if n > 0 and cmd == "-dispatch charter " + I2S(n) then
            call WC3Poc_DispatchBook(p, i, n, true)
        endif
    elseif SubString(cmd, 0, 15) == "-dispatch take " then
        set n = S2I(SubString(cmd, 15, StringLength(cmd)))
        if n > 0 and cmd == "-dispatch take " + I2S(n) then
            call WC3Poc_DispatchStart(p, i, n)
        endif
    endif
    set p = null
endfunction

function WC3Poc_DispatchInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    // @DISPATCH_CATALOG@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-dispatch", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_DispatchChat)
    call TimerStart(CreateTimer(), 10.0, true, function WC3Poc_DispatchTick)
    set chat = null
endfunction
