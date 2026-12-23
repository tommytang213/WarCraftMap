function WC3Poc_ImportOpen takes integer src, integer dst, integer f, integer other returns boolean
    if WC3PocPoliticalOwner[src] != f or WC3PocPoliticalOwner[dst] != other or WC3PocPoliticalPressure[src] >= 5 or WC3PocPoliticalPressure[dst] >= 5 then
        return false
    endif
    return f == 0 or other == 0 or (WC3PocCoastalWar[f] != other and WC3PocCoastalWar[other] != f)
endfunction

function WC3Poc_ImportLive takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetOwningPlayer(u) == Player(PLAYER_NEUTRAL_PASSIVE) and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) and not IsUnitLoaded(u)
endfunction

// The optional encounter uses a checked roadstead and never targets anyone
// except the enrolled Escort. It is not a prize or a source of new cargo.
function WC3Poc_ImportThreatClear takes integer n returns nothing
    local unit threat = WC3PocImportThreat[n]
    set WC3PocImportThreat[n] = null
    if threat != null and GetUnitTypeId(threat) != 0 and GetOwningPlayer(threat) == Player(PLAYER_NEUTRAL_AGGRESSIVE) then
        call RemoveUnit(threat)
    endif
    set threat = null
endfunction

function WC3Poc_ImportThreatBeaten takes integer n returns boolean
    local unit threat = WC3PocImportThreat[n]
    local boolean beaten = threat == null or GetUnitTypeId(threat) == 0 or GetWidgetLife(threat) <= 0.405
    set threat = null
    return beaten
endfunction

function WC3Poc_ImportThreatStart takes integer n, unit convoy returns nothing
    local integer src = WC3PocImportSource[n]
    local integer dst = WC3PocImportTarget[n]
    local integer captain = WC3PocImportEscortCaptain[n]
    local integer risk = IMaxBJ(WC3PocPiracyRiskUntil[src], WC3PocPiracyRiskUntil[dst]) - WC3PocCouncilRounds
    local real x = WC3PocPortRoadsteadX[src]
    local real y = WC3PocPortRoadsteadY[src]
    local real dx = GetUnitX(convoy) - x
    local real dy = GetUnitY(convoy) - y
    local unit raider = null
    if not WC3PocImportThreatTried[n] and captain > 0 and risk >= 3 and WC3PocImportEscortSamples[n] >= 2 and dx * dx + dy * dy <= 640000.0 then
        set WC3PocImportThreatTried[n] = true
        if IsPlayerEnemy(Player(PLAYER_NEUTRAL_AGGRESSIVE), Player(captain - 1)) and not IsTerrainPathable(x, y, PATHING_TYPE_FLOATABILITY) then
            set raider = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'hbsh', x, y, 90.0)
            if raider != null then
                call SetUnitAcquireRange(raider, 0.0)
                call BlzSetUnitName(raider, "Convoy raider")
                call BlzSetUnitMaxHP(raider, 330)
                call SetWidgetLife(raider, 330.0)
                call BlzSetUnitBaseDamage(raider, 12, 0)
                if IssueTargetOrder(raider, "attack", WC3PocImportEscortHull[n]) then
                    set WC3PocImportThreat[n] = raider
                    call WC3Poc_Say(Player(captain - 1), "A raider is pursuing your Escort. Drive it off before the convoy unloads to claim the escort reward.")
                else
                    call RemoveUnit(raider)
                endif
            endif
        endif
    endif
    set raider = null
endfunction

function WC3Poc_ImportEscortEnd takes integer n returns nothing
    local integer captain = WC3PocImportEscortCaptain[n]
    if captain > 0 and WC3PocEscortAssignment[captain - 1] == n then
        set WC3PocEscortAssignment[captain - 1] = 0
    endif
    call WC3Poc_ImportThreatClear(n)
    set WC3PocImportEscortCaptain[n] = 0
    set WC3PocImportEscortKey[n] = 0
    set WC3PocImportEscortMiss[n] = 0
    set WC3PocImportEscortSamples[n] = 0
    set WC3PocImportEscortHull[n] = null
endfunction

function WC3Poc_ImportEscortNear takes unit ship, unit convoy, real limit returns boolean
    local real dx = GetUnitX(ship) - GetUnitX(convoy)
    local real dy = GetUnitY(ship) - GetUnitY(convoy)
    return dx * dx + dy * dy <= limit * limit
endfunction

function WC3Poc_ImportEscortValid takes integer n returns boolean
    local integer i = WC3PocImportEscortCaptain[n] - 1
    local integer key = WC3PocImportEscortKey[n]
    local unit u = WC3PocImportEscortHull[n]
    local boolean valid = i >= 0 and i < 12 and key > i * 8 and key <= i * 8 + 7 and u != null and u == WC3PocShip[key] and GetUnitTypeId(u) != 0 and GetOwningPlayer(u) == Player(i) and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) and not IsUnitLoaded(u) and WC3PocPatrolPort[i] == 0 and ((key <= i * 8 + 6 and WC3PocShipClass[key] == 2) or (key == i * 8 + 7 and WC3Poc_OriginalWarship(u)))
    set u = null
    return valid
endfunction

// Existing original escort access follows the exact enrolled hull at sea.
function WC3Poc_ImportOriginalEscortActive takes integer i, unit hull returns boolean
    local integer n = 0
    if i < 0 or i >= 12 or hull == null or WC3PocShip[i * 8 + 7] != hull then
        return false
    endif
    set n = WC3PocEscortAssignment[i]
    return n > 0 and WC3PocImportEscortCaptain[n] == i + 1 and WC3PocImportEscortKey[n] == i * 8 + 7 and WC3PocImportEscortHull[n] == hull and WC3Poc_ImportEscortValid(n)
endfunction

function WC3Poc_ImportEscortJoin takes player p, integer i, integer n returns boolean
    local integer key = WC3PocShipSelected[i]
    local unit escort = WC3PocShip[key]
    local unit convoy = null
    local integer port = 0
    local boolean joined = false
    if n > 0 and n <= WC3PocImportCount then
        set port = WC3PocImportSource[n]
        set convoy = WC3PocImportShip[n]
        if WC3PocPatrolPort[i] == 0 and WC3Poc_ImportLive(convoy) and not WC3PocImportThreatTried[n] and WC3PocImportEscortCaptain[n] == 0 and WC3PocEscortAssignment[i] == 0 and WC3Poc_PoliticalTradeOpen(p, port) and WC3Poc_PoliticalTradeOpen(p, WC3PocImportTarget[n]) and escort != null and WC3Poc_FindPortMatching(p, escort, port) == port and (key != i * 8 + 7 or WC3Poc_OriginalShipAtBerth(p, escort, port)) and WC3Poc_ImportEscortNear(escort, convoy, 520.0) then
            set WC3PocImportEscortCaptain[n] = i + 1
            set WC3PocImportEscortKey[n] = key
            set WC3PocImportEscortHull[n] = escort
            if WC3Poc_ImportEscortValid(n) then
                set WC3PocEscortAssignment[i] = n
                set joined = true
            else
                call WC3Poc_ImportEscortEnd(n)
            endif
        endif
    endif
    set escort = null
    set convoy = null
    return joined
endfunction

function WC3Poc_ImportEscortStep takes integer n, unit convoy returns nothing
    local integer captain = WC3PocImportEscortCaptain[n]
    if captain > 0 then
        if not WC3Poc_ImportEscortValid(n) then
            call WC3Poc_ImportEscortEnd(n)
            call WC3Poc_Say(Player(captain - 1), "Convoy escort cancelled: the assigned hull is unavailable.")
        elseif WC3Poc_ImportEscortNear(WC3PocImportEscortHull[n], convoy, 900.0) then
            set WC3PocImportEscortMiss[n] = 0
            set WC3PocImportEscortSamples[n] = WC3PocImportEscortSamples[n] + 1
        else
            set WC3PocImportEscortMiss[n] = WC3PocImportEscortMiss[n] + 1
            if WC3PocImportEscortMiss[n] >= 3 then
                call WC3Poc_ImportEscortEnd(n)
                call WC3Poc_Say(Player(captain - 1), "Convoy escort cancelled: your ship was too far away at 3 consecutive checks.")
            endif
        endif
    endif
endfunction

function WC3Poc_ImportEscortSettle takes integer n, unit convoy, boolean arrived returns nothing
    local integer captain = WC3PocImportEscortCaptain[n]
    local integer port = WC3PocImportTarget[n]
    local player p = null
    if captain > 0 then
        set p = Player(captain - 1)
        if arrived and WC3Poc_ImportEscortValid(n) and WC3PocImportEscortSamples[n] >= 2 and WC3Poc_ImportThreatBeaten(n) and WC3Poc_ImportEscortNear(WC3PocImportEscortHull[n], convoy, 420.0) and WC3Poc_PoliticalTradeOpen(p, port) and WC3Poc_PoliticalTradeOpen(p, WC3PocImportSource[n]) then
            call WC3Poc_StoryCost(p, -36, 0)
            // Original armed hulls share the convoy reward, not the new fleet's XP.
            if WC3PocImportEscortKey[n] != (captain - 1) * 8 + 7 then
                call WC3Poc_ConvoyService(p, WC3PocImportEscortKey[n], WC3PocImportEscortHull[n])
            endif
            set WC3PocPortRespect[(captain - 1) * 32 + port] = WC3PocPortRespect[(captain - 1) * 32 + port] + 2
            call WC3Poc_Say(p, "Convoy delivered: 36 gold and 2 destination trust. The convoy retained its own cargo.")
        else
            call WC3Poc_Say(p, "Escort ended without a reward. The assigned hull must be close at unloading and any pursuing raider must be defeated.")
        endif
        call WC3Poc_ImportEscortEnd(n)
    endif
    set p = null
endfunction

function WC3Poc_ImportClose takes integer n, boolean arrived returns nothing
    local unit u = WC3PocImportShip[n]
    if u == null then
        return
    endif
    set WC3PocImportShip[n] = null
    set WC3PocImportExpires[n] = 0
    call WC3Poc_ImportEscortSettle(n, u, arrived)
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

// A board reason is also a dispatch condition. Reading it never reserves cargo.
function WC3Poc_ImportDelay takes integer n returns integer
    local integer src = WC3PocImportSource[n]
    local integer dst = WC3PocImportTarget[n]
    local integer g = WC3PocImportGood[n]
    local integer landing = dst * 16 + g
    if not WC3Poc_ImportOpen(src, dst, WC3PocPoliticalOwner[src], WC3PocPoliticalOwner[dst]) then
        return 2
    endif
    // High risk delays new departures, not a ship that has already reserved stock.
    if WC3PocPiracyRiskUntil[src] - WC3PocCouncilRounds >= WC3Poc_ConvoyRiskCutoff(src) or WC3PocPiracyRiskUntil[dst] - WC3PocCouncilRounds >= WC3Poc_ConvoyRiskCutoff(dst) then
        return 3
    endif
    if WC3PocMarketOffer[src * 16 + g] < 3 then
        return 4
    endif
    if WC3PocMarketOffer[landing] >= WC3PocOfferCap[landing] then
        return 5
    endif
    if IsTerrainPathable(WC3PocPortBerthX[src], WC3PocPortBerthY[src], PATHING_TYPE_FLOATABILITY) then
        return 6
    endif
    if WC3PocCouncilRounds < WC3PocImportLastDispatch[n] + WC3PocImportInterval[n] then
        return 1
    endif
    return 0
endfunction

function WC3Poc_ImportDelayLabel takes integer n returns string
    local integer reason = WC3Poc_ImportDelay(n)
    if reason == 1 then
        return " [next departure window: " + I2S(WC3PocImportLastDispatch[n] + WC3PocImportInterval[n] - WC3PocCouncilRounds) + " rounds away]"
    elseif reason == 2 then
        return " [route closed by war or blockade]"
    elseif reason == 3 then
        return " [waiting for shipping risk to subside]"
    elseif reason == 4 then
        return " [departure market lacks surplus]"
    elseif reason == 5 then
        return " [destination market is full]"
    elseif reason == 6 then
        return " [departure berth unavailable]"
    endif
    return " [awaiting departure]"
endfunction

function WC3Poc_ImportSail takes integer n returns boolean
    local integer src = WC3PocImportSource[n]
    local integer dst = WC3PocImportTarget[n]
    local integer f = WC3PocPoliticalOwner[src]
    local integer other = WC3PocPoliticalOwner[dst]
    local integer g = WC3PocImportGood[n]
    local integer stock = src * 16 + g
    local unit u = null
    if WC3PocImportShip[n] != null or WC3Poc_ImportDelay(n) != 0 then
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
    set WC3PocImportThreatTried[n] = false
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
        call WC3Poc_ImportEscortStep(n, u)
        set dx = GetUnitX(u) - WC3PocPortBerthX[dst]
        set dy = GetUnitY(u) - WC3PocPortBerthY[dst]
        if dx * dx + dy * dy <= 40000.0 then
            if WC3PocMarketOffer[key] < WC3PocOfferCap[key] then
                set WC3PocMarketOffer[key] = WC3PocMarketOffer[key] + 1
                call WC3Poc_ImportClose(n, true)
            endif
        else
            call WC3Poc_ImportThreatStart(n, u)
            if GetUnitCurrentOrder(u) == 0 then
                call IssuePointOrder(u, "move", WC3PocPortBerthX[dst], WC3PocPortBerthY[dst])
            endif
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

function WC3Poc_EscortReadiness takes player p, integer i, integer n returns nothing
    local unit convoy = null
    local unit escort = null
    if n < 1 or n > WC3PocImportCount or WC3PocEscortAssignment[i] != n or WC3PocImportEscortCaptain[n] != i + 1 then
        return
    endif
    set convoy = WC3PocImportShip[n]
    set escort = WC3PocImportEscortHull[n]
    if not WC3Poc_ImportLive(convoy) or not WC3Poc_ImportEscortValid(n) then
        call WC3Poc_Say(p, "Your assigned convoy or Escort is unavailable. No reward is ready.")
    elseif not WC3Poc_PoliticalTradeOpen(p, WC3PocImportSource[n]) or not WC3Poc_PoliticalTradeOpen(p, WC3PocImportTarget[n]) then
        call WC3Poc_Say(p, "Your commission cannot claim an escort reward while either endpoint is closed to it.")
    else
        call WC3Poc_Say(p, "Assigned Escort: " + GetUnitName(escort) + ". In Naval orders and convoy escorts, choose Mark the assigned convoy.")
        if not WC3Poc_ImportThreatBeaten(n) then
            call WC3Poc_Say(p, "A pursuer is still active. Defeat it before the convoy unloads.")
        endif
        if not WC3Poc_ImportEscortNear(escort, convoy, 900.0) then
            call WC3Poc_Say(p, "Your Escort is falling behind. Consecutive missed checks: " + I2S(WC3PocImportEscortMiss[n]) + "/3.")
        elseif not WC3Poc_ImportEscortNear(escort, convoy, 420.0) then
            call WC3Poc_Say(p, "Your Escort is close enough to follow, but needs to be closer when the cargo unloads.")
        elseif WC3PocImportEscortSamples[n] < 2 then
            call WC3Poc_Say(p, "Your Escort is close enough for unloading. Stay with the convoy for 2 checks.")
        elseif WC3Poc_ImportThreatBeaten(n) then
            call WC3Poc_Say(p, "Escort conditions met for now. Stay close until the cargo unloads.")
        endif
    endif
    set escort = null
    set convoy = null
endfunction

function WC3Poc_ImportChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer n = 1
    local string cmd = GetEventPlayerChatString()
    local string status = ""
    if cmd == "-convoy" then
        call WC3Poc_Say(p, "Use -convoy join N while your selected Escort is near a departing convoy. Stay close for 36 gold and 2 destination trust. Use -convoy leave to withdraw.")
        call WC3Poc_EscortReadiness(p, i, WC3PocEscortAssignment[i])
        loop
            exitwhen n > WC3PocImportCount
            if WC3PocEscortAssignment[i] == n then
                set status = " [your escort]"
            elseif WC3PocImportEscortCaptain[n] > 0 then
                set status = " [escort assigned]"
            elseif WC3Poc_ImportLive(WC3PocImportShip[n]) then
                set status = " [sailing]"
            else
                set status = WC3Poc_ImportDelayLabel(n)
            endif
            call WC3Poc_Say(p, I2S(n) + ". " + WC3PocPortName[WC3PocImportSource[n]] + " -> " + WC3PocPortName[WC3PocImportTarget[n]] + status)
            set n = n + 1
        endloop
    elseif cmd == "-convoy leave" and WC3PocEscortAssignment[i] > 0 then
        call WC3Poc_ImportEscortEnd(WC3PocEscortAssignment[i])
        call WC3Poc_Say(p, "Escort withdrawn. The convoy continues independently.")
    elseif SubString(cmd, 0, 13) == "-convoy join " then
        set n = S2I(SubString(cmd, 13, StringLength(cmd)))
        if cmd == "-convoy join " + I2S(n) then
            if WC3Poc_ImportEscortJoin(p, i, n) then
                call WC3Poc_Say(p, "Escort assigned to the exact convoy. Keep the selected hull nearby until unloading.")
            else
                call WC3Poc_Say(p, "Take an idle, living Escort to the route's open departure harbor before the unassigned convoy sails away.")
            endif
        endif
    endif
    set p = null
endfunction

// Do not allow a captured or dead escort to regain its assignment before
// the next five-second convoy tick. Only the enrolled exact hull matters.
function WC3Poc_ImportEscortLost takes nothing returns nothing
    local integer i = 0
    local integer n = 0
    local unit changed = GetTriggerUnit()
    if changed != null then
        loop
            exitwhen i >= 12
            set n = WC3PocEscortAssignment[i]
            if n > 0 and WC3PocImportEscortCaptain[n] == i + 1 and WC3PocImportEscortHull[n] == changed and (GetOwningPlayer(changed) != Player(i) or GetWidgetLife(changed) <= 0.405 or GetUnitTypeId(changed) == 0) then
                call WC3Poc_ImportEscortEnd(n)
                call WC3Poc_Say(Player(i), "Convoy escort cancelled: the assigned hull is unavailable.")
            endif
            set i = i + 1
        endloop
    endif
    set changed = null
endfunction

function WC3Poc_ImportInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local trigger hullLoss = CreateTrigger()
    local integer i = 0
    // @IMPORT_CATALOG@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-convoy", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_ImportChat)
    call TriggerRegisterAnyUnitEventBJ(hullLoss, EVENT_PLAYER_UNIT_DEATH)
    call TriggerRegisterAnyUnitEventBJ(hullLoss, EVENT_PLAYER_UNIT_CHANGE_OWNER)
    call TriggerAddAction(hullLoss, function WC3Poc_ImportEscortLost)
    set hullLoss = null
    call TimerStart(CreateTimer(), 5.0, true, function WC3Poc_ImportTick)
    set chat = null
endfunction
