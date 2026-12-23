function WC3Poc_MarchKey takes integer f, integer port returns integer
    return (f - 1) * 32 + port
endfunction

function WC3Poc_MarchesInit takes nothing returns nothing
    // @MARCH_CATALOG@
endfunction

// Campaign-owned units only. Never use or alter an inherited city unit.
function WC3Poc_FrontAlive takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetOwningPlayer(u) == Player(PLAYER_NEUTRAL_PASSIVE) and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) and not IsUnitLoaded(u)
endfunction

function WC3Poc_FrontRemove takes unit u returns nothing
    if u != null and GetUnitTypeId(u) != 0 and GetOwningPlayer(u) == Player(PLAYER_NEUTRAL_PASSIVE) then
        call RemoveUnit(u)
    endif
endfunction

function WC3Poc_FrontClear takes integer f returns nothing
    call WC3Poc_FrontRemove(WC3PocFrontAssault[f])
    call WC3Poc_FrontRemove(WC3PocFrontGuard[f])
    set WC3PocFrontAssault[f] = null
    set WC3PocFrontGuard[f] = null
    set WC3PocFrontStage[f] = 0
    set WC3PocFrontMarchStep[f] = 0
    set WC3PocFrontMarchObserved[f] = -1
    set WC3PocFrontStalled[f] = 0
    set WC3PocFrontMarchDistance[f] = 0.0
    set WC3PocFrontReserveWaves[f] = 0
    set WC3PocFrontSupportKey[f] = 0
    set WC3PocFrontSupportRound[f] = 0
    set WC3PocFrontSupportUnit[f] = null
    set WC3PocFrontStrength[f] = 0
    set WC3PocFrontResistance[f] = 0.0
endfunction

function WC3Poc_FrontDeploy takes integer f, integer rival, integer port returns boolean
    local real x = WC3PocFrontLandingX[port]
    local real y = WC3PocFrontLandingY[port]
    local real gx = WC3PocFrontPostX[port]
    local real gy = WC3PocFrontPostY[port]
    local unit a = null
    local unit d = null
    local integer road = WC3Poc_MarchKey(f, port)
    if WC3PocFrontStage[f] != 0 or port == WC3PocFactionSeat[f] or port == WC3PocFactionSeat[rival] or (x == gx and y == gy) then
        return false
    endif
    if WC3PocMarchCount[road] != 0 then
        set x = WC3PocMarchX[road * 16]
        set y = WC3PocMarchY[road * 16]
    endif
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) or IsTerrainPathable(gx, gy, PATHING_TYPE_WALKABILITY) then
        return false
    endif
    set a = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hfoo', x, y, 0.0)
    set d = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hfoo', gx, gy, 180.0)
    set WC3PocFrontAssault[f] = a
    set WC3PocFrontGuard[f] = d
    if not WC3Poc_FrontAlive(a) or not WC3Poc_FrontAlive(d) then
        call WC3Poc_FrontClear(f)
        set a = null
        set d = null
        return false
    endif
    if WC3PocMarchCount[road] == 0 then
        call BlzSetUnitName(a, WC3PocFactionName[f] + " Landing Company")
    else
        call BlzSetUnitName(a, WC3PocFactionName[f] + " Marching Column")
    endif
    call BlzSetUnitName(d, WC3PocFactionName[rival] + " Harbor Garrison")
    call SetUnitAcquireRange(a, 0.0)
    call SetUnitAcquireRange(d, 0.0)
    // Scripted skirmish deliberately does not alter neutral ownership or alliances.
    call SetUnitInvulnerable(a, true)
    call SetUnitInvulnerable(d, true)
    set WC3PocFrontStrength[f] = 4 + WC3PocFactionPower[f]
    set WC3PocFrontResistance[f] = I2R(1 + WC3PocPoliticalDefense[port]) + WC3Poc_EffectiveService(WC3PocFactionLandService[rival]) * WC3PocFactionDefensePerService
    set WC3PocFrontStage[f] = 1
    set WC3PocFrontMarchObserved[f] = -1
    if WC3PocMarchCount[road] == 0 then
        call IssuePointOrder(a, "move", gx, gy)
    else
        set WC3PocFrontMarchStep[f] = 1
        call IssuePointOrder(a, "move", WC3PocMarchX[road * 16 + 1], WC3PocMarchY[road * 16 + 1])
    endif
    set a = null
    set d = null
    return true
endfunction

function WC3Poc_FrontAtPost takes unit a, integer port returns boolean
    local real dx = 0.0
    local real dy = 0.0
    if not WC3Poc_FrontAlive(a) then
        return false
    endif
    set dx = GetUnitX(a) - WC3PocFrontPostX[port]
    set dy = GetUnitY(a) - WC3PocFrontPostY[port]
    return dx * dx + dy * dy <= 14400.0
endfunction

function WC3Poc_MarchAdvance takes integer f, integer port returns nothing
    local integer road = WC3Poc_MarchKey(f, port)
    local integer step = WC3PocFrontMarchStep[f]
    local integer key = road * 16 + step
    local real dx = 0.0
    local real dy = 0.0
    local unit a = WC3PocFrontAssault[f]
    if port <= 0 or step <= 0 or step >= WC3PocMarchCount[road] or not WC3Poc_FrontAlive(a) then
        set a = null
        return
    endif
    set dx = GetUnitX(a) - WC3PocMarchX[key]
    set dy = GetUnitY(a) - WC3PocMarchY[key]
    if dx * dx + dy * dy <= 9216.0 then
        set step = step + 1
        set WC3PocFrontMarchStep[f] = step
        if step < WC3PocMarchCount[road] then
            call IssuePointOrder(a, "move", WC3PocMarchX[key + 1], WC3PocMarchY[key + 1])
        endif
    elseif GetUnitCurrentOrder(a) == 0 then
        call IssuePointOrder(a, "move", WC3PocMarchX[key], WC3PocMarchY[key])
    endif
    set a = null
endfunction

function WC3Poc_MarchTick takes nothing returns nothing
    local integer f = 1
    loop
        exitwhen f > WC3PocFactionCount
        if WC3PocCoastalWar[f] != 0 and WC3PocFactionCampaignGoal[f] != 0 then
            call WC3Poc_MarchAdvance(f, WC3PocFactionCampaignGoal[f])
        endif
        set f = f + 1
    endloop
endfunction

function WC3Poc_FrontMarchSustain takes integer f, integer port, integer length, boolean supplied returns nothing
    local integer step = WC3PocFrontMarchStep[f]
    local integer key = WC3Poc_MarchKey(f, port) * 16 + step
    local unit u = WC3PocFrontAssault[f]
    local real dx = GetUnitX(u) - WC3PocFrontPostX[port]
    local real dy = GetUnitY(u) - WC3PocFrontPostY[port]
    local real distance = 0.0
    if step > 0 and step < length then
        set dx = GetUnitX(u) - WC3PocMarchX[key]
        set dy = GetUnitY(u) - WC3PocMarchY[key]
    endif
    set distance = dx * dx + dy * dy
    if step != WC3PocFrontMarchObserved[f] or distance + 4096.0 < WC3PocFrontMarchDistance[f] then
        set WC3PocFrontMarchObserved[f] = step
        set WC3PocFrontMarchDistance[f] = distance
        set WC3PocFrontStalled[f] = 0
    else
        set WC3PocFrontStalled[f] = WC3PocFrontStalled[f] + 1
    endif
    if not supplied then
        set WC3PocFrontStrength[f] = WC3PocFrontStrength[f] - 1
    endif
    if WC3PocFrontStalled[f] >= 3 or WC3PocFrontStrength[f] <= 0 then
        call WC3Poc_FrontClear(f)
        set WC3PocFrontStage[f] = 4
    endif
    set u = null
endfunction

function WC3Poc_FrontRound takes integer f, integer rival, integer port, boolean supplied, integer landed returns boolean
    local integer stage = WC3PocFrontStage[f]
    local integer length = WC3PocMarchCount[WC3Poc_MarchKey(f, port)]
    local real damage = 1.0
    local real companySupport = 0.0
    local integer defenders = 0
    local unit a = WC3PocFrontAssault[f]
    if stage == 0 then
        if supplied and (landed == 1 or length > 0) then
            call WC3Poc_FrontDeploy(f, rival, port)
        endif
        set a = null
        return false
    endif
    if stage == 4 then
        set a = null
        return false
    endif
    if not WC3Poc_FrontAlive(a) then
        call WC3Poc_FrontClear(f)
        set WC3PocFrontStage[f] = 4
        set a = null
        return false
    endif
    if length > 0 and WC3PocFrontMarchStep[f] < length then
        call WC3Poc_FrontMarchSustain(f, port, length, supplied)
        set a = null
        return false
    endif
    if not WC3Poc_FrontAtPost(a, port) then
        set WC3PocFrontStage[f] = IMinBJ(2, stage)
        call IssuePointOrder(a, "move", WC3PocFrontPostX[port], WC3PocFrontPostY[port])
        call WC3Poc_FrontMarchSustain(f, port, length, supplied)
        set a = null
        return false
    endif
    set WC3PocFrontStalled[f] = 0
    set WC3PocFrontMarchObserved[f] = -1
    set defenders = WC3Poc_FrontGarrison(port, rival)
    if supplied then
        set defenders = WC3Poc_ProvisionOriginalPost(port, rival, defenders)
    endif
    if not supplied or stage <= 2 or defenders > 0 then
        set WC3PocFrontStrength[f] = WC3PocFrontStrength[f] - 1 - defenders
        if WC3PocFrontStrength[f] <= 0 then
            if supplied and (stage <= 2 or defenders > 0) then
                set WC3PocFactionLandService[rival] = WC3PocFactionLandService[rival] + 1
            endif
            call WC3Poc_FrontClear(f)
            set WC3PocFrontStage[f] = 4
            set a = null
            return false
        endif
    endif
    if not supplied then
        if stage >= 3 then
            set WC3PocFrontStage[f] = 2
        endif
        set a = null
        return false
    endif
    if defenders == 0 then
        set damage = 2.0
    endif
    if WC3PocPoliticalSortieRound[port] == WC3PocCouncilRounds and defenders < 2 then
        set damage = damage + 1.0
    endif
    if WC3PocFrontResistance[f] > 0.0 then
        set damage = damage + WC3Poc_EffectiveService(WC3PocFactionLandService[f]) * WC3PocFactionAttackPerService
        set companySupport = WC3Poc_ApplyFrontSupport(f, port, WC3PocFrontResistance[f], damage)
        set damage = damage + companySupport
        if companySupport == 0.0 and WC3PocFrontResistance[f] > damage then
            set damage = damage + WC3Poc_ProvisionOriginalAssault(port, f, rival)
        endif
        set WC3PocFrontResistance[f] = RMaxBJ(0.0, WC3PocFrontResistance[f] - damage)
        if WC3PocFrontResistance[f] == 0.0 and WC3Poc_ReserveWave(f, rival, port) then
            set WC3PocFrontResistance[f] = 1.0
            set WC3PocFrontStage[f] = 2
        elseif WC3PocFrontResistance[f] == 0.0 then
            call WC3Poc_FrontRemove(WC3PocFrontGuard[f])
            set WC3PocFrontGuard[f] = null
            if defenders == 0 then
                set WC3PocFrontStage[f] = 3
            else
                set WC3PocFrontStage[f] = 2
            endif
        else
            set WC3PocFrontStage[f] = 2
        endif
        set a = null
        return false
    endif
    // A defender interrupt is not an unopposed occupation round.
    if defenders > 0 then
        set WC3PocFrontStage[f] = 2
        set a = null
        return false
    endif
    set WC3PocFrontStage[f] = 3
    // Advance only after consecutive, supplied council rounds with the post held.
    set a = null
    return stage >= 3
endfunction

function WC3Poc_FrontStatus takes integer stage, boolean overland returns string
    if stage == 0 and overland then
        return "Land front: waiting for rice to muster the overland column."
    elseif stage == 1 and overland then
        return "Land front: the column is following the overland road from its faction seat."
    elseif stage == 0 then
        return "Land front: waiting for the supply flotilla to reach the roadstead."
    elseif stage == 1 then
        return "Land front: the landing company is marching to the inland post."
    elseif stage == 2 then
        return "Land front: the post is contested or the force needs supplies."
    elseif stage == 3 then
        return "Land front: the post is occupied. Hold it through another supplied council review."
    endif
    return "Land front: the attacking force was routed. The harbor cannot change hands in this campaign."
endfunction
