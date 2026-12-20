function WC3Poc_RecoveryShipLive takes player p, unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) and not IsUnitLoaded(u) and WC3Poc_UsesBerth(u)
endfunction

function WC3Poc_RecoveryRememberBerth takes player p, integer key returns nothing
    local unit u = WC3PocShip[key]
    local integer port = 1
    local real x = 0.0
    local real y = 0.0
    local real dx = 0.0
    local real dy = 0.0
    if not WC3Poc_RecoveryShipLive(p, u) then
        set WC3PocLastBerthShip[key] = null
        set WC3PocLastBerthPort[key] = 0
        set u = null
        return
    endif
    set x = GetUnitX(u)
    set y = GetUnitY(u)
    if not IsTerrainPathable(x, y, PATHING_TYPE_FLOATABILITY) then
        loop
            exitwhen port > WC3PocPortCount
            set dx = x - WC3PocPortBerthX[port]
            set dy = y - WC3PocPortBerthY[port]
            if dx * dx + dy * dy <= 4096.0 then
                set WC3PocLastBerthShip[key] = u
                set WC3PocLastBerthPort[key] = port
                set WC3PocLastBerthAt[key] = WC3PocRecoveryClock
                exitwhen true
            endif
            set port = port + 1
        endloop
    endif
    set u = null
endfunction

function WC3Poc_RecoveryBerthTick takes nothing returns nothing
    local integer i = 0
    local integer slot = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            set slot = 1
            loop
                exitwhen slot > 7
                call WC3Poc_RecoveryRememberBerth(Player(i), i * 8 + slot)
                set slot = slot + 1
            endloop
        endif
        set i = i + 1
    endloop
endfunction

function WC3Poc_RecoveryShip takes player p, integer i, integer n returns boolean
    local integer key = i * 8 + n
    local integer port = WC3PocLastBerthPort[key]
    local unit u = WC3PocShip[key]
    local real x = 0.0
    local real y = 0.0
    local real bx = WC3PocPortBerthX[port]
    local real by = WC3PocPortBerthY[port]
    if n < 1 or n > 7 or port <= 0 or u != WC3PocLastBerthShip[key] or WC3PocRecoveryClock - WC3PocLastBerthAt[key] > 45 or not WC3Poc_RecoveryShipLive(p, u) then
        set u = null
        return false
    endif
    if n == 7 and LoadBoolean(WC3PocOriginalHullCustody, GetHandleId(u), 0) then
        set u = null
        return false
    endif
    if WC3PocUnstuckAgain[i] > WC3PocRecoveryClock or GetUnitCurrentOrder(u) != 0 or LoadInteger(WC3PocRecentCombat, GetHandleId(u), 0) > WC3PocRecoveryClock or u == WC3PocStoryTraveler[i] or u == WC3PocExploreScout[i] or u == WC3PocCarrier[i] or u == WC3PocDispatchCarrier[i] or u == WC3PocCaptiveEscort[i] or WC3Poc_ShipAssigned(i, key, u) then
        set u = null
        return false
    endif
    set x = GetUnitX(u)
    set y = GetUnitY(u)
    if (x - bx) * (x - bx) + (y - by) * (y - by) > 9216.0 or not IsTerrainPathable(x, y, PATHING_TYPE_FLOATABILITY) or IsTerrainPathable(bx, by, PATHING_TYPE_FLOATABILITY) then
        set u = null
        return false
    endif
    call SetUnitPosition(u, bx, by)
    if (GetUnitX(u) - bx) * (GetUnitX(u) - bx) + (GetUnitY(u) - by) * (GetUnitY(u) - by) > 2304.0 or IsTerrainPathable(GetUnitX(u), GetUnitY(u), PATHING_TYPE_FLOATABILITY) then
        call SetUnitX(u, x)
        call SetUnitY(u, y)
        set u = null
        return false
    endif
    set WC3PocUnstuckAgain[i] = WC3PocRecoveryClock + 120
    set u = null
    return true
endfunction

function WC3Poc_RecoveryShipChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local string cmd = GetEventPlayerChatString()
    local integer n = S2I(SubString(cmd, 14, StringLength(cmd)))
    if n >= 1 and n <= 6 and cmd == "-ship unstuck " + I2S(n) then
        if WC3Poc_RecoveryShip(p, GetPlayerId(p), n) then
            call WC3Poc_Say(p, "Recovered your ship at the nearby verified berth. Cargo, health and progress were not changed.")
        else
            call WC3Poc_Say(p, "No recovery. The ship must be stopped, out of combat, off assignment and stuck near a recently visited berth.")
        endif
    endif
    set p = null
endfunction

function WC3Poc_RecoveryClockTick takes nothing returns nothing
    set WC3PocRecoveryClock = WC3PocRecoveryClock + 1
endfunction

function WC3Poc_RecoveryCombat takes nothing returns nothing
    local unit target = BlzGetEventDamageTarget()
    local unit source = GetEventDamageSource()
    if GetEventDamage() > 0.0 then
        if target != null and (IsUnitType(target, UNIT_TYPE_HERO) or WC3Poc_UsesBerth(target)) then
            call SaveInteger(WC3PocRecentCombat, GetHandleId(target), 0, WC3PocRecoveryClock + 15)
        endif
        if source != null and (IsUnitType(source, UNIT_TYPE_HERO) or WC3Poc_UsesBerth(source)) then
            call SaveInteger(WC3PocRecentCombat, GetHandleId(source), 0, WC3PocRecoveryClock + 15)
        endif
    endif
    set target = null
    set source = null
endfunction

function WC3Poc_RecoveryUnstuck takes player p, integer i, integer n returns nothing
    local unit u = WC3PocCrewUnit[i * 8 + n]
    local real x = WC3PocCrewLandX[n]
    local real y = WC3PocCrewLandY[n]
    local real dx = 0.0
    local real dy = 0.0
    if not WC3Poc_CrewAlive(u, p) or IsUnitHidden(u) or IsUnitLoaded(u) or IsUnitType(u, UNIT_TYPE_FLYING) then
        call WC3Poc_Say(p, "Only a living, untransported named companion can use unstuck.")
    elseif GetUnitCurrentOrder(u) != 0 or LoadInteger(WC3PocRecentCombat, GetHandleId(u), 0) > WC3PocRecoveryClock then
        call WC3Poc_Say(p, "Stop the companion and wait until out of combat before using unstuck.")
    elseif WC3PocUnstuckAgain[i] > WC3PocRecoveryClock or u == WC3PocStoryTraveler[i] or u == WC3PocExploreScout[i] or u == WC3PocCarrier[i] or WC3PocCrewPersonal[i * 8 + n] == 1 then
        call WC3Poc_Say(p, "Unstuck is cooling down or the companion is on an active objective.")
    else
        set dx = GetUnitX(u) - x
        set dy = GetUnitY(u) - y
        if dx * dx + dy * dy > 9216.0 or not IsTerrainPathable(GetUnitX(u), GetUnitY(u), PATHING_TYPE_WALKABILITY) or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            call WC3Poc_Say(p, "No verified stuck tile within 96 of this companion's home landing. No one was moved.")
        else
            set dx = GetUnitX(u)
            set dy = GetUnitY(u)
            call SetUnitPosition(u, x, y)
            if (GetUnitX(u) - x)*(GetUnitX(u) - x) + (GetUnitY(u) - y)*(GetUnitY(u) - y) <= 2304.0 and not IsTerrainPathable(GetUnitX(u), GetUnitY(u), PATHING_TYPE_WALKABILITY) then
                set WC3PocUnstuckAgain[i] = WC3PocRecoveryClock + 120
                call WC3Poc_Say(p, "Moved locally onto the safe home landing. No healing or objective progress granted.")
            else
                call SetUnitX(u, dx)
                call SetUnitY(u, dy)
                call WC3Poc_Say(p, "Safe placement wasn't possible. Restored the original position.")
            endif
        endif
    endif
    set u = null
endfunction

function WC3Poc_RecoveryChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local string cmd = GetEventPlayerChatString()
    local integer n = S2I(SubString(cmd, 14, StringLength(cmd)))
    if n >= 1 and n <= WC3PocCrewCount and cmd == "-hero unstuck " + I2S(n) then
        call WC3Poc_RecoveryUnstuck(p, GetPlayerId(p), n)
    endif
    set p = null
endfunction

function WC3Poc_RecoverySet takes player p, string cmd returns nothing
    local integer i = GetPlayerId(p)
    if i < 0 or i >= 12 or WC3PocRecoveryHumanSlots != 1 or GetPlayerController(p) != MAP_CONTROL_USER or GetPlayerSlotState(p) != PLAYER_SLOT_STATE_PLAYING then
        call WC3Poc_Say(p, "Recovery protection is available only in a solo session.")
        return
    endif
    if cmd == "-god on" then
        set WC3PocRecoveryProtection[i] = true
    elseif cmd == "-god off" then
        set WC3PocRecoveryProtection[i] = false
    elseif cmd == "-god" then
        set WC3PocRecoveryProtection[i] = not WC3PocRecoveryProtection[i]
    else
        return
    endif
    if WC3PocRecoveryProtection[i] then
        call WC3Poc_Say(p, "Recovery protection ON. Your units and buildings ignore normal damage. Scripted removals can still happen.")
    else
        call WC3Poc_Say(p, "Recovery protection OFF.")
    endif
endfunction

function WC3Poc_RecoveryProtects takes unit u returns boolean
    local integer i = 0
    if u == null or WC3PocRecoveryHumanSlots != 1 then
        return false
    endif
    set i = GetPlayerId(GetOwningPlayer(u))
    return i >= 0 and i < 12 and WC3PocRecoveryProtection[i]
endfunction

function WC3Poc_RecoveryProtectDamage takes nothing returns nothing
    if GetEventDamage() > 0.0 and WC3Poc_RecoveryProtects(BlzGetEventDamageTarget()) then
        call BlzSetEventDamage(0.0)
    endif
endfunction

function WC3Poc_RecoveryProtectionReset takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= 12
        set WC3PocRecoveryProtection[i] = false
        set i = i + 1
    endloop
endfunction

function WC3Poc_RecoveryProtectionChat takes nothing returns nothing
    call WC3Poc_RecoverySet(GetTriggerPlayer(), GetEventPlayerChatString())
endfunction

function WC3Poc_RecoveryInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local trigger damage = CreateTrigger()
    local trigger shipchat = CreateTrigger()
    local trigger prevent = CreateTrigger()
    local trigger protection = CreateTrigger()
    local trigger load = CreateTrigger()
    local integer i = 0
    set WC3PocRecentCombat = InitHashtable()
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            set WC3PocRecoveryHumanSlots = WC3PocRecoveryHumanSlots + 1
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-hero unstuck ", false)
            call TriggerRegisterPlayerChatEvent(shipchat, Player(i), "-ship unstuck ", false)
            call TriggerRegisterPlayerChatEvent(protection, Player(i), "-god", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_RecoveryChat)
    call TriggerAddAction(shipchat, function WC3Poc_RecoveryShipChat)
    call TimerStart(CreateTimer(), 5.0, true, function WC3Poc_RecoveryBerthTick)
    call TriggerAddAction(protection, function WC3Poc_RecoveryProtectionChat)
    call TriggerRegisterAnyUnitEventBJ(prevent, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(prevent, function WC3Poc_RecoveryProtectDamage)
    call TriggerRegisterGameEvent(load, EVENT_GAME_LOADED)
    call TriggerAddAction(load, function WC3Poc_RecoveryProtectionReset)
    call TriggerRegisterAnyUnitEventBJ(damage, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(damage, function WC3Poc_RecoveryCombat)
    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_RecoveryClockTick)
    set chat = null
    set shipchat = null
    set damage = null
    set prevent = null
    set protection = null
    set load = null
endfunction
