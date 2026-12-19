function WC3Poc_ProgressFoundation takes unit u returns integer
    local integer level = GetHeroLevel(u)
    if level >= 10 then
        return 9
    endif
    if level > 1 then
        return level-1
    endif
    return 0
endfunction

function WC3Poc_ProgressEarned takes unit u returns integer
    local integer level = GetHeroLevel(u)
    if level >= 60 then
        return 11
    elseif level >= 25 then
        return 10
    endif
    return WC3Poc_ProgressFoundation(u)
endfunction

function WC3Poc_ProgressSpend takes player p, unit u, integer key, integer stat returns nothing
    local integer spent = WC3PocProgressStr[key]+WC3PocProgressAgi[key]+WC3PocProgressInt[key]
    if not WC3Poc_CrewAlive(u, p) or not IsUnitType(u, UNIT_TYPE_HERO) then
        call WC3Poc_Say(p, "Only your living named recruit can allocate earned points.")
    elseif spent >= WC3Poc_ProgressEarned(u) then
        call WC3Poc_Say(p, "No unspent points. Earn one at each native level 2-10, then one at 25 and 60.")
    elseif stat == 1 and WC3PocProgressStr[key] < 4 then
        call SetHeroStr(u, GetHeroStr(u, false)+1, true)
        set WC3PocProgressStr[key] = WC3PocProgressStr[key]+1
    elseif stat == 2 and WC3PocProgressAgi[key] < 4 then
        call SetHeroAgi(u, GetHeroAgi(u, false)+1, true)
        set WC3PocProgressAgi[key] = WC3PocProgressAgi[key]+1
    elseif stat == 3 and WC3PocProgressInt[key] < 4 then
        call SetHeroInt(u, GetHeroInt(u, false)+1, true)
        set WC3PocProgressInt[key] = WC3PocProgressInt[key]+1
    else
        call WC3Poc_Say(p, "Allocations cap at four points per stat.")
    endif
endfunction

function WC3Poc_ProgressRevive takes player p, unit u, integer n returns nothing
    local integer port = WC3PocCrewPort[n]
    local integer gold = 45
    if u == null or GetOwningPlayer(u) != p or not IsUnitType(u, UNIT_TYPE_HERO) then
        call WC3Poc_Say(p, "No eligible recruit of yours in that slot.")
    elseif not IsUnitType(u, UNIT_TYPE_DEAD) or GetWidgetLife(u) > 0.405 then
        call WC3Poc_Say(p, "This recruit is not fallen.")
    elseif WC3Poc_FindPortMatching(p, null, port) != port then
        call WC3Poc_Say(p, "Send another living unit to " + WC3PocPortName[port] + " to recover this recruit.")
    else
        set gold = WC3Poc_FaithRelief(GetPlayerId(p), 2, gold + 5*WC3Poc_ProgressFoundation(u))
        if not WC3Poc_StoryCost(p, gold, 8) then
            call WC3Poc_Say(p, "Recovery costs " + I2S(gold) + " gold / 8 lumber.")
        elseif ReviveHero(u, WC3PocCrewLandX[n], WC3PocCrewLandY[n], false) then
            call WC3Poc_Say(p, WC3PocCrewName[n] + " returned to their home port.")
        else
            if WC3Poc_StoryCost(p, -gold, -8) then
                call WC3Poc_Say(p, "The game refused the revival. Payment refunded.")
            endif
        endif
    endif
endfunction

function WC3Poc_ProgressCommand takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string s = GetEventPlayerChatString()
    local integer n = 1
    local integer key
    local unit u = null
    if s == "-hero" then
        call WC3Poc_Say(p, "-hero status | -hero str N | -hero agi N | -hero int N | -hero revive N | -hero unstuck N. One point at each native level 2-10, then one at 25 and 60; max 4 per stat.")
    else
        loop
            exitwhen n > WC3PocCrewCount
            set key = i*8+n
            set u = WC3PocCrewUnit[key]
            if s == "-hero status" and u != null and GetOwningPlayer(u) == p then
                call WC3Poc_Say(p, I2S(n) + ". " + WC3PocCrewName[n] + ": " + I2S(WC3Poc_ProgressEarned(u)-WC3PocProgressStr[key]-WC3PocProgressAgi[key]-WC3PocProgressInt[key]) + " unspent; allocated STR/AGI/INT " + I2S(WC3PocProgressStr[key]) + "/" + I2S(WC3PocProgressAgi[key]) + "/" + I2S(WC3PocProgressInt[key]))
            elseif s == "-hero str " + I2S(n) then
                call WC3Poc_ProgressSpend(p, u, key, 1)
            elseif s == "-hero agi " + I2S(n) then
                call WC3Poc_ProgressSpend(p, u, key, 2)
            elseif s == "-hero int " + I2S(n) then
                call WC3Poc_ProgressSpend(p, u, key, 3)
            elseif s == "-hero revive " + I2S(n) then
                call WC3Poc_ProgressRevive(p, u, n)
            endif
            set n = n+1
        endloop
    endif
    set u = null
    set p = null
endfunction

function WC3Poc_ProgressInit takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        call TriggerRegisterPlayerChatEvent(t, Player(i), "-hero", false)
        set i = i+1
    endloop
    call TriggerAddAction(t, function WC3Poc_ProgressCommand)
    set t = null
endfunction
