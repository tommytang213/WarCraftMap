function WC3Poc_DropCargo takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer g = 1
    if WC3PocCargoUsed[i] <= 0 then
        return
    endif
    loop
        exitwhen g > WC3PocMarketGoods
        if WC3PocCargo[i * 16 + g] > 0 then
            call WC3Poc_LotUse(p, i, g, WC3PocCargo[i * 16 + g], 0, 0)
        endif
        set WC3PocCargo[i * 16 + g] = 0
        set g = g + 1
    endloop
    set WC3PocCargoUsed[i] = 0
    set WC3PocCarrier[i] = null
    call WC3Poc_Say(p, "Carrier lost. Its trading cargo is lost with it.")
endfunction

// Only original trade goods take up freight space. Never move a physical
// good or reserve a quest item: the legacy cargo and shops stay authoritative.
function WC3Poc_OriginalShipPhysicalLots takes unit carrier returns integer
    local integer slot = 0
    local integer g = 0
    local integer raw = 0
    local integer used = 0
    local integer size = 0
    local item cargo = null
    if carrier == null or not WC3Poc_UsesBerth(carrier) then
        return 0
    endif
    set size = UnitInventorySize(carrier)
    loop
        exitwhen slot >= size or slot >= 6
        set cargo = UnitItemInSlot(carrier, slot)
        if cargo != null then
            set raw = GetItemTypeId(cargo)
            set g = 0
            loop
                exitwhen g > 26 or raw == 0
                if raw == udg_WuPingLeiXing[g] then
                    set used = used + 1
                    exitwhen true
                endif
                set g = g + 1
            endloop
        endif
        set slot = slot + 1
    endloop
    set cargo = null
    return used
endfunction

function WC3Poc_HoldCapacity takes integer i, unit carrier returns integer
    local integer n = i * 8 + 1
    local integer extra = 0
    local integer physical = 0
    if carrier != null and GetOwningPlayer(carrier) == Player(i) and GetUnitTypeId(carrier) != 0 and GetWidgetLife(carrier) > 0.405 then
        // Every eligible hull shares its actual physical trade goods with
        // the freight allocation. Never unload goods or erase a booked lot.
        set physical = WC3Poc_OriginalShipPhysicalLots(carrier)
        loop
            exitwhen n > i * 8 + 6
            if WC3PocShip[n] == carrier then
                if WC3PocShipClass[n] != 3 then
                    return 12 - physical
                endif
                if WC3PocShipMerchantFit[n] == 1 then
                    set extra = 3
                endif
                if WC3PocShipVariant[n] == 4 then
                    return 22 + extra - physical
                endif
                return 16 + extra - physical
            endif
            set n = n + 1
        endloop
        return 12 - physical
    endif
    return 12
endfunction

function WC3Poc_MarketPort takes player p returns integer
    local integer i = GetPlayerId(p)
    local unit u = WC3PocCarrier[i]
    if WC3PocCargoUsed[i] > 0 and (u == null or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or GetOwningPlayer(u) != p) then
        call WC3Poc_DropCargo(p)
    endif
    set u = WC3PocPreferredCarrier[i]
    if u != null and (GetOwningPlayer(u) != p or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405) then
        set WC3PocPreferredCarrier[i] = null
    endif
    set u = null
    if WC3PocCargoUsed[i] > 0 then
        return WC3Poc_FindPort(p, WC3PocCarrier[i])
    endif
    return WC3Poc_FindPort(p, WC3PocPreferredCarrier[i])
endfunction

// Preview goods and freight without discarding inventory or changing the preferred carrier.
function WC3Poc_MarketPeekPort takes player p returns integer
    local integer i = GetPlayerId(p)
    local unit u = WC3PocCarrier[i]
    local integer port = 0
    if WC3PocCargoUsed[i] > 0 and u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and GetOwningPlayer(u) == p then
        set port = WC3Poc_FindPort(p, u)
    else
        set u = WC3PocPreferredCarrier[i]
        if u != null and (GetOwningPlayer(u) != p or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405) then
            set u = null
        endif
        set port = WC3Poc_FindPort(p, u)
    endif
    set u = null
    return port
endfunction

function WC3Poc_MarketDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer i = 0
    loop
        exitwhen i >= 12
        if WC3PocCarrier[i] == u then
            call WC3Poc_DropCargo(Player(i))
            exitwhen true
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

// Each single-lot movement changes at most one price step. This common
// component moves both quotes without inverting their spread.
function WC3Poc_MarketPressureAtLevels takes integer port, integer k, integer stock, integer wanted returns integer
    local integer cap = WC3PocOfferCap[k]
    local integer need = WC3PocDemandCap[k]
    local integer step = 0
    if cap >= 4 and stock <= cap / 4 then
        set step = 2
    elseif cap > 0 and stock <= cap / 2 then
        set step = 1
    endif
    if need >= 3 and wanted <= need / 3 then
        set step = step - 1
    endif
    if WC3PocPoliticalPressure[port] >= 5 then
        set step = step + 1
    endif
    return step
endfunction

function WC3Poc_MarketPressureAtStock takes integer port, integer k, integer stock returns integer
    return WC3Poc_MarketPressureAtLevels(port, k, stock, WC3PocMarketDemand[k])
endfunction

function WC3Poc_MarketPressure takes integer port, integer k returns integer
    return WC3Poc_MarketPressureAtStock(port, k, WC3PocMarketOffer[k])
endfunction

function WC3Poc_BuyPriceAtLevels takes integer i, integer port, integer k, integer stock, integer wanted returns integer
    local integer base = WC3PocOfferPrice[k] + WC3PocGazetteAskNow[k] + WC3Poc_MarketPressureAtLevels(port, k, stock, wanted) - IMaxBJ(WC3Poc_AccordTariff(i, port), WC3Poc_RecognitionTariff(i, port))
    local integer rep = WC3PocPortRespect[i * 32 + port]
    if WC3PocPiracyRiskUntil[port] > WC3PocCouncilRounds then
        set base = base + 1
    endif
    if rep >= 8 then
        return IMaxBJ(3, base - 2)
    elseif rep <= -4 then
        return IMaxBJ(3, base + 2)
    endif
    return IMaxBJ(3, base)
endfunction

function WC3Poc_BuyPriceAtStock takes integer i, integer port, integer k, integer stock returns integer
    return WC3Poc_BuyPriceAtLevels(i, port, k, stock, WC3PocMarketDemand[k])
endfunction

function WC3Poc_BuyPrice takes integer i, integer port, integer k returns integer
    return WC3Poc_BuyPriceAtStock(i, port, k, WC3PocMarketOffer[k])
endfunction

// Quote without touching stock or credit. New events or another buyer
// can change it before payment, just like the posted single-lot quote.
function WC3Poc_MarketLotEstimate takes integer i, integer port, integer good, integer lots returns integer
    local integer k = port * 16 + good
    local integer stock = WC3PocMarketOffer[k]
    local integer total = 0
    if lots < 1 or good < 1 or good > WC3PocMarketGoods or port < 1 or lots > stock then
        return -1
    endif
    loop
        exitwhen lots == 0
        set total = total + WC3Poc_BuyPriceAtStock(i, port, k, stock)
        set stock = stock - 1
        set lots = lots - 1
    endloop
    return total
endfunction

function WC3Poc_BidAtDemand takes integer i, integer port, integer k, integer wanted returns integer
    local integer base = WC3PocBidPrice[k] + WC3PocGazetteBidNow[k] + WC3Poc_MarketPressureAtLevels(port, k, WC3PocMarketOffer[k], wanted)
    if WC3PocPiracyRiskUntil[port] > WC3PocCouncilRounds then
        set base = base - 1
    endif
    if WC3PocPortRespect[i * 32 + port] >= 8 then
        set base = base + 1
    endif
    // A 2-gold spread survives the immediate 1-step change after a purchase.
    return IMaxBJ(1, IMinBJ(base, WC3Poc_BuyPriceAtLevels(i, port, k, WC3PocMarketOffer[k], wanted) - 2))
endfunction

function WC3Poc_Bid takes integer i, integer port, integer k returns integer
    return WC3Poc_BidAtDemand(i, port, k, WC3PocMarketDemand[k])
endfunction

function WC3Poc_Trade takes player p, integer port, integer good, boolean buy returns nothing
    local integer i = GetPlayerId(p)
    local integer k = port * 16 + good
    local integer cargo = i * 16 + good
    local integer price = 0
    local integer dispatch = WC3PocDispatchActive[i]
    local integer reserved = 0
    local unit carrier = WC3PocCarrier[i]
    if dispatch != 0 and WC3PocDispatchGood[dispatch] == good then
        set reserved = WC3PocDispatchLots[dispatch]
    endif
    if port == 0 or good <= 0 or good > WC3PocMarketGoods then
        call WC3Poc_Say(p, "Bring a traveler or ship to the harbor wharf to see the market offers.")
        set carrier = null
        return
    endif
    if not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, port))
        set carrier = null
        return
    endif
    if buy then
        if WC3PocCargoUsed[i] == 0 then
            set carrier = WC3PocPortVisitor[i]
        endif
        set price = WC3Poc_BuyPrice(i, port, k)
        if WC3PocMarketOffer[k] <= 0 then
            call WC3Poc_Say(p, "Sold out for now. No charge.")
        elseif WC3PocCargoUsed[i] >= WC3Poc_HoldCapacity(i, carrier) then
            call WC3Poc_Say(p, "This carrier is full. Sell or store some cargo before buying.")
        elseif not WC3Poc_StoryCost(p, price, 0) then
            call WC3Poc_Say(p, "Not enough gold. Nothing changed.")
        else
            if WC3PocCargoUsed[i] == 0 then
                set WC3PocCarrier[i] = WC3PocPortVisitor[i]
            endif
            call WC3Poc_LotAdd(i, good, price, port)
            set WC3PocMarketOffer[k] = WC3PocMarketOffer[k] - 1
            set WC3PocCargo[cargo] = WC3PocCargo[cargo] + 1
            set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] + 1
            call WC3Poc_CommonwealthTradeRevenue(i, port, price)
            call WC3Poc_Say(p, "Bought 1 lot of " + WC3PocGoodName[good] + " for " + I2S(price) + " gold.")
        endif
    elseif WC3PocCargo[cargo] <= 0 then
        call WC3Poc_Say(p, "You have no cargo of that kind.")
    elseif WC3PocCargo[cargo] <= reserved then
        call WC3Poc_Say(p, "Those lots are reserved for your active dispatch.")
    elseif WC3PocLotIllicit[WC3Poc_LotBase(i, good) + reserved] then
        call WC3Poc_Say(p, "The oldest unreserved lot is marked contraband. Fence it at Wenzhou or Hue rather than selling it here.")
    elseif WC3PocMarketDemand[k] <= 0 then
        call WC3Poc_Say(p, "This market is not buying that good right now.")
    else
        set price = WC3Poc_Bid(i, port, k)
        call WC3Poc_LotUseRange(p, i, good, reserved, 1, port, price)
        set WC3PocMarketDemand[k] = WC3PocMarketDemand[k] - 1
        set WC3PocCargo[cargo] = WC3PocCargo[cargo] - 1
        set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] - 1
        if WC3PocCargoUsed[i] == 0 then
            set WC3PocCarrier[i] = null
        endif
        call WC3Poc_StoryCost(p, -price, 0)
        call WC3Poc_Say(p, "Sold 1 lot of " + WC3PocGoodName[good] + " for " + I2S(price) + " gold.")
    endif
    set carrier = null
endfunction

function WC3Poc_FencePrice takes player p, integer i, integer port returns integer
    local integer price = IMaxBJ(1, WC3Poc_Bid(i, port, port * 16 + 4) / 2)
    if WC3Poc_HavenMemberAt(p, i, port) then
        return price + 1
    endif
    return price
endfunction

function WC3Poc_FenceSale takes player p, integer i, integer port returns nothing
    local integer sailcloth = i * 16 + 4
    local integer k = port * 16 + 4
    local integer dispatch = WC3PocDispatchActive[i]
    local integer reserved = 0
    local integer price = 0
    local unit carrier = WC3PocCarrier[i]
    if dispatch != 0 and WC3PocDispatchGood[dispatch] == 4 then
        set reserved = WC3PocDispatchLots[dispatch]
    endif
    if not WC3Poc_HavenSite(port) or WC3PocPirateInfamy[i] < 3 or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Fences at Wenzhou and Hue deal with captains of at least 3 infamy and only while you have access to the harbor.")
    elseif carrier == null or WC3Poc_FindPortMatching(p, carrier, port) != port or WC3PocCargo[sailcloth] <= reserved or not WC3PocLotIllicit[WC3Poc_LotBase(i, 4) + reserved] then
        call WC3Poc_Say(p, "Bring your exact carrier; its oldest unreserved Sailcloth lot must be marked contraband.")
    elseif WC3PocMarketDemand[k] <= 0 then
        call WC3Poc_Say(p, "The fence cannot buy more Sailcloth right now.")
    else
        set price = WC3Poc_FencePrice(p, i, port)
        if not WC3Poc_StoryCost(p, -price, 0) then
            set carrier = null
            return
        endif
        set WC3PocPiratePrizeProceeds[i] = WC3PocPiratePrizeProceeds[i] + price
        call WC3Poc_LotUseRange(p, i, 4, reserved, 1, 0, 0)
        set WC3PocMarketDemand[k] = WC3PocMarketDemand[k] - 1
        set WC3PocCargo[sailcloth] = WC3PocCargo[sailcloth] - 1
        set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] - 1
        if WC3PocCargoUsed[i] == 0 then
            set WC3PocCarrier[i] = null
        endif
        call WC3Poc_Say(p, "Fenced 1 Sailcloth. No merchant profit credit or standing. Gold paid: " + I2S(price) + ".")
    endif
    set carrier = null
endfunction

function WC3Poc_Manifest takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer freight = WC3PocDispatchActive[i]
    local integer reserved = 0
    local integer good = 1
    local integer n = 0
    local integer base = 0
    local integer origin = 0
    local string where = ""
    local string note = ""
    local unit carrier = WC3PocCarrier[i]
    if carrier == null or WC3PocCargoUsed[i] <= 0 or GetOwningPlayer(carrier) != p or GetUnitTypeId(carrier) == 0 or GetWidgetLife(carrier) <= 0.405 then
        call WC3Poc_Say(p, "No living carrier with cargo to inspect.")
    else
        call WC3Poc_Say(p, "Cargo manifest for " + GetUnitName(carrier) + " (" + I2S(WC3PocCargoUsed[i]) + " lots).")
        loop
            exitwhen good > WC3PocMarketGoods
            set base = WC3Poc_LotBase(i, good)
            set n = 0
            set reserved = 0
            if freight != 0 and WC3PocDispatchGood[freight] == good then
                set reserved = WC3PocDispatchLots[freight]
            endif
            loop
                exitwhen n >= WC3PocCargo[i * 16 + good]
                set origin = WC3PocLotOrigin[base + n]
                set where = "not purchased at a recorded market"
                if origin > 0 and origin <= WC3PocPortCount then
                    set where = WC3PocPortName[origin]
                endif
                set note = ""
                if WC3PocLotIllicit[base + n] then
                    set note = " [contraband]"
                elseif n < reserved then
                    set note = " [freight bond]"
                endif
                call WC3Poc_Say(p, WC3PocGoodName[good] + " " + I2S(n + 1) + ": " + where + " | purchase cost: " + I2S(WC3PocLotBasis[base + n]) + note)
                set n = n + 1
            endloop
            set good = good + 1
        endloop
    endif
    set carrier = null
endfunction

function WC3Poc_MarketSelectHull takes player p returns nothing
    local integer i = GetPlayerId(p)
    local unit ship = WC3PocCivicWoodActor[i]
    local integer port = 0
    if WC3PocCargoUsed[i] > 0 or WC3PocDispatchActive[i] != 0 then
        call WC3Poc_Say(p, "Unload or transfer your current ledger cargo before choosing another hull.")
    elseif WC3PocCivicSelectionCount[i] != 1 or ship == null or GetOwningPlayer(ship) != p or GetUnitTypeId(ship) == 0 or not WC3Poc_UsesBerth(ship) then
        call WC3Poc_Say(p, "Select one owned sailing hull at its water berth. Existing physical cargo stays aboard.")
    else
        set port = WC3Poc_FindPort(p, ship)
        if port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) then
            call WC3Poc_Say(p, "The selected hull must be alive and at an open water berth.")
        else
            set WC3PocPreferredCarrier[i] = ship
            call WC3Poc_Say(p, "Next ledger cargo will be loaded onto " + GetUnitName(ship) + ". No items or money moved.")
        endif
    endif
    set ship = null
endfunction

// Report only that captain's past observations, not live remote prices.
function WC3Poc_MarketNotes takes player p, integer good returns nothing
    local integer i = GetPlayerId(p)
    local integer port = 1
    local integer key = 0
    local integer shown = 0
    if good < 1 or good > WC3PocMarketGoods then
        return
    endif
    if WC3PocMerchantScore[i] < 6 then
        call WC3Poc_Say(p, "Price notes need 6 merchant standing.")
        return
    endif
    call WC3Poc_Say(p, "Recorded bids, not live quotes: " + WC3PocGoodName[good] + ".")
    loop
        exitwhen port > WC3PocPortCount
        set key = WC3Poc_QuoteKey(i, port, good)
        if WC3PocMerchantLastPrice[key] > 0 then
            set shown = shown + 1
            call WC3Poc_Say(p, WC3PocPortName[port] + " | recorded bid " + I2S(WC3PocMerchantLastPrice[key]) + " | rounds ago: " + I2S(IMaxBJ(0, WC3PocCouncilRounds - WC3PocMerchantLastRound[key])) + ".")
        endif
        set port = port + 1
    endloop
    if shown == 0 then
        call WC3Poc_Say(p, "No past quotes for that good. Open the market at a harbor to record its current prices.")
    endif
endfunction

// Preview only the exact next sale; the offset matches the bonded prefix in Trade.
function WC3Poc_MarketMargin takes player p, integer good returns nothing
    local integer i = GetPlayerId(p)
    local integer port = 0
    local integer key = 0
    local integer reserved = 0
    local integer slot = 0
    local integer bid = 0
    local integer basis = 0
    local integer dispatch = WC3PocDispatchActive[i]
    local unit carrier = WC3PocCarrier[i]
    if good < 1 or good > WC3PocMarketGoods then
        set carrier = null
        return
    endif
    if carrier == null or GetOwningPlayer(carrier) != p or GetUnitTypeId(carrier) == 0 or GetWidgetLife(carrier) <= 0.405 then
        call WC3Poc_Say(p, "No living carrier with cargo to inspect.")
        set carrier = null
        return
    endif
    set port = WC3Poc_FindPort(p, carrier)
    if dispatch != 0 and WC3PocDispatchGood[dispatch] == good then
        set reserved = WC3PocDispatchLots[dispatch]
    endif
    set key = port * 16 + good
    set slot = WC3Poc_LotBase(i, good) + reserved
    if port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocMarketDemand[key] <= 0 or not WC3Poc_LawfulCargoAt(i, good, reserved) then
        call WC3Poc_Say(p, "No eligible next sale here. Bring a lawful, unreserved lot on its carrier to an open market with demand.")
    else
        set bid = WC3Poc_Bid(i, port, key)
        set basis = WC3PocLotBasis[slot]
        if basis > 0 and WC3PocLotOrigin[slot] > 0 then
            call WC3Poc_Say(p, "Next sale preview | bid: " + I2S(bid) + " | original cost: " + I2S(basis) + " | net gold: " + I2S(bid - basis) + ". No lot sold.")
        else
            call WC3Poc_Say(p, "Next sale preview | bid: " + I2S(bid) + " | no recorded purchase cost. No lot sold.")
        endif
    endif
    set carrier = null
endfunction

function WC3Poc_MarketChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string cmd = GetEventPlayerChatString()
    local integer port = 0
    local integer g = 0
    local integer k = 0
    local integer observed = 0
    local integer bid = 0
    local integer note = 0
    local string trend = ""
    if cmd == "-market manifest" then
        call WC3Poc_Manifest(p)
        call WC3Poc_Say(p, "Use -market margin N to preview the next unreserved lot's sale at this port.")
    elseif cmd == "-market select" then
        call WC3Poc_MarketSelectHull(p)
    elseif cmd == "-market cargo" then
        set port = WC3Poc_MarketPort(p)
        if WC3PocCarrier[i] != null then
            call WC3Poc_Say(p, "Carrier: " + GetUnitName(WC3PocCarrier[i]) + ". Bring it to port to trade.")
        else
            call WC3Poc_Say(p, "Select one ship and choose it for your next purchase at the wharf market.")
        endif
        if WC3PocCargoUsed[i] > 0 then
            call WC3Poc_Say(p, "Cargo lots: " + I2S(WC3PocCargoUsed[i]) + " | hold limit " + I2S(WC3Poc_HoldCapacity(i, WC3PocCarrier[i])) + ".")
        else
            call WC3Poc_Say(p, "Cargo lots: " + I2S(WC3PocCargoUsed[i]) + " | hold limit " + I2S(WC3Poc_HoldCapacity(i, WC3PocPortVisitor[i])) + ".")
        endif
        set g = 1
        loop
            exitwhen g > WC3PocMarketGoods
            if WC3PocCargo[i * 16 + g] > 0 then
                call WC3Poc_Say(p, WC3PocGoodName[g] + " x" + I2S(WC3PocCargo[i * 16 + g]))
            endif
            set g = g + 1
        endloop
    elseif cmd == "-market" then
        set port = WC3Poc_MarketPort(p)
        if port == 0 then
            call WC3Poc_Say(p, "No harbor market in range. Use -market cargo for totals or -market manifest for lot records.")
        elseif not WC3Poc_PoliticalTradeOpen(p, port) then
            call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, port))
        else
            call WC3Poc_Say(p, WC3PocPortName[port] + " market. -market buy <number> or -market sell <number> trades 1 lot.")
            call WC3Poc_Say(p, "Thin stock and siege pressure raise quotes; filled demand lowers quotes. Prices are recalculated for every lot.")
            if WC3PocMerchantScore[i] >= 6 then
                call WC3Poc_Say(p, "Use -market notes N to compare your recorded bids for good N.")
            endif
            set g = 1
            loop
                exitwhen g > WC3PocMarketGoods
                set k = port * 16 + g
                set bid = WC3Poc_Bid(i, port, k)
                set note = WC3Poc_QuoteKey(i, port, g)
                set observed = WC3PocMerchantLastPrice[note]
                set trend = ""
                if WC3PocMerchantScore[i] >= 6 and observed > 0 and observed != bid then
                    set trend = " Last seen bid " + I2S(observed) + "."
                endif
                set WC3PocMerchantLastPrice[note] = bid
                set WC3PocMerchantLastRound[note] = WC3PocCouncilRounds
                call WC3Poc_Say(p, I2S(g) + ". " + WC3PocGoodName[g] + " | pay " + I2S(WC3Poc_BuyPrice(i, port, k)) + " (" + I2S(WC3PocMarketOffer[k]) + " lots), earn " + I2S(bid) + " (" + I2S(WC3PocMarketDemand[k]) + " wanted)." + trend)
                set g = g + 1
            endloop
        endif
    elseif cmd == "-market fence" then
        call WC3Poc_FenceSale(p, i, WC3Poc_MarketPort(p))
    elseif cmd == "-market standing" then
        call WC3Poc_Say(p, "Merchant standing: " + I2S(WC3PocMerchantScore[i]) + " | Realized chosen sales: " + I2S(WC3PocMerchantProfit[i]) + " gold net on purchased lots. Repeating the same good between the same two ports earns less standing.")
    elseif SubString(cmd, 0, 15) == "-market margin " then
        set g = S2I(SubString(cmd, 15, StringLength(cmd)))
        if g > 0 and cmd == "-market margin " + I2S(g) then
            call WC3Poc_MarketMargin(p, g)
        endif
    elseif SubString(cmd, 0, 14) == "-market notes " then
        set g = S2I(SubString(cmd, 14, StringLength(cmd)))
        if g > 0 and cmd == "-market notes " + I2S(g) then
            call WC3Poc_MarketNotes(p, g)
        endif
    elseif SubString(cmd, 0, 12) == "-market buy " then
        set g = S2I(SubString(cmd, 12, StringLength(cmd)))
        if g > 0 and cmd == "-market buy " + I2S(g) then
            call WC3Poc_Trade(p, WC3Poc_MarketPort(p), g, true)
        endif
    elseif SubString(cmd, 0, 13) == "-market sell " then
        set g = S2I(SubString(cmd, 13, StringLength(cmd)))
        if g > 0 and cmd == "-market sell " + I2S(g) then
            call WC3Poc_Trade(p, WC3Poc_MarketPort(p), g, false)
        endif
    endif
    set p = null
endfunction

function WC3Poc_MarketRestock takes nothing returns nothing
    local integer port = 1
    local integer g = 0
    local integer k = 0
    loop
        exitwhen port > WC3PocPortCount
        set g = 1
        loop
            exitwhen g > WC3PocMarketGoods
            set k = port * 16 + g
            if WC3PocMarketOffer[k] < WC3PocOfferCap[k] then
                set WC3PocMarketOffer[k] = WC3PocMarketOffer[k] + 1
            endif
            if WC3PocMarketDemand[k] < WC3PocDemandCap[k] then
                set WC3PocMarketDemand[k] = WC3PocMarketDemand[k] + 1
            endif
            set g = g + 1
        endloop
        set port = port + 1
    endloop
endfunction

function WC3Poc_MarketInit takes nothing returns nothing
    local integer i = 0
    local trigger chat = CreateTrigger()
    local trigger deaths = CreateTrigger()
    set WC3PocMerchantRoutes = InitHashtable()
    // @PORT_MARKET_CATALOG@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-market", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_MarketChat)
    call TriggerRegisterAnyUnitEventBJ(deaths, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(deaths, function WC3Poc_MarketDeath)
    call TimerStart(CreateTimer(), 150.0, true, function WC3Poc_MarketRestock)
    set chat = null
    set deaths = null
endfunction
