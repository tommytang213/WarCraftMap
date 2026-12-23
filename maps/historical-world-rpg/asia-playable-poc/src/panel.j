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

function WC3Poc_PanelMode takes integer i, dialog clicked, button choice returns integer
    local integer mode = 0
    local integer key = i * 32
    if i < 0 or i >= 12 or clicked == null or choice == null then
        return -1
    endif
    loop
        exitwhen mode >= 32
        if clicked == WC3PocHarborOptionDialog[key + mode] and choice == WC3PocHarborPanelOption[key + mode] then
            return mode
        endif
        set mode = mode + 1
    endloop
    return -1
endfunction

function WC3Poc_MarketToolsShow takes player p, integer i, boolean notes returns nothing
    local integer g = 0
    local dialog page = WC3PocMarketMenu[i]
    call DialogClear(page)
    loop
        exitwhen g >= 16
        set WC3PocMarketMenuButton[i * 16 + g] = null
        set g = g + 1
    endloop
    if notes then
        set WC3PocMarketBulkChoice[i] = -2
        call DialogSetMessage(page, "Compare recorded prices by good")
    else
        set WC3PocMarketBulkChoice[i] = -3
        call DialogSetMessage(page, "Preview profit on the next lawful lot")
    endif
    set g = 1
    loop
        exitwhen g > WC3PocMarketGoods
        set WC3PocMarketMenuButton[i * 16 + g - 1] = DialogAddButton(page, WC3PocGoodName[g], 0)
        set g = g + 1
    endloop
    set WC3PocMarketMenuBack[i] = DialogAddButton(page, "Back to the market", 27)
    call DialogDisplay(p, page, true)
    set page = null
endfunction

function WC3Poc_MarketMenuShow takes player p, integer i, boolean buying returns nothing
    local dialog page = WC3PocMarketMenu[i]
    local integer port = WC3Poc_MarketPeekPort(p)
    local integer offset = i * 16
    local integer g = 1
    local integer post = 0
    local integer buy = 0
    local integer sell = 0
    local integer note = 0
    local unit visitor = WC3PocPortVisitor[i]
    set WC3PocMarketBulkChoice[i] = -1
    set WC3PocMarketMenuBuying[i] = buying
    set WC3PocMarketMenuPort[i] = port
    set WC3PocMarketMenuVisitor[i] = visitor
    set WC3PocMarketWorldSite[i] = WC3PocWorldBoundSite[i]
    call DialogClear(page)
    // Clear old handles before issuing new goods buttons.
    loop
        exitwhen g > 16
        set WC3PocMarketMenuButton[offset + g - 1] = null
        set g = g + 1
    endloop
    if port > 0 and visitor != null and WC3Poc_PoliticalTradeOpen(p, port) then
        if buying then
            call DialogSetMessage(page, WC3PocPortName[port] + " | Select a good to buy")
        else
            call DialogSetMessage(page, WC3PocPortName[port] + " | Select a good to sell")
        endif
        set g = 1
        loop
            exitwhen g > WC3PocMarketGoods
            set post = port * 16 + g
            set note = WC3Poc_QuoteKey(i, port, g)
            set WC3PocMerchantLastPrice[note] = WC3Poc_Bid(i, port, post)
            set WC3PocMerchantLastRound[note] = WC3PocCouncilRounds
            if buying and WC3PocMarketOffer[post] > 0 then
                set buy = WC3Poc_BuyPrice(i, port, post)
                set WC3PocMarketMenuButton[offset + g - 1] = DialogAddButton(page, "Buy: " + WC3PocGoodName[g] + " | " + I2S(buy) + " gold", 0)
            endif
            if not buying and WC3PocCargo[i * 16 + g] > 0 and WC3PocMarketDemand[post] > 0 then
                set sell = WC3Poc_Bid(i, port, post)
                set WC3PocMarketMenuButton[offset + g + 5] = DialogAddButton(page, "Sell: " + WC3PocGoodName[g] + " | " + I2S(sell) + " gold", 0)
            endif
            set g = g + 1
        endloop
    else
        call DialogSetMessage(page, "Trade needs a carrier at an open harbor.")
    endif
    set WC3PocMarketMenuButton[offset + 12] = DialogAddButton(page, "My recorded market prices", 0)
    set WC3PocMarketMenuButton[offset + 13] = DialogAddButton(page, "Preview cargo sale margin", 0)
    set WC3PocMarketMenuButton[offset + 14] = DialogAddButton(page, "Use a selected original ship for future cargo", 0)
    set WC3PocMarketMenuButton[offset + 15] = DialogAddButton(page, "Read merchant standing and net profit", 0)
    set WC3PocMarketMenuBack[i] = DialogAddButton(page, "Back to the map", 27)
    call DialogDisplay(p, page, true)
    set visitor = null
    set page = null
endfunction

function WC3Poc_MarketWorldCurrent takes player p, integer i, integer port, unit carrier returns boolean
    local integer site = WC3PocMarketWorldSite[i]
    if site <= 0 then
        return not WC3PocWorldLive
    endif
    return site == WC3PocWorldBoundSite[i] and WC3PocWorldRole[site] == WC3PocWorldWharf and carrier == WC3PocWorldBoundActor[i] and WC3Poc_LocalPort(p) == port
endfunction

// Trace the same stock/demand transitions as consecutive Trade calls. Each
// quote binds the marginal price and the ordered sellable lots, not an average.
function WC3Poc_MarketBulkQuote takes player p, integer i, integer choice, integer wanted, boolean snapshot returns integer
    local integer port = WC3PocMarketMenuPort[i]
    local unit carrier = WC3PocMarketMenuVisitor[i]
    local integer good = 1 + ModuloInteger(choice, 6)
    local integer k = port * 16 + good
    local integer dispatch = WC3PocDispatchActive[i]
    local integer reserved = 0
    local integer count = 0
    local integer n = 0
    local integer slot = 0
    local integer base = WC3Poc_LotBase(i, good)
    local integer price = 0
    local integer sum = 0
    local boolean buy = choice < 6
    if choice < 0 or choice > 11 or port <= 0 or carrier == null or GetPlayerId(p) != i or wanted < 1 or wanted > 8 or (WC3PocCargoUsed[i] > 0 and WC3PocCarrier[i] != carrier) or not WC3Poc_MarketWorldCurrent(p, i, port, carrier) or WC3Poc_MarketPeekPort(p) != port or WC3PocPortVisitor[i] != carrier or not WC3Poc_PoliticalTradeOpen(p, port) then
        set carrier = null
        return -1
    endif
    if buy then
        set count = IMinBJ(WC3PocMarketOffer[k], WC3Poc_HoldCapacity(i, carrier) - WC3PocCargoUsed[i])
    else
        if dispatch != 0 and WC3PocDispatchGood[dispatch] == good then
            set reserved = WC3PocDispatchLots[dispatch]
        endif
        set count = IMinBJ(WC3PocMarketDemand[k], WC3PocCargo[i * 16 + good] - reserved)
    endif
    set carrier = null
    if count < wanted then
        return -1
    endif
    loop
        exitwhen n >= wanted
        set slot = i * 8 + n
        if buy then
            set price = WC3Poc_BuyPriceAtStock(i, port, k, WC3PocMarketOffer[k] - n)
        else
            if WC3PocLotIllicit[base + reserved + n] then
                return -1
            endif
            set price = WC3Poc_BidAtDemand(i, port, k, WC3PocMarketDemand[k] - n)
            if snapshot then
                set WC3PocMarketBulkBasis[slot] = WC3PocLotBasis[base + reserved + n]
                set WC3PocMarketBulkOrigin[slot] = WC3PocLotOrigin[base + reserved + n]
            elseif WC3PocMarketBulkBasis[slot] != WC3PocLotBasis[base + reserved + n] or WC3PocMarketBulkOrigin[slot] != WC3PocLotOrigin[base + reserved + n] then
                return -1
            endif
        endif
        if snapshot then
            set WC3PocMarketBulkPrice[slot] = price
        elseif WC3PocMarketBulkPrice[slot] != price then
            return -1
        endif
        set sum = sum + price
        set n = n + 1
    endloop
    return sum
endfunction

function WC3Poc_MarketBulkCommit takes player p, integer i, integer wanted returns boolean
    local integer choice = WC3PocMarketBulkChoice[i]
    local integer port = WC3PocMarketMenuPort[i]
    local integer good = 1 + ModuloInteger(choice, 6)
    local integer total = 0
    local integer n = 0
    if wanted < 1 or wanted > WC3PocMarketBulkLimit[i] then
        return false
    endif
    set total = WC3Poc_MarketBulkQuote(p, i, choice, wanted, false)
    if total < 0 then
        call WC3Poc_Say(p, "Market price, carrier or eligible lots changed. Nothing traded.")
        return false
    elseif choice < 6 and GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) < total then
        call WC3Poc_Say(p, "Not enough gold. Nothing changed.")
        return false
    endif
    // Warcraft dispatches this synchronized action as one callback; no timer
    // or other order runs between the validated lots.
    loop
        exitwhen n >= wanted
        call WC3Poc_Trade(p, port, good, choice < 6)
        set n = n + 1
    endloop
    return true
endfunction

function WC3Poc_MarketBulkShow takes player p, integer i, integer choice returns nothing
    local integer n = 0
    local integer total = 0
    local integer good = 1 + ModuloInteger(choice, 6)
    local dialog page = WC3PocMarketMenu[i]
    set WC3PocMarketBulkChoice[i] = choice
    set WC3PocMarketBulkLimit[i] = 0
    call DialogClear(page)
    loop
        exitwhen n >= 16
        set WC3PocMarketMenuButton[i * 16 + n] = null
        set n = n + 1
    endloop
    if choice < 6 then
        call DialogSetMessage(page, "Choose quantity to buy: " + WC3PocGoodName[good])
    else
        call DialogSetMessage(page, "Choose quantity to sell: " + WC3PocGoodName[good])
    endif
    set n = 1
    loop
        exitwhen n > 8
        set total = WC3Poc_MarketBulkQuote(p, i, choice, n, true)
        exitwhen total < 0
        set WC3PocMarketMenuButton[i * 16 + n - 1] = DialogAddButton(page, I2S(n) + " lots | Exact total: " + I2S(total) + " gold", 0)
        set WC3PocMarketBulkLimit[i] = n
        set n = n + 1
    endloop
    if WC3PocMarketBulkLimit[i] == 0 then
        call DialogSetMessage(page, "No valid lots at this quote.")
    endif
    set WC3PocMarketMenuBack[i] = DialogAddButton(page, "Back to the market", 27)
    call DialogDisplay(p, page, true)
    set page = null
endfunction

function WC3Poc_MarketMenuClick takes player p, integer i, button clicked returns nothing
    local integer n = 0
    local integer k = 0
    local integer choice = WC3PocMarketBulkChoice[i]
    if clicked == null then
        return
    endif
    if clicked == WC3PocMarketMenuBack[i] then
        call DialogDisplay(p, WC3PocMarketMenu[i], false)
        if choice != -1 then
            call WC3Poc_MarketMenuShow(p, i, WC3PocMarketMenuBuying[i])
        endif
        return
    endif
    loop
        exitwhen n >= 16
        if clicked == WC3PocMarketMenuButton[i * 16 + n] then
            loop
                exitwhen k >= 16
                set WC3PocMarketMenuButton[i * 16 + k] = null
                set k = k + 1
            endloop
            if choice >= 0 then
                call WC3Poc_MarketBulkCommit(p, i, n + 1)
                call WC3Poc_MarketMenuShow(p, i, choice < 6)
            elseif choice == -2 and n < WC3PocMarketGoods then
                call DialogDisplay(p, WC3PocMarketMenu[i], false)
                call WC3Poc_MarketNotes(p, n + 1)
            elseif choice == -3 and n < WC3PocMarketGoods then
                call DialogDisplay(p, WC3PocMarketMenu[i], false)
                call WC3Poc_MarketMargin(p, n + 1)
            elseif choice == -1 and n < 12 then
                call WC3Poc_MarketBulkShow(p, i, n)
            elseif choice == -1 and (n == 12 or n == 13) then
                call WC3Poc_MarketToolsShow(p, i, n == 12)
            elseif choice == -1 and n == 14 then
                call DialogDisplay(p, WC3PocMarketMenu[i], false)
                call WC3Poc_MarketSelectHull(p)
            elseif choice == -1 and n == 15 then
                call DialogDisplay(p, WC3PocMarketMenu[i], false)
                call WC3Poc_Say(p, "Merchant standing: " + I2S(WC3PocMerchantScore[i]) + " | Realized chosen sales: " + I2S(WC3PocMerchantProfit[i]) + " gold net on purchased lots. Repeating the same good between the same two ports earns less standing.")
            endif
            return
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_StoryMenuClear takes integer i returns nothing
    local integer n = 1
    call DialogClear(WC3PocStoryMenu[i])
    loop
        exitwhen n > 17
        set WC3PocStoryMenuButton[i * 24 + n] = null
        set WC3PocStoryMenuId[i * 24 + n] = 0
        set n = n + 1
    endloop
endfunction

function WC3Poc_StoryMenuOption takes integer i, integer n, string caption returns nothing
    set WC3PocStoryMenuButton[i * 24 + n] = DialogAddButton(WC3PocStoryMenu[i], caption, 0)
endfunction

function WC3Poc_StoryMenuBoard takes player p, integer i, integer page returns nothing
    local integer port = WC3Poc_LocalPort(p)
    local integer n = 1
    local integer count = 0
    local integer cell = 0
    local integer skip = (page - 1) * 5
    local integer lead = 0
    local integer active = WC3PocCurrentStory[i]
    call WC3Poc_StoryMenuClear(i)
    if WC3PocQuestNpcReady then
        set port = WC3Poc_QuestNpcSessionPort(p, i)
    endif
    set WC3PocStoryMenuAt[i] = port
    set WC3PocStoryMenuPage[i] = page
    set WC3PocStoryMenuShown[i] = 0
    set WC3PocStoryMenuBranch[i] = 0
    if WC3PocQuestNpcReady and port == 0 then
        call DialogSetMessage(WC3PocStoryMenu[i], "Visit the local quest giver with your traveler.")
    elseif WC3PocCurrentBranch[i] != 0 then
        call DialogSetMessage(WC3PocStoryMenu[i], "Story in progress")
        call WC3Poc_StoryMenuOption(i, 6, WC3PocStoryTitle[active])
    elseif port > 0 then
        if WC3PocQuestNpcReady then
            set lead = WC3PocPortOpeningFollowup[port]
            if lead > 0 and (WC3PocStoryResult[WC3Poc_StoryResultIndex(i, lead)] != 0 or not WC3Poc_StoryIsOffered(lead, i)) then
                set lead = 0
            endif
        endif
        // Put the captain's own local sequel chain before unrelated offers.
        loop
            exitwhen n > WC3PocStoryCount
            if WC3Poc_StoryLocalFollowup(p, i, port, n, 0) then
                set count = count + 1
                if count > skip and count <= skip + 5 then
                    set cell = count - skip
                    set WC3PocStoryMenuId[i * 24 + cell] = n
                    call WC3Poc_StoryMenuOption(i, cell, WC3PocStoryTitle[n])
                endif
            endif
            set n = n + 1
        endloop
        if lead > 0 and not WC3Poc_StoryLocalFollowup(p, i, port, lead, 0) then
            set count = count + 1
            if count > skip and count <= skip + 5 then
                set cell = count - skip
                set WC3PocStoryMenuId[i * 24 + cell] = lead
                call WC3Poc_StoryMenuOption(i, cell, WC3PocStoryTitle[lead])
            endif
        endif
        set n = 1
        loop
            exitwhen n > WC3PocStoryCount
            if n != lead and WC3PocStoryPort[n] == port and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] == 0 and WC3Poc_StoryIsOffered(n, i) and not WC3Poc_StoryLocalFollowup(p, i, port, n, 0) then
                set count = count + 1
                if count > skip and count <= skip + 5 then
                    set cell = count - skip
                    set WC3PocStoryMenuId[i * 24 + cell] = n
                    call WC3Poc_StoryMenuOption(i, cell, WC3PocStoryTitle[n])
                endif
            endif
            set n = n + 1
        endloop
        if count == 0 then
            call DialogSetMessage(WC3PocStoryMenu[i], "No offers at this harbor right now.")
        else
            call DialogSetMessage(WC3PocStoryMenu[i], WC3PocPortName[port] + " | Local stories")
        endif
        if count > skip + 5 then
            call WC3Poc_StoryMenuOption(i, 7, "Next offers")
        endif
        if page > 1 then
            call WC3Poc_StoryMenuOption(i, 8, "Previous offers")
        endif
    else
        call DialogSetMessage(WC3PocStoryMenu[i], "Approach a harbor to see its local offers.")
    endif
    call WC3Poc_StoryMenuOption(i, 9, "Back to the map")
    call DialogDisplay(p, WC3PocStoryMenu[i], true)
endfunction

function WC3Poc_StoryMenuQuote takes player p, integer b, string label returns nothing
    local integer n = b / 2
    local integer prior = WC3PocStoryWorldBranch[n]
    local string effect = WC3Poc_StoryImpactText(b)
    call WC3Poc_Say(p, label + WC3PocStoryLabel[b] + " | " + WC3PocPortName[WC3PocStoryDestination[b]])
    call WC3Poc_Say(p, "Pay now: " + I2S(WC3PocStoryCostGold[b]) + " gold / " + I2S(WC3PocStoryCostLumber[b]) + " lumber. Completion payout: " + I2S(WC3PocStoryRewardGold[b]) + " gold / " + I2S(WC3PocStoryRewardLumber[b]) + " lumber.")
    call WC3Poc_Say(p, "Net after completion: " + I2S(WC3PocStoryRewardGold[b] - WC3PocStoryCostGold[b]) + " gold / " + I2S(WC3PocStoryRewardLumber[b] - WC3PocStoryCostLumber[b]) + " lumber. Trust at " + WC3PocPortName[WC3PocStoryPort[n]] + ": " + I2S(WC3PocStoryRespect[b]) + ".")
    if WC3PocStoryImpactType[b] > 0 and WC3PocStoryImpactSettled[n] then
        if prior == n * 2 or prior == n * 2 + 1 then
            call WC3Poc_Say(p, "Shared outcome already settled: " + WC3PocStoryLabel[prior] + ". Your personal payout and trust remain available.")
        else
            call WC3Poc_Say(p, "Shared outcome already settled. Your personal payout and trust remain available.")
        endif
    elseif effect != "" then
        call WC3Poc_Say(p, effect)
    endif
endfunction

function WC3Poc_StoryMenuDetail takes player p, integer i, boolean confirmAbandon returns nothing
    local integer n = WC3PocCurrentStory[i]
    local integer b = WC3PocCurrentBranch[i]
    if n <= 0 then
        call WC3Poc_StoryMenuBoard(p, i, 1)
        return
    endif
    call WC3Poc_StoryMenuClear(i)
    set WC3PocStoryMenuShown[i] = n
    set WC3PocStoryMenuBranch[i] = b
    if confirmAbandon then
        call DialogSetMessage(WC3PocStoryMenu[i], "Abandoning loses the gold and lumber spent, and 1 local trust.")
        call WC3Poc_StoryMenuOption(i, 16, "Confirm abandonment")
        call WC3Poc_StoryMenuOption(i, 17, "Keep the active story")
    elseif b != 0 then
        call DialogSetMessage(WC3PocStoryMenu[i], WC3PocStoryTitle[n] + " | " + WC3PocPortName[WC3PocStoryDestination[b]])
        call WC3Poc_StoryMenuOption(i, 13, "Mark the story destination")
        if not WC3PocQuestNpcReady or (WC3PocQuestNpcActor[i] == WC3PocStoryTraveler[i] and WC3Poc_QuestNpcSessionPort(p, i) == WC3PocStoryDestination[b]) then
            call WC3Poc_StoryMenuOption(i, 14, "Complete the story")
        else
            call WC3Poc_Say(p, "Bring the committed traveler to the destination quest giver.")
        endif
        call WC3Poc_StoryMenuOption(i, 15, "Abandon the story")
        call WC3Poc_StoryMenuOption(i, 9, "Back to the map")
    else
        call DialogSetMessage(WC3PocStoryMenu[i], WC3PocStoryTitle[n])
        call WC3Poc_Say(p, WC3PocStoryBrief[n])
        if WC3PocStoryGateKind[n] == 15 then
            call WC3Poc_Say(p, "Required companion: " + WC3PocCrewName[WC3PocStoryGateValue[n]] + ".")
        elseif not WC3PocQuestNpcReady then
            call WC3Poc_StoryMenuOption(i, 12, "Use the nearest traveler")
            call WC3Poc_StoryMenuOption(i, 11, "Use the selected unit as traveler")
        endif
        call WC3Poc_StoryMenuQuote(p, 2 * n, "A: ")
        call WC3Poc_StoryMenuQuote(p, 2 * n + 1, "B: ")
        if WC3Poc_StoryDestinationReady(WC3PocStoryDestination[2 * n]) then
            call WC3Poc_StoryMenuOption(i, 10, "A: " + I2S(WC3PocStoryCostGold[2 * n]) + " gold / " + I2S(WC3PocStoryCostLumber[2 * n]) + " lumber to accept")
        else
            call WC3Poc_Say(p, "Choice A destination contact is unavailable.")
        endif
        if WC3Poc_StoryDestinationReady(WC3PocStoryDestination[2 * n + 1]) then
            call WC3Poc_StoryMenuOption(i, 6, "B: " + I2S(WC3PocStoryCostGold[2 * n + 1]) + " gold / " + I2S(WC3PocStoryCostLumber[2 * n + 1]) + " lumber to accept")
        else
            call WC3Poc_Say(p, "Choice B destination contact is unavailable.")
        endif
        call WC3Poc_StoryMenuOption(i, 17, "Return to local offers")
    endif
    call DialogDisplay(p, WC3PocStoryMenu[i], true)
endfunction

function WC3Poc_StoryMenuAction takes player p, integer i, integer action returns nothing
    local integer shown = WC3PocStoryMenuShown[i]
    local integer branch = WC3PocStoryMenuBranch[i]
    local integer n = 0
    if action == 9 then
        return
    elseif shown == 0 then
        if action >= 1 and action <= 5 then
            set n = WC3PocStoryMenuId[i * 24 + action]
            if n > 0 and (WC3PocQuestNpcReady or WC3Poc_LocalPort(p) == WC3PocStoryMenuAt[i]) and WC3Poc_StoryIsOffered(n, i) and WC3Poc_StoryPreview(p, i, n) then
                call WC3Poc_StoryMenuDetail(p, i, false)
                return
            endif
        elseif action == 6 then
            call WC3Poc_StoryMenuDetail(p, i, false)
            return
        elseif action == 7 then
            call WC3Poc_StoryMenuBoard(p, i, WC3PocStoryMenuPage[i] + 1)
            return
        elseif action == 8 and WC3PocStoryMenuPage[i] > 1 then
            call WC3Poc_StoryMenuBoard(p, i, WC3PocStoryMenuPage[i] - 1)
            return
        endif
    elseif shown == WC3PocCurrentStory[i] and branch == WC3PocCurrentBranch[i] then
        if branch == 0 then
            if action == 6 or action == 10 then
                if action == 6 then
                    set n = 1
                endif
                call WC3Poc_StoryPick(p, i, n)
            elseif action == 11 and WC3PocCivicSelectionCount[i] == 1 then
                call WC3Poc_StoryTravelerChoose(p, i, WC3PocCivicWoodActor[i])
            elseif action == 12 then
                set WC3PocStoryPreferredTraveler[i] = null
            elseif action == 17 then
                call WC3Poc_StoryMenuBoard(p, i, 1)
                return
            endif
        elseif action == 13 then
            call WC3Poc_RouteStory(p, i)
            return
        elseif action == 14 then
            call WC3Poc_StoryClose(p, i, true)
            call WC3Poc_StoryCompletionCue(p, i, shown, branch)
        elseif action == 15 then
            call WC3Poc_StoryMenuDetail(p, i, true)
            return
        elseif action == 16 then
            call WC3Poc_StoryClose(p, i, false)
        endif
        call WC3Poc_StoryMenuDetail(p, i, false)
        return
    endif
    call WC3Poc_StoryMenuBoard(p, i, 1)
endfunction

// Background advice is a local clerk's reading of the existing opening order.
// It never books an order, changes a reward, or fabricates completion.
function WC3Poc_OpeningOriginStoryLine takes integer i, integer port returns string
    local integer origin = WC3PocBackground[i]
    local integer lead = WC3PocPortOpeningFollowup[port]
    local integer result = 0
    if origin < 1 or origin > 3 or lead <= 0 or WC3PocStoryGateKind[lead] != 20 or WC3PocStoryPort[lead] != port then
        return ""
    endif
    if not WC3Poc_StoryPlayerGateOpen(lead, i) then
        return ""
    endif
    set result = WC3PocStoryResult[WC3Poc_StoryResultIndex(i, lead)]
    if result == lead * 2 or result == lead * 2 + 1 then
        if WC3PocStoryWorldBranch[lead] != result or WC3PocStoryWorldPlayer[lead] != i + 1 then
            return WC3Poc_StoryReceiptText(i, lead, result)
        endif
    endif
    if result == lead * 2 then
        if port == 3 then
            return "Your first agreement opened the public counter to short silk lengths. It was not another freight payment."
        endif
        return "Your first agreement opened small rice sales at the ferry landing. The choice is recorded."
    elseif result == lead * 2 + 1 then
        if port == 3 then
            return "Your first agreement gave the Hangzhou weavers a standing bid for the matched silk."
        endif
        return "Your first agreement added the ferry order to the Hue rice trader's tally."
    elseif result != 0 or not WC3Poc_StoryIsOffered(lead, i) then
        return ""
    endif
    if port == 3 then
        if origin == 1 then
            return "Merchant, a public silk counter eases local buying; a sample returned to Hangzhou creates a standing bid. Which market suits your next cargo?"
        elseif origin == 2 then
            return "Pilot, you can settle here without another voyage, or carry the sample tally back to Hangzhou and establish a silk buyer."
        endif
        return "Factor, Xu needs a clear tally. Choose the local public counter or take the sample record back to the Hangzhou weavers."
    elseif port == 9 then
        if origin == 1 then
            return "Merchant, a local bowl counter opens small rice sales; a return order to Hue creates demand there. Choose your next market."
        elseif origin == 2 then
            return "Pilot, feed the ferry crews here or return to Hue with the paid order. The latter keeps your river route active."
        endif
        return "Factor, the ferry keeper can record small measures here, or you can bring the paid account to Hue for the next purchase."
    endif
    return ""
endfunction

function WC3Poc_OpeningOriginFreightLine takes integer i, integer port, integer offer returns string
    local integer origin = WC3PocBackground[i]
    if origin < 1 or origin > 3 or not WC3PocDispatchOpening[offer] or WC3PocDispatchFrom[offer] != port or WC3PocDispatchFulfilled[i * 64 + offer] then
        return ""
    endif
    if offer == 27 then
        if origin == 1 then
            return "Merchant, reserve just one dry silk bolt and the 10-gold bond. Wenzhou pays on delivery; ask Xu about the next sale."
        elseif origin == 2 then
            return "Pilot, Wenzhou is the receiving berth. Keep this order aboard the booked ship and speak to Xu after delivery."
        endif
        return "Factor, keep the silk tally intact. Xu in Wenzhou will need the checked tally before discussing the sample."
    elseif offer == 28 then
        if origin == 1 then
            return "Merchant, one rice lot and the 10-gold bond are enough. The Haojing ferry keeper pays on delivery; learn about the next sale."
        elseif origin == 2 then
            return "Pilot, take the booked ship to Haojing with its rice. The ferry keeper can discuss the next crossing after delivery."
        endif
        return "Factor, preserve the rice tally through delivery. The Haojing keeper can discuss the next account once it is checked."
    endif
    return ""
endfunction

function WC3Poc_QuestNpcInteract takes player p, unit npc, unit actor, integer port returns boolean
    local integer i = GetPlayerId(p)
    local integer branch = 0
    local string advice = ""
    if i < 0 or i >= 12 or not WC3PocQuestNpcReady or not WC3Poc_QuestNpcNear(p, npc, actor, port) then
        return false
    endif
    set WC3PocQuestNpcActor[i] = actor
    set WC3PocQuestNpcPort[i] = port
    set branch = WC3PocCurrentBranch[i]
    if branch != 0 and actor == WC3PocStoryTraveler[i] and port == WC3PocStoryDestination[branch] then
        call WC3Poc_StoryMenuDetail(p, i, false)
    else
        if branch == 0 and (port == 3 or port == 9) then
            set advice = WC3Poc_OpeningOriginStoryLine(i, port)
            if advice != "" then
                call WC3Poc_Say(p, advice)
            endif
        endif
        call WC3Poc_StoryMenuBoard(p, i, 1)
    endif
    return true
endfunction

function WC3Poc_StoryMenuClick takes player p, integer i, button clicked returns nothing
    local integer n = 1
    if clicked != null then
        loop
            exitwhen n > 17
            if clicked == WC3PocStoryMenuButton[i * 24 + n] then
                set WC3PocStoryMenuButton[i * 24 + n] = null
                call DialogDisplay(p, WC3PocStoryMenu[i], false)
                call WC3Poc_StoryMenuAction(p, i, n)
                return
            endif
            set n = n + 1
        endloop
    endif
endfunction

function WC3Poc_FreightAdd takes integer i, integer buttonId, string label returns nothing
    set WC3PocFreightButton[i * 16 + buttonId] = DialogAddButton(WC3PocFreightMenu[i], label, 0)
endfunction

function WC3Poc_LedgerAdd takes integer i, integer action, string label returns nothing
    set WC3PocLedgerButton[i * 16 + action] = DialogAddButton(WC3PocLedgerMenu[i], label, 0)
endfunction

// The starter contract's existing authority remains unchanged; the
// world-mode controls require the same exact live wharf visit at commit.
function WC3Poc_LedgerVisitReady takes player p, integer i, integer site, unit actor, integer port returns boolean
    if i < 0 or i >= 12 or i != GetPlayerId(p) then
        return false
    elseif not WC3PocWorldLive then
        return true
    endif
    return site > 0 and site == WC3PocWorldBoundSite[i] and WC3PocWorldRole[site] == WC3PocWorldWharf and actor != null and actor == WC3PocWorldBoundActor[i] and WC3PocWorldBoundVessel[i] == null and WC3PocWorldBoundCompany[i] == null and GetOwningPlayer(actor) == p and port > 0 and WC3Poc_LocalPort(p) == port
endfunction

function WC3Poc_LedgerShow takes player p, integer i, integer view, integer offer returns nothing
    local integer n = 0
    local integer active = WC3PocActive[i]
    local string message = "Starter contracts"
    local integer site = WC3PocWorldBoundSite[i]
    local integer port = WC3PocWorldPort[site]
    local unit actor = WC3PocWorldBoundActor[i]
    call DialogClear(WC3PocLedgerMenu[i])
    loop
        exitwhen n >= 16
        set WC3PocLedgerButton[i * 16 + n] = null
        set n = n + 1
    endloop
    set WC3PocLedgerWorldSite[i] = 0
    set WC3PocLedgerWorldPort[i] = 0
    set WC3PocLedgerWorldActor[i] = null
    if not WC3Poc_LedgerVisitReady(p, i, site, actor, port) then
        call WC3Poc_Say(p, "Return to your chosen wharf to read or settle its starter contracts.")
        set actor = null
        return
    endif
    set WC3PocLedgerWorldSite[i] = site
    set WC3PocLedgerWorldPort[i] = port
    set WC3PocLedgerWorldActor[i] = actor
    set actor = null
    set WC3PocLedgerMenuVersion[i] = WC3PocLedgerVersion[i]
    set WC3PocLedgerMenuActive[i] = active
    set WC3PocLedgerView[i] = view
    set WC3PocLedgerOffer[i] = offer
    set WC3PocLedgerMenuHero[i] = WC3PocVessel[i]
    if view == 1 and offer > 0 and offer <= 5 then
        set message = WC3PocTitle[offer] + " | " + WC3PocBrief[offer] + " Pay: " + I2S(WC3PocGoldPay[offer]) + " gold and " + I2S(WC3PocLumberPay[offer]) + " lumber."
        if offer == 1 or offer == 4 then
            set WC3PocLedgerMenuHero[i] = WC3Poc_Hero(p)
            if WC3PocLedgerMenuHero[i] != null then
                set message = message + " | Tracked captain: " + GetUnitName(WC3PocLedgerMenuHero[i])
            endif
        endif
        if (offer != 1 and offer != 4) or WC3PocLedgerMenuHero[i] != null then
            call WC3Poc_LedgerAdd(i, 11, "Accept this starter contract")
        endif
        call WC3Poc_LedgerAdd(i, 12, "Back to starter contracts")
    elseif view == 2 then
        set message = "Abandon the active starter contract without payment?"
        call WC3Poc_LedgerAdd(i, 11, "Confirm abandoning this contract")
        call WC3Poc_LedgerAdd(i, 12, "Back to starter contracts")
    elseif view == 3 then
        set message = "Buy the starter permit for 35 gold and 15 lumber? Your next 3 payouts each gain 8 lumber."
        call WC3Poc_LedgerAdd(i, 11, "Confirm buying the starter permit")
        call WC3Poc_LedgerAdd(i, 12, "Back to starter contracts")
    elseif active > 0 then
        set message = WC3PocTitle[active] + " | In progress"
        call WC3Poc_LedgerAdd(i, 6, "Read starter contract progress")
        if WC3Poc_State(p, i, false) then
            call WC3Poc_LedgerAdd(i, 7, "Claim the completed starter contract")
        endif
        call WC3Poc_LedgerAdd(i, 8, "Review abandoning the starter contract")
        if (active == 1 or active == 4) and WC3PocVessel[i] != null then
            call WC3Poc_LedgerAdd(i, 10, "Mark this contract's starting point")
        endif
    else
        set n = 1
        loop
            exitwhen n > 5
            if not WC3Poc_Completed(i, n) then
                call WC3Poc_LedgerAdd(i, n, WC3PocTitle[n])
            endif
            set n = n + 1
        endloop
    endif
    if view == 0 then
        if WC3PocLicense[i] == 0 and WC3Poc_Remaining(i) >= 3 then
            call WC3Poc_LedgerAdd(i, 9, "Review the starter permit")
        elseif WC3PocLicense[i] != 0 then
            set message = message + " | Bonus claims left: " + I2S(WC3PocBonus[i])
        endif
    endif
    call DialogSetMessage(WC3PocLedgerMenu[i], message)
    call WC3Poc_LedgerAdd(i, 0, "Back to the map")
    call DialogDisplay(p, WC3PocLedgerMenu[i], true)
endfunction

function WC3Poc_FreightMenuShow takes player p, integer i, integer page, integer offer, boolean confirmAbandon returns nothing
    local integer port = WC3Poc_LocalPort(p)
    local integer active = WC3PocDispatchActive[i]
    local integer n = 0
    local integer found = 0
    local integer slot = 0
    local integer pay = 0
    local string advice = ""
    call DialogClear(WC3PocFreightMenu[i])
    loop
        exitwhen n >= 16
        set WC3PocFreightButton[i * 16 + n] = null
        set WC3PocFreightOfferId[i * 16 + n] = 0
        set n = n + 1
    endloop
    set WC3PocFreightPage[i] = page
    set WC3PocFreightWorldSite[i] = WC3PocWorldBoundSite[i]
    set WC3PocFreightWorldActor[i] = WC3PocWorldBoundActor[i]
    set WC3PocFreightAt[i] = port
    set WC3PocFreightShown[i] = active
    set WC3PocFreightDeadline[i] = WC3PocDispatchDeadline[i]
    set WC3PocFreightCarrier[i] = WC3PocDispatchCarrier[i]
    if active > 0 then
        if confirmAbandon then
            call DialogSetMessage(WC3PocFreightMenu[i], "Abandon the order and forfeit your bond?")
            call WC3Poc_FreightAdd(i, 12, "Confirm freight abandonment")
            call WC3Poc_FreightAdd(i, 13, "Keep the freight order")
        else
            call DialogSetMessage(WC3PocFreightMenu[i], WC3PocDispatchTitle[active] + " | " + WC3PocPortName[WC3PocDispatchTo[active]])
            call WC3Poc_Say(p, "Council rounds remaining: " + I2S(IMaxBJ(0, WC3PocDispatchDeadline[i] - WC3PocCouncilRounds)) + ".")
            if WC3Poc_PoliticalTradeOpen(p, WC3PocDispatchTo[active]) then
                call WC3Poc_FreightAdd(i, 7, "Mark delivery harbor")
                call WC3Poc_FreightAdd(i, 8, "Deliver bonded freight")
            else
                call WC3Poc_FreightAdd(i, 9, "Mark bond return harbor")
                call WC3Poc_FreightAdd(i, 10, "Return to reclaim the bond")
            endif
            call WC3Poc_FreightAdd(i, 11, "Abandon freight")
        endif
    elseif offer > 0 then
        set WC3PocFreightShown[i] = -offer
        set WC3PocFreightCarrier[i] = WC3PocCarrier[i]
        set pay = WC3PocDispatchPay[offer]
        call DialogSetMessage(WC3PocFreightMenu[i], WC3PocDispatchTitle[offer])
        call WC3Poc_Say(p, WC3PocDispatchBrief[offer])
        if (offer == 27 or offer == 28) and WC3PocWorldLive and WC3Poc_LedgerVisitReady(p, i, WC3PocFreightWorldSite[i], WC3PocFreightWorldActor[i], port) then
            set advice = WC3Poc_OpeningOriginFreightLine(i, port, offer)
            if advice != "" then
                call WC3Poc_Say(p, advice)
            endif
        endif
        call WC3Poc_Say(p, "Booking window in council rounds: " + I2S(WC3Poc_DispatchTerms(p, i, offer)) + ".")
        call WC3Poc_Say(p, WC3PocPortName[WC3PocDispatchTo[offer]] + " | " + WC3PocGoodName[WC3PocDispatchGood[offer]] + " x" + I2S(WC3PocDispatchLots[offer]))
        if WC3PocDispatchStudy[offer] > 0 and not WC3PocBranchStudyDone[i * 32 + WC3PocDispatchStudy[offer]] then
            call WC3Poc_Say(p, "Required research: " + WC3PocBranchStudyName[WC3PocDispatchStudy[offer]])
        elseif not WC3Poc_PoliticalTradeOpen(p, WC3PocDispatchTo[offer]) then
            call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, WC3PocDispatchTo[offer]))
        elseif not WC3PocDispatchClosed[i * 64 + offer] then
            call WC3Poc_FreightAdd(i, 7, "Book (10 gold bond) | Payment: " + I2S(pay))
        elseif WC3Poc_DispatchRenewable(i, offer) then
            call WC3Poc_FreightAdd(i, 8, "Renew (10 gold bond) | Payment: " + I2S(pay - 8))
        endif
        call WC3Poc_FreightAdd(i, 13, "Back to freight offers")
    else
        call DialogSetMessage(WC3PocFreightMenu[i], WC3PocPortName[port] + " | Freight offers")
        set n = 1
        loop
            exitwhen n > WC3PocDispatchCount
            if port > 0 and WC3PocDispatchFrom[n] == port and WC3Poc_DispatchOffer(n) and (not WC3PocDispatchClosed[i * 64 + n] or WC3Poc_DispatchRenewable(i, n)) then
                if found >= (page - 1) * 5 and slot < 5 then
                    set WC3PocFreightOfferId[i * 16 + slot] = n
                    call WC3Poc_FreightAdd(i, slot, WC3PocDispatchTitle[n])
                    set slot = slot + 1
                endif
                set found = found + 1
            endif
            set n = n + 1
        endloop
        if found == 0 then
            call DialogSetMessage(WC3PocFreightMenu[i], "No freight offers nearby.")
        endif
        if found > page * 5 then
            call WC3Poc_FreightAdd(i, 5, "Next offers")
        endif
        if page > 1 then
            call WC3Poc_FreightAdd(i, 6, "Previous offers")
        endif
    endif
    // Native wharf freight also reaches starter contracts while bonded
    // freight is active. Neither opening a ledger nor returning books an order.
    if offer == 0 and not confirmAbandon and WC3PocWorldLive and WC3Poc_LedgerVisitReady(p, i, WC3PocFreightWorldSite[i], WC3PocFreightWorldActor[i], port) and (WC3PocActive[i] > 0 or WC3Poc_Remaining(i) > 0) then
        call WC3Poc_FreightAdd(i, 15, "Starter contracts")
    endif
    call WC3Poc_FreightAdd(i, 14, "Back to the map")
    call DialogDisplay(p, WC3PocFreightMenu[i], true)
endfunction

// The receiving clerk is a real unit. A settlement is not quest acceptance.
function WC3Poc_FreightFollowupLead takes player p, integer port, unit carrier returns boolean
    local unit npc = WC3PocQuestNpcUnit[port]
    if WC3PocQuestNpcReady and WC3Poc_QuestNpcNear(p, npc, carrier, port) then
        call PingMinimapForPlayer(p, GetUnitX(npc), GetUnitY(npc), 5.0)
        call WC3Poc_Say(p, GetUnitName(npc) + " | " + "Your delivery is on the tally. Speak to the marked clerk about what comes next.")
        set npc = null
        return true
    endif
    set npc = null
    return false
endfunction

function WC3Poc_FreightMenuAction takes player p, integer i, integer action returns nothing
    local integer n = WC3PocFreightShown[i]
    local integer active = WC3PocDispatchActive[i]
    local integer port = WC3PocFreightAt[i]
    local integer page = WC3PocFreightPage[i]
    local integer offering = 0
    local boolean opening = false
    local integer site = WC3PocFreightWorldSite[i]
    local unit actor = WC3PocFreightWorldActor[i]
    if action == 14 then
        set actor = null
        return
    endif
    if site > 0 and (site != WC3PocWorldBoundSite[i] or WC3PocWorldRole[site] != WC3PocWorldWharf or actor == null or actor != WC3PocWorldBoundActor[i] or GetOwningPlayer(actor) != p or GetWidgetLife(actor) <= 0.405 or WC3Poc_LocalPort(p) != port) then
        call WC3Poc_Say(p, "Your ship is no longer at this wharf. Return to the berth to resume the order.")
        set actor = null
        return
    endif
    set actor = null
    if action == 15 then
        if n >= 0 and n == active and WC3PocFreightButton[i * 16 + 12] == null and WC3PocWorldLive and WC3Poc_LedgerVisitReady(p, i, site, WC3PocFreightWorldActor[i], port) and (WC3PocActive[i] > 0 or WC3Poc_Remaining(i) > 0) then
            call WC3Poc_LedgerShow(p, i, 0, 0)
        endif
        return
    endif
    if active > 0 and active == n and WC3PocFreightDeadline[i] == WC3PocDispatchDeadline[i] and WC3PocFreightCarrier[i] == WC3PocDispatchCarrier[i] then
        if action == 7 then
            call WC3Poc_RouteFreightDelivery(p, i)
        elseif action == 8 then
            set opening = site > 0 and WC3PocDispatchOpening[active] and WC3PocDispatchTo[active] == port and not WC3PocDispatchFulfilled[i * 64 + active]
            if opening then
                set actor = WC3PocFreightCarrier[i]
            endif
            call WC3Poc_DispatchClose(p, i, true)
            if opening and WC3PocDispatchFulfilled[i * 64 + active] and WC3Poc_FreightFollowupLead(p, port, actor) then
                set actor = null
                return
            endif
            set actor = null
        elseif action == 9 then
            call WC3Poc_RouteFreightReturn(p, i)
        elseif action == 10 then
            call WC3Poc_DispatchReturn(p, i)
        elseif action == 11 then
            call WC3Poc_FreightMenuShow(p, i, page, 0, true)
            return
        elseif action == 12 then
            call WC3Poc_DispatchClose(p, i, false)
        endif
    elseif active == 0 and WC3Poc_LocalPort(p) == port and port > 0 then
        if action >= 0 and action < 5 and n == 0 then
            set offering = WC3PocFreightOfferId[i * 16 + action]
            if offering > 0 and WC3PocDispatchFrom[offering] == port and WC3Poc_DispatchOffer(offering) then
                call WC3Poc_FreightMenuShow(p, i, page, offering, false)
                return
            endif
        elseif action == 5 and n == 0 then
            set page = page + 1
        elseif action == 6 and n == 0 and page > 1 then
            set page = page - 1
        elseif (action == 7 or action == 8) and n < 0 and WC3PocFreightCarrier[i] != null and WC3PocFreightCarrier[i] == WC3PocCarrier[i] then
            call WC3Poc_DispatchBook(p, i, -n, action == 8)
        endif
    endif
    call WC3Poc_FreightMenuShow(p, i, page, 0, false)
endfunction

function WC3Poc_FreightMenuClick takes player p, integer i, button clicked returns nothing
    local integer n = 0
    if clicked != null then
        loop
            exitwhen n >= 16
            if clicked == WC3PocFreightButton[i * 16 + n] then
                set WC3PocFreightButton[i * 16 + n] = null
                call DialogDisplay(p, WC3PocFreightMenu[i], false)
                call WC3Poc_FreightMenuAction(p, i, n)
                return
            endif
            set n = n + 1
        endloop
    endif
endfunction

function WC3Poc_WarehouseMenuAdd takes integer i, integer action, string label returns nothing
    set WC3PocWarehouseMenuButton[i * 16 + action] = DialogAddButton(WC3PocWarehouseMenu[i], label, 0)
endfunction

// A single read-only walk of the same admissible sequence as WarehouseBatch.
// Save or verify each lot's provenance before accepting a quantity.
function WC3Poc_WarehouseBulkQuote takes player p, integer i, integer port, unit carrier, integer good, integer wanted, boolean deposit, boolean snapshot returns integer
    local integer row = WC3Poc_WarehouseRow(i, port)
    local integer limit = 0
    local integer count = 0
    local integer slot = 0
    local integer dispatch = WC3PocDispatchActive[i]
    local integer reserved = 0
    local integer basis = 0
    local integer origin = 0
    local integer key = 0
    local integer bound = 0
    if good < 1 or good > WC3PocMarketGoods or carrier == null or wanted < 1 or wanted > 8 or not WC3Poc_WarehouseAccess(p, i, port) or WC3Poc_FindPortMatching(p, carrier, port) != port then
        return 0
    endif
    if deposit then
        set limit = 8 - WC3PocWarehouseCount[row]
        if dispatch != 0 and WC3PocDispatchGood[dispatch] == good then
            set reserved = WC3PocDispatchLots[dispatch]
        endif
        set bound = WC3PocCargo[i * 16 + good]
        set slot = reserved
    else
        set limit = WC3Poc_HoldCapacity(i, carrier) - WC3PocCargoUsed[i]
        set bound = WC3PocWarehouseCount[row]
    endif
    loop
        exitwhen slot >= bound or count >= limit or count >= wanted
        if deposit then
            set key = WC3Poc_LotBase(i, good) + slot
            exitwhen WC3PocLotIllicit[key]
            set basis = WC3PocLotBasis[key]
            set origin = WC3PocLotOrigin[key]
        else
            set key = row * 8 + slot
            if WC3PocWarehouseGood[key] == good then
                set basis = WC3PocWarehouseBasis[key]
                set origin = WC3PocWarehouseOrigin[key]
            endif
        endif
        if deposit or WC3PocWarehouseGood[key] == good then
            set key = i * 8 + count
            if snapshot then
                set WC3PocWarehouseBulkBasis[key] = basis
                set WC3PocWarehouseBulkOrigin[key] = origin
            elseif WC3PocWarehouseBulkBasis[key] != basis or WC3PocWarehouseBulkOrigin[key] != origin then
                return 0
            endif
            set count = count + 1
        endif
        set slot = slot + 1
    endloop
    return count
endfunction

function WC3Poc_AccessoryAdd takes integer i, integer action, string label returns nothing
    set WC3PocAccessoryButton[i * 24 + action] = DialogAddButton(WC3PocAccessoryMenu[i], label, 0)
endfunction

function WC3Poc_AccessoryShow takes player p, integer i, integer page, integer n, integer crew, integer pending returns nothing
    local integer maxPage = (WC3PocRelicCount + 5) / 6
    local integer action = 0
    local integer slot = i * 32 + n
    local integer old = WC3PocRelicWearer[slot]
    local integer row = 0
    local integer port = WC3PocRelicPort[n]
    local unit u = WC3PocCrewUnit[i * 8 + crew]
    local unit prior = WC3PocCrewUnit[i * 8 + old]
    local string label = ""
    call DialogClear(WC3PocAccessoryMenu[i])
    loop
        exitwhen action >= 24
        set WC3PocAccessoryButton[i * 24 + action] = null
        set action = action + 1
    endloop
    set WC3PocAccessoryPage[i] = page
    set WC3PocAccessoryId[i] = n
    set WC3PocAccessoryCrew[i] = crew
    set WC3PocAccessoryPending[i] = pending
    set WC3PocAccessoryWearer[i] = old
    set WC3PocAccessoryOwned[i] = WC3PocRelicOwned[slot]
    set WC3PocAccessoryRefined[i] = WC3PocRelicRefined[slot]
    set WC3PocAccessoryReplaced[i] = WC3PocRelicAtCrew[i * 8 + crew]
    set WC3PocAccessoryUser[i] = u
    set WC3PocAccessoryPrior[i] = prior
    set WC3PocAccessoryWitness[i] = null
    set WC3PocAccessoryWorldSite[i] = WC3PocWorldBoundSite[i]
    if page == 0 then
        call DialogSetMessage(WC3PocAccessoryMenu[i], "Inventory and equipment")
        call WC3Poc_AccessoryAdd(i, 18, "Inspect my bags, cargo and warehouse")
        call WC3Poc_AccessoryAdd(i, 19, "Open the accessory collection")
    elseif n == 0 then
        call DialogSetMessage(WC3PocAccessoryMenu[i], "Accessory collection " + I2S(page) + "/" + I2S(maxPage))
        set action = 1
        loop
            set row = (page - 1) * 6 + action
            exitwhen action > 6 or row > WC3PocRelicCount
            set label = WC3PocRelicName[row]
            if WC3PocRelicOwned[i * 32 + row] then
                set label = label + " (in your collection)"
            endif
            call WC3Poc_AccessoryAdd(i, action, label)
            set action = action + 1
        endloop
        if page > 1 then
            call WC3Poc_AccessoryAdd(i, 7, "Previous accessory page")
        endif
        if page < maxPage then
            call WC3Poc_AccessoryAdd(i, 8, "Next accessory page")
        endif
    else
        set label = WC3PocRelicName[n] + " | " + WC3PocRelicGrade[n] + " | " + WC3Poc_RelicLine(i, n)
        if pending > 0 then
            if pending == 1 then
                set port = WC3Poc_FindPort(p, u)
                set label = WC3PocCrewName[crew] + ": " + WC3PocRelicName[n] + " | " + WC3PocPortName[port]
                if old > 0 then
                    set label = label + " | Currently worn by " + WC3PocCrewName[old]
                endif
                if WC3PocAccessoryReplaced[i] > 0 then
                    set label = label + " | Returns to collection: " + WC3PocRelicName[WC3PocAccessoryReplaced[i]]
                endif
                set WC3PocAccessoryWitness[i] = u
            elseif pending == 2 then
                set port = WC3Poc_FindPort(p, prior)
                set label = "Store accessory: " + WC3PocRelicName[n]
                set WC3PocAccessoryWitness[i] = prior
            else
                if WC3PocRelicRefined[slot] == 1 then
                    set label = "Masterwork: 120 gold, 18 lumber; research/workshop tier 3 | " + WC3Poc_RelicMasterLabel(n)
                else
                    set label = "Refine for 65 gold and 10 lumber: " + WC3PocRelicName[n]
                endif
                if WC3Poc_RelicWorkshopReady(p, i, port) then
                    set WC3PocAccessoryWitness[i] = WC3PocPortVisitor[i]
                endif
            endif
            if pending != 3 or WC3PocAccessoryWitness[i] != null then
                call WC3Poc_AccessoryAdd(i, 20, "Confirm accessory action")
            endif
            call WC3Poc_AccessoryAdd(i, 21, "Cancel accessory action")
        elseif not WC3PocRelicOwned[slot] then
            call WC3Poc_AccessoryAdd(i, 9, "Read how to earn this accessory")
            if WC3Poc_RelicAvailable(i, n) and WC3Poc_RelicWorkshopReady(p, i, port) and WC3Poc_PoliticalTradeOpen(p, port) then
                set WC3PocAccessoryWitness[i] = WC3PocPortVisitor[i]
                call WC3Poc_AccessoryAdd(i, 10, "Claim this accessory")
            endif
        elseif crew > 0 then
            call WC3Poc_AccessoryAdd(i, 9, "Compare with this companion's accessory")
            if crew != old then
                call WC3Poc_AccessoryAdd(i, 10, "Review equip or transfer")
            endif
            call WC3Poc_AccessoryAdd(i, 17, "Choose another companion")
        else
            set action = 1
            loop
                exitwhen action > WC3PocCrewCount
                if WC3Poc_CrewAlive(WC3PocCrewUnit[i * 8 + action], p) then
                    call WC3Poc_AccessoryAdd(i, 10 + action, WC3PocCrewName[action])
                endif
                set action = action + 1
            endloop
            if old > 0 then
                call WC3Poc_AccessoryAdd(i, 15, "Review storing the accessory")
            endif
            if WC3PocRelicRefined[slot] < 2 and WC3Poc_RelicWorkshopReady(p, i, port) then
                set WC3PocAccessoryWitness[i] = WC3PocPortVisitor[i]
                if WC3PocRelicRefined[slot] == 0 then
                    call WC3Poc_AccessoryAdd(i, 16, "Review workshop refinement")
                elseif WC3PocRelicRefined[slot] == 1 then
                    call WC3Poc_AccessoryAdd(i, 16, "Review the masterwork upgrade")
                endif
            endif
            call WC3Poc_AccessoryAdd(i, 17, "Back to the collection")
        endif
        call DialogSetMessage(WC3PocAccessoryMenu[i], label)
    endif
    set WC3PocAccessoryPort[i] = port
    call WC3Poc_AccessoryAdd(i, 0, "Back to the map")
    call DialogDisplay(p, WC3PocAccessoryMenu[i], true)
    set u = null
    set prior = null
endfunction

function WC3Poc_AccessoryAction takes player p, integer i, integer action returns nothing
    local integer page = WC3PocAccessoryPage[i]
    local integer n = WC3PocAccessoryId[i]
    local integer c = WC3PocAccessoryCrew[i]
    local integer pending = WC3PocAccessoryPending[i]
    local integer slot = i * 32 + n
    local integer old = WC3PocRelicWearer[slot]
    local integer port = WC3PocAccessoryPort[i]
    local unit u = WC3PocCrewUnit[i * 8 + c]
    local unit prior = WC3PocCrewUnit[i * 8 + old]
    if action == 0 then
        set u = null
        set prior = null
        return
    elseif page == 0 then
        if action == 18 then
            call WC3Poc_PanelInventory(p, i)
        elseif action == 19 then
            call WC3Poc_AccessoryShow(p, i, 1, 0, 0, 0)
        endif
    elseif n == 0 then
        if action >= 1 and action <= 6 and (page - 1) * 6 + action <= WC3PocRelicCount then
            call WC3Poc_AccessoryShow(p, i, page, (page - 1) * 6 + action, 0, 0)
        elseif action == 7 and page > 1 then
            call WC3Poc_AccessoryShow(p, i, page - 1, 0, 0, 0)
        elseif action == 8 and page * 6 < WC3PocRelicCount then
            call WC3Poc_AccessoryShow(p, i, page + 1, 0, 0, 0)
        endif
    elseif n <= WC3PocRelicCount then
        if action == 21 then
            call WC3Poc_AccessoryShow(p, i, page, n, c, 0)
        elseif action == 17 then
            if c > 0 then
                call WC3Poc_AccessoryShow(p, i, page, n, 0, 0)
            else
                call WC3Poc_AccessoryShow(p, i, page, 0, 0, 0)
            endif
        elseif action == 9 and pending == 0 then
            if c > 0 and u == WC3PocAccessoryUser[i] then
                call WC3Poc_RelicCompare(p, i, n, c)
            else
                call WC3Poc_Say(p, WC3PocRelicSource[n] + " Claim at " + WC3PocPortName[WC3PocRelicPort[n]] + " when trade is open.")
            endif
        elseif WC3PocAccessoryOwned[i] == WC3PocRelicOwned[slot] and old == WC3PocAccessoryWearer[i] and prior == WC3PocAccessoryPrior[i] and WC3PocAccessoryRefined[i] == WC3PocRelicRefined[slot] and u == WC3PocAccessoryUser[i] and WC3PocRelicAtCrew[i * 8 + c] == WC3PocAccessoryReplaced[i] then
            if not WC3PocRelicOwned[slot] then
                if action == 10 and WC3PocAccessoryWitness[i] != null and (not WC3PocWorldLive or WC3PocAccessoryWorldSite[i] == WC3PocWorldBoundSite[i]) and WC3Poc_RelicWorkshopReady(p, i, port) and WC3PocPortVisitor[i] == WC3PocAccessoryWitness[i] then
                    call WC3Poc_RelicClaim(p, i, n)
                    call WC3Poc_AccessoryShow(p, i, page, n, 0, 0)
                endif
            elseif pending == 0 then
                if action > 10 and action <= 10 + WC3PocCrewCount and c == 0 and WC3Poc_CrewAlive(WC3PocCrewUnit[i * 8 + action - 10], p) then
                    call WC3Poc_AccessoryShow(p, i, page, n, action - 10, 0)
                elseif action == 10 and c > 0 and WC3Poc_CrewAlive(u, p) then
                    call WC3Poc_AccessoryShow(p, i, page, n, c, 1)
                elseif action == 15 and old > 0 and WC3Poc_CrewAlive(prior, p) then
                    call WC3Poc_AccessoryShow(p, i, page, n, 0, 2)
                elseif action == 16 and WC3PocAccessoryWitness[i] != null and (not WC3PocWorldLive or WC3PocAccessoryWorldSite[i] == WC3PocWorldBoundSite[i]) and WC3Poc_RelicWorkshopReady(p, i, port) and WC3PocPortVisitor[i] == WC3PocAccessoryWitness[i] then
                    call WC3Poc_AccessoryShow(p, i, page, n, 0, 3)
                endif
            elseif action == 20 then
                if port > 0 and WC3PocAccessoryWitness[i] != null then
                    if pending == 1 and WC3Poc_CrewAlive(u, p) and WC3Poc_FindPort(p, u) == port then
                        call WC3Poc_RelicEquip(p, i, n, c)
                    elseif pending == 2 and WC3Poc_CrewAlive(prior, p) and WC3Poc_FindPort(p, prior) == port then
                        call WC3Poc_RelicUnequip(p, i, n)
                    elseif pending == 3 and (not WC3PocWorldLive or WC3PocAccessoryWorldSite[i] == WC3PocWorldBoundSite[i]) and WC3Poc_RelicWorkshopReady(p, i, port) and WC3PocPortVisitor[i] == WC3PocAccessoryWitness[i] then
                        call WC3Poc_RelicRefine(p, i, n)
                    endif
                endif
                call WC3Poc_AccessoryShow(p, i, page, n, c, 0)
            endif
        else
            call WC3Poc_Say(p, "Accessory or wearer changed. No action taken.")
        endif
    endif
    set u = null
    set prior = null
endfunction

function WC3Poc_AccessoryClick takes player p, integer i, button clicked returns nothing
    local integer action = 0
    local integer k = 0
    if clicked == null then
        return
    endif
    loop
        exitwhen action >= 24
        if clicked == WC3PocAccessoryButton[i * 24 + action] then
            loop
                exitwhen k >= 24
                set WC3PocAccessoryButton[i * 24 + k] = null
                set k = k + 1
            endloop
            call DialogDisplay(p, WC3PocAccessoryMenu[i], false)
            call WC3Poc_AccessoryAction(p, i, action)
            return
        endif
        set action = action + 1
    endloop
endfunction

function WC3Poc_WarehouseMenuShow takes player p, integer i, integer mode returns nothing
    local integer port = WC3Poc_LocalPort(p)
    local integer row = WC3Poc_WarehouseRow(i, port)
    local integer g = 0
    local integer count = 0
    local integer quote = 0
    local integer post = 0
    call DialogClear(WC3PocWarehouseMenu[i])
    loop
        exitwhen g >= 16
        set WC3PocWarehouseMenuButton[i * 16 + g] = null
        set g = g + 1
    endloop
    set WC3PocWarehouseMenuAt[i] = port
    set WC3PocWarehouseMenuWorldSite[i] = WC3PocWorldBoundSite[i]
    set WC3PocWarehouseMenuWorldActor[i] = WC3PocWorldBoundActor[i]
    set WC3PocWarehouseMenuMode[i] = mode
    set WC3PocWarehouseMenuShip[i] = WC3PocCarrier[i]
    if WC3PocCargoUsed[i] == 0 then
        set WC3PocWarehouseMenuShip[i] = WC3PocPortVisitor[i]
    endif
    if WC3Poc_WarehouseAccess(p, i, port) then
        call DialogSetMessage(WC3PocWarehouseMenu[i], WC3PocPortName[port] + " | Private warehouse: " + I2S(WC3PocWarehouseCount[row]) + "/8.")
        if mode == 1 or mode == 2 or mode == 6 or mode == 7 then
            set g = 1
            loop
                exitwhen g > WC3PocMarketGoods
                if mode == 1 or mode == 6 then
                    set count = WC3PocCargo[i * 16 + g]
                else
                    set count = WC3Poc_WarehouseKindCount(row, g)
                endif
                if count > 0 then
                    call WC3Poc_WarehouseMenuAdd(i, g, WC3PocGoodName[g] + " x" + I2S(count))
                endif
                set g = g + 1
            endloop
            call WC3Poc_WarehouseMenuAdd(i, 13, "Back to the warehouse")
        elseif mode == 4 or mode == 5 then
            set g = WC3PocWarehouseBulkGood[i]
            set count = WC3Poc_WarehouseBulkQuote(p, i, port, WC3PocWarehouseMenuShip[i], g, 8, mode == 4, true)
            set WC3PocWarehouseBulkLimit[i] = count
            if count == 0 then
                call DialogSetMessage(WC3PocWarehouseMenu[i], "No eligible lots fit this move.")
            elseif mode == 4 then
                call DialogSetMessage(WC3PocWarehouseMenu[i], "Choose lots to store: " + WC3PocGoodName[g])
            else
                call DialogSetMessage(WC3PocWarehouseMenu[i], "Choose lots to withdraw: " + WC3PocGoodName[g])
            endif
            set g = 1
            loop
                exitwhen g > count
                call WC3Poc_WarehouseMenuAdd(i, g, "Move exactly " + I2S(g))
                set g = g + 1
            endloop
            call WC3Poc_WarehouseMenuAdd(i, 13, "Back to the warehouse")
        elseif mode == 3 then
            call DialogSetMessage(WC3PocWarehouseMenu[i], "Donate 1 rice lot without payment?")
            call WC3Poc_WarehouseMenuAdd(i, 12, "Confirm rice donation")
            call WC3Poc_WarehouseMenuAdd(i, 13, "Back to the warehouse")
        elseif mode >= 8 and port == 2 then
            set WC3PocExchangeMenuTerm[i] = WC3PocExchangeUntil[port]
            set WC3PocExchangeMenuSteward[i] = WC3PocSteward[port]
            set WC3PocExchangeMenuDeputy[i] = WC3Poc_OfficeOnDuty(port)
            set WC3PocExchangeMenuWorks[i] = WC3PocCivicCredits[port]
            call DialogSetMessage(WC3PocWarehouseMenu[i], "Quanzhou warehouse exchange")
            if mode == 11 then
                call DialogSetMessage(WC3PocWarehouseMenu[i], "Open for 10 rounds using 24 gold from the local works balance?")
                call WC3Poc_WarehouseMenuAdd(i, 12, "Confirm exchange commission")
            elseif WC3Poc_ExchangeActive(port) then
                if mode == 8 then
                    call WC3Poc_WarehouseMenuAdd(i, 7, "Buy directly into my warehouse")
                    call WC3Poc_WarehouseMenuAdd(i, 8, "Sell directly from my warehouse")
                else
                    set g = 1
                    loop
                        exitwhen g > WC3PocMarketGoods
                        set post = port * 16 + g
                        set quote = 0
                        if mode == 9 and WC3PocMarketOffer[post] > 0 and WC3PocWarehouseCount[row] < 8 then
                            set quote = WC3Poc_BuyPrice(i, port, post) + 1
                        elseif mode == 10 and WC3PocMarketDemand[post] > 0 and WC3Poc_WarehouseKindCount(row, g) > 0 then
                            set quote = WC3Poc_Bid(i, port, post) - 1
                        endif
                        if quote > 0 then
                            set WC3PocExchangeMenuQuote[i * 8 + g] = quote
                            call WC3Poc_WarehouseMenuAdd(i, g, WC3PocGoodName[g] + " | 1 lot with fee: " + I2S(quote) + " gold")
                        endif
                        set g = g + 1
                    endloop
                endif
            elseif mode == 8 and WC3PocSteward[port] == i + 1 then
                call WC3Poc_WarehouseMenuAdd(i, 9, "Review commissioning the exchange")
            else
                call DialogSetMessage(WC3PocWarehouseMenu[i], "The exchange is closed or not staffed.")
            endif
            call WC3Poc_WarehouseMenuAdd(i, 13, "Back to the warehouse")
        else
            if port == 2 then
                call WC3Poc_WarehouseMenuAdd(i, 15, "Quanzhou warehouse exchange")
            endif
            call WC3Poc_WarehouseMenuAdd(i, 7, "Store cargo by the lot")
            call WC3Poc_WarehouseMenuAdd(i, 8, "Withdraw cargo by the lot")
            call WC3Poc_WarehouseMenuAdd(i, 10, "Store several lots")
            call WC3Poc_WarehouseMenuAdd(i, 11, "Withdraw several lots")
            if WC3PocSteward[port] == i + 1 and WC3Poc_WarehouseKindCount(row, 1) > 0 then
                call WC3Poc_WarehouseMenuAdd(i, 9, "Donate rice to the public shelf")
            endif
        endif
    else
        call DialogSetMessage(WC3PocWarehouseMenu[i], "No private warehouse available at this harbor.")
    endif
    // The native wharf warehouse button exposes the same collection even
    // if this captain has not unlocked private warehouse service.
    if mode == 0 and WC3PocWorldLive and WC3Poc_RelicWorkshopReady(p, i, port) then
        call WC3Poc_WarehouseMenuAdd(i, 6, "Open the accessory collection")
    endif
    call WC3Poc_WarehouseMenuAdd(i, 14, "Back to the map")
    call DialogDisplay(p, WC3PocWarehouseMenu[i], true)
endfunction

function WC3Poc_WarehouseMenuAction takes player p, integer i, integer action returns nothing
    local integer port = WC3Poc_LocalPort(p)
    local integer mode = WC3PocWarehouseMenuMode[i]
    local unit carrier = WC3PocCarrier[i]
    local boolean moved = false
    local integer quantity = 0
    local integer good = 0
    local integer quote = 0
    if WC3PocCargoUsed[i] == 0 then
        set carrier = WC3PocPortVisitor[i]
    endif
    if action == 14 then
        set carrier = null
        return
    elseif mode == 0 and action == 6 then
        if WC3PocWorldLive and port == WC3PocWarehouseMenuAt[i] and WC3PocWarehouseMenuWorldSite[i] == WC3PocWorldBoundSite[i] and WC3PocWarehouseMenuWorldActor[i] == WC3PocWorldBoundActor[i] and WC3Poc_RelicWorkshopReady(p, i, port) then
            call WC3Poc_AccessoryShow(p, i, 1, 0, 0, 0)
        endif
        set carrier = null
        return
    elseif port != WC3PocWarehouseMenuAt[i] or not WC3Poc_WarehouseAccess(p, i, port) then
        set mode = 0
    elseif mode == 0 and action == 15 and port == 2 then
        set mode = 8
    elseif mode >= 8 and port == 2 and action != 13 then
        if mode == 8 and action >= 7 and action <= 9 then
            set mode = action + 2
        elseif WC3PocExchangeUntil[port] != WC3PocExchangeMenuTerm[i] or WC3PocSteward[port] != WC3PocExchangeMenuSteward[i] or WC3Poc_OfficeOnDuty(port) != WC3PocExchangeMenuDeputy[i] then
            call WC3Poc_Say(p, "Exchange authority or term changed. Nothing committed.")
            set mode = 8
        elseif mode == 11 and action == 12 then
            if WC3PocExchangeMenuWorks[i] == WC3PocCivicCredits[port] then
                call WC3Poc_ExchangeCommission(p, port)
            else
                call WC3Poc_Say(p, "Local works balance changed. No commission funded.")
            endif
            set mode = 8
        elseif (mode == 9 or mode == 10) and action >= 1 and action <= WC3PocMarketGoods and WC3Poc_ExchangeActive(port) then
            if mode == 9 then
                set quote = WC3Poc_BuyPrice(i, port, port * 16 + action) + 1
            else
                set quote = WC3Poc_Bid(i, port, port * 16 + action) - 1
            endif
            if quote > 0 and quote == WC3PocExchangeMenuQuote[i * 8 + action] then
                call WC3Poc_ExchangeDeal(p, port, action, mode == 9)
            else
                call WC3Poc_Say(p, "Exchange quote changed. No trade made.")
            endif
        endif
    elseif mode == 0 and action >= 7 and action <= 9 then
        set mode = action - 6
    elseif mode == 0 and (action == 10 or action == 11) then
        set mode = action - 4
    elseif (mode == 6 or mode == 7) and action >= 1 and action <= WC3PocMarketGoods and carrier != null and carrier == WC3PocWarehouseMenuShip[i] then
        set WC3PocWarehouseBulkGood[i] = action
        set mode = mode - 2
    elseif (mode == 4 or mode == 5) and action >= 1 and action <= 8 then
        set good = WC3PocWarehouseBulkGood[i]
        if carrier != null and carrier == WC3PocWarehouseMenuShip[i] and action <= WC3PocWarehouseBulkLimit[i] and WC3Poc_WarehouseBulkQuote(p, i, port, carrier, good, action, mode == 4, false) == action then
            set quantity = WC3Poc_WarehouseBatch(p, port, good, action, mode == 4)
            call WC3Poc_Say(p, "Warehouse lots moved: " + I2S(quantity) + ".")
        else
            call WC3Poc_Say(p, "Warehouse lots, carrier or capacity changed. Nothing moved.")
        endif
    elseif action == 13 then
        set mode = 0
    elseif mode == 3 and action == 12 then
        call WC3Poc_WarehouseDonate(p, port)
        set mode = 0
    elseif (mode == 1 or mode == 2) and action >= 1 and action <= WC3PocMarketGoods then
        if carrier != null and carrier == WC3PocWarehouseMenuShip[i] then
            if mode == 1 then
                set moved = WC3Poc_WarehouseDeposit(p, port, action)
            else
                set moved = WC3Poc_WarehouseWithdraw(p, port, action)
            endif
        endif
        if moved then
            call WC3Poc_Say(p, "Moved 1 warehouse lot.")
        else
            call WC3Poc_Say(p, "No cargo moved. Check your ship, reserved cargo and free space.")
        endif
    endif
    call WC3Poc_WarehouseMenuShow(p, i, mode)
    set carrier = null
endfunction

function WC3Poc_WarehouseMenuClick takes player p, integer i, button clicked returns nothing
    local integer n = 0
    if clicked != null then
        loop
            exitwhen n >= 16
            if clicked == WC3PocWarehouseMenuButton[i * 16 + n] then
                set WC3PocWarehouseMenuButton[i * 16 + n] = null
                call DialogDisplay(p, WC3PocWarehouseMenu[i], false)
                call WC3Poc_WarehouseMenuAction(p, i, n)
                return
            endif
            set n = n + 1
        endloop
    endif
endfunction

function WC3Poc_DockAdd takes integer i, integer slot, string label returns nothing
    set WC3PocDockButton[i * 16 + slot] = DialogAddButton(WC3PocDockMenu[i], label, 0)
endfunction

function WC3Poc_DockYardOffer takes integer port, integer hull returns boolean
    if hull == 4 then
        return port == 8
    elseif hull == 5 then
        return port == 6
    elseif hull == 6 then
        return port == 4
    endif
    return hull >= 1 and hull <= 3 and WC3Poc_Shipyard(port, hull)
endfunction

function WC3Poc_DockOrderLabel takes integer hull returns string
    if hull == 1 then
        return "Coastal Packet (180 gold / 24 lumber)"
    elseif hull == 2 then
        return "Harbor Escort (360 gold / 46 lumber)"
    elseif hull == 3 then
        return "Ocean Merchant Junk (290 gold / 35 lumber)"
    elseif hull == 4 then
        return "Manila Provision Junk (400 gold / 48 lumber)"
    elseif hull == 5 then
        return "Ryukyu Signal Cutter (410 gold / 49 lumber)"
    endif
    return "Hangzhou Guardship (540 gold / 72 lumber)"
endfunction

function WC3Poc_DockRefitLabel takes player p, integer port, integer fitting, integer damage returns string
    local integer gold = 0
    local integer relief = 0
    local string label = ""
    if fitting == 1 then
        return "Hull bracing (up to 95 gold / 18 lumber)"
    elseif fitting == 2 then
        return "Rig upgrade (up to 65 gold / 9 lumber)"
    elseif fitting == 3 then
        return "Broadside drill (up to 110 gold / 12 lumber)"
    elseif fitting == 4 then
        set gold = WC3Poc_DockWorkGold(p, port, 4, damage)
        set relief = 8 + (damage + 19) / 20 - gold
        set label = "Repair (gold / lumber): " + I2S(gold) + "/" + I2S(2 + damage / 150)
        // Explain the existing checked discount; do not quote a second price
        // or imply both allowances apply when only one enters settlement.
        if relief >= 4 then
            return label + " (commission saves " + I2S(relief) + " gold)"
        elseif relief > 0 then
            return label + " (yard investment saves " + I2S(relief) + " gold)"
        endif
        return label
    elseif fitting == 5 then
        return "Deep hold (gold / lumber): " + I2S(WC3Poc_DockWorkGold(p, port, 5, 0)) + "/17"
    endif
    return "Packet rig (92 gold / 14 lumber)"
endfunction

// A ship's own controls must never turn into another hull's registry.
function WC3Poc_DockBoundSlot takes player p, integer i returns integer
    local integer n = 1
    local unit u = WC3PocWorldBoundVessel[i]
    if u != null and WC3PocCivicSelectionCount[i] == 1 and WC3PocCivicWoodActor[i] == u and GetOwningPlayer(u) == p and WC3Poc_PortVisitorValid(u) and WC3Poc_UsesBerth(u) then
        loop
            exitwhen n > 7
            if WC3PocShip[i * 8 + n] == u then
                set u = null
                return n
            endif
            set n = n + 1
        endloop
    endif
    set u = null
    return 0
endfunction

// A ship's local page must not operate a naval assignment of another hull.
// Slot zero is the explicit captain-wide registry, not a selected vessel.
function WC3Poc_DockNavalMatches takes integer i, integer selected, unit hull, integer n returns boolean
    if n == 0 then
        if WC3PocPatrolPort[i] == 0 or selected == 0 then
            return true
        endif
        return selected > 0 and selected <= 7 and hull != null and WC3PocPatrolShip[i] == i * 8 + selected and WC3PocShip[i * 8 + selected] == hull and GetOwningPlayer(hull) == Player(i) and GetWidgetLife(hull) > 0.405 and GetUnitTypeId(hull) != 0
    endif
    if n < 0 or WC3PocImportEscortCaptain[n] != i + 1 then
        return false
    endif
    if selected == 0 then
        return true
    endif
    return selected > 0 and selected <= 7 and hull != null and WC3PocShip[i * 8 + selected] == hull and WC3PocImportEscortKey[n] == i * 8 + selected and WC3PocImportEscortHull[n] == hull and WC3Poc_ImportEscortValid(n)
endfunction

function WC3Poc_DockShow takes player p, integer i, integer selected, integer view returns nothing
    local integer n = 0
    local unit u = null
    local integer yard = 0
    local integer damage = 0
    local integer assignment = WC3PocEscortAssignment[i]
    local integer patrol = WC3PocPatrolPort[i]
    local integer bound = 0
    if WC3PocWorldBoundVessel[i] != null then
        set bound = WC3Poc_DockBoundSlot(p, i)
        if bound == 0 then
            return
        endif
        if selected != bound or view == 1 or view == 8 then
            set selected = bound
            set view = 0
        endif
    endif
    if view >= 3 and view <= 5 and not WC3Poc_DockNavalMatches(i, selected, WC3PocShip[i * 8 + selected], assignment) then
        set view = 0
    endif
    set yard = WC3Poc_LocalPort(p)
    call DialogClear(WC3PocDockMenu[i])
    loop
        exitwhen n >= 16
        set WC3PocDockButton[i * 16 + n] = null
        set WC3PocDockOffer[i * 16 + n] = null
        set WC3PocDockConvoyCandidate[i * 16 + n] = null
        set n = n + 1
    endloop
    set WC3PocDockSlot[i] = selected
    set WC3PocDockYard[i] = yard
    set WC3PocDockRepairDamage[i] = 0
    set WC3PocDockView[i] = view
    set WC3PocDockShip[i] = WC3PocShip[i * 8 + selected]
    set WC3PocDockCargo[i] = WC3PocCarrier[i]
    set WC3PocDockPort[i] = 0
    if WC3PocDockCargo[i] != null then
        set WC3PocDockPort[i] = WC3Poc_FindPort(p, WC3PocDockCargo[i])
    endif
    if view < 8 then
        set WC3PocDockOrder[i] = 0
        set WC3PocDockQuotedHull[i] = null
        set WC3PocDockQuotedWharf[i] = 0
        set WC3PocDockQuotedYardSite[i] = 0
    endif
    if view == 8 or view == 9 then
        set n = WC3PocDockOrder[i]
        if view == 8 then
            call DialogSetMessage(WC3PocDockMenu[i], WC3Poc_DockOrderLabel(n))
        else
            set u = WC3PocDockQuotedHull[i]
            if u != null then
                call DialogSetMessage(WC3PocDockMenu[i], GetUnitName(u) + " | " + WC3Poc_DockRefitLabel(p, WC3PocDockQuotedPort[i], n, WC3PocDockQuotedDamage[i]))
            endif
        endif
        call WC3Poc_DockAdd(i, 1, "Confirm shipyard order")
        call WC3Poc_DockAdd(i, 2, "Cancel without paying the yard")
    elseif view == 6 or view == 7 then
        set WC3PocDockSurveySerial[i] = WC3PocSurveySerial[i]
        set WC3PocDockSurveyCourse[i] = WC3PocSurveyCourse[i]
        set WC3PocDockSurveyNext[i] = WC3Poc_SurveyNext(i)
        set WC3PocDockSurveyHull[i] = WC3PocSurveyHull[i]
        call DialogSetMessage(WC3PocDockMenu[i], "Coastal survey")
        if WC3PocDockSurveyCourse[i] > 0 then
            if view == 7 then
                call WC3Poc_DockAdd(i, 5, "Confirm abandonment without refund")
                call WC3Poc_DockAdd(i, 6, "Keep the survey")
            else
                if selected > 0 and WC3PocDockShip[i] == WC3PocDockSurveyHull[i] then
                    call WC3Poc_DockAdd(i, 1, "Mark the next survey berth")
                    call WC3Poc_DockAdd(i, 2, "Record arrival at the survey berth")
                endif
                call WC3Poc_DockAdd(i, 3, "Abandon the survey")
            endif
        elseif selected > 0 then
            set WC3PocDockSurveyGold[i] = WC3Poc_SurveyGold(p, 1)
            if not WC3PocSurveyDone[i * 4 + 1] then
                call WC3Poc_DockAdd(i, 1, "Survey Tayouan (gold / lumber): " + I2S(WC3Poc_SurveyGold(p, 1)) + "/4")
            endif
            if not WC3PocSurveyDone[i * 4 + 2] then
                call WC3Poc_DockAdd(i, 2, "Survey Manila (gold / lumber): " + I2S(WC3Poc_SurveyGold(p, 2)) + "/6")
            endif
            if WC3PocSurveyDone[i * 4 + 1] and WC3PocSurveyDone[i * 4 + 2] and not WC3PocSurveyDone[i * 4 + 3] then
                call WC3Poc_DockAdd(i, 4, "Survey Nagasaki and Quanzhou (gold / lumber): " + I2S(WC3Poc_SurveyGold(p, 3)) + "/10")
            endif
        endif
        if selected > 0 then
            call WC3Poc_DockAdd(i, 15, "Back to this ship")
        endif
    elseif view >= 3 then
        set WC3PocDockVoyageId[i] = assignment
        set WC3PocDockVoyageTarget[i] = WC3PocPatrolRaider[i]
        if assignment > 0 then
            set WC3PocDockVoyageTarget[i] = WC3PocImportShip[assignment]
            call DialogSetMessage(WC3PocDockMenu[i], "Assigned merchant convoy")
            if view == 4 then
                call WC3Poc_DockAdd(i, 13, "Confirm withdrawal without escort reward")
                call WC3Poc_DockAdd(i, 12, "Keep escorting")
            else
                call WC3Poc_DockAdd(i, 1, "Mark the assigned convoy")
                call WC3Poc_DockAdd(i, 2, "Check escort readiness")
                call WC3Poc_DockAdd(i, 3, "Withdraw the escort")
            endif
        elseif patrol > 0 then
            call DialogSetMessage(WC3PocDockMenu[i], WC3PocPortName[patrol] + " | Active sortie")
            if view == 5 then
                set WC3PocDockVoyageId[i] = -WC3PocPrizePreviewAction[i]
                call WC3Poc_DockAdd(i, 13, "Confirm the previewed prize decision")
                call WC3Poc_DockAdd(i, 12, "Cancel the prize preview")
            else
                call WC3Poc_DockAdd(i, 1, "Preview seizing cargo")
                call WC3Poc_DockAdd(i, 2, "Preview releasing the prize")
                call WC3Poc_DockAdd(i, 3, "Preview keeping the hull")
                call WC3Poc_DockAdd(i, 4, "Preview detaining the captain")
            endif
        elseif selected > 0 and WC3PocDockShip[i] != null then
            set u = WC3PocDockShip[i]
            set yard = WC3Poc_FindPort(p, u)
            set WC3PocDockYard[i] = yard
            call DialogSetMessage(WC3PocDockMenu[i], GetUnitName(u) + " | Naval orders")
            if yard > 0 and ((selected <= 6 and WC3PocShipClass[i * 8 + selected] == 2) or (selected == 7 and WC3Poc_OriginalWarship(u) and WC3Poc_OriginalShipAtBerth(p, u, yard))) then
                set n = 1
                loop
                    exitwhen n > WC3PocImportCount or n > 8
                    if WC3PocImportSource[n] == yard and WC3Poc_ImportLive(WC3PocImportShip[n]) and not WC3PocImportThreatTried[n] and WC3PocImportEscortCaptain[n] == 0 then
                        set WC3PocDockConvoyCandidate[i * 16 + n] = WC3PocImportShip[n]
                        call WC3Poc_DockAdd(i, n, "Escort convoy to " + WC3PocPortName[WC3PocImportTarget[n]])
                    endif
                    set n = n + 1
                endloop
                if selected <= 6 then
                    call WC3Poc_DockAdd(i, 9, "Patrol this harbor")
                    call WC3Poc_DockAdd(i, 10, "Screen against the hostile flotilla")
                    if WC3Poc_RaidEligible(i, yard) then
                        call WC3Poc_DockAdd(i, 11, "Launch an unlicensed raid")
                    endif
                endif
            endif
        else
            call DialogSetMessage(WC3PocDockMenu[i], "Select a living escort for naval orders.")
        endif
        if bound > 0 then
            call WC3Poc_DockAdd(i, 15, "Back to this ship")
        else
            call WC3Poc_DockAdd(i, 15, "Back to the ship registry")
        endif
    elseif view == 1 then
        call DialogSetMessage(WC3PocDockMenu[i], "Local shipyard: commission a ship")
        set n = 1
        loop
            exitwhen n > 6
            if WC3Poc_DockYardOffer(yard, n) then
                call WC3Poc_DockAdd(i, n, WC3Poc_DockOrderLabel(n))
            endif
            set n = n + 1
        endloop
        call WC3Poc_DockAdd(i, 10, "Back to the ship registry")
    elseif view == 2 and selected > 0 and WC3PocDockShip[i] != null then
        set u = WC3PocDockShip[i]
        set WC3PocDockYard[i] = WC3Poc_FindPort(p, u)
        set damage = BlzGetUnitMaxHP(u) - R2I(GetWidgetLife(u))
        set WC3PocDockRepairDamage[i] = damage
        call DialogSetMessage(WC3PocDockMenu[i], GetUnitName(u) + " | Shipyard refits")
        set n = 1
        loop
            exitwhen n > 6
            if (selected != 7 or n == 4) and (n != 4 or damage > 1) and (n < 5 or WC3PocShipClass[i * 8 + selected] == 3) then
                call WC3Poc_DockAdd(i, n, WC3Poc_DockRefitLabel(p, WC3PocDockYard[i], n, damage))
            endif
            set n = n + 1
        endloop
        if bound > 0 then
            call WC3Poc_DockAdd(i, 10, "Back to this ship")
        else
            call WC3Poc_DockAdd(i, 10, "Back to the ship registry")
        endif
    elseif selected > 0 and WC3PocDockShip[i] != null then
        set u = WC3PocDockShip[i]
        if WC3Poc_OriginalShipPhysicalLots(u) > 0 then
            call DialogSetMessage(WC3PocDockMenu[i], GetUnitName(u) + " | Hold capacity: " + I2S(WC3Poc_HoldCapacity(i, u)) + "\n" + "Original goods aboard reserve freight space: " + I2S(WC3Poc_OriginalShipPhysicalLots(u)))
        else
            call DialogSetMessage(WC3PocDockMenu[i], GetUnitName(u) + " | Hold capacity: " + I2S(WC3Poc_HoldCapacity(i, u)))
        endif
        if WC3PocCargoUsed[i] == 0 then
            call WC3Poc_DockAdd(i, 7, "Assign future cargo to this ship")
        elseif WC3PocCarrier[i] != u then
            call WC3Poc_DockAdd(i, 8, "Transfer all cargo to this ship")
        endif
        call WC3Poc_DockAdd(i, 6, "Local berth recovery")
        if selected == 7 then
            call WC3Poc_DockAdd(i, 12, "Repair this original ship")
            if WC3Poc_OriginalWarship(u) and ((assignment == 0 and patrol == 0 and WC3Poc_OriginalShipAtBerth(p, u, WC3Poc_FindPort(p, u))) or (assignment > 0 and WC3Poc_DockNavalMatches(i, selected, u, assignment))) then
                call WC3Poc_DockAdd(i, 11, "Escort a merchant convoy with this warship")
            endif
            if WC3Poc_OriginalScreenReady(p, i, u, WC3Poc_FindPort(p, u)) then
                call WC3Poc_DockAdd(i, 13, "Screen the harbor with this warship")
            endif
        else
            call WC3Poc_DockAdd(i, 12, "Refit or repair this ship")
            if WC3Poc_DockNavalMatches(i, selected, u, assignment) then
                call WC3Poc_DockAdd(i, 13, "Naval orders and convoy escorts")
            endif
        endif
        set WC3PocDockYard[i] = WC3Poc_FindPort(p, u)
        if WC3PocShipVariant[i * 8 + selected] == 4 then
            call WC3Poc_DockAdd(i, 4, "Donate 2 rice lots to the shortage market")
        elseif WC3PocShipVariant[i * 8 + selected] == 5 and (WC3PocSurveyCourse[i] == 0 or WC3PocSurveyHull[i] == u) then
            call WC3Poc_DockAdd(i, 5, "Survey from the signal cutter")
        elseif WC3PocShipVariant[i * 8 + selected] == 6 then
            call WC3Poc_DockAdd(i, 4, "Guardship station duty (1 stored hardwood)")
        endif
        if bound == 0 then
            call WC3Poc_DockAdd(i, 10, "Back to the ship registry")
        endif
    else
        call DialogSetMessage(WC3PocDockMenu[i], "Ship registry and cargo assignment")
        if yard > 0 then
            call WC3Poc_DockAdd(i, 11, "Visit the local shipyard")
        endif
        if assignment > 0 or patrol > 0 then
            call WC3Poc_DockAdd(i, 13, "Naval orders and convoy escorts")
        endif
        set n = 1
        loop
            exitwhen n > 6
            set u = WC3PocShip[i * 8 + n]
            if u != null and GetOwningPlayer(u) == p and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
                set WC3PocDockOffer[i * 16 + n] = u
                call WC3Poc_DockAdd(i, n, GetUnitName(u))
            endif
            set n = n + 1
        endloop
        set u = WC3PocShip[i * 8 + 7]
        if u != null and WC3Poc_OriginalShipAtBerth(p, u, WC3Poc_FindPort(p, u)) then
            set WC3PocDockOffer[i * 16 + 7] = u
            call WC3Poc_DockAdd(i, 7, "Original hull at berth: " + GetUnitName(u))
        endif
    endif
    if view == 0 then
        call WC3Poc_DockAdd(i, 15, "Prize negotiations and havens")
    endif
    if WC3PocPreferredCarrier[i] != null then
        call WC3Poc_DockAdd(i, 9, "Restore automatic carrier choice")
    endif
    call WC3Poc_DockAdd(i, 14, "Back to the map")
    call DialogDisplay(p, WC3PocDockMenu[i], true)
    set u = null
endfunction

function WC3Poc_DockVoyageAction takes player p, integer i, integer action, integer view returns integer
    local integer n = WC3PocEscortAssignment[i]
    local integer selected = WC3PocDockSlot[i]
    local unit target = WC3PocDockVoyageTarget[i]
    local unit ownShip = WC3PocDockShip[i]
    if n > 0 and n == WC3PocDockVoyageId[i] and target != null and target == WC3PocImportShip[n] and WC3Poc_DockNavalMatches(i, selected, ownShip, n) then
        if view == 4 then
            if action == 13 then
                call WC3Poc_ImportEscortEnd(n)
                call WC3Poc_Say(p, "Escort withdrawn. The convoy continues independently.")
            endif
        elseif view == 3 then
            if action == 1 and WC3Poc_ImportLive(target) and WC3Poc_ImportEscortValid(n) then
                call PingMinimapForPlayer(p, GetUnitX(target), GetUnitY(target), 5.0)
                call WC3Poc_Say(p, "Your assigned convoy is marked at its current position.")
            elseif action == 2 then
                call WC3Poc_EscortReadiness(p, i, n)
            elseif action == 3 then
                set ownShip = null
                set target = null
                return 4
            endif
        endif
    elseif n == 0 and WC3PocPatrolPort[i] > 0 and target != null and target == WC3PocPatrolRaider[i] and WC3Poc_DockNavalMatches(i, selected, ownShip, n) then
        if view == 5 then
            if action == 13 and target == WC3PocPrizePreviewTarget[i] and WC3PocDockVoyageId[i] == -WC3PocPrizePreviewAction[i] then
                call WC3Poc_PrizeConfirm(p, i)
            elseif action == 12 then
                call WC3Poc_PrizeClear(i)
            endif
        elseif view == 3 and action >= 1 and action <= 4 then
            call WC3Poc_PrizePreview(p, i, action)
            if WC3PocPrizePreviewTarget[i] == target and WC3PocPrizePreviewAction[i] == action then
                set ownShip = null
                set target = null
                return 5
            endif
        endif
    elseif view == 3 and n == 0 and WC3PocPatrolPort[i] == 0 and selected > 0 and selected <= 7 and ownShip != null and ownShip == WC3PocShip[i * 8 + selected] and WC3PocDockYard[i] > 0 and WC3Poc_FindPort(p, ownShip) == WC3PocDockYard[i] and (selected <= 6 or (WC3Poc_OriginalWarship(ownShip) and WC3Poc_OriginalShipAtBerth(p, ownShip, WC3PocDockYard[i]))) then
        if WC3Poc_ShipSelect(p, i, selected) then
            if action == 9 and selected <= 6 then
                call WC3Poc_ShipPatrol(p)
            elseif action == 10 and selected <= 6 then
                call WC3Poc_ShipScreen(p)
            elseif action == 11 and selected <= 6 then
                call WC3Poc_ShipRaid(p)
            elseif action > 0 and action <= 8 and WC3PocDockConvoyCandidate[i * 16 + action] != null and WC3PocDockConvoyCandidate[i * 16 + action] == WC3PocImportShip[action] then
                if WC3Poc_ImportEscortJoin(p, i, action) then
                    call WC3Poc_Say(p, "Escort assigned to the exact convoy. Keep the selected hull nearby until unloading.")
                else
                    call WC3Poc_Say(p, "Take an idle, living Escort to the route's open departure harbor before the unassigned convoy sails away.")
                endif
            endif
        endif
    endif
    set ownShip = null
    set target = null
    return 3
endfunction

function WC3Poc_DockSurveyAction takes player p, integer i, integer action, integer view returns integer
    local integer course = WC3PocSurveyCourse[i]
    local integer next = WC3Poc_SurveyNext(i)
    local integer slot = WC3PocDockSlot[i]
    local integer key = WC3PocSurveyKey[i]
    local unit u = WC3PocSurveyHull[i]
    local boolean aboard = slot > 0 and slot <= 6 and i * 8 + slot == key and u != null and WC3PocDockShip[i] == u and WC3Poc_SurveyHullValid(p, i, key, u)
    local boolean atYard = slot == 0 and WC3PocWorldRole[WC3PocWorldBoundSite[i]] == WC3PocWorldYard and WC3Poc_LocalPort(p) == 6
    if course > 0 and course == WC3PocDockSurveyCourse[i] and WC3PocSurveySerial[i] == WC3PocDockSurveySerial[i] and next == WC3PocDockSurveyNext[i] and u != null and u == WC3PocDockSurveyHull[i] then
        if view == 7 then
            if action == 5 and (aboard or atYard) then
                call WC3Poc_SurveyCancel(i)
            endif
        elseif action == 3 and (aboard or atYard) then
            set u = null
            return 7
        elseif action == 2 and aboard then
            call WC3Poc_SurveyCheck(p, i)
        elseif action == 1 and aboard and next > 0 and WC3Poc_PoliticalTradeOpen(p, next) then
            call WC3Poc_RoutePing(p, next, "Coastal survey", u)
        endif
    elseif view == 6 and course == 0 and WC3PocDockSurveyCourse[i] == 0 and WC3PocSurveySerial[i] == WC3PocDockSurveySerial[i] and (action == 1 or action == 2 or action == 4) and slot > 0 and slot <= 6 and WC3PocDockShip[i] != null and WC3PocDockShip[i] == WC3PocShip[i * 8 + slot] then
        if WC3PocDockSurveyGold[i] != WC3Poc_SurveyGold(p, 1) then
            call WC3Poc_Say(p, "Your survey quote changed. Review the updated cost before departing.")
        elseif WC3Poc_ShipSelect(p, i, slot) then
            if action == 4 then
                call WC3Poc_SurveyStart(p, i, 3)
            else
                call WC3Poc_SurveyStart(p, i, action)
            endif
        endif
    endif
    set u = null
    return 6
endfunction

function WC3Poc_PrizeMenuAdd takes integer i, integer action, string label returns nothing
    set WC3PocPrizeMenuButton[i * 16 + action] = DialogAddButton(WC3PocPrizeMenu[i], label, 0)
endfunction

function WC3Poc_PrizeMenuLabel takes integer action returns string
    if action == 2 then
        return "Accept standard ransom (45 gold)"
    elseif action == 3 then
        return "Demand higher ransom (75 gold and 5 broker trust)"
    elseif action == 4 then
        return "Release on parole without payment"
    elseif action == 5 then
        return "Join local haven (50 gold)"
    elseif action == 6 then
        return "Patch selected Escort (19 gold, 1 hardwood)"
    elseif action == 7 then
        return "Rig selected Escort (85 gold, 2 hardwood)"
    elseif action == 8 then
        return "Surrender haven berth without refund"
    endif
    return "Sell 1 illicit Sailcloth lot"
endfunction

function WC3Poc_PrizeMenuShow takes player p, integer i, integer pending returns nothing
    local integer k = 0
    local integer port = WC3Poc_LocalPort(p)
    local integer broker = WC3PocCaptiveBroker[i]
    local integer haven = WC3PocHavenPort[i]
    local integer key = WC3PocShipSelected[i]
    local integer fence = WC3Poc_MarketPeekPort(p)
    local string label = "Prize negotiations and havens"
    call DialogClear(WC3PocPrizeMenu[i])
    loop
        exitwhen k >= 16
        set WC3PocPrizeMenuButton[i * 16 + k] = null
        set k = k + 1
    endloop
    set WC3PocPrizeMenuPending[i] = pending
    set WC3PocPrizeMenuHaven[i] = haven
    set WC3PocPrizeMenuBroker[i] = broker
    set WC3PocPrizeMenuPayer[i] = WC3PocCaptivePayer[i]
    set WC3PocPrizeMenuSource[i] = WC3PocCaptiveSource[i]
    set WC3PocPrizeMenuUntil[i] = WC3PocCaptiveUntil[i]
    set WC3PocPrizeMenuAuthority[i] = WC3PocCaptiveAuthority[i]
    set WC3PocPrizeMenuEscort[i] = WC3PocCaptiveEscort[i]
    set WC3PocPrizeMenuShipKey[i] = key
    set WC3PocPrizeMenuShip[i] = WC3PocShip[key]
    set WC3PocPrizeMenuCarrier[i] = WC3PocCarrier[i]
    set WC3PocPrizeMenuPrice[i] = 0
    set WC3PocPrizeMenuVisitor[i] = null
    if pending == 9 then
        set port = fence
        if WC3Poc_HavenSite(port) then
            set WC3PocPrizeMenuPrice[i] = WC3Poc_FencePrice(p, i, port)
        endif
    elseif pending == 5 and port > 0 and WC3Poc_FindPortMatching(p, null, port) == port then
        set WC3PocPrizeMenuVisitor[i] = WC3PocPortVisitor[i]
    endif
    set WC3PocPrizeMenuPort[i] = port
    if pending > 0 then
        set label = WC3Poc_PrizeMenuLabel(pending)
        if pending == 9 then
            set label = label + " | Quoted gold: " + I2S(WC3PocPrizeMenuPrice[i])
        endif
        call WC3Poc_PrizeMenuAdd(i, 11, "Confirm the displayed terms")
        call WC3Poc_PrizeMenuAdd(i, 12, "Keep the current arrangement")
    else
        if broker > 0 and WC3Poc_CaptiveAboard(p, i) then
            set label = label + " | Broker: " + WC3PocPortName[broker] + " | Rounds left: " + I2S(WC3PocCaptiveUntil[i] - WC3PocCouncilRounds)
            call WC3Poc_PrizeMenuAdd(i, 1, "Mark the broker for the assigned Escort")
            call WC3Poc_PrizeMenuAdd(i, 2, WC3Poc_PrizeMenuLabel(2))
            call WC3Poc_PrizeMenuAdd(i, 3, WC3Poc_PrizeMenuLabel(3))
            call WC3Poc_PrizeMenuAdd(i, 4, WC3Poc_PrizeMenuLabel(4))
        endif
        if haven > 0 then
            call WC3Poc_PrizeMenuAdd(i, 8, WC3Poc_PrizeMenuLabel(8))
            if WC3Poc_HavenMemberAt(p, i, haven) then
                if port == haven then
                    call WC3Poc_PrizeMenuAdd(i, 13, "Read my haven market report")
                endif
                if key > i * 8 and key <= i * 8 + 6 and WC3PocShipClass[key] == 2 and WC3PocShip[key] != null and WC3Poc_FindPortMatching(p, WC3PocShip[key], haven) == haven then
                    call WC3Poc_PrizeMenuAdd(i, 6, WC3Poc_PrizeMenuLabel(6))
                    call WC3Poc_PrizeMenuAdd(i, 7, WC3Poc_PrizeMenuLabel(7))
                endif
            endif
        elseif WC3Poc_HavenSite(port) then
            call WC3Poc_PrizeMenuAdd(i, 5, WC3Poc_PrizeMenuLabel(5))
        endif
        if WC3Poc_HavenSite(fence) and WC3PocCarrier[i] != null then
            call WC3Poc_PrizeMenuAdd(i, 9, WC3Poc_PrizeMenuLabel(9))
        endif
        call WC3Poc_PrizeMenuAdd(i, 10, "Read my prize record and haven rules")
    endif
    call DialogSetMessage(WC3PocPrizeMenu[i], label)
    call WC3Poc_PrizeMenuAdd(i, 0, "Back to the ship registry")
    call DialogDisplay(p, WC3PocPrizeMenu[i], true)
endfunction

function WC3Poc_PrizeMenuSameCaptive takes player p, integer i returns boolean
    return WC3PocPrizeMenuBroker[i] > 0 and WC3PocPrizeMenuBroker[i] == WC3PocCaptiveBroker[i] and WC3PocPrizeMenuEscort[i] == WC3PocCaptiveEscort[i] and WC3PocPrizeMenuUntil[i] == WC3PocCaptiveUntil[i] and WC3PocPrizeMenuSource[i] == WC3PocCaptiveSource[i] and WC3PocPrizeMenuPayer[i] == WC3PocCaptivePayer[i] and WC3PocPrizeMenuAuthority[i] == WC3PocCaptiveAuthority[i] and WC3Poc_CaptiveAboard(p, i)
endfunction

function WC3Poc_PrizeMenuAction takes player p, integer i, integer action returns nothing
    local integer pending = WC3PocPrizeMenuPending[i]
    local integer port = WC3PocPrizeMenuPort[i]
    local integer key = WC3PocPrizeMenuShipKey[i]
    local integer haven = WC3PocPrizeMenuHaven[i]
    local boolean sameHaven = haven > 0 and haven == WC3PocHavenPort[i]
    if action == 0 then
        call WC3Poc_DockShow(p, i, 0, 0)
    elseif action == 12 then
        call WC3Poc_PrizeMenuShow(p, i, 0)
    elseif action == 1 and WC3Poc_PrizeMenuSameCaptive(p, i) then
        call WC3Poc_RoutePing(p, WC3PocPrizeMenuBroker[i], "Exchange broker", WC3PocCaptiveEscort[i])
    elseif action == 10 and pending == 0 then
        call WC3Poc_Say(p, "Recorded pirate prizes: " + I2S(WC3PocPiratePrizeCases[i]) + " | realized prize gold: " + I2S(WC3PocPiratePrizeProceeds[i]))
        call WC3Poc_Say(p, "Infamy: " + I2S(WC3PocPirateInfamy[i]) + ". Wenzhou and Hue admit independent captains with 6 infamy; their fences require 3.")
    elseif action == 13 and sameHaven and WC3Poc_LocalPort(p) == haven then
        call WC3Poc_HavenReport(p, i, haven)
    elseif action >= 2 and action <= 9 and pending == 0 then
        if (action > 4 or WC3Poc_PrizeMenuSameCaptive(p, i)) and (action < 6 or action > 8 or sameHaven) then
            call WC3Poc_PrizeMenuShow(p, i, action)
        endif
    elseif action == 11 then
        if pending >= 2 and pending <= 4 and WC3Poc_PrizeMenuSameCaptive(p, i) then
            if pending == 4 then
                call WC3Poc_CaptiveResolve(p, i, 0)
            else
                call WC3Poc_CaptiveResolve(p, i, pending - 1)
            endif
        elseif pending == 5 and haven == 0 and WC3PocHavenPort[i] == 0 and WC3Poc_HavenSite(port) and WC3Poc_LocalPort(p) == port and WC3PocPrizeMenuVisitor[i] != null and WC3Poc_FindPortMatching(p, null, port) == port and WC3PocPortVisitor[i] == WC3PocPrizeMenuVisitor[i] then
            call WC3Poc_HavenJoin(p, i, port)
        elseif (pending == 6 or pending == 7) and sameHaven and key == WC3PocShipSelected[i] and WC3PocPrizeMenuShip[i] != null and WC3PocPrizeMenuShip[i] == WC3PocShip[key] then
            if pending == 6 then
                call WC3Poc_HavenRepair(p, i, haven)
            else
                call WC3Poc_HavenRig(p, i)
            endif
        elseif pending == 8 and sameHaven then
            call WC3Poc_HavenLeave(p, i)
        elseif pending == 9 and WC3Poc_HavenSite(port) and WC3PocPrizeMenuCarrier[i] != null and WC3PocPrizeMenuCarrier[i] == WC3PocCarrier[i] and WC3Poc_MarketPeekPort(p) == port and WC3Poc_FencePrice(p, i, port) == WC3PocPrizeMenuPrice[i] then
            call WC3Poc_FenceSale(p, i, port)
        else
            call WC3Poc_Say(p, "The prisoner, harbor, ship or quote changed. Nothing committed.")
        endif
        call WC3Poc_PrizeMenuShow(p, i, 0)
    endif
endfunction

function WC3Poc_PrizeMenuClick takes player p, integer i, button clicked returns nothing
    local integer action = 0
    local integer k = 0
    if clicked == null then
        return
    endif
    loop
        exitwhen action >= 16
        if clicked == WC3PocPrizeMenuButton[i * 16 + action] then
            loop
                exitwhen k >= 16
                set WC3PocPrizeMenuButton[i * 16 + k] = null
                set k = k + 1
            endloop
            call DialogDisplay(p, WC3PocPrizeMenu[i], false)
            call WC3Poc_PrizeMenuAction(p, i, action)
            return
        endif
        set action = action + 1
    endloop
endfunction

function WC3Poc_GrowthAdd takes integer i, integer action, string label returns nothing
    set WC3PocGrowthButton[i * 12 + action] = DialogAddButton(WC3PocGrowthMenu[i], label, 0)
endfunction

function WC3Poc_GrowthStat takes integer action returns string
    if action == 1 then
        return "Strength"
    elseif action == 2 then
        return "Agility"
    endif
    return "Intelligence"
endfunction

function WC3Poc_GrowthShow takes player p, integer i, integer n, boolean ship, integer pending returns nothing
    local integer key = i * 8 + n
    local integer port = WC3PocCrewPort[n]
    local integer k = 0
    local integer current = 0
    local integer spent = WC3PocProgressStr[key] + WC3PocProgressAgi[key] + WC3PocProgressInt[key]
    local integer path = 0
    local integer stage = 0
    local integer receipt = 0
    local integer chosen = WC3PocGrowthCareerReceipt[i]
    local unit chosenTarget = WC3PocGrowthCareerTarget[i]
    local string label = "Growth and local recovery"
    local unit u = WC3PocCrewUnit[key]
    call DialogClear(WC3PocGrowthMenu[i])
    loop
        exitwhen k >= 12
        set WC3PocGrowthButton[i * 12 + k] = null
        if k < 4 then
            set WC3PocGrowthDepotUnit[i * 4 + k] = null
            set WC3PocGrowthDepotRations[i * 4 + k] = 0
        endif
        set k = k + 1
    endloop
    set WC3PocGrowthShip[i] = ship
    set WC3PocGrowthSlot[i] = n
    set WC3PocGrowthPending[i] = pending
    set WC3PocGrowthWitness[i] = null
    set WC3PocGrowthReviveSite[i] = 0
    set WC3PocGrowthGold[i] = 0
    set WC3PocGrowthBerth[i] = 0
    set WC3PocGrowthCareerPort[i] = 0
    set WC3PocGrowthCareerReceipt[i] = 0
    set WC3PocGrowthCareerTarget[i] = null
    if ship then
        set u = WC3PocShip[key]
        set WC3PocGrowthBerth[i] = WC3PocLastBerthPort[key]
    endif
    set WC3PocGrowthUnit[i] = u
    set WC3PocGrowthStr[i] = WC3PocProgressStr[key]
    set WC3PocGrowthAgi[i] = WC3PocProgressAgi[key]
    set WC3PocGrowthInt[i] = WC3PocProgressInt[key]
    set WC3PocGrowthEarned[i] = 0
    if u != null and GetOwningPlayer(u) == p then
        if ship then
            set label = GetUnitName(u) + " | Local berth recovery"
            if WC3PocGrowthBerth[i] > 0 and WC3PocLastBerthShip[key] == u then
                call WC3Poc_GrowthAdd(i, 6, "Try returning this stuck ship to its last berth")
            endif
        elseif IsUnitType(u, UNIT_TYPE_HERO) then
            set WC3PocGrowthEarned[i] = WC3Poc_ProgressEarned(u)
            if pending >= 9 and pending <= 14 and WC3Poc_CareerLive(p, i, n, u) then
                set path = WC3PocCareerPath[key]
                set stage = WC3PocCareerStage[key]
                set WC3PocGrowthCareerPath[i] = path
                set WC3PocGrowthCareerStage[i] = stage
                if pending <= 11 and path == 0 then
                    set WC3PocGrowthCareerPort[i] = port
                    set label = "Choose this permanent career: " + WC3Poc_CareerName(pending - 8)
                    if WC3Poc_FindPortMatching(p, u, port) == port and WC3Poc_PoliticalTradeOpen(p, port) then
                        call WC3Poc_GrowthAdd(i, 7, "Confirm career enrollment")
                    endif
                elseif pending == 12 and path > 0 and stage < 3 then
                    set port = WC3Poc_CareerDutyPort(path, stage)
                    set WC3PocGrowthCareerPort[i] = port
                    set label = WC3PocPortName[port] + " | Career service"
                    if path == 1 then
                        call WC3Poc_Say(p, "Bring this companion to the charted open harbor to certify its approach.")
                    elseif path == 2 then
                        call WC3Poc_Say(p, "Donate 1 stored lawful rice lot to the public market. The shelf must have space.")
                    else
                        call WC3Poc_Say(p, "File the local petition for 8 gold. It requires 5 local trust and records 1 more.")
                    endif
                    if WC3Poc_CareerDutyAvailable(p, i, n, u, port, stage) then
                        call WC3Poc_GrowthAdd(i, 7, "Confirm this career service")
                    endif
                elseif pending == 13 and path == 2 and stage == 3 then
                    set port = WC3Poc_FindPort(p, u)
                    set WC3PocGrowthCareerPort[i] = port
                    set label = "Depot order: 18 gold and 1 stored rice lot for 4 rations"
                    call WC3Poc_Say(p, "Choose a local company with 1 to 6 rations. Orders are limited to one per captain every 2 rounds.")
                    set k = 1
                    loop
                        exitwhen k > 4
                        set receipt = i * 8 + k
                        if WC3Poc_CareerDepotTarget(p, i, n, u, port, receipt) then
                            set WC3PocGrowthDepotUnit[i * 4 + k - 1] = WC3PocCompanyUnit[receipt]
                            set WC3PocGrowthDepotRations[i * 4 + k - 1] = WC3PocCompanyRations[receipt]
                            call WC3Poc_GrowthAdd(i, k, GetUnitName(WC3PocCompanyUnit[receipt]) + " | Rations: " + I2S(WC3PocCompanyRations[receipt]))
                            set current = current + 1
                        endif
                        set k = k + 1
                    endloop
                    if current == 0 then
                        call WC3Poc_Say(p, "The specialist service is not available here under the current terms.")
                    endif
                elseif (pending == 13 and path != 2 and path > 0 and stage == 3) or (pending == 14 and path == 2 and stage == 3) then
                    set port = WC3Poc_FindPort(p, u)
                    set WC3PocGrowthCareerPort[i] = port
                    if path == 2 then
                        set label = "Depot order: 18 gold and 1 stored rice lot for 4 rations"
                        if chosenTarget != null and WC3PocCompanyUnit[chosen] == chosenTarget and WC3Poc_CareerDepotTarget(p, i, n, u, port, chosen) then
                            set receipt = chosen
                            set WC3PocGrowthCareerTarget[i] = chosenTarget
                            set label = GetUnitName(chosenTarget) + " | Rations: " + I2S(WC3PocCompanyRations[chosen]) + " -> " + I2S(WC3PocCompanyRations[chosen] + 4) + "\n" + label
                        endif
                    else
                        set receipt = WC3Poc_CareerReceipt(p, i, n, u, port)
                        if path == 1 then
                            set current = WC3Poc_CareerCharterGood(i, port)
                            if current == 2 then
                                set label = "Manila pilot charter: 38 gold for 1 Quanzhou porcelain lot"
                            elseif current == 6 then
                                set label = "Nagasaki pilot charter: 38 gold for 1 Manila hardwood lot"
                            else
                                set label = "Pilot charter: 38 gold for 1 Ryukyu sailcloth lot"
                            endif
                            call WC3Poc_Say(p, "Once per harbor, deliver the lawful cargo from the listed origin to your local warehouse while the destination market is buying it.")
                            call WC3Poc_Say(p, "Complete the Manila survey to open its porcelain charter, and the full circuit for the Nagasaki hardwood charter.")
                        else
                            set label = "Recognition extension: 24 gold and 4 lumber for 4 rounds"
                            call WC3Poc_Say(p, "Return to a foreign seat that currently recognizes your commonwealth. One extension per faction.")
                        endif
                    endif
                    set WC3PocGrowthCareerReceipt[i] = receipt
                    if receipt > 0 then
                        set WC3PocGrowthCareerTerms[i] = WC3Poc_CareerTerms(i, path, port, receipt)
                        call WC3Poc_GrowthAdd(i, 7, "Confirm the specialist service")
                    else
                        call WC3Poc_Say(p, "The specialist service is not available here under the current terms.")
                    endif
                endif
                set WC3PocGrowthCareerOwner[i] = WC3PocPoliticalOwner[WC3PocGrowthCareerPort[i]]
                call WC3Poc_GrowthAdd(i, 8, "Return without committing the career order")
            elseif pending >= 1 and pending <= 3 then
                set label = WC3PocCrewName[n] + " | Permanently allocate 1 point: " + WC3Poc_GrowthStat(pending)
                call WC3Poc_GrowthAdd(i, 7, "Confirm the displayed recovery or allocation")
                call WC3Poc_GrowthAdd(i, 8, "Cancel recovery or allocation")
            elseif pending == 4 then
                set WC3PocGrowthGold[i] = WC3Poc_ProgressReviveGold(p, u)
                set WC3PocGrowthWitness[i] = WC3Poc_CrewRecruitVisitor(p, i, port)
                set WC3PocGrowthReviveSite[i] = WC3PocWorldBoundSite[i]
                set label = WC3PocCrewName[n] + " | Recover at " + WC3PocPortName[port] + ": " + I2S(WC3PocGrowthGold[i]) + " gold / 8 lumber."
                if WC3PocGrowthWitness[i] != null then
                    call WC3Poc_GrowthAdd(i, 7, "Confirm the displayed recovery or allocation")
                endif
                call WC3Poc_GrowthAdd(i, 8, "Cancel recovery or allocation")
            elseif WC3Poc_CrewAlive(u, p) then
                set label = WC3PocCrewName[n] + " | Unspent points: " + I2S(WC3PocGrowthEarned[i] - spent) + " | STR/AGI/INT: " + I2S(WC3PocProgressStr[key]) + "/" + I2S(WC3PocProgressAgi[key]) + "/" + I2S(WC3PocProgressInt[key])
                set k = 1
                loop
                    exitwhen k > 3 or spent >= WC3PocGrowthEarned[i]
                    if k == 1 then
                        set current = WC3PocProgressStr[key]
                    elseif k == 2 then
                        set current = WC3PocProgressAgi[key]
                    else
                        set current = WC3PocProgressInt[key]
                    endif
                    if (current < 4 and spent < 11) or (current == 4 and GetHeroLevel(u) >= 90 and WC3PocProgressMastery[key] == 0) then
                        call WC3Poc_GrowthAdd(i, k, "Review 1 point in " + WC3Poc_GrowthStat(k))
                    endif
                    set k = k + 1
                endloop
                call WC3Poc_GrowthAdd(i, 5, "Try local recovery for this stuck companion")
                if WC3Poc_CareerLive(p, i, n, u) then
                    set path = WC3PocCareerPath[key]
                    set stage = WC3PocCareerStage[key]
                    if path == 0 then
                        call WC3Poc_GrowthAdd(i, 9, "Review the Navigator career")
                        call WC3Poc_GrowthAdd(i, 10, "Review the Quartermaster career")
                        call WC3Poc_GrowthAdd(i, 11, "Review the Envoy career")
                        call WC3Poc_Say(p, "Enroll at this companion's home port. Navigator opens premium freight, Quartermaster opens depot resupply, and Envoy extends recognition.")
                    elseif stage < 3 then
                        set label = label + " | " + WC3Poc_CareerName(path) + " " + I2S(stage) + "/3"
                        call WC3Poc_GrowthAdd(i, 9, "Review career service at " + WC3PocPortName[WC3Poc_CareerDutyPort(path, stage)])
                    else
                        set label = label + " | " + WC3Poc_CareerName(path) + " 3/3"
                        call WC3Poc_GrowthAdd(i, 10, "Review the unlocked specialist service")
                    endif
                endif
            elseif IsUnitType(u, UNIT_TYPE_DEAD) then
                call WC3Poc_GrowthAdd(i, 4, "Review revival at the home port")
            endif
        endif
    endif
    call DialogSetMessage(WC3PocGrowthMenu[i], label)
    call WC3Poc_GrowthAdd(i, 0, "Back to the map")
    call DialogDisplay(p, WC3PocGrowthMenu[i], true)
    set u = null
    set chosenTarget = null
endfunction

function WC3Poc_GrowthAction takes player p, integer i, integer action returns nothing
    local integer n = WC3PocGrowthSlot[i]
    local integer key = i * 8 + n
    local integer port = WC3PocCrewPort[n]
    local integer pending = WC3PocGrowthPending[i]
    local integer target = i * 8 + action
    local unit candidate = null
    local integer path = WC3PocCareerPath[key]
    local integer stage = WC3PocCareerStage[key]
    local boolean committed = false
    local unit u = WC3PocGrowthUnit[i]
    if action == 0 then
        set u = null
        return
    elseif WC3PocGrowthShip[i] then
        if action == 6 and n >= 1 and n <= 7 and u != null and u == WC3PocShip[key] and u == WC3PocLastBerthShip[key] and WC3PocGrowthBerth[i] == WC3PocLastBerthPort[key] and WC3Poc_RecoveryShip(p, i, n) then
            call WC3Poc_Say(p, "Returned locally to the recorded berth.")
        else
            call WC3Poc_Say(p, "The ship has no safe local recovery available.")
        endif
    elseif n > 0 and n <= WC3PocCrewCount and u != null and u == WC3PocCrewUnit[key] and GetOwningPlayer(u) == p then
        if pending == 0 and action >= 1 and action <= 4 then
            call WC3Poc_GrowthShow(p, i, n, false, action)
        elseif action == 8 then
            if pending == 14 and path == 2 and stage == 3 then
                call WC3Poc_GrowthShow(p, i, n, false, 13)
            else
                call WC3Poc_GrowthShow(p, i, n, false, 0)
            endif
        elseif pending == 0 and action == 5 then
            call WC3Poc_RecoveryUnstuck(p, i, n)
        elseif pending == 0 and action >= 9 and action <= 11 and WC3Poc_CareerLive(p, i, n, u) then
            if path == 0 then
                call WC3Poc_GrowthShow(p, i, n, false, action)
            elseif action == 9 and stage < 3 then
                call WC3Poc_GrowthShow(p, i, n, false, 12)
            elseif action == 10 and stage == 3 then
                call WC3Poc_GrowthShow(p, i, n, false, 13)
            endif
        elseif pending == 13 and path == 2 and stage == 3 and action >= 1 and action <= 4 then
            set candidate = WC3PocGrowthDepotUnit[i * 4 + action - 1]
            set port = WC3PocGrowthCareerPort[i]
            if candidate != null and WC3PocCompanyUnit[target] == candidate and WC3PocCompanyRations[target] == WC3PocGrowthDepotRations[i * 4 + action - 1] and WC3PocGrowthCareerOwner[i] == WC3PocPoliticalOwner[port] and WC3Poc_CareerDepotTarget(p, i, n, u, port, target) then
                set WC3PocGrowthCareerReceipt[i] = target
                set WC3PocGrowthCareerTarget[i] = candidate
                call WC3Poc_GrowthShow(p, i, n, false, 14)
            else
                call WC3Poc_GrowthShow(p, i, n, false, 13)
            endif
        elseif action == 7 then
            if pending >= 9 and pending <= 14 then
                if path == WC3PocGrowthCareerPath[i] and stage == WC3PocGrowthCareerStage[i] and WC3PocGrowthCareerOwner[i] == WC3PocPoliticalOwner[WC3PocGrowthCareerPort[i]] then
                    if pending <= 11 and path == 0 and port == WC3PocGrowthCareerPort[i] then
                        set committed = WC3Poc_CareerEnroll(p, i, n, u, pending - 8)
                    elseif pending == 12 then
                        set committed = WC3Poc_CareerDuty(p, i, n, u, WC3PocGrowthCareerPort[i], stage)
                    elseif (pending == 13 and path != 2) or (pending == 14 and path == 2) then
                        set committed = WC3Poc_CareerReward(p, i, n, u, WC3PocGrowthCareerPort[i], WC3PocGrowthCareerReceipt[i], WC3PocGrowthCareerTerms[i], WC3PocGrowthCareerTarget[i])
                    endif
                endif
                if not committed then
                    call WC3Poc_Say(p, "The companion, location, or career terms no longer qualify. Nothing changed.")
                endif
            elseif pending >= 1 and pending <= 3 and WC3Poc_ProgressEarned(u) == WC3PocGrowthEarned[i] and WC3PocGrowthStr[i] == WC3PocProgressStr[key] and WC3PocGrowthAgi[i] == WC3PocProgressAgi[key] and WC3PocGrowthInt[i] == WC3PocProgressInt[key] then
                call WC3Poc_ProgressSpend(p, u, key, pending)
            elseif pending == 4 and WC3PocGrowthGold[i] == WC3Poc_ProgressReviveGold(p, u) and WC3PocGrowthWitness[i] != null and (not WC3PocWorldLive or WC3PocGrowthReviveSite[i] == WC3PocWorldBoundSite[i]) and WC3Poc_CrewRecruitVisitor(p, i, port) == WC3PocGrowthWitness[i] then
                call WC3Poc_ProgressRevive(p, u, n)
            else
                call WC3Poc_Say(p, "The allocation, witness or price changed. Nothing committed.")
            endif
            call WC3Poc_GrowthShow(p, i, n, false, 0)
        endif
    endif
    set u = null
    set candidate = null
endfunction

function WC3Poc_GrowthClick takes player p, integer i, button clicked returns nothing
    local integer action = 0
    local integer k = 0
    if clicked == null then
        return
    endif
    loop
        exitwhen action >= 12
        if clicked == WC3PocGrowthButton[i * 12 + action] then
            loop
                exitwhen k >= 12
                set WC3PocGrowthButton[i * 12 + k] = null
                set k = k + 1
            endloop
            call DialogDisplay(p, WC3PocGrowthMenu[i], false)
            call WC3Poc_GrowthAction(p, i, action)
            return
        endif
        set action = action + 1
    endloop
endfunction

function WC3Poc_DockAction takes player p, integer i, integer action returns nothing
    local integer selected = WC3PocDockSlot[i]
    local integer key = i * 8 + selected
    local unit cargo = WC3PocCarrier[i]
    local unit refit = WC3PocDockShip[i]
    local integer view = WC3PocDockView[i]
    local integer port = WC3PocDockYard[i]
    local integer order = WC3PocDockOrder[i]
    local boolean same = refit != null and refit == WC3PocShip[key]
    local integer wharf = WC3PocWorldBoundSite[i]
    local integer yardSite = 0
    local integer bound = 0
    if action != 14 and WC3PocWorldBoundVessel[i] != null then
        set bound = WC3Poc_DockBoundSlot(p, i)
        if bound == 0 or selected != bound or refit != WC3PocWorldBoundVessel[i] then
            set cargo = null
            set refit = null
            return
        endif
    endif
    if action == 14 then
        set WC3PocDockOrder[i] = 0
        set WC3PocDockQuotedHull[i] = null
        set cargo = null
        set refit = null
        return
    elseif action == 6 and view == 0 and selected > 0 and same then
        call WC3Poc_GrowthShow(p, i, selected, true, 0)
        set cargo = null
        set refit = null
        return
    elseif action == 15 and view == 0 then
        call WC3Poc_PrizeMenuShow(p, i, 0)
        set cargo = null
        set refit = null
        return
    elseif view == 8 then
        set port = WC3PocDockQuotedPort[i]
        set WC3PocDockOrder[i] = 0
        if action == 1 and order >= 1 and order <= 6 then
            if port > 0 and WC3Poc_LocalPort(p) == port and WC3Poc_DockYardOffer(port, order) then
                call WC3Poc_ShipCommission(p, order)
            else
                call WC3Poc_Say(p, "The quoted shipyard changed. Review the order again.")
            endif
        endif
        set view = 1
    elseif view == 9 then
        set port = WC3PocDockQuotedPort[i]
        set WC3PocDockOrder[i] = 0
        if action == 1 and order >= 1 and order <= 6 then
            if port > 0 and same and WC3PocDockQuotedHull[i] == refit and (WC3PocDockQuotedWharf[i] == 0 or (WC3PocDockQuotedWharf[i] == wharf and WC3PocWorldBoundActor[i] == refit and WC3Poc_LocalPort(p) == port and WC3PocDockQuotedYardSite[i] > 0 and WC3Poc_WorldServiceYardSite(p, port, refit) == WC3PocDockQuotedYardSite[i])) and WC3Poc_FindPort(p, refit) == port and (order != 4 or BlzGetUnitMaxHP(refit) - R2I(GetWidgetLife(refit)) <= WC3PocDockQuotedDamage[i]) then
                if (order == 4 or order == 5) and WC3PocDockQuotedGold[i] != WC3Poc_DockWorkGold(p, port, order, WC3PocDockQuotedDamage[i]) then
                    call WC3Poc_Say(p, "Your shipyard quote changed. Review the updated cost before confirming.")
                elseif WC3Poc_ShipSelect(p, i, selected) then
                    call WC3Poc_Refit(p, order)
                endif
            else
                call WC3Poc_Say(p, "The quoted hull, damage or yard changed. Review the order again.")
            endif
        endif
        set WC3PocDockQuotedHull[i] = null
        set view = 2
    elseif action == 15 and view >= 3 then
        if view != 6 and view != 7 then
            set selected = 0
        endif
        set view = 0
    elseif view == 6 or view == 7 then
        set view = WC3Poc_DockSurveyAction(p, i, action, view)
        if selected == 0 and WC3PocSurveyCourse[i] == 0 then
            set cargo = null
            set refit = null
            return
        endif
    elseif view >= 3 then
        set view = WC3Poc_DockVoyageAction(p, i, action, view)
    elseif action == 11 and view == 0 and selected == 7 and same and WC3Poc_OriginalWarship(refit) then
        if (WC3PocEscortAssignment[i] == 0 and WC3PocPatrolPort[i] == 0 and WC3Poc_OriginalShipAtBerth(p, refit, port)) or (WC3PocEscortAssignment[i] > 0 and WC3Poc_DockNavalMatches(i, selected, refit, WC3PocEscortAssignment[i])) then
            set view = 3
        endif
    elseif action == 13 and view == 0 and selected == 7 and same then
        if WC3Poc_OriginalScreenReady(p, i, refit, port) and WC3Poc_ShipSelect(p, i, selected) then
            call WC3Poc_ShipScreen(p)
        endif
    elseif action == 13 and view == 0 and selected != 7 then
        if WC3Poc_DockNavalMatches(i, selected, refit, WC3PocEscortAssignment[i]) then
            set view = 3
        endif
    elseif action == 5 and view == 0 and selected > 0 and same and WC3PocShipVariant[key] == 5 and (WC3PocSurveyCourse[i] == 0 or WC3PocSurveyHull[i] == refit) then
        set view = 6
    elseif action == 4 and view == 0 and selected > 0 and same then
        call WC3Poc_ShipSpecial(p, i, key, port)
    elseif action == 11 and view == 0 and selected == 0 then
        set view = 1
    elseif action == 12 and view == 0 and selected > 0 and same then
        set view = 2
    elseif action >= 1 and action <= 6 and view == 1 then
        if port > 0 and WC3Poc_LocalPort(p) == port and WC3Poc_DockYardOffer(port, action) then
            set WC3PocDockOrder[i] = action
            set WC3PocDockQuotedPort[i] = port
            set view = 8
        endif
    elseif action >= 1 and action <= 6 and view == 2 and (selected != 7 or action == 4) then
        if wharf > 0 and WC3PocWorldRole[wharf] == WC3PocWorldWharf then
            set yardSite = WC3Poc_WorldServiceYardSite(p, port, refit)
        else
            set wharf = 0
        endif
        if port > 0 and same and WC3Poc_FindPort(p, refit) == port and (wharf == 0 or (yardSite > 0 and WC3PocWorldBoundActor[i] == refit and WC3Poc_LocalPort(p) == port)) and (action != 4 or BlzGetUnitMaxHP(refit) - R2I(GetWidgetLife(refit)) <= WC3PocDockRepairDamage[i]) then
            set WC3PocDockQuotedWharf[i] = wharf
            set WC3PocDockQuotedYardSite[i] = yardSite
            set WC3PocDockOrder[i] = action
            set WC3PocDockQuotedPort[i] = port
            set WC3PocDockQuotedHull[i] = refit
            set WC3PocDockQuotedDamage[i] = WC3PocDockRepairDamage[i]
            if action == 4 or action == 5 then
                set WC3PocDockQuotedGold[i] = WC3Poc_DockWorkGold(p, port, action, WC3PocDockQuotedDamage[i])
            endif
            set view = 9
        endif
    elseif action >= 1 and action <= 7 and selected == 0 and WC3PocDockOffer[i * 16 + action] != null and WC3PocDockOffer[i * 16 + action] == WC3PocShip[i * 8 + action] then
        if WC3Poc_ShipSelect(p, i, action) then
            set selected = action
        endif
    elseif action == 9 then
        call WC3Poc_ShipCargoOrder(p, i, 3)
    elseif (action == 7 or action == 8) and selected > 0 and selected <= 7 and WC3PocDockShip[i] != null and WC3PocDockShip[i] == WC3PocShip[key] and WC3PocDockCargo[i] == cargo then
        if action == 7 or (cargo != null and WC3PocDockPort[i] > 0 and WC3Poc_FindPort(p, cargo) == WC3PocDockPort[i]) then
            if WC3Poc_ShipSelect(p, i, selected) then
                call WC3Poc_ShipCargoOrder(p, i, action - 6)
            endif
        endif
    elseif action == 10 then
        set view = 0
        set selected = 0
    endif
    call WC3Poc_DockShow(p, i, selected, view)
    set cargo = null
    set refit = null
endfunction

function WC3Poc_DockClick takes player p, integer i, button clicked returns nothing
    local integer n = 0
    if clicked != null then
        loop
            exitwhen n >= 16
            if clicked == WC3PocDockButton[i * 16 + n] then
                set WC3PocDockButton[i * 16 + n] = null
                call DialogDisplay(p, WC3PocDockMenu[i], false)
                call WC3Poc_DockAction(p, i, n)
                return
            endif
            set n = n + 1
        endloop
    endif
endfunction

function WC3Poc_CompanyMenuAdd takes integer i, integer action, string label returns nothing
    set WC3PocCompanyMenuButton[i * 24 + action] = DialogAddButton(WC3PocCompanyMenu[i], label, 0)
endfunction

function WC3Poc_CompanyMusterLabel takes integer offer returns string
    if offer == 1 then
        return "Harbor Guard (45 gold / 9 lumber)"
    elseif offer == 2 then
        return "Coastal Bowman (60 gold / 12 lumber)"
    elseif offer == 3 then
        return "Road Lancers (105 gold / 18 lumber)"
    endif
    return WC3PocCompanyOfferName[offer] + " (" + I2S(WC3PocCompanyOfferGold[offer]) + "/" + I2S(WC3PocCompanyOfferLumber[offer]) + ")"
endfunction

function WC3Poc_CompanyBoundSlot takes player p, integer i returns integer
    local integer n = 1
    local unit u = WC3PocWorldBoundCompany[i]
    if u != null and WC3PocCivicSelectionCount[i] == 1 and WC3PocCivicWoodActor[i] == u and WC3Poc_CrewAlive(u, p) and WC3Poc_PortVisitorValid(u) then
        loop
            exitwhen n > 4
            if WC3PocCompanyUnit[i * 8 + n] == u then
                set u = null
                return n
            endif
            set n = n + 1
        endloop
    endif
    set u = null
    return 0
endfunction

function WC3Poc_CompanyMenuShow takes player p, integer i, integer slot, integer view returns nothing
    local integer n = 0
    local integer key = i * 8 + slot
    local integer port = WC3Poc_LocalPort(p)
    local unit u = WC3PocCompanyUnit[key]
    call DialogClear(WC3PocCompanyMenu[i])
    loop
        exitwhen n >= 24
        set WC3PocCompanyMenuButton[i * 24 + n] = null
        set WC3PocCompanyMenuOffer[i * 24 + n] = null
        set n = n + 1
    endloop
    set WC3PocCompanyMenuPort[i] = port
    set WC3PocCompanyMenuSlot[i] = slot
    set WC3PocCompanyMenuUnit[i] = u
    set WC3PocCompanyMenuView[i] = view
    set WC3PocCompanyMenuUnitPort[i] = 0
    set WC3PocCompanyMenuRiceCarrier[i] = null
    set WC3PocCompanyMenuHireSite[i] = 0
    set WC3PocCompanyMenuHireVisitor[i] = null
    if view != 6 then
        set WC3PocCompanyMenuFrontUnit[i] = null
    endif
    if view == 6 and slot > 0 then
        set n = WC3PocAllegiance[i]
        set WC3PocCompanyMenuFrontFaction[i] = n
        set WC3PocCompanyMenuFrontEpoch[i] = WC3PocWarEpisode[n]
        set WC3PocCompanyMenuFrontUnit[i] = WC3PocFrontAssault[n]
        set WC3PocCompanyMenuAttack[i] = WC3PocFactionCampaignGoal[n]
        call DialogSetMessage(WC3PocCompanyMenu[i], "Issue 3 rations from 1 campaign reserve? The final reserve is protected.")
        if WC3PocCompanyMenuFrontUnit[i] != null and WC3Poc_FrontRationEligible(p, i, key, WC3PocCompanyMenuAttack[i]) then
            call WC3Poc_CompanyMenuAdd(i, 14, "Confirm field rations")
        endif
        call WC3Poc_CompanyMenuAdd(i, 15, "Keep the campaign reserve")
    elseif view == 3 or view == 4 then
        set n = WC3PocWatchPort[i]
        if n > 0 then
            set WC3PocCompanyMenuOffer[i * 24 + 13] = WC3PocWatchThreat[i]
            if view == 4 then
                call DialogSetMessage(WC3PocCompanyMenu[i], "Abandon this land encounter? No bounty or attempt refund.")
                call WC3Poc_CompanyMenuAdd(i, 13, "Confirm withdrawal")
                call WC3Poc_CompanyMenuAdd(i, 14, "Keep fighting")
            else
                call DialogSetMessage(WC3PocCompanyMenu[i], WC3Poc_WatchTitle(n) + " | Seconds left: " + I2S(WC3PocWatchSeconds[i]))
                call WC3Poc_CompanyMenuAdd(i, 13, "Abandon the land encounter")
            endif
        else
            call DialogSetMessage(WC3PocCompanyMenu[i], "No land encounter in progress.")
        endif
    elseif view == 5 and slot > 0 and WC3Poc_CrewAlive(u, p) then
        set n = WC3Poc_FindPort(p, u)
        set WC3PocCompanyMenuUnitPort[i] = n
        if n > 0 and WC3Poc_WatchTime(n) > 0 then
            call DialogSetMessage(WC3PocCompanyMenu[i], WC3Poc_WatchTitle(n) + " | " + I2S(WC3Poc_WatchTime(n)) + " s / " + I2S(WC3Poc_WatchGold(n)) + " gold / " + I2S(WC3Poc_WatchTrust(n)) + " trust")
            if WC3PocWatchPort[i] == 0 and not WC3PocWatchPaid[i * 32 + n] and WC3PocWatchAttempts[i * 32 + n] < 3 and WC3PocCompanyRations[key] > 0 and WC3Poc_PoliticalTradeOpen(p, n) then
                call WC3Poc_CompanyMenuAdd(i, 13, "Confirm and start this land encounter")
            endif
        else
            call DialogSetMessage(WC3PocCompanyMenu[i], "Bring this company to a land watch board.")
        endif
        call WC3Poc_CompanyMenuAdd(i, 14, "Read attempts and full terms")
    elseif view == 1 then
        call DialogSetMessage(WC3PocCompanyMenu[i], "Muster companies (gold / lumber)")
        if WC3PocWorldLive then
            set WC3PocCompanyMenuHireSite[i] = WC3PocWorldBoundSite[i]
            set WC3PocCompanyMenuHireVisitor[i] = WC3Poc_CrewRecruitVisitor(p, i, port)
        endif
        if not WC3PocWorldLive or WC3PocCompanyMenuHireVisitor[i] != null then
            set n = 1
            loop
                exitwhen n > WC3PocCompanyOfferLast or n > 14
                if n <= 3 or WC3PocCompanyOfferPort[n] == port then
                    call WC3Poc_CompanyMenuAdd(i, n, WC3Poc_CompanyMusterLabel(n))
                endif
                set n = n + 1
            endloop
        endif
    elseif view == 2 and slot > 0 and WC3Poc_CrewAlive(u, p) then
        call DialogSetMessage(WC3PocCompanyMenu[i], "Share up to 3 rations with a nearby company")
        set n = 1
        loop
            exitwhen n > 4
            set u = WC3PocCompanyUnit[i * 8 + n]
            if n != slot and WC3Poc_CrewAlive(u, p) then
                set WC3PocCompanyMenuOffer[i * 24 + n] = u
                call WC3Poc_CompanyMenuAdd(i, n, GetUnitName(u))
            endif
            set n = n + 1
        endloop
    elseif slot > 0 and WC3Poc_CrewAlive(u, p) then
        set WC3PocCompanyMenuQuote[i] = WC3Poc_CompanyOutfitPrice(p, WC3PocCompanyRole[key])
        if WC3PocCompanyRations[key] <= 5 then
            call DialogSetMessage(WC3PocCompanyMenu[i], GetUnitName(u) + " | Rations: " + I2S(WC3PocCompanyRations[key]) + "\n" + WC3Poc_CompanyResupplyCaption(p, WC3PocCompanyRations[key]))
        else
            call DialogSetMessage(WC3PocCompanyMenu[i], GetUnitName(u) + " | Rations: " + I2S(WC3PocCompanyRations[key]))
        endif
        set WC3PocCompanyMenuUnitPort[i] = WC3Poc_FindPort(p, u)
        set n = WC3PocCompanyMenuUnitPort[i]
        if n > 0 then
            set WC3PocCompanyMenuRice[i] = WC3Poc_BuyPrice(i, n, n * 16 + 1)
            call WC3Poc_CompanyMenuAdd(i, 1, "Market rice (gold): " + I2S(WC3PocCompanyMenuRice[i]))
        endif
        set WC3PocCompanyMenuAttack[i] = WC3Poc_WarObjective(WC3PocAllegiance[i])
        set WC3PocCompanyMenuDefense[i] = WC3Poc_DefensiveObjective(WC3PocAllegiance[i])
        set WC3PocCompanyMenuRiceCarrier[i] = WC3PocCarrier[i]
        call WC3Poc_CompanyMenuAdd(i, 2, "Resupply from unbonded ship cargo")
        call WC3Poc_CompanyMenuAdd(i, 3, "Resupply from the private warehouse")
        call WC3Poc_CompanyMenuAdd(i, 4, "Share rations with another company")
        if WC3PocCompanyMenuAttack[i] > 0 then
            call WC3Poc_CompanyMenuAdd(i, 5, "Assault: " + WC3PocPortName[WC3PocCompanyMenuAttack[i]])
            call WC3Poc_CompanyMenuAdd(i, 7, "Reinforce inland post: " + WC3PocPortName[WC3PocCompanyMenuAttack[i]])
            call WC3Poc_CompanyMenuAdd(i, 20, "Mark the offensive inland post")
        endif
        if WC3PocCompanyMenuDefense[i] > 0 then
            call WC3Poc_CompanyMenuAdd(i, 6, "Relieve: " + WC3PocPortName[WC3PocCompanyMenuDefense[i]])
            call WC3Poc_CompanyMenuAdd(i, 23, "Mark the defensive inland post")
        endif
        call WC3Poc_CompanyMenuAdd(i, 8, "Assign this company to the harbor watch")
        call WC3Poc_CompanyMenuAdd(i, 12, "Mark this company on the minimap")
        call WC3Poc_CompanyMenuAdd(i, 13, "Preview a timed land encounter")
        set WC3PocCompanyMenuFrontFaction[i] = WC3PocAllegiance[i]
        set WC3PocCompanyMenuFrontEpoch[i] = WC3PocWarEpisode[WC3PocCompanyMenuFrontFaction[i]]
        if WC3PocFieldSupplyTarget[i] > 0 and WC3PocFieldSupplyCourier[i] == u and WC3PocFieldSupplyKey[i] == key then
            call WC3Poc_CompanyMenuAdd(i, 17, "Unload sealed rice at the recorded inland post")
            call WC3Poc_CompanyMenuAdd(i, 18, "Mark the supply destination: " + WC3PocPortName[WC3PocFieldSupplyTarget[i]])
        elseif WC3PocFieldSupplyTarget[i] == 0 and n > 0 and n == WC3PocFactionSeat[WC3PocCompanyMenuFrontFaction[i]] and WC3PocCompanyMenuAttack[i] > 0 then
            set WC3PocCompanyMenuFrontUnit[i] = WC3PocFrontAssault[WC3PocCompanyMenuFrontFaction[i]]
            if WC3PocCompanyMenuFrontUnit[i] != null then
                call WC3Poc_CompanyMenuAdd(i, 16, "Load 1 private warehouse rice lot for the inland front")
            endif
        endif
        if WC3Poc_FrontRationEligible(p, i, key, WC3PocCompanyMenuAttack[i]) then
            call WC3Poc_CompanyMenuAdd(i, 14, "Request surplus field rations")
        endif
        if WC3PocCompanyVariant[key] == 7 then
            call WC3Poc_CompanyMenuAdd(i, 11, "Field works: 1 stored hardwood and 2 rations. Building Craft can save an extra round.")
        elseif WC3PocCompanyVariant[key] == 8 and WC3PocCompanyMenuAttack[i] > 0 then
            call WC3Poc_CompanyMenuAdd(i, 11, "Survey inland resistance (1 ration)")
        elseif WC3PocCompanyVariant[key] == 6 and WC3PocCompanyMenuAttack[i] > 0 then
            call WC3Poc_CompanyMenuAdd(i, 11, "Carry 4 rations into the campaign reserve")
        endif
        if WC3PocCompanyKit[key] == 0 and WC3PocCompanyFieldWork[key] then
            call WC3Poc_CompanyMenuAdd(i, 9, "Protection outfit (gold / 12 lumber): " + I2S(WC3PocCompanyMenuQuote[i]))
            call WC3Poc_CompanyMenuAdd(i, 10, "Skirmishing outfit (gold / 12 lumber): " + I2S(WC3PocCompanyMenuQuote[i]))
        endif
    else
        call DialogSetMessage(WC3PocCompanyMenu[i], "Land companies and campaign supply")
        set n = 1
        loop
            exitwhen n > 4
            set u = WC3PocCompanyUnit[i * 8 + n]
            if WC3Poc_CrewAlive(u, p) then
                set WC3PocCompanyMenuOffer[i * 24 + n] = u
                call WC3Poc_CompanyMenuAdd(i, n, GetUnitName(u))
            endif
            set n = n + 1
        endloop
        if not WC3PocWorldLive or WC3Poc_CrewRecruitVisitor(p, i, port) != null then
            call WC3Poc_CompanyMenuAdd(i, 5, "Recruit at a muster harbor")
        endif
        set n = WC3PocAllegiance[i]
        set WC3PocCompanyMenuSupplySite[i] = WC3PocWorldBoundSite[i]
        set WC3PocCompanyMenuSupplyVisitor[i] = WC3PocWorldBoundActor[i]
        set WC3PocCompanyMenuSupplyFaction[i] = n
        set WC3PocCompanyMenuSupplyEpoch[i] = WC3PocWarEpisode[n]
        set WC3PocCompanyMenuSupplyGoal[i] = WC3PocFactionCampaignGoal[n]
        set WC3PocCompanyMenuSupplyCarrier[i] = WC3PocCarrier[i]
        if not WC3PocWorldLive or (WC3Poc_CompanySupplySeat(n, port) and WC3PocFactionSeat[n] == port and WC3Poc_CompanySupplyLocal(p, i, port)) then
            call WC3Poc_CompanyMenuAdd(i, 6, "Donate carried rice to the campaign")
            call WC3Poc_CompanyMenuAdd(i, 7, "Supply the campaign from your warehouse")
        endif
        if WC3PocFieldSupplyTarget[i] > 0 then
            call WC3Poc_CompanyMenuAdd(i, 19, "Discard the sealed rice shipment (no refund)")
        endif
        if WC3PocWatchPort[i] > 0 then
            call WC3Poc_CompanyMenuAdd(i, 8, "Active land encounter")
        endif
        if WC3PocHarborWatchPort[i] > 0 then
            call WC3Poc_CompanyMenuAdd(i, 9, "Mark the assigned harbor watch")
        endif
    endif
    if slot > 0 or view > 0 then
        if WC3PocWorldBoundCompany[i] == null then
            call WC3Poc_CompanyMenuAdd(i, 21, "Back to land companies")
        elseif view > 0 then
            call WC3Poc_CompanyMenuAdd(i, 21, "Back to this company")
        endif
    endif
    call WC3Poc_CompanyMenuAdd(i, 22, "Back to the map")
    call DialogDisplay(p, WC3PocCompanyMenu[i], true)
    set u = null
endfunction

function WC3Poc_CompanyMenuAction takes player p, integer i, integer action returns nothing
    local integer slot = WC3PocCompanyMenuSlot[i]
    local integer view = WC3PocCompanyMenuView[i]
    local integer key = i * 8 + slot
    local integer port = WC3PocCompanyMenuPort[i]
    local boolean samePlace = WC3Poc_LocalPort(p) == port
    local unit exact = WC3PocCompanyMenuUnit[i]
    local unit offered = WC3PocCompanyMenuOffer[i * 24 + action]
    local integer unitPort = WC3PocCompanyMenuUnitPort[i]
    local integer faction = WC3PocAllegiance[i]
    local boolean sameUnitPort = exact != null and unitPort > 0 and WC3Poc_FindPort(p, exact) == unitPort
    local boolean sameWar = faction == WC3PocCompanyMenuFrontFaction[i] and WC3PocWarEpisode[faction] == WC3PocCompanyMenuFrontEpoch[i]
    local integer bound = 0
    if action != 22 and WC3PocWorldBoundCompany[i] != null then
        set bound = WC3Poc_CompanyBoundSlot(p, i)
        if bound == 0 or (slot != bound and not (slot == 0 and (view == 3 or view == 4) and WC3PocWatchCaptain[i] == WC3PocWorldBoundCompany[i])) then
            set exact = null
            set offered = null
            return
        endif
    endif
    if action == 22 then
        set WC3PocCompanyMenuFrontUnit[i] = null
        set exact = null
        set offered = null
        return
    elseif action == 21 then
        set slot = bound
        set view = 0
    elseif view == 3 or view == 4 then
        if action == 13 and WC3PocWatchPort[i] > 0 and offered != null and offered == WC3PocWatchThreat[i] then
            if view == 3 then
                set view = 4
            else
                call WC3Poc_WatchAbandon(p, i)
                set slot = bound
                set view = 0
            endif
        else
            set view = 3
        endif
    elseif view == 1 then
        if samePlace and port > 0 and action > 0 and action <= WC3PocCompanyOfferLast and action <= 14 and (not WC3PocWorldLive or (WC3PocCompanyMenuHireSite[i] == WC3PocWorldBoundSite[i] and WC3PocCompanyMenuHireVisitor[i] != null and WC3PocCompanyMenuHireVisitor[i] == WC3Poc_CrewRecruitVisitor(p, i, port))) then
            call WC3Poc_CompanyHire(p, action)
        endif
    elseif slot == 0 and view == 0 then
        if action > 0 and action <= 4 and offered == WC3PocCompanyUnit[i * 8 + action] and WC3Poc_CrewAlive(offered, p) then
            set slot = action
        elseif action == 5 and (not WC3PocWorldLive or (samePlace and WC3Poc_CrewRecruitVisitor(p, i, port) != null)) then
            set view = 1
        elseif (action == 6 or action == 7) and samePlace and port > 0 then
            if not WC3PocWorldLive or (faction == WC3PocCompanyMenuSupplyFaction[i] and WC3PocFactionSeat[faction] == port and WC3PocWarEpisode[faction] == WC3PocCompanyMenuSupplyEpoch[i] and WC3PocFactionCampaignGoal[faction] == WC3PocCompanyMenuSupplyGoal[i] and WC3PocCompanyMenuSupplySite[i] == WC3PocWorldBoundSite[i] and WC3PocCompanyMenuSupplyVisitor[i] == WC3PocWorldBoundActor[i] and WC3Poc_CompanySupplyLocal(p, i, port)) then
                if action == 6 and (not WC3PocWorldLive or WC3PocCompanyMenuSupplyCarrier[i] == WC3PocCarrier[i]) then
                    call WC3Poc_CompanyConvoy(p, i)
                elseif action == 7 then
                    call WC3Poc_CompanyConvoyStore(p, i)
                endif
            endif
        elseif action == 8 then
            set view = 3
        elseif action == 9 then
            call WC3Poc_RouteHarborWatch(p, i)
        elseif action == 19 and WC3PocFieldSupplyTarget[i] > 0 then
            call WC3Poc_FieldSupplyClear(i)
            call WC3Poc_Say(p, "Sealed rice discarded. No warehouse refund.")
        endif
    elseif slot > 0 and slot <= 4 and exact == WC3PocCompanyUnit[key] and WC3Poc_CrewAlive(exact, p) then
        if view == 6 then
            if action == 14 and faction == WC3PocCompanyMenuFrontFaction[i] and WC3PocWarEpisode[faction] == WC3PocCompanyMenuFrontEpoch[i] and WC3PocCompanyMenuFrontUnit[i] != null and WC3PocCompanyMenuFrontUnit[i] == WC3PocFrontAssault[faction] then
                call WC3Poc_FrontRationIssue(p, i, key, WC3PocCompanyMenuAttack[i])
            endif
            set WC3PocCompanyMenuFrontUnit[i] = null
            set view = 0
        elseif view == 5 then
            if action == 13 and sameUnitPort then
                call WC3Poc_WatchStart(p, i, slot)
                if WC3PocWatchPort[i] > 0 and WC3PocWatchCaptain[i] == exact then
                    set slot = 0
                    set view = 3
                endif
            elseif action == 14 then
                call WC3Poc_WatchPreview(p, i, slot)
            endif
        elseif view == 2 then
            if action > 0 and action <= 4 and action != slot and offered == WC3PocCompanyUnit[i * 8 + action] and WC3Poc_CrewAlive(offered, p) then
                call WC3Poc_CompanyShare(p, slot, action)
            endif
            set view = 0
        elseif action == 1 and sameUnitPort and WC3Poc_BuyPrice(i, unitPort, unitPort * 16 + 1) <= WC3PocCompanyMenuRice[i] then
            call WC3Poc_CompanySupply(p, key)
        elseif action == 2 and sameUnitPort and WC3PocCompanyMenuRiceCarrier[i] != null and WC3PocCompanyMenuRiceCarrier[i] == WC3PocCarrier[i] then
            call WC3Poc_CompanyCargoSupply(p, i, key)
        elseif action == 3 and sameUnitPort then
            call WC3Poc_CompanyStoreSupply(p, key)
        elseif action == 4 then
            set view = 2
        elseif action == 5 and sameUnitPort and sameWar and WC3PocCompanyMenuAttack[i] == unitPort and WC3Poc_WarObjective(WC3PocAllegiance[i]) == unitPort then
            call WC3Poc_CompanyWarOrder(p, key, true)
        elseif action == 6 and sameUnitPort and sameWar and WC3PocCompanyMenuDefense[i] == unitPort and WC3Poc_DefensiveObjective(WC3PocAllegiance[i]) == unitPort then
            call WC3Poc_CompanyWarOrder(p, key, false)
        elseif action == 7 and sameWar and WC3PocCompanyMenuAttack[i] > 0 and WC3Poc_WarObjective(WC3PocAllegiance[i]) == WC3PocCompanyMenuAttack[i] then
            if WC3Poc_CompanyFrontSupport(p, key) then
                call WC3Poc_Say(p, "Reinforcements pledged. Keep that company at the contested inland post until the next council review.")
            else
                call WC3Poc_Say(p, "Reinforcements require an active offensive front, the exact company at the post and enough rations. Only one order per review.")
            endif
        elseif (action == 20 or action == 23) and sameWar then
            if (action == 20 and WC3PocCompanyMenuAttack[i] > 0 and WC3Poc_WarObjective(faction) == WC3PocCompanyMenuAttack[i]) or (action == 23 and WC3PocCompanyMenuDefense[i] > 0 and WC3Poc_DefensiveObjective(faction) == WC3PocCompanyMenuDefense[i]) then
                call WC3Poc_RouteInland(p, action == 23)
                // Return to the map so the selected company can be moved normally.
                set bound = 0
                loop
                    exitwhen bound >= 24
                    set WC3PocCompanyMenuButton[i * 24 + bound] = null
                    set bound = bound + 1
                endloop
                set exact = null
                set offered = null
                return
            endif
        elseif action == 16 and sameUnitPort and faction == WC3PocCompanyMenuFrontFaction[i] then
            if WC3Poc_FieldSupplyPickup(p, i, key, unitPort, WC3PocCompanyMenuAttack[i], WC3PocCompanyMenuFrontEpoch[i], WC3PocCompanyMenuFrontUnit[i]) then
                call WC3Poc_Say(p, "Rice sealed for this company. Mark the destination and move the company to its recorded inland post.")
            else
                call WC3Poc_Say(p, "Loading requires this supplied company, an active offensive front and 1 private rice lot at your open faction seat.")
            endif
        elseif action == 17 then
            if WC3Poc_FieldSupplyDeliver(p, i, key) then
                call WC3Poc_Say(p, "The company delivered 1 sealed rice lot to the campaign reserve. This counts as field service.")
            else
                call WC3Poc_Say(p, "Nothing unloaded. The reserve needs room and the original supplied company must reach the same active inland post.")
            endif
        elseif action == 18 and WC3PocFieldSupplyTarget[i] > 0 and WC3PocFieldSupplyCourier[i] == exact and WC3PocFieldSupplyKey[i] == key then
            call PingMinimapForPlayer(p, WC3PocFrontPostX[WC3PocFieldSupplyTarget[i]], WC3PocFrontPostY[WC3PocFieldSupplyTarget[i]], 5.0)
        elseif action == 8 and sameUnitPort then
            call WC3Poc_HarborWatchOrder(p, i, key)
        elseif action == 12 then
            call WC3Poc_RouteCompany(p, i, slot)
        elseif action == 13 then
            set view = 5
        elseif action == 14 then
            set view = 6
        elseif action == 11 then
            if WC3PocCompanyVariant[key] == 7 then
                call WC3Poc_CompanySpecial(p, i, key, unitPort)
            elseif sameWar then
                call WC3Poc_CompanySpecial(p, i, key, WC3PocCompanyMenuAttack[i])
            endif
        elseif (action == 9 or action == 10) and sameUnitPort and WC3Poc_CompanyOutfitPrice(p, WC3PocCompanyRole[key]) <= WC3PocCompanyMenuQuote[i] then
            call WC3Poc_CompanyFit(p, key, action - 8)
        endif
    else
        set slot = bound
        set view = 0
    endif
    call WC3Poc_CompanyMenuShow(p, i, slot, view)
    set exact = null
    set offered = null
endfunction

function WC3Poc_CompanyMenuClick takes player p, integer i, button clicked returns nothing
    local integer n = 0
    if clicked != null then
        loop
            exitwhen n >= 24
            if clicked == WC3PocCompanyMenuButton[i * 24 + n] then
                set WC3PocCompanyMenuButton[i * 24 + n] = null
                call DialogDisplay(p, WC3PocCompanyMenu[i], false)
                call WC3Poc_CompanyMenuAction(p, i, n)
                return
            endif
            set n = n + 1
        endloop
    endif
endfunction

function WC3Poc_ResearchMenuAdd takes integer i, integer action, string label returns nothing
    set WC3PocResearchMenuButton[i * 24 + action] = DialogAddButton(WC3PocResearchMenu[i], label, 0)
endfunction

function WC3Poc_FaithMenuShow takes player p, integer i, integer selection, integer port returns nothing
    local integer current = WC3PocFaith[i]
    local integer host = WC3PocFaithHost[port]
    local integer f = WC3PocAllegiance[i]
    set WC3PocFaithMenuAffiliation[i] = current
    set WC3PocFaithMenuHost[i] = host
    set WC3PocFaithMenuTier[i] = WC3PocFaithSupport[i]
    set WC3PocFaithMenuFaction[i] = f
    if selection == -12 then
        call DialogSetMessage(WC3PocResearchMenu[i], "Fund one local tuition scholarship for 9 public gold?")
        call WC3Poc_Say(p, "Any affiliation may use it here for 12 rounds. Only the best discount applies.")
        call WC3Poc_ResearchMenuAdd(i, 13, "Confirm the school scholarship")
        call WC3Poc_ResearchMenuAdd(i, 15, "Cancel scholarship funding")
    elseif selection == -11 then
        call DialogSetMessage(WC3PocResearchMenu[i], "Leave your current affiliation?")
        call WC3Poc_Say(p, "Previous support is not refunded or transferred.")
        call WC3Poc_ResearchMenuAdd(i, 3, "Confirm leaving your affiliation")
        call WC3Poc_ResearchMenuAdd(i, 15, "Keep your current affiliation")
    else
        call DialogSetMessage(WC3PocResearchMenu[i], "Voluntary affiliations and civic grants")
        if host > 0 then
            if current == 0 then
                call WC3Poc_ResearchMenuAdd(i, 1, "Join for 10 gold: " + WC3PocFaithName[host])
            elseif current != host then
                call WC3Poc_ResearchMenuAdd(i, 2, "Switch for 10 gold and 1 trust: " + WC3PocFaithName[host])
            elseif WC3PocFaithSupport[i] < 2 then
                call WC3Poc_ResearchMenuAdd(i, 4, "Support your network (gold): " + I2S(5 + 5 * WC3PocFaithSupport[i]))
            endif
        endif
        if current != 0 then
            call WC3Poc_ResearchMenuAdd(i, 3, "Leave your current affiliation")
        endif
        if f > 0 and port == WC3PocFactionSeat[f] then
            if WC3PocFaithPatron[f * 4 + 1] then
                call WC3Poc_ResearchMenuAdd(i, 7, "Withdraw the schools grant")
            else
                call WC3Poc_ResearchMenuAdd(i, 5, "Sponsor schools (45 gold)")
            endif
            if WC3PocFaithPatron[f * 4 + 2] then
                call WC3Poc_ResearchMenuAdd(i, 8, "Withdraw the shrines grant")
            else
                call WC3Poc_ResearchMenuAdd(i, 6, "Sponsor shrines (45 gold)")
            endif
        endif
        if port > 0 and port == WC3PocFreePort[i] and WC3Poc_CommonwealthGoverns(i, port) then
            if WC3PocFaithCivicGrant[i] then
                call WC3Poc_ResearchMenuAdd(i, 10, "End the commonwealth faith grant")
            else
                call WC3Poc_ResearchMenuAdd(i, 9, "Fund both networks (9 public gold)")
            endif
        endif
        if WC3Poc_SchoolFundOffer(i, port) then
            call WC3Poc_ResearchMenuAdd(i, 13, "Preview Open School Fund")
        endif
        call WC3Poc_ResearchMenuAdd(i, 11, "View affiliation history")
        call WC3Poc_ResearchMenuAdd(i, 12, "Read local communities and influence")
        if not WC3PocWorldLive or WC3PocWorldRole[WC3PocWorldBoundSite[i]] != WC3PocWorldCouncil then
            call WC3Poc_ResearchMenuAdd(i, 21, "Back to research")
        endif
    endif
endfunction

function WC3Poc_FaithMenuAction takes player p, integer i, integer selection, integer port, integer action returns integer
    if action == 21 then
        return 0
    elseif port != WC3PocResearchMenuPort[i] or WC3PocFaith[i] != WC3PocFaithMenuAffiliation[i] or WC3PocFaithHost[port] != WC3PocFaithMenuHost[i] or WC3PocAllegiance[i] != WC3PocFaithMenuFaction[i] then
        return -10
    elseif selection == -12 then
        if action == 13 and WC3PocFaithMenuSchoolOffice[i] == WC3PocOfficeTurnover[port] then
            call WC3Poc_SchoolFundOpen(p, i, port)
        endif
    elseif action == 13 and WC3Poc_SchoolFundOffer(i, port) then
        set WC3PocFaithMenuSchoolOffice[i] = WC3PocOfficeTurnover[port]
        return -12
    elseif selection == -11 then
        if action == 3 then
            call WC3Poc_FaithPersonal(p, i, port, 3)
        endif
    elseif action == 3 then
        return -11
    elseif action == 1 or action == 2 or (action == 4 and WC3PocFaithSupport[i] == WC3PocFaithMenuTier[i]) then
        call WC3Poc_FaithPersonal(p, i, port, action)
    elseif action >= 5 and action <= 8 then
        call WC3Poc_FaithGrant(p, i, port, 1 + ModuloInteger(action - 5, 2), action <= 6)
    elseif action == 9 or action == 10 then
        call WC3Poc_FaithCivic(p, i, port, action == 9)
    elseif action == 11 then
        call WC3Poc_FaithHistoryRead(p, i)
    elseif action == 12 then
        call WC3Poc_FaithBoard(p, i, port)
    endif
    return -10
endfunction

function WC3Poc_ResearchMenuShow takes player p, integer i, integer selection returns nothing
    local integer n = 0
    local integer port = WC3Poc_LocalPort(p)
    local integer tier = WC3PocCivicSchool[port]
    local integer studyPort = 0
    local integer year = udg_Date[0]
    call DialogClear(WC3PocResearchMenu[i])
    loop
        exitwhen n >= 24
        set WC3PocResearchMenuButton[i * 24 + n] = null
        set n = n + 1
    endloop
    set WC3PocResearchMenuSelected[i] = selection
    set WC3PocResearchMenuPort[i] = port
    set WC3PocResearchMenuGold[i] = 0
    set WC3PocResearchMenuLumber[i] = 0
    if selection <= -10 then
        call WC3Poc_FaithMenuShow(p, i, selection, port)
    elseif selection == -1 and tier > 0 then
        call DialogSetMessage(WC3PocResearchMenu[i], WC3PocTechTitle[tier] + " | " + WC3PocPortName[port])
        if WC3Poc_SchoolFundCredit(p, port) > 0 then
            call WC3Poc_Say(p, "A local school scholarship is available. It does not stack with another tuition discount.")
        endif
        call WC3Poc_CivicStudyNotice(p, tier)
        if WC3PocResearchStage[i] < tier and WC3Poc_SchoolVisitReady(p, i, port) then
            set WC3PocResearchMenuSelected[i] = -tier - 1
            set WC3PocResearchMenuGold[i] = WC3Poc_CivicStudyLocalPrice(p, tier, port)
            set WC3PocResearchMenuLumber[i] = WC3PocTechLumber[tier]
            call WC3Poc_ResearchMenuAdd(i, 20, "Fund civic study (gold / lumber): " + I2S(WC3PocResearchMenuGold[i]) + "/" + I2S(WC3PocResearchMenuLumber[i]))
        endif
        call WC3Poc_ResearchMenuAdd(i, 21, "Back to research")
    elseif selection > 0 and selection <= WC3PocBranchStudyCount then
        set studyPort = WC3PocBranchStudyPort[selection]
        set WC3PocResearchMenuGold[i] = WC3Poc_BranchStudyLocalPrice(p, selection, year)
        set WC3PocResearchMenuLumber[i] = WC3PocBranchStudyLumber[selection]
        call DialogSetMessage(WC3PocResearchMenu[i], WC3PocBranchStudyName[selection] + " | " + WC3PocPortName[studyPort])
        call WC3Poc_BranchStudyInspect(p, selection)
        call WC3Poc_Say(p, "Current gold / lumber tuition: " + I2S(WC3PocResearchMenuGold[i]) + "/" + I2S(WC3PocResearchMenuLumber[i]))
        if port == studyPort and WC3Poc_SchoolVisitReady(p, i, port) and WC3Poc_BranchStudyBlock(p, i, selection, year) == 0 then
            call WC3Poc_ResearchMenuAdd(i, 20, "Fund institution (gold / lumber): " + I2S(WC3PocResearchMenuGold[i]) + "/" + I2S(WC3PocResearchMenuLumber[i]))
        endif
        if WC3Poc_StudyDestination(i, selection) > 0 then
            call WC3Poc_ResearchMenuAdd(i, 17, "Mark the newly unlocked service")
        endif
        if WC3Poc_SchoolLocation(studyPort) > 0 then
            call WC3Poc_ResearchMenuAdd(i, 23, "Mark this institution's school")
        endif
        call WC3Poc_ResearchMenuAdd(i, 21, "Back to research")
    else
        call DialogSetMessage(WC3PocResearchMenu[i], "Civic studies and specialist institutions")
        if tier > 0 then
            call WC3Poc_ResearchMenuAdd(i, 19, "Local civic school: " + WC3PocTechTitle[tier])
        endif
        call WC3Poc_ResearchMenuAdd(i, 18, "Faith networks and grants")
        set n = 1
        loop
            exitwhen n > WC3PocBranchStudyCount or n >= 18
            call WC3Poc_ResearchMenuAdd(i, n, WC3PocBranchStudyName[n] + WC3Poc_BranchStudyStatus(p, i, n, year))
            set n = n + 1
        endloop
    endif
    call WC3Poc_ResearchMenuAdd(i, 22, "Back to the map")
    call DialogDisplay(p, WC3PocResearchMenu[i], true)
endfunction

function WC3Poc_ResearchMenuAction takes player p, integer i, integer action returns nothing
    local integer selection = WC3PocResearchMenuSelected[i]
    local integer port = WC3Poc_LocalPort(p)
    local integer year = udg_Date[0]
    local integer tier = WC3PocCivicSchool[port]
    local boolean councilOrigin = WC3PocWorldLive and WC3PocWorldRole[WC3PocWorldBoundSite[i]] == WC3PocWorldCouncil
    if action == 22 or (councilOrigin and (selection > -10 or action == 21)) then
        return
    elseif selection <= -10 then
        set selection = WC3Poc_FaithMenuAction(p, i, selection, port, action)
    elseif action == 18 and selection == 0 then
        set selection = -10
    elseif action == 19 and selection == 0 and port == WC3PocResearchMenuPort[i] then
        set selection = -1
    elseif action > 0 and action < 19 and action <= WC3PocBranchStudyCount and selection == 0 then
        set selection = action
    elseif action == 17 and selection > 0 and selection <= WC3PocBranchStudyCount then
        call WC3Poc_StudyMarkDestination(p, i, selection)
    elseif action == 23 and selection > 0 and selection <= WC3PocBranchStudyCount then
        call WC3Poc_SchoolMark(p, WC3PocBranchStudyPort[selection])
    elseif action == 20 and port > 0 and port == WC3PocResearchMenuPort[i] and WC3Poc_SchoolVisitReady(p, i, port) then
        if selection > 0 and selection <= WC3PocBranchStudyCount and port == WC3PocBranchStudyPort[selection] and WC3Poc_BranchStudyBlock(p, i, selection, year) == 0 and WC3Poc_BranchStudyLocalPrice(p, selection, year) <= WC3PocResearchMenuGold[i] and WC3PocBranchStudyLumber[selection] <= WC3PocResearchMenuLumber[i] then
            call WC3Poc_StudyBranch(p, port, selection)
            if WC3PocBranchStudyDone[i * 32 + selection] then
                call WC3Poc_ResearchMenuShow(p, i, selection)
                return
            endif
        elseif tier > 0 and selection == -tier - 1 and WC3Poc_PoliticalTradeOpen(p, port) and WC3Poc_CivicStudyLocalPrice(p, tier, port) <= WC3PocResearchMenuGold[i] and WC3PocTechLumber[tier] <= WC3PocResearchMenuLumber[i] then
            call WC3Poc_CivicStudy(p, port)
        endif
        set selection = 0
    else
        set selection = 0
    endif
    call WC3Poc_ResearchMenuShow(p, i, selection)
endfunction

function WC3Poc_ResearchMenuClick takes player p, integer i, button clicked returns nothing
    local integer n = 0
    if clicked != null then
        loop
            exitwhen n >= 24
            if clicked == WC3PocResearchMenuButton[i * 24 + n] then
                set WC3PocResearchMenuButton[i * 24 + n] = null
                call DialogDisplay(p, WC3PocResearchMenu[i], false)
                call WC3Poc_ResearchMenuAction(p, i, n)
                return
            endif
            set n = n + 1
        endloop
    endif
endfunction

function WC3Poc_CouncilMenuAdd takes integer i, integer action, string label returns nothing
    set WC3PocCouncilMenuButton[i * 24 + action] = DialogAddButton(WC3PocCouncilMenu[i], label, 0)
endfunction

function WC3Poc_CouncilMenuShow takes player p, integer i, integer view, integer amount returns nothing
    local integer n = 0
    local integer port = WC3Poc_LocalPort(p)
    local integer level = WC3PocCivicLevel[port]
    local integer limit = 0
    local integer key = 0
    local unit candidate = null
    call DialogClear(WC3PocCouncilMenu[i])
    loop
        exitwhen n >= 24
        set WC3PocCouncilMenuButton[i * 24 + n] = null
        set WC3PocCouncilMenuCandidate[i * 24 + n] = null
        set n = n + 1
    endloop
    set WC3PocCouncilMenuPort[i] = port
    set WC3PocCouncilMenuView[i] = view
    set WC3PocCouncilMenuAmount[i] = amount
    set WC3PocCouncilMenuLevel[i] = level
    set WC3PocCouncilMenuGold[i] = 0
    set WC3PocCouncilMenuPublicGold[i] = 0
    set WC3PocCouncilMenuOfficeCrew[i] = WC3PocOfficeCompanion[port]
    set WC3PocCouncilMenuTurnover[i] = WC3PocOfficeTurnover[port]
    if view != 6 then
        set WC3PocCouncilGranaryPort[i] = 0
    endif
    if port > 0 then
        if view == 4 then
            call DialogSetMessage(WC3PocCouncilMenu[i], WC3PocPortName[port] + " | Port office")
            call WC3Poc_OfficeBoard(p, port)
            if WC3PocSteward[port] == i + 1 then
                set n = 1
                loop
                    exitwhen n > WC3PocCrewCount or n > 8
                    set key = i * 8 + n
                    set candidate = WC3PocCrewUnit[key]
                    if WC3PocOfficeAtPort[key] == 0 and WC3PocGovernance[n] >= 2 and WC3PocCrewTrust[key] >= 3 and WC3Poc_CrewAlive(candidate, p) and WC3Poc_FindPortMatching(p, candidate, port) == port and WC3Poc_PoliticalTradeOpen(p, port) then
                        set WC3PocCouncilMenuCandidate[i * 24 + n] = candidate
                        call WC3Poc_CouncilMenuAdd(i, n, GetHeroProperName(candidate) + " | Appoint (20 gold)")
                    endif
                    set n = n + 1
                endloop
                if WC3PocOfficeCaptain[port] == i + 1 and WC3PocCouncilMenuOfficeCrew[i] > 0 then
                    call WC3Poc_CouncilMenuAdd(i, 9, "Return the office to the resident")
                endif
            endif
            call WC3Poc_CouncilMenuAdd(i, 21, "Back to the harbor council")
        elseif view == 5 then
            call DialogSetMessage(WC3PocCouncilMenu[i], "Spend the selected original timber item?")
            call WC3Poc_Say(p, "This removes the exact original timber from the selected bag and spends 35 gold and 6 lumber. Do not spend timber reserved for a quest.")
            call WC3Poc_CouncilMenuAdd(i, 1, "Confirm original timber reconstruction")
            call WC3Poc_CouncilMenuAdd(i, 2, "Keep the original timber")
        elseif view == 6 then
            call DialogSetMessage(WC3PocCouncilMenu[i], "Build a granary for 50 gold and 2 stored lawful hardwood lots?")
            call WC3Poc_Say(p, "Construction takes 2 council rounds and adds rice storage space, not free rice.")
            call WC3Poc_CouncilMenuAdd(i, 1, "Confirm granary construction")
            call WC3Poc_CouncilMenuAdd(i, 2, "Keep your gold and timber")
        elseif view == 1 or view == 2 then
            if view == 1 then
                set limit = IMinBJ(10000 - WC3PocCivicSavings[i * 32 + port], GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD))
                call DialogSetMessage(WC3PocCouncilMenu[i], "Deposit gold: " + I2S(amount))
            else
                set limit = WC3PocCivicSavings[i * 32 + port]
                call DialogSetMessage(WC3PocCouncilMenu[i], "Withdraw gold: " + I2S(amount))
            endif
            call WC3Poc_Say(p, "Maximum available here: " + I2S(limit))
            call WC3Poc_CouncilMenuAdd(i, 1, "+1")
            call WC3Poc_CouncilMenuAdd(i, 2, "+10")
            call WC3Poc_CouncilMenuAdd(i, 3, "+100")
            call WC3Poc_CouncilMenuAdd(i, 4, "+1000")
            call WC3Poc_CouncilMenuAdd(i, 5, "Set amount to maximum")
            call WC3Poc_CouncilMenuAdd(i, 6, "Reset amount")
            if amount > 0 and amount <= limit then
                if view == 1 then
                    call WC3Poc_CouncilMenuAdd(i, 7, "Confirm deposit")
                else
                    call WC3Poc_CouncilMenuAdd(i, 7, "Confirm withdrawal")
                endif
            endif
            call WC3Poc_CouncilMenuAdd(i, 21, "Back to the harbor council")
        elseif view == 3 then
            call DialogSetMessage(WC3PocCouncilMenu[i], WC3PocPortName[port] + " | Local works")
            if WC3PocSteward[port] == i + 1 and WC3Poc_PoliticalTradeOpen(p, port) then
                if level < 3 then
                    set WC3PocCouncilMenuGold[i] = WC3Poc_SponsorWorksPrice(p, WC3PocCivicGood[port], 60 + 35 * level)
                    call WC3Poc_CouncilMenuAdd(i, 1, "Improve works (gold / lumber): " + I2S(WC3PocCouncilMenuGold[i]) + "/" + I2S(15 + 8 * level))
                endif
                if WC3Poc_CivicCanRebuild(p, port) then
                    call WC3Poc_CouncilMenuAdd(i, 2, "Reconstruct (35 gold / 8 lumber)")
                    call WC3Poc_CouncilMenuAdd(i, 3, "Reconstruct with 1 stored hardwood (35 gold / 6 lumber)")
                    if WC3Poc_CivicSelectedTimber(p, i, port) != null then
                        call WC3Poc_CouncilMenuAdd(i, 11, "Reconstruct with 1 timber item carried by the visitor")
                    endif
                    if WC3Poc_CommonwealthGoverns(i, port) then
                        set WC3PocCouncilMenuPublicGold[i] = WC3PocPolityFormRepairGold[WC3PocCommonwealthForm[i]]
                        call WC3Poc_CouncilMenuAdd(i, 4, "Public reconstruction (treasury gold): " + I2S(WC3PocCouncilMenuPublicGold[i]))
                    endif
                    if WC3PocOccupationOwner[port] > 0 and WC3PocOccupationChoice[port] == 0 then
                        call WC3Poc_CouncilMenuAdd(i, 5, "Relief charter (24 gold and stored rice)")
                        call WC3Poc_CouncilMenuAdd(i, 6, "Reserve charter (18 gold and public rice)")
                    endif
                endif
                call WC3Poc_CouncilMenuAdd(i, 7, "Enable the public granary policy")
                call WC3Poc_CouncilMenuAdd(i, 8, "Disable the public granary policy")
                call WC3Poc_CouncilMenuAdd(i, 9, "Enable standing public reconstruction")
                if WC3PocCivicGood[port] == 1 and level >= 1 and WC3PocResearchStage[i] >= 1 and WC3PocGranaryReady[port] == 0 and WC3PocPoliticalPressure[port] < 5 and WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds then
                    call WC3Poc_CouncilMenuAdd(i, 12, "Preview granary construction")
                endif
            endif
            if WC3PocCommonwealthAutoRepair[i] then
                call WC3Poc_CouncilMenuAdd(i, 10, "Cancel standing public reconstruction")
            endif
            call WC3Poc_CouncilMenuAdd(i, 21, "Back to the harbor council")
        else
            call DialogSetMessage(WC3PocCouncilMenu[i], WC3PocPortName[port] + " | Harbor council")
            call WC3Poc_CouncilMenuAdd(i, 1, "Deposit into the local bank")
            call WC3Poc_CouncilMenuAdd(i, 2, "Withdraw from the local bank")
            if WC3Poc_PoliticalTradeOpen(p, port) then
                if WC3PocSteward[port] == 0 then
                    call WC3Poc_CouncilMenuAdd(i, 3, "Claim steward charter (70 gold / 15 lumber)")
                elseif WC3PocSteward[port] == i + 1 then
                    call WC3Poc_CouncilMenuAdd(i, 4, "Collect steward revenue")
                endif
            endif
            call WC3Poc_CouncilMenuAdd(i, 5, "Local works and recovery policy")
            call WC3Poc_CouncilMenuAdd(i, 6, "Read the local council report")
            call WC3Poc_CouncilMenuAdd(i, 7, "Read accounts and balances")
            call WC3Poc_CouncilMenuAdd(i, 8, "Port office and companions")
        endif
    else
        call DialogSetMessage(WC3PocCouncilMenu[i], "Approach a harbor to visit its council.")
        if WC3PocCommonwealthAutoRepair[i] then
            call WC3Poc_CouncilMenuAdd(i, 20, "Cancel standing public reconstruction")
        endif
    endif
    call WC3Poc_CouncilMenuAdd(i, 22, "Back to the map")
    call DialogDisplay(p, WC3PocCouncilMenu[i], true)
    set candidate = null
endfunction

function WC3Poc_CouncilMenuAction takes player p, integer i, integer action returns nothing
    local integer port = WC3Poc_LocalPort(p)
    local integer view = WC3PocCouncilMenuView[i]
    local integer amount = WC3PocCouncilMenuAmount[i]
    local integer level = WC3PocCouncilMenuLevel[i]
    local integer limit = 0
    local unit candidate = null
    if action == 22 then
        return
    elseif action == 20 and port == 0 and WC3PocCouncilMenuPort[i] == 0 then
        call WC3Poc_CivicPublicRepairOrder(p, i, port, false)
    elseif action == 21 or port <= 0 or port != WC3PocCouncilMenuPort[i] then
        set view = 0
        set amount = 0
    elseif view == 4 then
        if WC3PocOfficeTurnover[port] == WC3PocCouncilMenuTurnover[i] and WC3PocOfficeCompanion[port] == WC3PocCouncilMenuOfficeCrew[i] then
            if action >= 1 and action <= WC3PocCrewCount and action <= 8 then
                set candidate = WC3PocCouncilMenuCandidate[i * 24 + action]
                if candidate != null and candidate == WC3PocCrewUnit[i * 8 + action] then
                    if not WC3Poc_OfficeAppoint(p, port, action) then
                        call WC3Poc_Say(p, "Appointment needs your charter, open services, 20 gold and your unassigned local companion with 3 trust.")
                    endif
                endif
            elseif action == 9 then
                call WC3Poc_OfficeRelease(p, port)
            endif
        endif
    elseif view == 5 then
        if action == 1 then
            call WC3Poc_CivicRebuildWoodExact(p, port, WC3PocCouncilMenuWoodActor[i], WC3PocCouncilMenuWood[i])
        endif
        set view = 3
    elseif view == 6 then
        if action == 1 and WC3PocCouncilGranaryPort[i] == port then
            if WC3PocCouncilGranaryOwner[i] == WC3PocPoliticalOwner[port] and WC3PocCouncilGranaryRepair[i] == WC3PocPortRepairUntil[port] then
                call WC3Poc_CivicGranary(p, i, port)
            else
                call WC3Poc_Say(p, "The granary site changed. Review the construction terms again.")
            endif
        endif
        set WC3PocCouncilGranaryPort[i] = 0
        set view = 3
    elseif view == 1 or view == 2 then
        if view == 1 then
            set limit = IMinBJ(10000 - WC3PocCivicSavings[i * 32 + port], GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD))
        else
            set limit = WC3PocCivicSavings[i * 32 + port]
        endif
        if action == 1 then
            set amount = IMinBJ(limit, amount + 1)
        elseif action == 2 then
            set amount = IMinBJ(limit, amount + 10)
        elseif action == 3 then
            set amount = IMinBJ(limit, amount + 100)
        elseif action == 4 then
            set amount = IMinBJ(limit, amount + 1000)
        elseif action == 5 then
            set amount = limit
        elseif action == 6 then
            set amount = 0
        elseif action == 7 and amount > 0 and amount <= limit then
            call WC3Poc_CivicBank(p, port, amount, view == 1)
            set amount = 0
        endif
    elseif view == 3 then
        if action == 12 then
            set WC3PocCouncilGranaryPort[i] = port
            set WC3PocCouncilGranaryOwner[i] = WC3PocPoliticalOwner[port]
            set WC3PocCouncilGranaryRepair[i] = WC3PocPortRepairUntil[port]
            set view = 6
        elseif action == 1 and level == WC3PocCivicLevel[port] and WC3Poc_PoliticalTradeOpen(p, port) and WC3Poc_SponsorWorksPrice(p, WC3PocCivicGood[port], 60 + 35 * level) <= WC3PocCouncilMenuGold[i] then
            call WC3Poc_CivicImprove(p, port)
        elseif action == 2 then
            call WC3Poc_CivicRebuild(p, port)
        elseif action == 3 then
            call WC3Poc_CivicRebuildStore(p, port)
        elseif action == 4 and WC3PocCouncilMenuPublicGold[i] > 0 and WC3PocPolityFormRepairGold[WC3PocCommonwealthForm[i]] <= WC3PocCouncilMenuPublicGold[i] then
            call WC3Poc_CivicRebuildPublic(p, port)
        elseif action == 5 or action == 6 then
            call WC3Poc_OccupationPolicy(p, port, action - 4)
        elseif action == 7 or action == 8 then
            call WC3Poc_GrainPolicy(p, i, port, action == 7)
        elseif action == 9 or action == 10 then
            call WC3Poc_CivicPublicRepairOrder(p, i, port, action == 9)
        elseif action == 11 and WC3Poc_CivicCanRebuild(p, port) then
            set WC3PocCouncilMenuWood[i] = WC3Poc_CivicSelectedTimber(p, i, port)
            if WC3PocCouncilMenuWood[i] != null then
                set WC3PocCouncilMenuWoodActor[i] = WC3Poc_CivicTimberActor(p, i, port)
                set view = 5
            endif
        endif
    elseif action == 1 or action == 2 then
        set view = action
        set amount = 0
    elseif action == 3 and WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_CivicClaim(p, port)
    elseif action == 4 then
        call WC3Poc_CivicCollect(p, port)
    elseif action == 5 then
        set view = 3
    elseif action == 6 then
        call WC3Poc_CivicBoard(p, port)
    elseif action == 7 then
        call WC3Poc_FinanceStatement(p)
    elseif action == 8 then
        set view = 4
    endif
    if view != 5 then
        set WC3PocCouncilMenuWoodActor[i] = null
        set WC3PocCouncilMenuWood[i] = null
    endif
    call WC3Poc_CouncilMenuShow(p, i, view, amount)
    set candidate = null
endfunction

function WC3Poc_CouncilMenuClick takes player p, integer i, button clicked returns nothing
    local integer n = 0
    if clicked != null then
        loop
            exitwhen n >= 24
            if clicked == WC3PocCouncilMenuButton[i * 24 + n] then
                set WC3PocCouncilMenuButton[i * 24 + n] = null
                call DialogDisplay(p, WC3PocCouncilMenu[i], false)
                call WC3Poc_CouncilMenuAction(p, i, n)
                return
            endif
            set n = n + 1
        endloop
    endif
endfunction

function WC3Poc_DiplomacyAdd takes integer i, integer action, string label returns nothing
    set WC3PocDiplomacyLabel[i * 16 + action] = label
    set WC3PocDiplomacyButton[i * 16 + action] = DialogAddButton(WC3PocDiplomacyMenu[i], label, 0)
endfunction

function WC3Poc_PolityMenuShow takes player p, integer i, integer view, integer port returns nothing
    local integer n = 1
    local integer form = WC3PocCommonwealthForm[i]
    local integer capital = WC3PocFreePort[i]
    local integer member = WC3PocCommonwealthMember[i]
    local integer owner = WC3PocPoliticalOwner[port]
    set WC3PocDiplomacyCapital[i] = capital
    set WC3PocDiplomacyMember[i] = member
    set WC3PocDiplomacyForm[i] = form
    set WC3PocDiplomacyTreasury[i] = WC3PocCommonwealthTreasury[i]
    if view == 10 then
        return
    elseif view == 5 or view == 6 or view == 7 then
        if view == 5 then
            call DialogSetMessage(WC3PocDiplomacyMenu[i], "Found government (185 gold / 40 lumber)")
        elseif view == 6 then
            call DialogSetMessage(WC3PocDiplomacyMenu[i], "Found pirate government (185 gold / 40 lumber)")
        else
            call DialogSetMessage(WC3PocDiplomacyMenu[i], "Amend government (70 gold / 12 lumber)")
        endif
        loop
            exitwhen n > WC3PocPolityFormCount or n >= 12
            if n != form then
                call WC3Poc_DiplomacyAdd(i, n, WC3PocPolityFormName[n])
                call WC3Poc_Say(p, WC3PocPolityFormName[n] + " | Levy / treasury cap / relief lots / recognition rounds: " + I2S(WC3PocPolityFormLevy[n]) + "/" + I2S(WC3PocPolityFormCap[n]) + "/" + I2S(WC3PocPolityFormRice[n]) + "/" + I2S(WC3PocPolityFormRecognitionRounds[n]))
            endif
            set n = n + 1
        endloop
        call WC3Poc_DiplomacyAdd(i, 12, "Back to government")
    elseif view == 8 or view == 9 then
        if view == 8 then
            call DialogSetMessage(WC3PocDiplomacyMenu[i], "Return the capital and close the government?")
            call WC3Poc_Say(p, "The capital returns to its former controller. Public treasury and recognition will be cleared; the compact fee is not refunded.")
        else
            call DialogSetMessage(WC3PocDiplomacyMenu[i], "Release the current member harbor?")
            call WC3Poc_Say(p, "The member returns to its former authority. Standing orders end; the capital and public treasury remain.")
        endif
        call WC3Poc_DiplomacyAdd(i, 1, "Confirm port return")
        call WC3Poc_DiplomacyAdd(i, 12, "Back to government")
    else
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "Free ports and commonwealth government")
        if port > 0 and WC3PocSteward[port] == i + 1 then
            if capital == 0 then
                call WC3Poc_DiplomacyAdd(i, 1, "Sign a free-port compact (160 gold / 30 lumber)")
            elseif port == capital then
                call WC3Poc_DiplomacyAdd(i, 2, "Return the capital to its former controller")
                if form == 0 then
                    call WC3Poc_DiplomacyAdd(i, 5, "Choose a commonwealth charter")
                    if WC3PocHavenPort[i] > 0 then
                        call WC3Poc_DiplomacyAdd(i, 6, "Choose an outlaw charter")
                    endif
                else
                    call WC3Poc_DiplomacyAdd(i, 7, "Amend the commonwealth charter")
                endif
            elseif port == member then
                call WC3Poc_DiplomacyAdd(i, 9, "Release the member harbor")
            elseif form > 0 and member == 0 then
                call WC3Poc_DiplomacyAdd(i, 8, "Federate this harbor (140 gold / 24 lumber)")
            endif
        endif
        if port > 0 and (port == capital or port == member) then
            call WC3Poc_DiplomacyAdd(i, 3, "Enable the market reserve policy")
            call WC3Poc_DiplomacyAdd(i, 4, "Restore ordinary market production")
        endif
        if form > 0 then
            if owner > 0 and port == WC3PocFactionSeat[owner] then
                call WC3Poc_DiplomacyAdd(i, 10, "Seek recognition (28 gold / 4 lumber)")
            endif
            call WC3Poc_DiplomacyAdd(i, 11, "Rice relief and standing orders")
        endif
        call WC3Poc_DiplomacyAdd(i, 12, "Read commonwealth status")
    endif
endfunction

function WC3Poc_PolityRiceShow takes player p, integer i, integer port returns nothing
    local integer form = WC3PocCommonwealthForm[i]
    call DialogSetMessage(WC3PocDiplomacyMenu[i], "Commonwealth rice relief")
    if WC3Poc_CommonwealthGoverns(i, port) then
        call WC3Poc_DiplomacyAdd(i, 1, "Release public rice (maximum treasury gold): " + I2S(WC3PocPolityFormRice[form] * WC3PocPolityFormRiceCost[form]))
        if WC3PocCommonwealthMember[i] > 0 then
            call WC3Poc_DiplomacyAdd(i, 2, "Transfer rice to this port (1 public gold per lot)")
            if port == WC3PocFreePort[i] then
                call WC3Poc_DiplomacyAdd(i, 3, "Enable standing capital-to-member rice deliveries")
            endif
        endif
    endif
    if WC3PocCommonwealthAutoRice[i] then
        call WC3Poc_DiplomacyAdd(i, 4, "Cancel standing rice deliveries")
    endif
    call WC3Poc_DiplomacyAdd(i, 12, "Back to government")
endfunction

function WC3Poc_PolityMenuAction takes player p, integer i, integer view, integer port, integer action returns integer
    if action == 12 and view != 4 then
        return 4
    elseif WC3PocFreePort[i] != WC3PocDiplomacyCapital[i] or WC3PocCommonwealthMember[i] != WC3PocDiplomacyMember[i] or WC3PocCommonwealthForm[i] != WC3PocDiplomacyForm[i] then
        call WC3Poc_Say(p, "The political situation changed. Review the current terms.")
        return 4
    elseif view == 4 then
        if action == 1 or action == 3 or action == 4 then
            call WC3Poc_FreePortAction(p, i, port, action)
        elseif action == 2 then
            return 8
        elseif action >= 5 and action <= 7 then
            return action
        elseif action == 8 then
            call WC3Poc_CommonwealthFederate(p, i, port)
        elseif action == 9 then
            return 9
        elseif action == 10 then
            call WC3Poc_RecognitionSign(p, i, port)
        elseif action == 11 then
            return 10
        elseif action == 12 then
            call WC3Poc_CommonwealthStatus(p, i, port)
        endif
        return 4
    elseif view == 5 or view == 6 then
        if action >= 1 and action <= WC3PocPolityFormCount then
            call WC3Poc_CommonwealthFound(p, i, port, action, view == 6)
        endif
        return 4
    elseif view == 7 then
        if action >= 1 and action <= WC3PocPolityFormCount then
            call WC3Poc_CommonwealthAmend(p, i, port, action)
        endif
        return 4
    elseif view == 8 then
        if action == 1 and WC3PocCommonwealthTreasury[i] <= WC3PocDiplomacyTreasury[i] then
            call WC3Poc_FreePortAction(p, i, port, 2)
        endif
        return 4
    elseif view == 9 then
        if action == 1 then
            call WC3Poc_CommonwealthSecede(p, i, port)
        endif
        return 4
    elseif view == 10 then
        if action == 1 then
            call WC3Poc_CommonwealthRelief(p, i, port)
        elseif action == 2 then
            call WC3Poc_CommonwealthRiceTransfer(p, i, port)
        elseif action == 3 or action == 4 then
            call WC3Poc_CommonwealthRiceOrders(p, i, port, action == 3)
        endif
        return 10
    endif
    return 4
endfunction

function WC3Poc_OriginalAccessionCandidate takes player p returns unit
    local group g = null
    local unit u = null
    local unit found = null
    local integer raw = 0
    if gg_trg_CHUANGUOYUXI2 == null or not IsTriggerEnabled(gg_trg_CHUANGUOYUXI2) then
        return null
    endif
    set g = CreateGroup()
    call GroupEnumUnitsOfPlayer(g, p, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        set raw = GetUnitTypeId(u)
        if (raw == 'H001' or raw == 'H00U') and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_DEAD) and GetItemOfTypeFromUnitBJ(u, 'I07E') != null then
            if found != null then
                set found = null
                exitwhen true
            endif
            set found = u
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = found
    set found = null
    return u
endfunction

function WC3Poc_OriginalAccessionClick takes player p, integer i returns nothing
    local unit u = WC3Poc_OriginalAccessionCandidate(p)
    if u != null and u == WC3PocOriginalAccessionHero[i] and WC3PocOriginalAccessionSeal[i] != null and GetItemOfTypeFromUnitBJ(u, 'I07E') == WC3PocOriginalAccessionSeal[i] then
        call WC3Poc_OriginalAccession(p)
    else
        call WC3Poc_Say(p, "The original seal or rightful hero changed. No accession.")
    endif
    set WC3PocOriginalAccessionHero[i] = null
    set WC3PocOriginalAccessionSeal[i] = null
    set u = null
endfunction

function WC3Poc_OriginalRelationTarget takes player p, integer n returns boolean
    return n >= 1 and n <= 12 and n != GetPlayerId(p) + 1 and (n > 6 or GetPlayerSlotState(Player(n - 1)) == PLAYER_SLOT_STATE_PLAYING)
endfunction

function WC3Poc_OriginalRelationReady takes player p, integer i returns boolean
    local integer site = WC3PocDiplomacyOriginSite[i]
    return i >= 0 and i < 6 and GetPlayerId(p) == i and site > 0 and site == WC3PocWorldBoundSite[i] and WC3PocDiplomacyOriginActor[i] != null and WC3PocDiplomacyOriginActor[i] == WC3PocWorldBoundActor[i] and WC3PocWorldRole[site] == WC3PocWorldCouncil and WC3Poc_LocalPort(p) == WC3PocWorldPort[site]
endfunction

function WC3Poc_DiplomacyShow takes player p, integer i, integer view returns nothing
    local integer n = 0
    local integer port = WC3Poc_LocalPort(p)
    local integer f = WC3PocAllegiance[i]
    local integer other = WC3PocPoliticalOwner[port]
    local unit legacy = null
    local integer rival = WC3PocCoastalWar[f]
    local integer partner = WC3Poc_AllyOf(f)
    local integer trade = WC3Poc_AccordLeft(f, other, 1)
    local integer peace = WC3Poc_AccordLeft(f, other, 2)
    call DialogClear(WC3PocDiplomacyMenu[i])
    loop
        exitwhen n >= 16
        set WC3PocDiplomacyButton[i * 16 + n] = null
        set n = n + 1
    endloop
    set WC3PocDiplomacyView[i] = view
    // Only the council entry or early wharf origin establishes a visit.
    // Arrival at the original relation root uses the same exact council.
    if WC3PocWorldLive and (view == 0 or view == 62 or view == 63) then
        set WC3PocDiplomacyVisitSite[i] = WC3PocWorldBoundSite[i]
        set WC3PocDiplomacyVisitActor[i] = WC3PocWorldBoundActor[i]
    endif
    if view != 53 then
        set WC3PocDiplomacyPendingView[i] = 0
        set WC3PocDiplomacyPendingAction[i] = 0
        set WC3PocDiplomacyPendingLabel[i] = ""
        set WC3PocDiplomacyPort[i] = port
        set WC3PocDiplomacyOwner[i] = other
        set WC3PocDiplomacyFaction[i] = f
        set WC3PocDiplomacyRival[i] = rival
        set WC3PocDiplomacyAlly[i] = partner
        set WC3PocDiplomacyEpisode[i] = WC3PocWarEpisode[f]
    endif
    if view == 53 then
        call DialogSetMessage(WC3PocDiplomacyMenu[i], WC3PocDiplomacyPendingLabel[i])
        call WC3Poc_DiplomacyAdd(i, 1, "Confirm political decision")
        call WC3Poc_DiplomacyAdd(i, 2, "Cancel without changing terms")
    elseif view == 60 then
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "Guangzhou, Ryukyu and Hue coastal compact")
        if WC3Poc_CoastLive() then
            call WC3Poc_Say(p, "The coastal compact is active. Normal trade restrictions still apply.")
        elseif WC3Poc_CoastPending() then
            call WC3Poc_Say(p, "Independent councils signed: " + I2S(WC3PocCoastCount) + "/3")
        else
            call WC3Poc_Say(p, "Commissioned envoys begin at their own seat with 8 trust. Both foreign delegates require 7 trust and 2 public rice lots in stock.")
        endif
        if WC3Poc_CoastOffer(p, i, port) > 0 then
            call WC3Poc_DiplomacyAdd(i, 1, "Preview the local council decision")
        endif
    elseif view == 61 then
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "Request this council's independent signature?")
        call WC3Poc_Say(p, "Only the final signature costs 90 gold and 12 lumber. Earlier signatures and canceling cost nothing.")
        call WC3Poc_DiplomacyAdd(i, 1, "Confirm local coastal compact decision")
        call WC3Poc_DiplomacyAdd(i, 2, "Return without signing")
    elseif view == 50 then
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "Original invitations and accession")
        call WC3Poc_DiplomacyAdd(i, 1, "Review signing my original invitations")
        set legacy = WC3Poc_OriginalAccessionCandidate(p)
        if legacy != null then
            call WC3Poc_DiplomacyAdd(i, 2, "Review imperial accession")
        endif
    elseif view == 51 then
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "Apply the original signature action to all eligible invitations you carry?")
        call WC3Poc_DiplomacyAdd(i, 1, "Confirm signing eligible invitations")
        call WC3Poc_DiplomacyAdd(i, 2, "Do not sign")
    elseif view == 52 then
        set legacy = WC3Poc_OriginalAccessionCandidate(p)
        set WC3PocOriginalAccessionHero[i] = legacy
        set WC3PocOriginalAccessionSeal[i] = null
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "Imperial accession consumes the seal and changes original loyalties and abilities.")
        if legacy != null then
            set WC3PocOriginalAccessionSeal[i] = GetItemOfTypeFromUnitBJ(legacy, 'I07E')
            call WC3Poc_DiplomacyAdd(i, 1, "Confirm accession with " + GetHeroProperName(legacy))
        endif
        call WC3Poc_DiplomacyAdd(i, 2, "Keep the seal and current loyalties")
    elseif view == 63 then
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "Original faction relations")
        if WC3Poc_OriginalRelationReady(p, i) then
            call WC3Poc_DiplomacyAdd(i, 1, "Offer an alliance")
            call WC3Poc_DiplomacyAdd(i, 2, "Choose a faction to declare war on")
        endif
    elseif view == 64 or view == 65 then
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "Choose the other faction")
        if WC3Poc_OriginalRelationReady(p, i) then
            set n = 1
            loop
                exitwhen n > 12
                if WC3Poc_OriginalRelationTarget(p, n) then
                    if view == 64 then
                        call WC3Poc_DiplomacyAdd(i, n, "Offer alliance to " + GetPlayerName(Player(n - 1)))
                    else
                        call WC3Poc_DiplomacyAdd(i, n, "Declare war on " + GetPlayerName(Player(n - 1)))
                    endif
                endif
                set n = n + 1
            endloop
        endif
        call WC3Poc_DiplomacyAdd(i, 13, "Back to faction relations")
    elseif view >= 4 and view != 62 then
        call WC3Poc_PolityMenuShow(p, i, view, port)
        if view == 10 then
            call WC3Poc_PolityRiceShow(p, i, port)
        endif
    elseif view == 1 or view == 62 then
        if view == 62 then
            call DialogSetMessage(WC3PocDiplomacyMenu[i], "Choose a starting background")
        else
            call DialogSetMessage(WC3PocDiplomacyMenu[i], "Captain origins and commissions")
            call WC3Poc_CoastalHonorBoard(p, f)
        endif
        if WC3PocBackground[i] == 0 and WC3PocCouncilRounds < 3 then
            call WC3Poc_DiplomacyAdd(i, 1, "Merchant: 50 gold and 5 lumber")
            call WC3Poc_DiplomacyAdd(i, 2, "Pilot: 18 gold, 15 lumber and 2 Ryukyu trust")
            call WC3Poc_DiplomacyAdd(i, 3, "Factor: 25 gold, 10 lumber and 3 Guangzhou trust")
        endif
        if view == 1 and port > 0 and other > 0 and port == WC3PocFactionSeat[other] and other != f and f == 0 then
            call WC3Poc_DiplomacyAdd(i, 4, "Accept the local faction commission (35 gold)")
        elseif view == 1 and port > 0 and f > 0 and port == WC3PocFactionSeat[f] and rival == 0 then
            call WC3Poc_DiplomacyAdd(i, 5, "Resign the current commission")
        endif
    elseif view == 2 then
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "Trade, non-aggression and defensive alliances")
        call WC3Poc_AccordStatus(p, f)
        call WC3Poc_AllianceStatus(p, f)
        if f > 0 and other > 0 and other != f and port == WC3PocFactionSeat[other] then
            if trade == 0 then
                call WC3Poc_DiplomacyAdd(i, 1, "Sign trade accord (70 gold / 10 lumber)")
            elseif trade <= 3 then
                call WC3Poc_DiplomacyAdd(i, 3, "Renew trade accord (70 gold / 10 lumber)")
            endif
            if peace == 0 then
                call WC3Poc_DiplomacyAdd(i, 2, "Sign non-aggression (85 gold / 12 lumber)")
            elseif peace <= 3 then
                call WC3Poc_DiplomacyAdd(i, 4, "Renew non-aggression (85 gold / 12 lumber)")
            endif
            if partner == 0 then
                call WC3Poc_DiplomacyAdd(i, 5, "Sign defensive alliance (105 gold / 15 lumber)")
            endif
        endif
        if f > 0 and partner > 0 and port == WC3PocFactionSeat[f] then
            call WC3Poc_DiplomacyAdd(i, 6, "Renew defensive alliance (65 gold / 10 lumber)")
            call WC3Poc_DiplomacyAdd(i, 7, "Withdraw from the defensive alliance")
        endif
    elseif view == 3 then
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "War council and peace terms")
        if f > 0 and port == WC3PocFactionSeat[f] then
            if rival == 0 then
                call WC3Poc_DiplomacyAdd(i, 1, "Petition for a war front (55 gold / 10 lumber)")
            else
                call WC3Poc_DiplomacyAdd(i, 2, "Offer truce (95 gold / 10 lumber)")
                call WC3Poc_DiplomacyAdd(i, 3, "Offer armistice (145 gold / 18 lumber)")
                call WC3Poc_DiplomacyAdd(i, 4, "Offer tribute peace (55 gold / 6 lumber plus tribute)")
                call WC3Poc_DiplomacyAdd(i, 5, "Buy a letter of marque (35 gold)")
            endif
        endif
        if port > 0 and WC3PocSteward[port] == i + 1 then
            call WC3Poc_DiplomacyAdd(i, 6, "Fortify local defenses (40 gold / 16 lumber)")
        endif
        call WC3Poc_DiplomacyAdd(i, 7, "Read war objectives")
        call WC3Poc_DiplomacyAdd(i, 8, "Read letter of marque status")
    else
        call DialogSetMessage(WC3PocDiplomacyMenu[i], "Diplomacy and commissions")
        call WC3Poc_DiplomacyAdd(i, 1, "Origins and faction commissions")
        call WC3Poc_DiplomacyAdd(i, 2, "Treaties and defensive alliances")
        call WC3Poc_DiplomacyAdd(i, 3, "War council and peace terms")
        call WC3Poc_DiplomacyAdd(i, 4, "Read the diplomatic report")
        call WC3Poc_DiplomacyAdd(i, 5, "Free ports and commonwealth government")
        call WC3Poc_DiplomacyAdd(i, 7, "Original invitations and accession")
        call WC3Poc_DiplomacyAdd(i, 9, "Three-council coastal compact")
        call WC3Poc_DiplomacyAdd(i, 8, "Read local sovereignty and trade control")
    endif
    if view > 0 and view != 53 and view < 62 then
        call WC3Poc_DiplomacyAdd(i, 13, "Back to diplomacy")
    endif
    call WC3Poc_DiplomacyAdd(i, 14, "Back to the map")
    call DialogDisplay(p, WC3PocDiplomacyMenu[i], true)
    set legacy = null
endfunction

function WC3Poc_DiplomacyAction takes player p, integer i, integer action returns nothing
    local integer view = WC3PocDiplomacyView[i]
    local integer port = WC3Poc_LocalPort(p)
    local integer f = WC3PocAllegiance[i]
    local integer clause = 0
    local boolean committing = false
    local boolean current = port == WC3PocDiplomacyPort[i] and WC3PocPoliticalOwner[port] == WC3PocDiplomacyOwner[i] and f == WC3PocDiplomacyFaction[i] and WC3PocCoastalWar[f] == WC3PocDiplomacyRival[i] and WC3Poc_AllyOf(f) == WC3PocDiplomacyAlly[i] and WC3PocWarEpisode[f] == WC3PocDiplomacyEpisode[i]
    if action == 14 then
        set WC3PocDiplomacyOriginSite[i] = 0
        set WC3PocDiplomacyOriginActor[i] = null
        set WC3PocDiplomacyPendingAction[i] = 0
        return
    endif
    if view >= 63 and view <= 65 then
        if not WC3Poc_OriginalRelationReady(p, i) then
            set WC3PocDiplomacyOriginSite[i] = 0
            set WC3PocDiplomacyOriginActor[i] = null
            return
        endif
        if view == 63 and (action == 1 or action == 2) then
            call WC3Poc_DiplomacyShow(p, i, 63 + action)
        elseif (view == 64 or view == 65) and action == 13 then
            call WC3Poc_DiplomacyShow(p, i, 63)
        elseif (view == 64 or view == 65) and WC3Poc_OriginalRelationTarget(p, action) then
            set WC3PocDiplomacyOriginSite[i] = 0
            set WC3PocDiplomacyOriginActor[i] = null
            call WC3Poc_OriginalRelationCommit(p, Player(action - 1), view - 51)
        endif
        return
    endif
    if view == 53 then
        set view = WC3PocDiplomacyPendingView[i]
        set committing = action == 1 and WC3PocDiplomacyPendingAction[i] > 0
        set action = WC3PocDiplomacyPendingAction[i]
        set WC3PocDiplomacyPendingAction[i] = 0
        if not committing then
            set WC3PocDiplomacyOriginSite[i] = 0
            set WC3PocDiplomacyOriginActor[i] = null
            call WC3Poc_DiplomacyShow(p, i, view)
            return
        endif
    elseif current and action >= 1 and ((view == 1 and action <= 5) or (view == 62 and action <= 3 and WC3Poc_WorldOriginReady(p, i, WC3PocWorldBoundSite[i], WC3PocWorldBoundActor[i])) or (view == 2 and action <= 7) or (view == 3 and action <= 6)) then
        if view == 62 then
            set WC3PocDiplomacyOriginSite[i] = WC3PocWorldBoundSite[i]
            set WC3PocDiplomacyOriginActor[i] = WC3PocWorldBoundActor[i]
        endif
        set WC3PocDiplomacyPendingView[i] = view
        set WC3PocDiplomacyPendingAction[i] = action
        set WC3PocDiplomacyPendingLabel[i] = WC3PocDiplomacyLabel[i * 16 + action]
        call WC3Poc_DiplomacyShow(p, i, 53)
        return
    endif
    if view == 62 then
        if committing and current and action >= 1 and action <= 3 and WC3PocDiplomacyOriginSite[i] == WC3PocWorldBoundSite[i] and WC3PocDiplomacyOriginActor[i] == WC3PocWorldBoundActor[i] and WC3Poc_WorldOriginReady(p, i, WC3PocWorldBoundSite[i], WC3PocWorldBoundActor[i]) then
            call WC3Poc_ChooseOrigin(p, action)
        elseif action != 14 then
            call WC3Poc_Say(p, "The background offer is no longer available here.")
        endif
        set WC3PocDiplomacyOriginSite[i] = 0
        set WC3PocDiplomacyOriginActor[i] = null
        return
    elseif action == 13 then
        set view = 0
    elseif view == 60 and action == 1 then
        set WC3PocDiplomacyCoastAction[i] = WC3Poc_CoastOffer(p, i, port)
        if WC3PocDiplomacyCoastAction[i] > 0 then
            set WC3PocDiplomacyCoastSerial[i] = WC3PocCoastSerial
            set view = 61
        endif
    elseif view == 61 then
        if action == 1 and current then
            call WC3Poc_CoastCommit(p, i, port, WC3PocDiplomacyCoastAction[i], WC3PocDiplomacyCoastSerial[i])
        endif
        set WC3PocDiplomacyCoastAction[i] = 0
        set view = 60
    elseif view == 50 and action == 1 then
        set view = 51
    elseif view == 50 and action == 2 then
        set view = 52
    elseif view == 51 and action == 1 then
        call WC3Poc_OriginalInvitation(p)
        set view = 50
    elseif view == 52 and action == 1 then
        call WC3Poc_OriginalAccessionClick(p, i)
        set view = 50
    elseif (view == 51 or view == 52) and action == 2 then
        set view = 50
    elseif view == 0 then
        if action >= 1 and action <= 3 then
            set view = action
        elseif action == 4 then
            call WC3Poc_PoliticsBoard(p, port)
        elseif action == 7 then
            set view = 50
        elseif action == 5 then
            set view = 4
        elseif action == 9 then
            set view = 60
        elseif action == 8 then
            call WC3Poc_SovereigntyRead(p, port)
        endif
    elseif committing and current and view == 1 and action >= 1 and action <= 3 then
        call WC3Poc_ChooseOrigin(p, action)
    elseif current then
        if view >= 4 then
            set view = WC3Poc_PolityMenuAction(p, i, view, port, action)
        elseif view == 1 then
            if action == 4 then
                call WC3Poc_JoinCommission(p, i, port)
            elseif action == 5 then
                call WC3Poc_ResignCommission(p, i, port)
            endif
        elseif view == 2 then
            if action >= 1 and action <= 4 then
                set clause = 1 + ModuloInteger(action - 1, 2)
                if WC3Poc_AccordTerm(p, i, port, clause, action >= 3) then
                    call WC3Poc_Say(p, "Your accord has been recorded.")
                else
                    call WC3Poc_Say(p, "Treaty requirements no longer met. Nothing charged.")
                endif
            elseif action == 5 then
                call WC3Poc_AllianceSign(p, i, port)
            elseif action == 6 then
                call WC3Poc_AllianceRenew(p, i, port)
            elseif action == 7 then
                call WC3Poc_AllianceWithdraw(p, i, port)
            endif
        elseif view == 3 then
            if action == 1 then
                call WC3Poc_PetitionWar(p, i, port)
            elseif action >= 2 and action <= 4 then
                call WC3Poc_PeaceTerms(p, i, port, action - 1)
            elseif action == 5 then
                call WC3Poc_LetterIssue(p, i, port)
            elseif action == 6 then
                call WC3Poc_FortifyPort(p, i, port)
            elseif action == 7 then
                call WC3Poc_WarBrief(p, f)
            elseif action == 8 then
                call WC3Poc_LetterStatus(p, i)
            endif
        endif
    else
        call WC3Poc_Say(p, "The political situation changed. Review the current terms.")
    endif
    call WC3Poc_DiplomacyShow(p, i, view)
endfunction

function WC3Poc_DiplomacyClick takes player p, integer i, button clicked returns nothing
    local integer n = 0
    local integer k = 0
    if clicked != null then
        loop
            exitwhen n >= 16
            if clicked == WC3PocDiplomacyButton[i * 16 + n] then
                loop
                    exitwhen k >= 16
                    set WC3PocDiplomacyButton[i * 16 + k] = null
                    set k = k + 1
                endloop
                call DialogDisplay(p, WC3PocDiplomacyMenu[i], false)
                call WC3Poc_DiplomacyAction(p, i, n)
                return
            endif
            set n = n + 1
        endloop
    endif
endfunction

function WC3Poc_ChartMenuAdd takes integer i, integer action, string label returns nothing
    set WC3PocChartMenuButton[i * 16 + action] = DialogAddButton(WC3PocChartMenu[i], label, 0)
endfunction

function WC3Poc_ChartMenuShow takes player p, integer i, boolean confirm returns nothing
    local integer active = WC3PocExploreActive[i]
    local integer site = WC3PocWorldBoundSite[i]
    local integer port = WC3Poc_LocalPort(p)
    local integer n = 0
    local integer next = 0
    local unit visitor = null
    if site > 0 then
        if port > 0 and WC3PocWorldRole[site] == WC3PocWorldWharf then
            set visitor = WC3PocWorldBoundActor[i]
        endif
    elseif not WC3PocWorldLive and port > 0 and WC3Poc_FindPortMatching(p, null, port) == port then
        set visitor = WC3PocPortVisitor[i]
    endif
    call DialogClear(WC3PocChartMenu[i])
    loop
        exitwhen n >= 16
        set WC3PocChartMenuButton[i * 16 + n] = null
        set n = n + 1
    endloop
    set WC3PocChartMenuSite[i] = site
    set WC3PocChartMenuPort[i] = port
    set WC3PocChartMenuVisitor[i] = visitor
    set WC3PocChartMenuClue[i] = active
    set WC3PocChartMenuScout[i] = WC3PocExploreScout[i]
    set WC3PocChartMenuConfirm[i] = confirm and active > 0
    if active > 0 then
        set next = WC3Poc_ExploreNextPort(i, active)
    endif
    set WC3PocChartMenuNext[i] = next
    if WC3PocChartMenuConfirm[i] then
        call DialogSetMessage(WC3PocChartMenu[i], "Release this clue? Chart records and recovered caches are kept.")
        call WC3Poc_ChartMenuAdd(i, 12, "Confirm clue release")
        call WC3Poc_ChartMenuAdd(i, 13, "Keep the clue")
    else
        call DialogSetMessage(WC3PocChartMenu[i], "Charts and clues")
        if visitor != null and not WC3PocExploreCharted[i * 32 + port] then
            call WC3Poc_ChartMenuAdd(i, 7, "Record this harbor: " + WC3PocPortName[port])
        endif
        if active > 0 then
            call DialogSetMessage(WC3PocChartMenu[i], WC3PocExploreTitle[active] + " | " + WC3PocPortName[next])
            call WC3Poc_ChartMenuAdd(i, 8, "Mark the next clue approach")
            if not WC3PocWorldLive or (visitor != null and visitor == WC3PocExploreScout[i] and port == next) then
                call WC3Poc_ChartMenuAdd(i, 9, "Search with the bound scout")
            endif
            call WC3Poc_ChartMenuAdd(i, 11, "Release the clue")
        else
            set n = 1
            loop
                exitwhen n > WC3PocExploreCount
                if visitor != null and WC3PocExploreOrigin[n] == port and not WC3PocExploreFound[i * 16 + n] then
                    call WC3Poc_ChartMenuAdd(i, n, "Read clue: " + WC3PocExploreTitle[n])
                endif
                set n = n + 1
            endloop
        endif
        call WC3Poc_ChartMenuAdd(i, 10, "Read my charts and recovered clues")
        // The native wharf chart command also reaches the early origin
        // decision without spending another native shop stock slot.
        if site > 0 and visitor != null and WC3Poc_WorldOriginReady(p, i, site, visitor) then
            call WC3Poc_ChartMenuAdd(i, 14, "Choose a starting background")
        endif
        if WC3PocWorldLive and site > 0 and visitor != null then
            call WC3Poc_ChartMenuAdd(i, 15, "Widen camera view")
        endif
    endif
    call WC3Poc_ChartMenuAdd(i, 0, "Back to the map")
    call DialogDisplay(p, WC3PocChartMenu[i], true)
    set visitor = null
endfunction

function WC3Poc_ChartMenuAction takes player p, integer i, integer action returns boolean
    local integer site = WC3PocChartMenuSite[i]
    local integer port = WC3PocChartMenuPort[i]
    local integer active = WC3PocExploreActive[i]
    local integer next = WC3PocChartMenuNext[i]
    local unit u = WC3PocExploreScout[i]
    local boolean confirm = false
    local unit visitor = WC3PocChartMenuVisitor[i]
    local boolean localVisit = false
    if port > 0 and visitor != null and WC3Poc_LocalPort(p) == port then
        if site > 0 then
            set localVisit = site == WC3PocWorldBoundSite[i] and WC3PocWorldRole[site] == WC3PocWorldWharf and visitor == WC3PocWorldBoundActor[i]
        elseif not WC3PocWorldLive then
            set localVisit = WC3Poc_FindPortMatching(p, null, port) == port and visitor == WC3PocPortVisitor[i]
        endif
    endif
    if action == 0 then
        set u = null
        set visitor = null
        return false
    elseif action == 10 and not WC3PocChartMenuConfirm[i] then
        call WC3Poc_ExploreJournal(p, i)
    elseif action == 14 and not WC3PocChartMenuConfirm[i] then
        if localVisit and site > 0 and WC3Poc_WorldOriginReady(p, i, site, visitor) then
            call WC3Poc_DiplomacyShow(p, i, 62)
            set u = null
            set visitor = null
            return true
        endif
    elseif action == 15 and not WC3PocChartMenuConfirm[i] then
        if WC3PocWorldLive and site > 0 and localVisit then
            call WC3Poc_OriginalCameraReset(p)
        endif
    elseif (action == 7 or (action >= 1 and action <= WC3PocExploreCount and active == 0 and WC3PocChartMenuClue[i] == 0 and WC3PocExploreOrigin[action] == port)) and not WC3PocChartMenuConfirm[i] then
        if localVisit then
            if action == 7 then
                call WC3Poc_ExploreRecord(p, i, port)
            else
                call WC3Poc_ExploreStartFor(p, i, action, visitor)
            endif
        endif
    // A captain's existing chart can be read or released while traveling;
    // only a new clue, recorded discovery or physical search needs a visit.
    elseif active > 0 and active == WC3PocChartMenuClue[i] and next == WC3Poc_ExploreNextPort(i, active) and u == WC3PocChartMenuScout[i] then
        if WC3PocChartMenuConfirm[i] then
            if action == 12 then
                call WC3Poc_ExploreCancel(p, i)
            endif
        elseif action == 8 and u != null and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_DEAD) then
            call WC3Poc_RoutePing(p, next, WC3PocExploreTitle[active], u)
        elseif action == 9 and (not WC3PocWorldLive or (localVisit and visitor == u and port == next)) then
            call WC3Poc_ExploreSearch(p, i)
        elseif action == 11 then
            set confirm = true
        endif
    endif
    set u = null
    set visitor = null
    return confirm
endfunction

function WC3Poc_ChartMenuClick takes player p, integer i, button clicked returns nothing
    local integer action = 0
    local integer k = 0
    local boolean confirm = false
    if clicked == null then
        return
    endif
    loop
        exitwhen action >= 16
        if clicked == WC3PocChartMenuButton[i * 16 + action] then
            loop
                exitwhen k >= 16
                set WC3PocChartMenuButton[i * 16 + k] = null
                set k = k + 1
            endloop
            call DialogDisplay(p, WC3PocChartMenu[i], false)
            set confirm = WC3Poc_ChartMenuAction(p, i, action)
            if action != 0 and action != 10 and action != 15 and (action != 14 or not confirm) then
                call WC3Poc_ChartMenuShow(p, i, confirm)
            endif
            return
        endif
        set action = action + 1
    endloop
endfunction

function WC3Poc_CrewMenuAdd takes integer i, integer action, string label returns nothing
    set WC3PocCrewMenuButton[i * 24 + action] = DialogAddButton(WC3PocCrewMenu[i], label, 0)
endfunction

function WC3Poc_CrewMenuQuote takes integer key, integer action, boolean lumber returns integer
    local integer setId = ModuloInteger(action - 11, 3)
    if action == 5 then
        if lumber then
            return WC3PocCrewLumber[ModuloInteger(key, 8)]
        endif
        return WC3PocCrewGold[ModuloInteger(key, 8)]
    endif
    if setId == 0 or WC3PocCrewGearOwned[WC3Poc_GearKey(key, setId, action <= 13)] then
        return 0
    endif
    if lumber then
        return WC3PocEquipmentLumber[setId]
    endif
    return WC3PocEquipmentGold[setId]
endfunction

function WC3Poc_CrewMenuShow takes player p, integer i, integer n, integer pending returns nothing
    local integer action = 0
    local integer key = i * 8 + n
    local integer home = WC3PocCrewPort[n]
    local unit u = WC3PocCrewUnit[key]
    call DialogClear(WC3PocCrewMenu[i])
    loop
        exitwhen action >= 24
        set WC3PocCrewMenuButton[i * 24 + action] = null
        set action = action + 1
    endloop
    set WC3PocCrewMenuIndex[i] = n
    set WC3PocCrewMenuUnit[i] = u
    set WC3PocCrewMenuRequest[i] = WC3PocCrewPersonal[key]
    set WC3PocCrewMenuCoat[i] = WC3PocCrewCoat[key]
    set WC3PocCrewMenuKit[i] = WC3PocCrewKit[key]
    set WC3PocCrewMenuPending[i] = pending
    set WC3PocCrewMenuWitness[i] = null
    set WC3PocCrewMenuRecruitSite[i] = 0
    if n <= 0 then
        call DialogSetMessage(WC3PocCrewMenu[i], "Companion roster")
        set action = 1
        loop
            exitwhen action > WC3PocCrewCount
            if not WC3PocWorldLive or WC3PocCrewUnit[i * 8 + action] != null or WC3Poc_CrewRecruitVisitor(p, i, WC3PocCrewPort[action]) != null then
                call WC3Poc_CrewMenuAdd(i, action, WC3PocCrewName[action])
            endif
            set action = action + 1
        endloop
    elseif pending != 0 then
        set WC3PocCrewMenuGold[i] = WC3Poc_CrewMenuQuote(key, pending, false)
        set WC3PocCrewMenuLumber[i] = WC3Poc_CrewMenuQuote(key, pending, true)
        if pending == 5 then
            set WC3PocCrewMenuWitness[i] = WC3Poc_CrewRecruitVisitor(p, i, home)
            set WC3PocCrewMenuRecruitSite[i] = WC3PocWorldBoundSite[i]
        elseif WC3Poc_FindPortMatching(p, u, home) == home then
            set WC3PocCrewMenuWitness[i] = WC3PocPortVisitor[i]
        endif
        call DialogSetMessage(WC3PocCrewMenu[i], WC3PocCrewName[n] + ": " + I2S(WC3PocCrewMenuGold[i]) + " gold / " + I2S(WC3PocCrewMenuLumber[i]) + " lumber.")
        if pending != 5 or WC3PocCrewMenuWitness[i] != null then
            call WC3Poc_CrewMenuAdd(i, 20, "Confirm companion action")
        endif
        call WC3Poc_CrewMenuAdd(i, 21, "Cancel companion action")
    else
        call DialogSetMessage(WC3PocCrewMenu[i], WC3PocCrewName[n] + " | " + WC3PocPortName[home])
        if u == null then
            if not WC3PocWorldLive or WC3Poc_CrewRecruitVisitor(p, i, home) != null then
                call WC3Poc_CrewMenuAdd(i, 5, "Review recruitment: " + I2S(WC3PocCrewRespect[n]) + " standing")
            endif
        elseif WC3Poc_CrewAlive(u, p) then
            if WC3PocCrewPersonal[key] == 0 then
                call WC3Poc_CrewMenuAdd(i, 6, "Accept the companion's request")
            elseif WC3PocCrewPersonal[key] == 1 then
                call WC3Poc_CrewMenuAdd(i, 7, "Mark the companion's destination")
                call WC3Poc_CrewMenuAdd(i, 8, "Complete the companion's request")
            elseif not WC3PocCrewOath[key] then
                call WC3Poc_CrewMenuAdd(i, 9, "Swear the lasting oath at home")
            endif
            call WC3Poc_CrewMenuAdd(i, 10, "Compare outfit bonuses and prices")
            call WC3Poc_CrewMenuAdd(i, 11, "Store the equipped coat")
            call WC3Poc_CrewMenuAdd(i, 12, "Choose the Marine coat")
            call WC3Poc_CrewMenuAdd(i, 13, "Choose the Pilot coat")
            call WC3Poc_CrewMenuAdd(i, 14, "Store the equipped kit")
            call WC3Poc_CrewMenuAdd(i, 15, "Choose the Marine kit")
            call WC3Poc_CrewMenuAdd(i, 16, "Choose the Pilot kit")
        else
            call DialogSetMessage(WC3PocCrewMenu[i], WC3PocCrewName[n] + ": companion unavailable.")
        endif
        if u != null and GetOwningPlayer(u) == p then
            call WC3Poc_CrewMenuAdd(i, 22, "Growth and local recovery")
        endif
        call WC3Poc_CrewMenuAdd(i, 17, "Back to the companion roster")
    endif
    call WC3Poc_CrewMenuAdd(i, 0, "Back to the map")
    call DialogDisplay(p, WC3PocCrewMenu[i], true)
    set u = null
endfunction

function WC3Poc_CrewMenuAction takes player p, integer i, integer action returns nothing
    local integer n = WC3PocCrewMenuIndex[i]
    local integer pending = WC3PocCrewMenuPending[i]
    local integer key = i * 8 + n
    local unit u = WC3PocCrewUnit[key]
    local integer home = WC3PocCrewPort[n]
    if action == 0 then
        set u = null
        return
    elseif n == 0 and action >= 1 and action <= WC3PocCrewCount then
        if not WC3PocWorldLive or WC3PocCrewUnit[i * 8 + action] != null or WC3Poc_CrewRecruitVisitor(p, i, WC3PocCrewPort[action]) != null then
            call WC3Poc_CrewMenuShow(p, i, action, 0)
        endif
    elseif n > 0 and n <= WC3PocCrewCount and action == 17 then
        call WC3Poc_CrewMenuShow(p, i, 0, 0)
    elseif n > 0 and n <= WC3PocCrewCount and u == WC3PocCrewMenuUnit[i] then
        if action == 22 and pending == 0 and u != null then
            call WC3Poc_GrowthShow(p, i, n, false, 0)
        elseif action == 21 and pending != 0 then
            call WC3Poc_CrewMenuShow(p, i, n, 0)
        elseif action == 20 and (pending == 5 or (pending >= 11 and pending <= 16)) then
            if WC3PocCrewMenuGold[i] == WC3Poc_CrewMenuQuote(key, pending, false) and WC3PocCrewMenuLumber[i] == WC3Poc_CrewMenuQuote(key, pending, true) and WC3PocCrewMenuWitness[i] != null and ((pending == 5 and (not WC3PocWorldLive or WC3PocCrewMenuRecruitSite[i] == WC3PocWorldBoundSite[i]) and WC3PocCrewMenuWitness[i] == WC3Poc_CrewRecruitVisitor(p, i, home)) or (pending != 5 and WC3Poc_FindPortMatching(p, u, home) == home and WC3PocCrewMenuWitness[i] == WC3PocPortVisitor[i])) and WC3PocCrewMenuCoat[i] == WC3PocCrewCoat[key] and WC3PocCrewMenuKit[i] == WC3PocCrewKit[key] then
                if pending == 5 and u == null then
                    call WC3Poc_CrewRecruit(p, n, key)
                elseif pending != 5 and WC3Poc_CrewAlive(u, p) then
                    call WC3Poc_CrewEquip(p, n, key, ModuloInteger(pending - 11, 3), pending <= 13)
                endif
            else
                call WC3Poc_Say(p, "Companion, location or quote changed. No action taken.")
            endif
            call WC3Poc_CrewMenuShow(p, i, n, 0)
        elseif pending == 0 and ((action == 5 and u == null and (not WC3PocWorldLive or WC3Poc_CrewRecruitVisitor(p, i, home) != null)) or (action >= 11 and action <= 16 and WC3Poc_CrewAlive(u, p))) then
            call WC3Poc_CrewMenuShow(p, i, n, action)
        elseif pending == 0 and WC3Poc_CrewAlive(u, p) then
            if action == 10 then
                call WC3Poc_GearCompare(p, key)
            elseif WC3PocCrewMenuRequest[i] == WC3PocCrewPersonal[key] then
                if action == 6 and WC3PocCrewPersonal[key] == 0 then
                    call WC3Poc_CrewPersonalAction(p, n, key, 1)
                elseif action == 7 and WC3PocCrewPersonal[key] == 1 then
                    call WC3Poc_RoutePing(p, WC3PocCrewPersonalTo[n], "Companion voyage", u)
                elseif action == 8 and WC3PocCrewPersonal[key] == 1 then
                    call WC3Poc_CrewPersonalAction(p, n, key, 2)
                elseif action == 9 and WC3PocCrewPersonal[key] == 2 and not WC3PocCrewOath[key] then
                    call WC3Poc_CrewPersonalAction(p, n, key, 3)
                endif
            endif
        endif
    endif
    set u = null
endfunction

function WC3Poc_CrewMenuClick takes player p, integer i, button clicked returns nothing
    local integer action = 0
    local integer k = 0
    if clicked == null then
        return
    endif
    loop
        exitwhen action >= 24
        if clicked == WC3PocCrewMenuButton[i * 24 + action] then
            loop
                exitwhen k >= 24
                set WC3PocCrewMenuButton[i * 24 + k] = null
                set k = k + 1
            endloop
            call DialogDisplay(p, WC3PocCrewMenu[i], false)
            call WC3Poc_CrewMenuAction(p, i, action)
            return
        endif
        set action = action + 1
    endloop
endfunction

function WC3Poc_OldClueTitle takes integer clue returns string
    if clue == 2 then
        return "The scholar's translation"
    elseif clue == 3 then
        return "The final word puzzle"
    elseif clue == 4 then
        return "The navigator's birth name"
    elseif clue == 5 then
        return "The poet of the river"
    elseif clue == 6 then
        return "The lesson of civilization"
    elseif clue == 7 then
        return "The question of the eye"
    elseif clue == 8 then
        return "The lost frontier city"
    elseif clue == 9 then
        return "The lesson at Longchang"
    endif
    return ""
endfunction

function WC3Poc_OldClueArmed takes integer clue returns boolean
    local trigger t = null
    local boolean ready = false
    if clue == 2 then
        set t = gg_trg_MAP21
    elseif clue == 3 then
        set t = gg_trg_MAP31
    elseif clue == 4 then
        set t = gg_trg_RENWU75JIESHU
    elseif clue == 5 then
        set t = gg_trg_RENWU96JIESHU
    elseif clue == 6 then
        set t = gg_trg_RENWU105JIESHU
    elseif clue == 7 then
        set t = gg_trg_RENWU106JIESHU
    elseif clue == 8 then
        set t = gg_trg_RENWU112JIESHU
    elseif clue == 9 then
        set t = gg_trg_JUQING7JIESHU2
    endif
    set ready = t != null and IsTriggerEnabled(t)
    set t = null
    return ready
endfunction

function WC3Poc_OldClueAnswer takes integer clue, integer answer returns string
    if clue == 2 then
        if answer == 0 then
            return "@@ORIGINAL_DISCOVERY_2@@"
        elseif answer == 1 then
            return "The Nine Chapters"
        endif
        return "The Book of Changes"
    elseif clue == 4 then
        if answer == 0 then
            return "@@ORIGINAL_QUEST_4@@"
        elseif answer == 1 then
            return "Zheng Zhilong"
        endif
        return "Ma Huan"
    elseif clue == 5 then
        if answer == 0 then
            return "@@ORIGINAL_QUEST_5@@"
        elseif answer == 1 then
            return "Luo Guanzhong"
        endif
        return "Su Shi"
    elseif clue == 6 then
        if answer == 0 then
            return "@@ORIGINAL_QUEST_6@@"
        elseif answer == 1 then
            return "Wealth"
        endif
        return "Glory"
    elseif clue == 7 then
        if answer == 0 then
            return "@@ORIGINAL_QUEST_7@@"
        elseif answer == 1 then
            return "Revenge"
        endif
        return "Fortune"
    elseif clue == 8 then
        if answer == 0 then
            return "@@ORIGINAL_QUEST_8@@"
        elseif answer == 1 then
            return "The pass at Juyong"
        endif
        return "The shore of Qinghai Lake"
    elseif clue == 9 then
        if answer == 0 then
            return "@@ORIGINAL_QUEST_9@@"
        elseif answer == 1 then
            return "Learning without practice"
        endif
        return "Respecting authority"
    endif
    if answer == 0 then
        return "@@ORIGINAL_DISCOVERY_3@@"
    elseif answer == 1 then
        return "Maritime Empire"
    endif
    return "Ming Merchant"
endfunction

function WC3Poc_OldClueControl takes integer i, integer action, string label returns nothing
    set WC3PocOldClueButton[i * 16 + action] = DialogAddButton(WC3PocOldClueMenu[i], label, 0)
endfunction

function WC3Poc_OldClueHere takes player p, integer i, integer clue, unit visitor returns boolean
    local integer key = i * 16 + clue
    local real dx = 0.
    local real dy = 0.
    if i < 0 or i >= 12 or clue < 2 or clue > 9 or visitor == null or WC3PocOriginalClueWitness[key] != visitor or not WC3Poc_OldClueArmed(clue) or not WC3Poc_CrewAlive(visitor, p) or IsUnitLoaded(visitor) or IsUnitHidden(visitor) then
        return false
    endif
    set dx = GetUnitX(visitor) - WC3PocOriginalClueX[key]
    set dy = GetUnitY(visitor) - WC3PocOriginalClueY[key]
    return dx * dx + dy * dy <= 48400.
endfunction

function WC3Poc_OldClueForHero takes player p, integer i, unit visitor returns integer
    local integer n = 2
    loop
        exitwhen n > 9
        if WC3Poc_OldClueHere(p, i, n, visitor) then
            return n
        endif
        set n = n + 1
    endloop
    return 0
endfunction

function WC3Poc_OldClueShow takes player p, integer i, integer clue returns nothing
    local integer n = 0
    local integer offset = ModuloInteger(i + clue, 3)
    local unit u = WC3PocOriginalClueWitness[i * 16 + clue]
    if not WC3Poc_OldClueHere(p, i, clue, u) then
        set u = null
        return
    endif
    call DialogClear(WC3PocOldClueMenu[i])
    loop
        exitwhen n >= 16
        set WC3PocOldClueButton[i * 16 + n] = null
        set n = n + 1
    endloop
    set WC3PocOldClueCurrent[i] = clue
    set WC3PocOldClueSpeaker[i] = u
    if clue == 2 then
        call DialogSetMessage(WC3PocOldClueMenu[i], "Which book did the scholar translate?")
    elseif clue == 3 then
        call DialogSetMessage(WC3PocOldClueMenu[i], "Which title fits the original word puzzle?")
    else
        call DialogSetMessage(WC3PocOldClueMenu[i], WC3Poc_OldClueTitle(clue) + " | Choose a reply while your original hero is nearby.")
    endif
    set n = 1
    loop
        exitwhen n > 3
        call WC3Poc_OldClueControl(i, n, WC3Poc_OldClueAnswer(clue, ModuloInteger(n - 1 + offset, 3)))
        set n = n + 1
    endloop
    call WC3Poc_OldClueControl(i, 12, "Leave this answer for later")
    call DialogDisplay(p, WC3PocOldClueMenu[i], true)
    set u = null
endfunction

function WC3Poc_OldClueAction takes player p, integer i, integer action returns nothing
    local integer clue = WC3PocOldClueCurrent[i]
    local unit u = WC3PocOldClueSpeaker[i]
    if (clue >= 2 and clue <= 9) and action >= 1 and action <= 3 then
        if not WC3Poc_OldClueHere(p, i, clue, u) then
            call WC3Poc_Say(p, "This original clue is no longer available to that traveler.")
        elseif ModuloInteger(action - 1 + ModuloInteger(i + clue, 3), 3) != 0 then
            call WC3Poc_Say(p, "That reply does not fit. Read the original clue again.")
        else
            if clue == 2 or clue == 3 then
                set WC3PocOriginalClueWitness[i * 16 + clue] = null
                if clue == 2 then
                    call WC3Poc_OriginalDiscovery2()
                else
                    call WC3Poc_OriginalDiscovery3()
                endif
                call WC3Poc_Say(p, "The discovery is revealed at its original location.")
            elseif clue == 4 then
                call WC3Poc_OriginalQuestReply4(p)
            elseif clue == 5 then
                call WC3Poc_OriginalQuestReply5(p)
            elseif clue == 6 then
                call WC3Poc_OriginalQuestReply6(p)
            elseif clue == 7 then
                call WC3Poc_OriginalQuestReply7(p)
            elseif clue == 8 then
                call WC3Poc_OriginalQuestReply8(p)
            elseif clue == 9 then
                call WC3Poc_OriginalQuestReply9(p)
            endif
            if clue >= 4 and WC3Poc_OldClueArmed(clue) then
                call WC3Poc_Say(p, "Stay with the original quest giver and try your reply again.")
            endif
        endif
        call WC3Poc_OldClueShow(p, i, clue)
    endif
    set u = null
endfunction

function WC3Poc_OldClueAtEncounter takes nothing returns nothing
    local player p = WC3PocOriginalCluePlayer
    local integer i = 0
    if p != null then
        set i = GetPlayerId(p)
        if i >= 0 and i < 12 and WC3PocUiPage[i] == null then
            call WC3Poc_OldClueShow(p, i, WC3PocOriginalClueIndex)
        endif
    endif
    set p = null
endfunction

function WC3Poc_OldClueClick takes player p, integer i, button clicked returns nothing
    local integer action = 0
    local integer k = 0
    if clicked == null then
        return
    endif
    loop
        exitwhen action >= 16
        if clicked == WC3PocOldClueButton[i * 16 + action] then
            loop
                exitwhen k >= 16
                set WC3PocOldClueButton[i * 16 + k] = null
                set k = k + 1
            endloop
            call DialogDisplay(p, WC3PocOldClueMenu[i], false)
            call WC3Poc_OldClueAction(p, i, action)
            return
        endif
        set action = action + 1
    endloop
endfunction

function WC3Poc_LedgerAction takes player p, integer i, integer action returns nothing
    local integer view = WC3PocLedgerView[i]
    local integer offer = WC3PocLedgerOffer[i]
    local integer active = WC3PocActive[i]
    if action == 0 then
        return
    elseif not WC3Poc_LedgerVisitReady(p, i, WC3PocLedgerWorldSite[i], WC3PocLedgerWorldActor[i], WC3PocLedgerWorldPort[i]) then
        call WC3Poc_Say(p, "Return to your chosen wharf to read or settle its starter contracts.")
        return
    elseif action == 12 then
        call WC3Poc_LedgerShow(p, i, 0, 0)
    elseif WC3PocLedgerMenuVersion[i] != WC3PocLedgerVersion[i] or WC3PocLedgerMenuActive[i] != active then
        call WC3Poc_Say(p, "The active starter contract changed. Nothing committed.")
        call WC3Poc_LedgerShow(p, i, 0, 0)
    elseif view == 1 and action == 11 and active == 0 and offer >= 1 and offer <= 5 then
        if (offer != 1 and offer != 4) or (WC3PocLedgerMenuHero[i] != null and WC3Poc_Hero(p) == WC3PocLedgerMenuHero[i]) then
            call WC3Poc_Take(p, i, offer)
        else
            call WC3Poc_Say(p, "The chosen route captain changed. No contract accepted.")
        endif
        call WC3Poc_LedgerShow(p, i, 0, 0)
    elseif view == 2 and action == 11 and active > 0 then
        call WC3Poc_LedgerCancel(p, i)
        call WC3Poc_LedgerShow(p, i, 0, 0)
    elseif view == 3 and action == 11 then
        call WC3Poc_Charter(p, i)
        call WC3Poc_LedgerShow(p, i, 0, 0)
    elseif view == 0 then
        if action >= 1 and action <= 5 and active == 0 and not WC3Poc_Completed(i, action) then
            call WC3Poc_LedgerShow(p, i, 1, action)
        elseif action == 6 and active > 0 then
            call WC3Poc_State(p, i, true)
        elseif action == 7 and active > 0 and WC3PocVessel[i] == WC3PocLedgerMenuHero[i] then
            call WC3Poc_Claim(p, i)
            call WC3Poc_LedgerShow(p, i, 0, 0)
        elseif action == 8 and active > 0 then
            call WC3Poc_LedgerShow(p, i, 2, 0)
        elseif action == 9 and WC3PocLicense[i] == 0 and WC3Poc_Remaining(i) >= 3 then
            call WC3Poc_LedgerShow(p, i, 3, 0)
        elseif action == 10 and (active == 1 or active == 4) and WC3PocVessel[i] == WC3PocLedgerMenuHero[i] and WC3Poc_CrewAlive(WC3PocVessel[i], p) then
            call PingMinimapForPlayer(p, WC3PocOriginX[i], WC3PocOriginY[i], 5.0)
            call WC3Poc_Say(p, "Marked the original starting point of this contract.")
        endif
    endif
endfunction

function WC3Poc_LedgerClick takes player p, integer i, button clicked returns nothing
    local integer action = 0
    local integer k = 0
    if clicked == null then
        return
    endif
    loop
        exitwhen action >= 16
        if clicked == WC3PocLedgerButton[i * 16 + action] then
            loop
                exitwhen k >= 16
                set WC3PocLedgerButton[i * 16 + k] = null
                set k = k + 1
            endloop
            call DialogDisplay(p, WC3PocLedgerMenu[i], false)
            call WC3Poc_LedgerAction(p, i, action)
            return
        endif
        set action = action + 1
    endloop
endfunction

function WC3Poc_RecordsAdd takes integer i, integer action, string label returns nothing
    set WC3PocRecordsButton[i * 16 + action] = DialogAddButton(WC3PocRecordsMenu[i], label, 0)
endfunction

function WC3Poc_RewardLabel takes integer sponsor, integer choice returns string
    if sponsor == 7 then
        if choice == 1 then
            return "Send 2 rice lots to the offensive campaign"
        endif
        return "Give 2 rice lots to the local public market"
    elseif sponsor == 10 then
        if choice == 2 then
            return "Free Escort bracing (+150 life, +1.5 armor)"
        endif
        return "Free Escort speed rig"
    elseif sponsor == 11 then
        if choice == 3 then
            return "Manila deep hold (+3 lots, -24 speed; 97 gold / 17 lumber)"
        endif
        return "One-time full bond guarantee on embargo return"
    endif
    return ""
endfunction

// The same commendation ledger is used at the physical council or Manila
// yard. A local quote cannot travel to a different visitor or service.
function WC3Poc_RewardVisitReady takes player p, integer i, integer port, boolean yard returns boolean
    local integer site = 0
    local unit prior = null
    local boolean ready = false
    if not WC3PocWorldLive then
        return true
    endif
    set site = WC3PocRewardOriginSite[i]
    if site > 0 and port > 0 and site == WC3PocWorldBoundSite[i] and WC3PocRewardOriginActor[i] != null and WC3PocRewardOriginActor[i] == WC3PocWorldBoundActor[i] and WC3PocWorldPort[site] == port and ((yard and WC3PocWorldRole[site] == WC3PocWorldYard) or (not yard and WC3PocWorldRole[site] == WC3PocWorldCouncil)) then
        set prior = WC3PocPortVisitor[i]
        set ready = WC3Poc_LocalPort(p) == port
        set WC3PocPortVisitor[i] = prior
        set prior = null
    endif
    return ready
endfunction

// The last actual map-selected ship, not the obsolete registry selection,
// determines which commissioned hull can receive a country fitting.
function WC3Poc_RewardMapHullKey takes player p, integer i, integer port, boolean yard returns integer
    local unit hull = WC3PocWorldSelectedShip[i]
    local unit prior = null
    local integer n = 1
    local integer found = 0
    if hull == null or GetOwningPlayer(hull) != p or not WC3Poc_PortVisitorValid(hull) or not WC3Poc_UsesBerth(hull) or (yard and WC3PocRewardOriginActor[i] != hull) then
        set hull = null
        return 0
    endif
    set prior = WC3PocPortVisitor[i]
    if WC3Poc_FindPortMatching(p, hull, port) == port then
        loop
            exitwhen n > 6 or found != 0
            if WC3PocShip[i * 8 + n] == hull then
                set found = i * 8 + n
            endif
            set n = n + 1
        endloop
    endif
    set WC3PocPortVisitor[i] = prior
    set prior = null
    set hull = null
    return found
endfunction

function WC3Poc_RecordsShow takes player p, integer i, integer view, integer page returns nothing
    local integer n = 0
    local integer count = 0
    local integer cell = 0
    local integer skip = (page - 1) * 6
    local string label = ""
    local integer rewardPort = 0
    call DialogClear(WC3PocRecordsMenu[i])
    loop
        exitwhen n >= 16
        set WC3PocRecordsButton[i * 16 + n] = null
        set WC3PocRecordsEntry[i * 16 + n] = 0
        set n = n + 1
    endloop
    set WC3PocRecordsView[i] = view
    set WC3PocRecordsPage[i] = page
    if view != 6 then
        set WC3PocRewardHull[i] = null
        set WC3PocRewardKey[i] = 0
    endif
    if view == 0 then
        call DialogSetMessage(WC3PocRecordsMenu[i], "Routes and next steps")
        call WC3Poc_RecordsAdd(i, 1, "Mark Guangzhou's land approach")
        call WC3Poc_RecordsAdd(i, 2, "Mark Guangzhou's sea berth")
        call WC3Poc_RecordsAdd(i, 3, "Charted destinations")
        call WC3Poc_RecordsAdd(i, 4, "Read local and active opportunities")
        call WC3Poc_RecordsAdd(i, 5, "Dated chronicle")
        call WC3Poc_RecordsAdd(i, 6, "My completed stories")
        call WC3Poc_RecordsAdd(i, 10, "Restore the original camera view")
        call WC3Poc_RecordsAdd(i, 13, "Bulletins, traditions and war maps")
    elseif view == 4 then
        call DialogSetMessage(WC3PocRecordsMenu[i], "Bulletins, traditions and war maps")
        call WC3Poc_RecordsAdd(i, 1, "Read this harbor's gazette")
        call WC3Poc_RecordsAdd(i, 2, "Command and faction service")
        call WC3Poc_RecordsAdd(i, 3, "Original map traditions")
        call WC3Poc_RecordsAdd(i, 4, "Original country rank and privileges")
        call WC3Poc_RecordsAdd(i, 5, "Original campaign milestones")
        call WC3Poc_RecordsAdd(i, 6, "Mark the offensive inland post")
        call WC3Poc_RecordsAdd(i, 7, "Mark the defensive inland post")
    elseif view == 5 then
        set n = WC3Poc_OriginalSponsor(i)
        set rewardPort = WC3Poc_CountryCommendationPort(i, n)
        set WC3PocRewardOriginSite[i] = WC3PocWorldBoundSite[i]
        set WC3PocRewardOriginActor[i] = WC3PocWorldBoundActor[i]
        call DialogSetMessage(WC3PocRecordsMenu[i], "Country commendations")
        call WC3Poc_RecordsAdd(i, 5, "Check rank, privileges and requirements")
        if not WC3PocCountryCommendation[i] and rewardPort > 0 then
            if (n == 7 or n == 10 or n == 11) and WC3Poc_RewardVisitReady(p, i, rewardPort, false) then
                call WC3Poc_RecordsAdd(i, 1, WC3Poc_RewardLabel(n, 0))
                if n == 7 then
                    call WC3Poc_RecordsAdd(i, 2, WC3Poc_RewardLabel(n, 1))
                elseif n == 10 then
                    call WC3Poc_RecordsAdd(i, 3, WC3Poc_RewardLabel(n, 2))
                endif
            endif
            if n == 11 and WC3Poc_RewardVisitReady(p, i, 8, true) then
                call WC3Poc_RecordsAdd(i, 4, WC3Poc_RewardLabel(n, 3))
            endif
        endif
    elseif view == 6 then
        set label = WC3Poc_RewardLabel(WC3PocRewardSponsor[i], WC3PocRewardChoice[i])
        if WC3PocRewardHull[i] != null then
            set label = label + " | " + GetUnitName(WC3PocRewardHull[i])
        endif
        call DialogSetMessage(WC3PocRecordsMenu[i], label)
        call WC3Poc_RecordsAdd(i, 1, "Confirm your only commendation")
        call WC3Poc_RecordsAdd(i, 2, "Cancel and keep the reward available")
    elseif view == 1 then
        set n = 1
        loop
            exitwhen n > WC3PocHistoryCount
            if WC3PocHistoryOutcome[n] != 0 then
                set count = count + 1
            endif
            set n = n + 1
        endloop
        if count == 0 then
            call DialogSetMessage(WC3PocRecordsMenu[i], "No dated milestones have resolved yet.")
        else
            call DialogSetMessage(WC3PocRecordsMenu[i], "Chronicle page " + I2S(page) + "/" + I2S((count + 3) / 4))
            call WC3Poc_RecordsAdd(i, 9, "Read the selected chronicle page")
        endif
        set WC3PocRecordsChroniclePage[i] = page
        if page > 1 then
            call WC3Poc_RecordsAdd(i, 7, "Newer entries")
        endif
        if count > page * 4 then
            call WC3Poc_RecordsAdd(i, 8, "Older entries")
        endif
    else
        set n = 1
        if view == 2 then
            set WC3PocRecordsStoryPage[i] = page
        endif
        loop
            exitwhen (view == 2 and n > WC3PocStoryCount) or (view == 3 and n > WC3PocPortCount)
            set label = ""
            if view == 2 and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] != 0 then
                set label = WC3PocStoryTitle[n]
                if WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] == -1 then
                    set label = label + " [abandoned]"
                else
                    set label = label + " [settled]"
                endif
            elseif view == 3 and WC3PocExploreCharted[i * 32 + n] then
                set label = WC3PocPortName[n]
            endif
            if label != "" then
                set count = count + 1
                if count > skip and count <= skip + 6 then
                    set cell = count - skip
                    set WC3PocRecordsEntry[i * 16 + cell] = n
                    call WC3Poc_RecordsAdd(i, cell, label)
                endif
            endif
            set n = n + 1
        endloop
        if view == 2 then
            if count == 0 then
                set label = "No closed local stories yet."
            else
                set label = "Story results " + I2S(page) + "/" + I2S((count + 5) / 6)
            endif
        elseif count == 0 then
            set label = "No destinations charted yet."
        else
            set label = "Charted destinations"
        endif
        call DialogSetMessage(WC3PocRecordsMenu[i], label)
        if page > 1 then
            call WC3Poc_RecordsAdd(i, 7, "Previous record page")
        endif
        if count > skip + 6 then
            call WC3Poc_RecordsAdd(i, 8, "Next record page")
        endif
    endif
    if view == 5 then
        call WC3Poc_RecordsAdd(i, 0, "Back to the map")
    elseif view == 6 then
        call WC3Poc_RecordsAdd(i, 0, "Country commendations")
    else
        call WC3Poc_RecordsAdd(i, 0, "Back to the logbook")
    endif
    call DialogDisplay(p, WC3PocRecordsMenu[i], true)
endfunction

function WC3Poc_RecordsAction takes player p, integer i, integer action returns nothing
    local integer view = WC3PocRecordsView[i]
    local integer page = WC3PocRecordsPage[i]
    local integer n = WC3PocRecordsEntry[i * 16 + action]
    local integer sponsor = 0
    local integer port = 0
    local integer key = 0
    local integer prior = 0
    if action == 0 and view == 6 then
        call WC3Poc_RecordsShow(p, i, 5, 1)
    elseif action == 0 and view == 5 then
        return
    elseif action == 0 then
        call DialogDisplay(p, WC3PocHarborPanel[i], true)
    elseif view == 0 then
        if action == 1 or action == 2 then
            call WC3Poc_RouteStartingHarbor(p, action == 2)
        elseif action == 3 then
            call WC3Poc_RecordsShow(p, i, 3, 1)
        elseif action == 4 then
            call WC3Poc_NextAction(p, WC3Poc_LocalPort(p))
        elseif action == 5 then
            call WC3Poc_RecordsShow(p, i, 1, IMaxBJ(1, WC3PocRecordsChroniclePage[i]))
        elseif action == 6 then
            call WC3Poc_RecordsShow(p, i, 2, IMaxBJ(1, WC3PocRecordsStoryPage[i]))
        elseif action == 10 then
            call WC3Poc_OriginalCameraReset(p)
        elseif action == 13 then
            call WC3Poc_RecordsShow(p, i, 4, 1)
        endif
    elseif view == 4 then
        if action == 1 then
            call WC3Poc_GazetteRead(p)
        elseif action == 2 then
            call WC3Poc_DoctrineRead(p)
        elseif action == 3 then
            call WC3Poc_LegacyTraditionView(p)
        elseif action == 4 then
            call WC3Poc_CountryRankRead(p)
        elseif action == 5 then
            call WC3Poc_DeedRead(p)
        elseif action == 6 or action == 7 then
            call WC3Poc_RouteInland(p, action == 7)
        endif
    elseif view == 5 then
        if action == 5 then
            call WC3Poc_CountryRankRead(p)
        elseif action >= 1 and action <= 4 then
            set sponsor = WC3Poc_OriginalSponsor(i)
            set port = WC3Poc_CountryCommendationPort(i, sponsor)
            if WC3PocCountryCommendation[i] or port == 0 or (sponsor != 7 and sponsor != 10 and sponsor != 11) or (action != 1 and not ((action == 2 and sponsor == 7) or (action == 3 and sponsor == 10) or (action == 4 and sponsor == 11))) then
                call WC3Poc_Say(p, "Your commendation offer changed. Check your country rank again.")
                return
            endif
            if action == 4 then
                set port = 8
            endif
            if not WC3Poc_RewardVisitReady(p, i, port, action == 4) then
                call WC3Poc_Say(p, "Your commendation offer changed. Check your country rank again.")
                return
            endif
            set WC3PocRewardSponsor[i] = sponsor
            set WC3PocRewardChoice[i] = action - 1
            set WC3PocRewardVisit[i] = port
            set WC3PocRewardKey[i] = 0
            set WC3PocRewardHull[i] = null
            if sponsor == 10 or action == 4 then
                if WC3PocWorldLive then
                    set key = WC3Poc_RewardMapHullKey(p, i, port, action == 4)
                else
                    set key = WC3PocShipSelected[i]
                endif
                if key <= i * 8 or key > i * 8 + 6 or WC3PocShip[key] == null or GetOwningPlayer(WC3PocShip[key]) != p then
                    call WC3Poc_Say(p, "Select your intended ship on the map, then return to claim its commendation.")
                    return
                endif
                set WC3PocRewardKey[i] = key
                set WC3PocRewardHull[i] = WC3PocShip[key]
            endif
            call WC3Poc_RecordsShow(p, i, 6, 1)
        endif
    elseif view == 6 then
        set key = WC3PocRewardKey[i]
        if action == 1 then
            set sponsor = WC3Poc_OriginalSponsor(i)
            set port = WC3Poc_CountryCommendationPort(i, sponsor)
            if WC3PocRewardChoice[i] == 3 and port > 0 then
                set port = 8
            endif
            if sponsor != WC3PocRewardSponsor[i] or port == 0 or port != WC3PocRewardVisit[i] or not WC3Poc_RewardVisitReady(p, i, port, WC3PocRewardChoice[i] == 3) or (key > 0 and (WC3PocRewardHull[i] != WC3PocShip[key] or (WC3PocWorldLive and key != WC3Poc_RewardMapHullKey(p, i, port, WC3PocRewardChoice[i] == 3)) or (not WC3PocWorldLive and key != WC3PocShipSelected[i]))) then
                call WC3Poc_Say(p, "Your commendation offer changed. Check your country rank again.")
            else
                // Keep the public reward handler and its payment rules, but
                // pass the exact map-selected hull through its existing key.
                set prior = WC3PocShipSelected[i]
                if WC3PocWorldLive and key > 0 then
                    set WC3PocShipSelected[i] = key
                endif
                call WC3Poc_CountryCommendation(p, WC3PocRewardChoice[i])
                set WC3PocShipSelected[i] = prior
            endif
        endif
        call WC3Poc_RecordsShow(p, i, 5, 1)
    elseif action == 7 and page > 1 then
        call WC3Poc_RecordsShow(p, i, view, page - 1)
    elseif action == 8 then
        call WC3Poc_RecordsShow(p, i, view, page + 1)
    elseif view == 1 and action == 9 then
        call WC3Poc_HistoryPage(p, page)
    elseif view == 2 and n > 0 and n <= WC3PocStoryCount and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] != 0 then
        call WC3Poc_PortRecordedStory(p, i, n)
    elseif view == 3 and n > 0 and n <= WC3PocPortCount and WC3PocExploreCharted[i * 32 + n] then
        call WC3Poc_RoutePing(p, n, "Charted harbor", null)
    endif
endfunction

function WC3Poc_RecordsClick takes player p, integer i, button clicked returns nothing
    local integer action = 0
    local integer k = 0
    if clicked == null then
        return
    endif
    loop
        exitwhen action >= 16
        if clicked == WC3PocRecordsButton[i * 16 + action] then
            loop
                exitwhen k >= 16
                set WC3PocRecordsButton[i * 16 + k] = null
                set k = k + 1
            endloop
            call DialogDisplay(p, WC3PocRecordsMenu[i], false)
            call WC3Poc_RecordsAction(p, i, action)
            return
        endif
        set action = action + 1
    endloop
endfunction

// These pages are transactions at a physical service, not portable menus.
function WC3Poc_LocalServicePageExpired takes player p, integer i, dialog page returns boolean
    local integer site = 0
    local integer role = 0
    local unit priorVisitor = null
    local boolean expired = false
    if not WC3PocWorldLive or page == null then
        return false
    endif
    if WC3PocWorldBoundVessel[i] != null and (page == WC3PocDockMenu[i] or page == WC3PocGrowthMenu[i] or page == WC3PocPrizeMenu[i]) then
        return WC3Poc_DockBoundSlot(p, i) == 0
    endif
    if WC3PocWorldBoundCompany[i] != null and page == WC3PocCompanyMenu[i] then
        return WC3Poc_CompanyBoundSlot(p, i) == 0
    endif
    set site = WC3PocWorldBoundSite[i]
    set role = WC3PocWorldRole[site]
    if page == WC3PocRecordsMenu[i] then
        if WC3PocRecordsView[i] == 5 or WC3PocRecordsView[i] == 6 then
            if site <= 0 or (role != WC3PocWorldCouncil and role != WC3PocWorldYard) then
                return true
            endif
            return not WC3Poc_RewardVisitReady(p, i, WC3PocWorldPort[site], role == WC3PocWorldYard)
        endif
        return false
    elseif page == WC3PocDiplomacyMenu[i] then
        if site <= 0 or site != WC3PocDiplomacyVisitSite[i] or WC3PocDiplomacyVisitActor[i] == null or WC3PocDiplomacyVisitActor[i] != WC3PocWorldBoundActor[i] then
            return true
        endif
        if WC3PocDiplomacyView[i] == 62 or (WC3PocDiplomacyView[i] == 53 and WC3PocDiplomacyPendingView[i] == 62) then
            set expired = role != WC3PocWorldWharf
        else
            set expired = role != WC3PocWorldCouncil
        endif
    elseif page == WC3PocFreightMenu[i] then
        // Quotes and active freight orders belong to the original wharf
        // visitor; the ship's portable chart is a different page.
        set expired = site <= 0 or role != WC3PocWorldWharf or site != WC3PocFreightWorldSite[i] or WC3PocFreightWorldActor[i] == null or WC3PocFreightWorldActor[i] != WC3PocWorldBoundActor[i] or WC3PocFreightAt[i] != WC3PocWorldPort[site]
    elseif page == WC3PocMarketMenu[i] or page == WC3PocWarehouseMenu[i] then
        set expired = site <= 0 or role != WC3PocWorldWharf
    elseif page == WC3PocCouncilMenu[i] then
        set expired = site <= 0 or role != WC3PocWorldCouncil
    elseif page == WC3PocResearchMenu[i] then
        // Faith services also use the school page at the council.
        set expired = site <= 0 or (role != WC3PocWorldSchool and role != WC3PocWorldCouncil)
    else
        return false
    endif
    if expired then
        return true
    endif
    // LocalPort writes a visitor scratch used by actual transactions.
    // A visual refresh must not rebind it or acquire trade authority.
    set priorVisitor = WC3PocPortVisitor[i]
    set expired = WC3Poc_LocalPort(p) != WC3PocWorldPort[site]
    set WC3PocPortVisitor[i] = priorVisitor
    set priorVisitor = null
    return expired
endfunction

function WC3Poc_PanelRoute takes player p, dialog source, button pressed returns nothing
    local integer i = GetPlayerId(p)
    local integer mode = 0
    if i < 0 or i >= 12 then
        set p = null
        return
    endif
    // Before the next refresh tick, a stale quote must not dispatch.
    if WC3Poc_LocalServicePageExpired(p, i, source) then
        call DialogDisplay(p, source, false)
        set p = null
        return
    endif
    if source != null and source == WC3PocWorldContextPage[i] and WC3PocWorldRouteHook != null then
        set WC3PocWorldDispatchPlayer = p
        set WC3PocWorldDispatchButton = pressed
        call TriggerExecute(WC3PocWorldRouteHook)
        set WC3PocWorldDispatchButton = null
        set WC3PocWorldDispatchPlayer = null
        set p = null
        return
    endif
    if source != null and source == WC3PocLedgerMenu[i] then
        call WC3Poc_LedgerClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocOldClueMenu[i] then
        call WC3Poc_OldClueClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocRecordsMenu[i] then
        call WC3Poc_RecordsClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocGrowthMenu[i] then
        call WC3Poc_GrowthClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocPrizeMenu[i] then
        call WC3Poc_PrizeMenuClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocAccessoryMenu[i] then
        call WC3Poc_AccessoryClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocCrewMenu[i] then
        call WC3Poc_CrewMenuClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocChartMenu[i] then
        call WC3Poc_ChartMenuClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocDiplomacyMenu[i] then
        call WC3Poc_DiplomacyClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocCouncilMenu[i] then
        call WC3Poc_CouncilMenuClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocResearchMenu[i] then
        call WC3Poc_ResearchMenuClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocCompanyMenu[i] then
        call WC3Poc_CompanyMenuClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocDockMenu[i] then
        call WC3Poc_DockClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocWarehouseMenu[i] then
        call WC3Poc_WarehouseMenuClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocFreightMenu[i] then
        call WC3Poc_FreightMenuClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocStoryMenu[i] then
        call WC3Poc_StoryMenuClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocMarketMenu[i] then
        call WC3Poc_MarketMenuClick(p, i, pressed)
        set p = null
        return
    endif
    set mode = WC3Poc_PanelMode(i, source, pressed)
    if (mode >= 0 and mode <= 2) or mode == 4 or mode == 5 or (mode >= 8 and mode <= 13) then
        call DialogDisplay(p, source, false)
        if mode >= 0 and mode <= 2 then
            call WC3Poc_Logbook(p, mode)
        elseif mode == 4 then
            call WC3Poc_RecordsShow(p, i, 0, 1)
        elseif mode == 8 then
            call DialogDisplay(p, WC3PocLogbookDetails[i], true)
        elseif mode == 9 then
            call WC3Poc_FinanceStatement(p)
        elseif mode == 10 then
            call WC3Poc_RecordsShow(p, i, 1, IMaxBJ(1, WC3PocRecordsChroniclePage[i]))
        elseif mode == 11 then
            call WC3Poc_RecordsShow(p, i, 2, IMaxBJ(1, WC3PocRecordsStoryPage[i]))
        elseif mode == 12 then
            call DialogDisplay(p, WC3PocHarborPanel[i], true)
        endif
    endif
    set p = null
endfunction

// Same synchronized, button-handle-based handlers as the original panel.
function WC3Poc_PanelClick takes nothing returns nothing
    call WC3Poc_PanelRoute(GetTriggerPlayer(), GetClickedDialog(), GetClickedButton())
endfunction

function WC3Poc_UiFrameClick takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer n = WC3Poc_UiFindButton(i, BlzGetTriggerFrame())
    local dialog current = null
    local integer count = 0
    if n < 0 then
        set p = null
        return
    endif
    set current = WC3PocUiPage[i]
    if n == 12 then
        call WC3Poc_UiDismiss(p)
    elseif n == 10 and WC3PocUiOffset[i] > 0 then
        set WC3PocUiOffset[i] = IMaxBJ(0, WC3PocUiOffset[i] - 10)
        call WC3Poc_UiRender(p, i)
    elseif n == 11 then
        set count = LoadInteger(WC3PocUiMetadata, GetHandleId(current), 0)
        if WC3PocUiOffset[i] + 10 < count then
            set WC3PocUiOffset[i] = WC3PocUiOffset[i] + 10
            call WC3Poc_UiRender(p, i)
        endif
    elseif n < 10 and WC3PocUiAssigned[i * 16 + n] != null then
        call WC3Poc_PanelRoute(p, current, WC3PocUiAssigned[i * 16 + n])
    endif
    set current = null
    set p = null
endfunction

function WC3Poc_UiEscape takes nothing returns nothing
    call WC3Poc_UiDismiss(GetTriggerPlayer())
endfunction

// Frames are siblings of the normal game UI. Remove all partial siblings
// and their input registrations if initialization cannot finish.
function WC3Poc_UiBootAbort takes trigger pressed, trigger escape returns nothing
    local integer n = 0
    if pressed != null then
        call DestroyTrigger(pressed)
    endif
    if escape != null then
        call DestroyTrigger(escape)
    endif
    loop
        exitwhen n >= 32
        if WC3PocUiButton[n] != null then
            call BlzDestroyFrame(WC3PocUiButton[n])
            set WC3PocUiButton[n] = null
        endif
        set n = n + 1
    endloop
    if WC3PocUiCover != null then
        call BlzDestroyFrame(WC3PocUiCover)
        set WC3PocUiCover = null
    endif
    if WC3PocUiHeading != null then
        call BlzDestroyFrame(WC3PocUiHeading)
        set WC3PocUiHeading = null
    endif
endfunction

function WC3Poc_UiInit takes nothing returns nothing
    local framehandle origin = BlzGetOriginFrame(ORIGIN_FRAME_GAME_UI, 0)
    local trigger pressed = CreateTrigger()
    local trigger escape = CreateTrigger()
    local framehandle row = null
    local integer bank = 0
    local integer n = 0
    local integer i = 0
    set WC3PocUiMetadata = InitHashtable()
    if origin == null or pressed == null or escape == null then
        call WC3Poc_UiBootAbort(pressed, escape)
        set pressed = null
        set escape = null
        return
    endif
    set WC3PocUiHeading = BlzCreateFrameByType("TEXT", "HarborPanelTitle", origin, "", 0)
    if WC3PocUiHeading == null then
        call WC3Poc_UiBootAbort(pressed, escape)
        set origin = null
        set pressed = null
        set escape = null
        return
    endif
    call BlzFrameSetAbsPoint(WC3PocUiHeading, FRAMEPOINT_TOPRIGHT, 0.779, 0.469)
    call BlzFrameSetSize(WC3PocUiHeading, 0.287, 0.055)
    call BlzFrameSetScale(WC3PocUiHeading, 0.9)
    call BlzFrameSetVisible(WC3PocUiHeading, false)
    set WC3PocUiCover = BlzCreateFrameByType("BACKDROP", "HarborPanelCover", origin, "", 0)
    if WC3PocUiCover == null then
        call WC3Poc_UiBootAbort(pressed, escape)
        set origin = null
        set pressed = null
        set escape = null
        return
    endif
    call BlzFrameSetAbsPoint(WC3PocUiCover, FRAMEPOINT_TOPRIGHT, 0.786, 0.477)
    call BlzFrameSetSize(WC3PocUiCover, 0.302, 0.382)
    call BlzFrameSetTexture(WC3PocUiCover, "UI\\Widgets\\EscMenu\\Human\\human-options-menu-background.blp", 0, true)
    call BlzFrameSetEnable(WC3PocUiCover, false)
    call BlzFrameSetLevel(WC3PocUiCover, 0)
    call BlzFrameSetLevel(WC3PocUiHeading, 2)
    call BlzFrameSetVisible(WC3PocUiCover, false)
    loop
        exitwhen bank >= 2
        set n = 0
        loop
            exitwhen n >= 13
            set row = BlzCreateFrame("ScriptDialogButton", origin, 0, 50 + bank * 16 + n)
            if row == null then
                call WC3Poc_UiBootAbort(pressed, escape)
                set origin = null
                set pressed = null
                set escape = null
                return
            endif
            set WC3PocUiButton[bank * 16 + n] = row
            if n < 10 then
                call BlzFrameSetAbsPoint(row, FRAMEPOINT_TOPRIGHT, 0.780, 0.413 - I2R(n) * 0.027)
                call BlzFrameSetSize(row, 0.290, 0.027)
                call BlzFrameSetScale(row, 0.85)
            else
                call BlzFrameSetAbsPoint(row, FRAMEPOINT_TOPRIGHT, 0.585 + I2R(n - 10) * 0.096, 0.140)
                call BlzFrameSetSize(row, 0.092, 0.026)
                if n == 10 then
                    call BlzFrameSetText(row, "Previous controls")
                elseif n == 11 then
                    call BlzFrameSetText(row, "More controls")
                else
                    call BlzFrameSetText(row, "Close harbor panel")
                endif
            endif
            call BlzFrameSetLevel(row, 3)
            call BlzFrameSetVisible(row, false)
            if BlzTriggerRegisterFrameEvent(pressed, row, FRAMEEVENT_CONTROL_CLICK) == null then
                call WC3Poc_UiBootAbort(pressed, escape)
                set row = null
                set origin = null
                set pressed = null
                set escape = null
                return
            endif
            set n = n + 1
        endloop
        set bank = bank + 1
    endloop
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            if BlzTriggerRegisterPlayerKeyEvent(escape, Player(i), OSKEY_ESCAPE, 0, true) == null then
                call WC3Poc_UiBootAbort(pressed, escape)
                set row = null
                set origin = null
                set pressed = null
                set escape = null
                return
            endif
        endif
        set i = i + 1
    endloop
    if TriggerAddAction(pressed, function WC3Poc_UiFrameClick) == null or TriggerAddAction(escape, function WC3Poc_UiEscape) == null then
        call WC3Poc_UiBootAbort(pressed, escape)
    endif
    set row = null
    set origin = null
    set pressed = null
    set escape = null
endfunction

function WC3Poc_PanelOpen takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    if i >= 0 and i < 12 and WC3PocHarborPanel[i] != null then
        set WC3PocWorldBoundSite[i] = 0
        set WC3PocWorldBoundActor[i] = null
        set WC3PocWorldBoundVessel[i] = null
        set WC3PocWorldBoundCompany[i] = null
        call DialogDisplay(p, WC3PocHarborPanel[i], true)
    endif
    set p = null
endfunction

function WC3Poc_HarborButtonClick takes nothing returns nothing
    if WC3PocHarborButton != null and BlzGetTriggerFrame() == WC3PocHarborButton then
        if WC3PocUiPage[GetPlayerId(GetTriggerPlayer())] != null then
            call WC3Poc_UiDismiss(GetTriggerPlayer())
        else
            call WC3Poc_PanelOpen()
        endif
    endif
endfunction

function WC3Poc_HarborOption takes integer key, integer mode, dialog source, string label, integer hotkey returns nothing
    set WC3PocHarborOptionDialog[key + mode] = source
    set WC3PocHarborPanelOption[key + mode] = DialogAddButton(source, label, hotkey)
endfunction

function WC3Poc_PanelInit takes nothing returns nothing
    local trigger click = CreateTrigger()
    local trigger chat = CreateTrigger()
    local trigger buttonClick = null
    local dialog picker = null
    local dialog details = null
    local dialog market = null
    local dialog stories = null
    local dialog freight = null
    local dialog warehouse = null
    local dialog dock = null
    local dialog companies = null
    local dialog research = null
    local dialog council = null
    local dialog diplomacy = null
    local integer i = 0
    local integer key = 0
    call WC3Poc_UiInit()
    call WC3Poc_InvViewInit()
    set WC3PocOriginalClueHook = CreateTrigger()
    call TriggerAddAction(WC3PocOriginalClueHook, function WC3Poc_OldClueAtEncounter)
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            set key = i * 32
            set picker = DialogCreate()
            set details = DialogCreate()
            set WC3PocHarborPanel[i] = picker
            set WC3PocLogbookDetails[i] = details
            call DialogSetMessage(picker, "Harbor Trials | Captain's logbook")
            call DialogSetMessage(details, "Harbor Trials | Personal records")
            call WC3Poc_HarborOption(key, 0, picker, "Harbor overview", 79)
            call WC3Poc_HarborOption(key, 1, picker, "Fleet and companies", 70)
            call WC3Poc_HarborOption(key, 2, picker, "Ports and charters", 80)
            call WC3Poc_HarborOption(key, 4, picker, "What can I do here?", 78)
            call WC3Poc_HarborOption(key, 8, picker, "History, accounts and journal", 72)
            call WC3Poc_HarborOption(key, 5, picker, "Back to the map", 27)





            call WC3Poc_HarborOption(key, 9, details, "Bank and treasury statement", 66)
            call WC3Poc_HarborOption(key, 10, details, "Dated chronicle", 72)
            call WC3Poc_HarborOption(key, 11, details, "My completed stories", 74)
            call WC3Poc_HarborOption(key, 12, details, "Back to the logbook", 76)
            call WC3Poc_HarborOption(key, 13, details, "Back to the map", 27)
            call TriggerRegisterDialogEvent(click, details)
            call TriggerRegisterDialogEvent(click, picker)
            set WC3PocLedgerMenu[i] = DialogCreate()
            call TriggerRegisterDialogEvent(click, WC3PocLedgerMenu[i])
            set WC3PocOldClueMenu[i] = DialogCreate()
            call TriggerRegisterDialogEvent(click, WC3PocOldClueMenu[i])
            set WC3PocRecordsMenu[i] = DialogCreate()
            call TriggerRegisterDialogEvent(click, WC3PocRecordsMenu[i])
            set WC3PocGrowthMenu[i] = DialogCreate()
            call TriggerRegisterDialogEvent(click, WC3PocGrowthMenu[i])
            set WC3PocPrizeMenu[i] = DialogCreate()
            call TriggerRegisterDialogEvent(click, WC3PocPrizeMenu[i])
            set WC3PocAccessoryMenu[i] = DialogCreate()
            call TriggerRegisterDialogEvent(click, WC3PocAccessoryMenu[i])
            set WC3PocCrewMenu[i] = DialogCreate()
            call TriggerRegisterDialogEvent(click, WC3PocCrewMenu[i])
            set WC3PocChartMenu[i] = DialogCreate()
            call TriggerRegisterDialogEvent(click, WC3PocChartMenu[i])
            set market = DialogCreate()
            set WC3PocMarketMenu[i] = market
            call TriggerRegisterDialogEvent(click, market)
            set stories = DialogCreate()
            set WC3PocStoryMenu[i] = stories
            call TriggerRegisterDialogEvent(click, stories)
            set freight = DialogCreate()
            set WC3PocFreightMenu[i] = freight
            call TriggerRegisterDialogEvent(click, freight)
            set warehouse = DialogCreate()
            set WC3PocWarehouseMenu[i] = warehouse
            call TriggerRegisterDialogEvent(click, warehouse)
            set dock = DialogCreate()
            set WC3PocDockMenu[i] = dock
            call TriggerRegisterDialogEvent(click, dock)
            set companies = DialogCreate()
            set WC3PocCompanyMenu[i] = companies
            call TriggerRegisterDialogEvent(click, companies)
            set research = DialogCreate()
            set WC3PocResearchMenu[i] = research
            call TriggerRegisterDialogEvent(click, research)
            set council = DialogCreate()
            set WC3PocCouncilMenu[i] = council
            call TriggerRegisterDialogEvent(click, council)
            set diplomacy = DialogCreate()
            set WC3PocDiplomacyMenu[i] = diplomacy
            call TriggerRegisterDialogEvent(click, diplomacy)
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
        call BlzFrameSetText(WC3PocHarborButton, "Captain's logbook")
        set buttonClick = CreateTrigger()
        call BlzTriggerRegisterFrameEvent(buttonClick, WC3PocHarborButton, FRAMEEVENT_CONTROL_CLICK)
        call TriggerAddAction(buttonClick, function WC3Poc_HarborButtonClick)
    endif
    set buttonClick = null
    set picker = null
    set details = null
    set market = null
    set stories = null
    set freight = null
    set warehouse = null
    set dock = null
    set companies = null
    set research = null
    set council = null
    set diplomacy = null
    set click = null
    set chat = null
endfunction
