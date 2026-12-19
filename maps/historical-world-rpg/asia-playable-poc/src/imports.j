function WC3Poc_ImportOpen takes integer src, integer dst, integer f, integer other returns boolean
    if WC3PocPoliticalOwner[src] != f or WC3PocPoliticalOwner[dst] != other or WC3PocPoliticalPressure[src] >= 5 or WC3PocPoliticalPressure[dst] >= 5 then
        return false
    endif
    return f == 0 or other == 0 or (WC3PocCoastalWar[f] != other and WC3PocCoastalWar[other] != f)
endfunction

function WC3Poc_ImportLive takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetOwningPlayer(u) == Player(PLAYER_NEUTRAL_PASSIVE) and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) and not IsUnitLoaded(u)
endfunction

function WC3Poc_ImportClose takes integer n, boolean arrived returns nothing
    local unit u = WC3PocImportShip[n]
    if u == null then
        return
    endif
    set WC3PocImportShip[n] = null
    set WC3PocImportExpires[n] = 0
    if arrived then
        set WC3PocImportDelivered[n] = WC3PocImportDelivered[n] + 1
    else
        set WC3PocImportLost[n] = WC3PocImportLost[n] + 1
    endif
    if GetUnitTypeId(u) != 0 and GetOwningPlayer(u) == Player(PLAYER_NEUTRAL_PASSIVE) then
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function WC3Poc_ImportSail takes integer n returns boolean
    local integer src = WC3PocImportSource[n]
    local integer dst = WC3PocImportTarget[n]
    local integer f = WC3PocPoliticalOwner[src]
    local integer other = WC3PocPoliticalOwner[dst]
    local integer g = WC3PocImportGood[n]
    local integer stock = src * 16 + g
    local integer landing = dst * 16 + g
    local unit u = null
    if WC3PocImportShip[n] != null or WC3PocCouncilRounds < WC3PocImportLastDispatch[n] + WC3PocImportInterval[n] or WC3PocMarketOffer[stock] < 3 or WC3PocMarketOffer[landing] >= WC3PocOfferCap[landing] or not WC3Poc_ImportOpen(src, dst, f, other) then
        return false
    endif
    // High risk delays new departures, not a ship that has already reserved stock.
    if WC3PocPiracyRiskUntil[src] - WC3PocCouncilRounds >= 6 or WC3PocPiracyRiskUntil[dst] - WC3PocCouncilRounds >= 6 then
        return false
    endif
    if IsTerrainPathable(WC3PocPortBerthX[src], WC3PocPortBerthY[src], PATHING_TYPE_FLOATABILITY) then
        return false
    endif
    set u = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hbot', WC3PocPortBerthX[src], WC3PocPortBerthY[src], 270.0)
    if not WC3Poc_ImportLive(u) then
        if u != null then
            call RemoveUnit(u)
        endif
        set u = null
        return false
    endif
    if not IssuePointOrder(u, "move", WC3PocPortBerthX[dst], WC3PocPortBerthY[dst]) then
        call RemoveUnit(u)
        set u = null
        return false
    endif
    call SetUnitAcquireRange(u, 0.0)
    call BlzSetUnitName(u, "Coastal merchant convoy")
    set WC3PocMarketOffer[stock] = WC3PocMarketOffer[stock] - 1
    set WC3PocImportLastDispatch[n] = WC3PocCouncilRounds
    set WC3PocImportExpires[n] = WC3PocCouncilRounds + 5
    set WC3PocImportFromFaction[n] = f
    set WC3PocImportToFaction[n] = other
    set WC3PocImportShip[n] = u
    set u = null
    return true
endfunction

function WC3Poc_ImportStep takes integer n returns nothing
    local unit u = WC3PocImportShip[n]
    local integer src = WC3PocImportSource[n]
    local integer dst = WC3PocImportTarget[n]
    local integer key = dst * 16 + WC3PocImportGood[n]
    local real dx = 0.0
    local real dy = 0.0
    if u == null then
        call WC3Poc_ImportSail(n)
    elseif not WC3Poc_ImportLive(u) or WC3PocCouncilRounds >= WC3PocImportExpires[n] or not WC3Poc_ImportOpen(src, dst, WC3PocImportFromFaction[n], WC3PocImportToFaction[n]) then
        call WC3Poc_ImportClose(n, false)
    else
        set dx = GetUnitX(u) - WC3PocPortBerthX[dst]
        set dy = GetUnitY(u) - WC3PocPortBerthY[dst]
        if dx * dx + dy * dy <= 40000.0 then
            if WC3PocMarketOffer[key] < WC3PocOfferCap[key] then
                set WC3PocMarketOffer[key] = WC3PocMarketOffer[key] + 1
                call WC3Poc_ImportClose(n, true)
            endif
        elseif GetUnitCurrentOrder(u) == 0 then
            call IssuePointOrder(u, "move", WC3PocPortBerthX[dst], WC3PocPortBerthY[dst])
        endif
    endif
    set u = null
endfunction

function WC3Poc_ImportTick takes nothing returns nothing
    local integer n = 1
    loop
        exitwhen n > WC3PocImportCount
        call WC3Poc_ImportStep(n)
        set n = n + 1
    endloop
endfunction

function WC3Poc_ImportInit takes nothing returns nothing
    // @IMPORT_CATALOG@
    call TimerStart(CreateTimer(), 5.0, true, function WC3Poc_ImportTick)
endfunction
