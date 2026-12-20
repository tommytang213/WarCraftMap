function WC3Poc_WatchTitle takes integer port returns string
    if port == 1 then
        return "Pearl River Embankment"
    elseif port == 2 then
        return "Quanzhou Customs Road"
    elseif port == 6 then
        return "Ryukyu Beacon Track"
    elseif port == 8 then
        return "Manila Storehouse Lane"
    endif
    return ""
endfunction

function WC3Poc_WatchName takes integer port returns string
    if port == 1 then
        return "Levee Extortionist"
    elseif port == 2 then
        return "Customs Road Breaker"
    elseif port == 6 then
        return "Beacon Saboteur"
    elseif port == 8 then
        return "Warehouse Enforcer"
    endif
    return ""
endfunction

function WC3Poc_WatchTime takes integer port returns integer
    if port == 1 then
        return 90
    elseif port == 2 then
        return 75
    elseif port == 6 then
        return 45
    elseif port == 8 then
        return 110
    endif
    return 0
endfunction

function WC3Poc_WatchGold takes integer port returns integer
    if port == 1 then
        return 50
    elseif port == 2 then
        return 65
    elseif port == 6 then
        return 75
    elseif port == 8 then
        return 95
    endif
    return 0
endfunction

function WC3Poc_WatchTrust takes integer port returns integer
    if port == 1 then
        return 2
    elseif port == 2 then
        return 2
    elseif port == 6 then
        return 3
    elseif port == 8 then
        return 3
    endif
    return 0
endfunction

function WC3Poc_WatchTune takes unit threat, integer port returns nothing
    if port == 2 then
        call BlzSetUnitMaxHP(threat, BlzGetUnitMaxHP(threat) + 40)
    elseif port == 8 then
        call BlzSetUnitMaxHP(threat, BlzGetUnitMaxHP(threat) + 80)
    endif
    call SetWidgetLife(threat, I2R(BlzGetUnitMaxHP(threat)))
    if port == 6 then
        call BlzSetUnitArmor(threat, BlzGetUnitArmor(threat) + 1.0)
    elseif port == 8 then
        call BlzSetUnitArmor(threat, BlzGetUnitArmor(threat) + 2.0)
    endif
endfunction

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
        if site > WC3PocCrewCount or WC3Poc_WatchTime(port) == 0 then
            call WC3Poc_Say(p, "The open land watch boards are at Guangzhou, Quanzhou, Ryukyu and Manila.")
        else
            set x = WC3PocCrewLandX[site]
            set y = WC3PocCrewLandY[site]
            if not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
                set threat = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'nban', x, y, 270.0)
            endif
            if threat != null and IssueTargetOrder(threat, "attack", captain) then
                call BlzSetUnitName(threat, WC3Poc_WatchName(port))
                call WC3Poc_WatchTune(threat, port)
                set WC3PocWatchAttempts[i * 32 + port] = WC3PocWatchAttempts[i * 32 + port] + 1
                set WC3PocWatchCaptain[i] = captain
                set WC3PocWatchThreat[i] = threat
                set WC3PocWatchSeconds[i] = WC3Poc_WatchTime(port)
                set WC3PocWatchPort[i] = port
                call WC3Poc_Say(p, WC3Poc_WatchTitle(port) + ": defeat the " + WC3Poc_WatchName(port) + " with the assigned company in " + I2S(WC3Poc_WatchTime(port)) + " seconds. Bounty " + I2S(WC3Poc_WatchGold(port)) + " gold and " + I2S(WC3Poc_WatchTrust(port)) + " local trust.")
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
                set WC3PocPortRespect[i * 32 + port] = WC3PocPortRespect[i * 32 + port] + WC3Poc_WatchTrust(port)
                call WC3Poc_StoryCost(Player(i), 0 - WC3Poc_WatchGold(port), 0)
                call WC3Poc_Say(Player(i), WC3Poc_WatchTitle(port) + " paid: " + I2S(WC3Poc_WatchGold(port)) + " gold and " + I2S(WC3Poc_WatchTrust(port)) + " local trust.")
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

function WC3Poc_WatchOwnerChanged takes nothing returns nothing
    local unit changed = GetTriggerUnit()
    local integer i = 0
    if changed != null then
        loop
            exitwhen i >= 12
            if WC3PocWatchPort[i] != 0 and WC3PocWatchCaptain[i] == changed and GetOwningPlayer(changed) != Player(i) then
                call WC3Poc_WatchEnd(i)
                call WC3Poc_Say(Player(i), "Assigned company changed hands. The watch ended without bounty.")
            endif
            set i = i + 1
        endloop
    endif
    set changed = null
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

function WC3Poc_WatchPreview takes player p, integer i, integer n returns nothing
    local unit company = null
    local integer port = 0
    local integer key = i * 8 + n
    if n >= 1 and n <= 4 then
        set company = WC3PocCompanyUnit[key]
    endif
    if WC3Poc_CrewAlive(company, p) then
        set port = WC3Poc_FindPort(p, company)
    endif
    if port <= 0 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3Poc_WatchTime(port) <= 0 then
        call WC3Poc_Say(p, "Bring an owned company to an open muster port to preview its land watch.")
    else
        call WC3Poc_Say(p, WC3Poc_WatchTitle(port) + " | watch timer " + I2S(WC3Poc_WatchTime(port)) + " seconds | bounty " + I2S(WC3Poc_WatchGold(port)) + " gold | trust " + I2S(WC3Poc_WatchTrust(port)) + ".")
        if WC3PocWatchPaid[i * 32 + port] then
            call WC3Poc_Say(p, "You have already received this watch's bounty.")
        else
            call WC3Poc_Say(p, "Attempts remaining here: " + I2S(IMaxBJ(0, 3 - WC3PocWatchAttempts[i * 32 + port])) + ". No attempt started.")
        endif
        if WC3PocCompanyRations[key] == 0 then
            call WC3Poc_Say(p, "Your company needs rations before it can accept.")
        endif
    endif
    set company = null
endfunction

function WC3Poc_WatchAbandon takes player p, integer i returns nothing
    if WC3PocWatchPort[i] > 0 then
        call WC3Poc_WatchEnd(i)
        call WC3Poc_Say(p, "Land watch abandoned. The attempt stays used and no bounty is paid.")
    endif
endfunction

function WC3Poc_WatchChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer n = 1
    local string cmd = GetEventPlayerChatString()
    if cmd == "-watch" then
        if WC3PocWatchPort[i] == 0 then
            call WC3Poc_Say(p, "-watch N assigns living supplied company N to the land watch at a muster port. See -company for numbers.")
            call WC3Poc_Say(p, "-watch preview N shows your company's local terms without starting an attempt.")
        else
            call WC3Poc_Say(p, "Land watch in " + WC3PocPortName[WC3PocWatchPort[i]] + ": " + I2S(WC3PocWatchSeconds[i]) + " seconds remain.")
            call WC3Poc_Say(p, "Use -watch abandon to stop it without a bounty or refund of the attempt.")
        endif
    elseif cmd == "-watch abandon" then
        call WC3Poc_WatchAbandon(p, i)
    else
        loop
            exitwhen n > 4
            if cmd == "-watch preview " + I2S(n) then
                call WC3Poc_WatchPreview(p, i, n)
                exitwhen true
            elseif cmd == "-watch " + I2S(n) then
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
    local trigger transfers = CreateTrigger()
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
    call TriggerRegisterAnyUnitEventBJ(transfers, EVENT_PLAYER_UNIT_CHANGE_OWNER)
    call TriggerAddAction(transfers, function WC3Poc_WatchOwnerChanged)
    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_WatchSecond)
    set chat = null
    set deaths = null
    set transfers = null
endfunction
