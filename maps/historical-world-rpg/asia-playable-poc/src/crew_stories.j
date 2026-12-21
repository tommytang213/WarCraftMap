function WC3Poc_CrewPersonalAction takes player p, integer n, integer key, integer action returns nothing
    local integer home = WC3PocCrewPort[n]
    local integer dest = WC3PocCrewPersonalTo[n]
    local integer xp = 0
    local unit u = WC3PocCrewUnit[key]
    if n < 1 or n > WC3PocCrewCount or key != GetPlayerId(p) * 8 + n or not WC3Poc_CrewAlive(u, p) or not IsUnitType(u, UNIT_TYPE_HERO) then
        call WC3Poc_Say(p, "This action needs your living companion.")
    elseif action == 1 then
        if WC3PocCrewPersonal[key] == 0 then
            if WC3Poc_FindPortMatching(p, u, home) == 0 then
                call WC3Poc_Say(p, "Bring the companion to " + WC3PocPortName[home] + " to accept.")
            else
                set WC3PocCrewPersonal[key] = 1
                call WC3Poc_Say(p, WC3PocCrewPersonalTitle[n] + ": " + WC3PocCrewPersonalBrief[n])
                call WC3Poc_Say(p, "Bring this companion to " + WC3PocPortName[dest] + ", then complete the request from the companion roster.")
            endif
        elseif WC3PocCrewPersonal[key] == 1 then
            call WC3Poc_Say(p, "The request is active. Bring the companion to " + WC3PocPortName[dest] + ".")
        else
            call WC3Poc_Say(p, "This companion's request is already resolved.")
        endif
    elseif action == 2 then
        if WC3PocCrewPersonal[key] != 1 or WC3Poc_FindPortMatching(p, u, dest) == 0 then
            call WC3Poc_Say(p, "You need this companion at " + WC3PocPortName[dest] + " with their request active.")
        else
            set WC3PocCrewPersonal[key] = 2
            call WC3Poc_CrewBondCredit(p, u, 4)
            call WC3Poc_StoryCost(p, -45, 0)
            call WC3Poc_Say(p, WC3PocCrewPersonalEnd[n] + " You gained 45 gold.")
            // The voyage is already closed before awarding engine XP.
            // The original level cap/curve still applies; never transfer XP.
            set xp = GetHeroXP(u)
            call AddHeroXP(u, 400, false)
            set xp = GetHeroXP(u) - xp
            if xp > 0 then
                call WC3Poc_Say(p, GetHeroProperName(u) + " | " + "Voyage experience earned: " + I2S(xp))
            endif
        endif
    elseif WC3PocCrewOath[key] then
        call WC3Poc_Say(p, "This companion is already Oathbound.")
    elseif WC3PocCrewPersonal[key] != 2 or WC3PocCrewTrust[key] < 8 or WC3Poc_FindPortMatching(p, u, home) == 0 then
        call WC3Poc_Say(p, "Finish the companion's request, reach 8 trust together, and return to their home port.")
    else
        set WC3PocCrewOath[key] = true
        call WC3Poc_CrewBondApply(u, key)
        call WC3Poc_Say(p, GetHeroProperName(u) + " swore a lasting oath. Total affinity bonus is now +3 to each attribute.")
        call WC3Poc_Say(p, "This companion can now take a special commission from the home harbor board.")
    endif
    set u = null
endfunction

function WC3Poc_CrewPersonalChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer n = 1
    local string cmd = GetEventPlayerChatString()
    loop
        exitwhen n > WC3PocCrewCount
        if cmd == "-crew request " + I2S(n) then
            call WC3Poc_CrewPersonalAction(p, n, i * 8 + n, 1)
            exitwhen true
        elseif cmd == "-crew finish " + I2S(n) then
            call WC3Poc_CrewPersonalAction(p, n, i * 8 + n, 2)
            exitwhen true
        elseif cmd == "-crew oath " + I2S(n) then
            call WC3Poc_CrewPersonalAction(p, n, i * 8 + n, 3)
            exitwhen true
        endif
        set n = n + 1
    endloop
    set p = null
endfunction

function WC3Poc_CrewPersonalInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    // @PERSONAL_STORIES@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-crew ", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_CrewPersonalChat)
    set chat = null
endfunction
