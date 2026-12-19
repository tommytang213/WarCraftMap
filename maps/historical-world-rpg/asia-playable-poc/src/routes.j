function WC3Poc_RoutePing takes player p, integer port, string label, unit traveler returns nothing
    if port <= 0 or port > WC3PocPortCount then
        call WC3Poc_Say(p, "No destination for that objective.")
    else
        if traveler == null then
            call WC3Poc_Say(p, label + ": " + WC3PocPortName[port] + " marked on your minimap.")
        else
            call WC3Poc_Say(p, label + ": take " + GetUnitName(traveler) + " to " + WC3PocPortName[port] + ". Landing marked on your minimap.")
        endif
        if traveler != null and WC3Poc_UsesBerth(traveler) then
            call PingMinimapForPlayer(p, WC3PocPortBerthX[port], WC3PocPortBerthY[port], 5.0)
        else
            call PingMinimapForPlayer(p, WC3PocPortX[port], WC3PocPortY[port], 5.0)
        endif
    endif
endfunction

function WC3Poc_RoutesChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer choice = WC3PocCurrentBranch[i]
    local integer freight = WC3PocDispatchActive[i]
    local integer clue = WC3PocExploreActive[i]
    local integer port = 0
    local integer c = 0
    local string cmd = GetEventPlayerChatString()
    if cmd == "-route" then
        call WC3Poc_Say(p, "Use -route story / freight / clue / war, -route crew N, or -route N for a harbor already in your chart.")
        if choice > 0 then
            call WC3Poc_Say(p, "Story: " + WC3PocStoryTitle[WC3PocCurrentStory[i]] + " -> " + WC3PocPortName[WC3PocStoryDestination[choice]] + ".")
        endif
        if freight > 0 then
            call WC3Poc_Say(p, "Freight: " + WC3PocPortName[WC3PocDispatchTo[freight]] + ", " + I2S(IMaxBJ(0, WC3PocDispatchDeadline[i] - WC3PocCouncilRounds)) + " minutes left.")
        endif
        if clue > 0 then
            call WC3Poc_Say(p, "Clue: " + WC3PocExploreTitle[clue] + ". The pin marks the port, not the hidden cache.")
        endif
    elseif cmd == "-route story" then
        call WC3Poc_RoutePing(p, WC3PocStoryDestination[choice], "Story", WC3PocStoryTraveler[i])
    elseif cmd == "-route freight" then
        call WC3Poc_RoutePing(p, WC3PocDispatchTo[freight], "Freight", WC3PocDispatchCarrier[i])
    elseif cmd == "-route war" then
        set port = WC3Poc_WarObjective(WC3PocAllegiance[i])
        if port != 0 then
            call WC3Poc_RoutePing(p, port, "War objective", null)
        else
            call WC3Poc_Say(p, "No current objective for your faction commission.")
        endif
    elseif cmd == "-route clue" then
        call WC3Poc_RoutePing(p, WC3Poc_ExploreNextPort(i, clue), "Clue coast", WC3PocExploreScout[i])
    elseif SubString(cmd, 0, 12) == "-route crew " then
        set c = S2I(SubString(cmd, 12, StringLength(cmd)))
        if c >= 1 and c <= WC3PocCrewCount and cmd == "-route crew " + I2S(c) then
            if WC3PocCrewPersonal[i * 8 + c] == 1 then
                call WC3Poc_RoutePing(p, WC3PocCrewPersonalTo[c], "Companion voyage", WC3PocCrewUnit[i * 8 + c])
            else
                call WC3Poc_Say(p, "This companion has no active voyage.")
            endif
        endif
    elseif SubString(cmd, 0, 7) == "-route " then
        set port = S2I(SubString(cmd, 7, StringLength(cmd)))
        if port >= 1 and port <= WC3PocPortCount and cmd == "-route " + I2S(port) then
            if WC3PocExploreCharted[i * 32 + port] then
                call WC3Poc_RoutePing(p, port, "Charted harbor", null)
            else
                call WC3Poc_Say(p, "This harbor isn't charted yet. Visit it and use -chart visit followed by its number.")
            endif
        endif
    endif
    set p = null
endfunction

function WC3Poc_RoutesInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-route", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_RoutesChat)
    set chat = null
endfunction
