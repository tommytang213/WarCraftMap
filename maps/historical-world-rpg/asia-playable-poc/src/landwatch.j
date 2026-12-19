function WC3Poc_WatchEnd takes integer i returns nothing
    local unit threat = WC3PocWatchThreat[i]
    set WC3PocWatchThreat[i] = null
    set WC3PocWatchCaptain[i] = null
    set WC3PocWatchSeconds[i] = 0
    set WC3PocWatchPort[i] = 0
    if threat != null and GetWidgetLife(threat) > 0.405 then
        call RemoveUnit(threat)
    endif
    set threat = null
endfunction

function WC3Poc_WatchStart takes player p, integer i, integer n returns nothing
    local unit captain = WC3PocCompanyUnit[i * 8 + n]
    local unit threat = null
    local integer port = 0
    local integer site = 1
    local real x = 0.0
    local real y = 0.0
    if WC3Poc_CrewAlive(captain, p) and WC3PocCompanyRations[i * 8 + n] > 0 then
        set port = WC3Poc_FindPort(p, captain)
    endif
    if port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Bring that supplied company to an open port.")
    elseif WC3PocWatchPort[i] != 0 or WC3PocWatchPaid[i * 32 + port] then
        call WC3Poc_Say(p, "One active watch at a time. Each harbor pays this bounty once.")
    elseif WC3PocWatchAttempts[i * 32 + port] >= 3 then
        call WC3Poc_Say(p, "The board allows at most 3 sorties at this harbor.")
    elseif not IsPlayerEnemy(Player(PLAYER_NEUTRAL_AGGRESSIVE), p) then
        call WC3Poc_Say(p, "The current game's diplomacy does not permit this encounter.")
    else
        loop
            exitwhen site > WC3PocCrewCount or WC3PocCrewPort[site] == port
            set site = site + 1
        endloop
        if site > WC3PocCrewCount then
            call WC3Poc_Say(p, "The open land watch boards are at Guangzhou, Quanzhou, Ryukyu and Manila.")
        else
            set x = WC3PocCrewLandX[site]
            set y = WC3PocCrewLandY[site]
            if not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
                set threat = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'nban', x, y, 270.0)
            endif
            if threat != null and IssueTargetOrder(threat, "attack", captain) then
                call BlzSetUnitName(threat, "Road Extortionist")
                set WC3PocWatchAttempts[i * 32 + port] = WC3PocWatchAttempts[i * 32 + port] + 1
                set WC3PocWatchCaptain[i] = captain
                set WC3PocWatchThreat[i] = threat
                set WC3PocWatchSeconds[i] = 90
                set WC3PocWatchPort[i] = port
                call WC3Poc_Say(p, WC3PocPortName[port] + " watch posted: defeat the road extortionist with the named company. Bounty 50 gold and 2 local trust.")
            else
                if threat != null then
                    call RemoveUnit(threat)
                endif
                call WC3Poc_Say(p, "The local encounter could not start. No bounty or slot consumed.")
            endif
        endif
    endif
    set captain = null
    set threat = null
endfunction

function WC3Poc_WatchDeath takes nothing returns nothing
    local unit dead = GetTriggerUnit()
    local unit killer = GetKillingUnit()
    local integer i = 0
    local integer port = 0
    loop
        exitwhen i >= 12
        set port = WC3PocWatchPort[i]
        if port != 0 and dead == WC3PocWatchThreat[i] then
            set WC3PocWatchThreat[i] = null
            if killer == WC3PocWatchCaptain[i] and WC3Poc_CrewAlive(killer, Player(i)) and WC3Poc_FindPortMatching(Player(i), killer, port) == port then
                set WC3PocWatchPaid[i * 32 + port] = true
                call WC3Poc_DoctrineLandAward(Player(i))
                set WC3PocPortRespect[i * 32 + port] = WC3PocPortRespect[i * 32 + port] + 2
                call WC3Poc_StoryCost(Player(i), -50, 0)
                call WC3Poc_Say(Player(i), "Land watch paid: 50 gold and 2 local trust.")
            else
                call WC3Poc_Say(Player(i), "The assigned company did not clear the threat locally. No bounty.")
            endif
            call WC3Poc_WatchEnd(i)
        elseif port != 0 and dead == WC3PocWatchCaptain[i] then
            call WC3Poc_Say(Player(i), "Assigned company fell. The watch failed.")
            call WC3Poc_WatchEnd(i)
        endif
        set i = i + 1
    endloop
    set dead = null
    set killer = null
endfunction

function WC3Poc_WatchSecond takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= 12
        if WC3PocWatchPort[i] != 0 then
            set WC3PocWatchSeconds[i] = WC3PocWatchSeconds[i] - 1
            if WC3PocWatchSeconds[i] <= 0 or not WC3Poc_CrewAlive(WC3PocWatchCaptain[i], Player(i)) then
                call WC3Poc_WatchEnd(i)
                call WC3Poc_Say(Player(i), "The watch closed. No bounty.")
            endif
        endif
        set i = i + 1
    endloop
endfunction

function WC3Poc_WatchChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer n = 1
    local string cmd = GetEventPlayerChatString()
    if cmd == "-watch" then
        if WC3PocWatchPort[i] == 0 then
            call WC3Poc_Say(p, "-watch N assigns living supplied company N to the land watch at a muster port. See -company for numbers.")
        else
            call WC3Poc_Say(p, "Land watch in " + WC3PocPortName[WC3PocWatchPort[i]] + ": " + I2S(WC3PocWatchSeconds[i]) + " seconds remain.")
        endif
    else
        loop
            exitwhen n > 4
            if cmd == "-watch " + I2S(n) then
                call WC3Poc_WatchStart(p, i, n)
                exitwhen true
            endif
            set n = n + 1
        endloop
    endif
    set p = null
endfunction

function WC3Poc_WatchInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local trigger deaths = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-watch", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_WatchChat)
    call TriggerRegisterAnyUnitEventBJ(deaths, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(deaths, function WC3Poc_WatchDeath)
    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_WatchSecond)
    set chat = null
    set deaths = null
endfunction
