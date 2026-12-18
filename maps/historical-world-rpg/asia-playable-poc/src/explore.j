function WC3Poc_ExploreRecord takes player p, integer i, integer port returns nothing
    local integer key = i*32+port
    if not WC3PocExploreCharted[key] then
        set WC3PocExploreCharted[key] = true
        call WC3Poc_Say(p, "Chart recorded: " + WC3PocPortName[port] + ".")
    endif
endfunction

function WC3Poc_ExploreStart takes player p, integer i, integer n returns nothing
    local integer port = WC3PocExploreOrigin[n]
    if WC3PocExploreFound[i*8+n] then
        call WC3Poc_Say(p, "This cache has already paid out.")
    elseif WC3PocExploreActive[i] != 0 then
        call WC3Poc_Say(p, "Finish or release your existing clue (-chart abandon).")
    elseif WC3Poc_FindPortMatching(p, null, port) == 0 then
        call WC3Poc_Say(p, "Read this clue at " + WC3PocPortName[port] + ".")
    else
        set WC3PocExploreActive[i] = n
        set WC3PocExploreScout[i] = WC3PocPortVisitor[i]
        call WC3Poc_ExploreRecord(p, i, port)
        call WC3Poc_Say(p, WC3PocExploreTitle[n] + ": " + WC3PocExploreClue[n])
        call WC3Poc_Say(p, "Bring the same scout to the destination approach and type -chart search.")
    endif
endfunction

function WC3Poc_ExploreSearch takes player p, integer i returns nothing
    local integer n = WC3PocExploreActive[i]
    local integer port = 0
    local unit u = WC3PocExploreScout[i]
    if n == 0 then
        call WC3Poc_Say(p, "No clue active. Type -chart for the board.")
    elseif u == null or GetOwningPlayer(u) != p or GetWidgetLife(u) <= 0.405 or IsUnitType(u, UNIT_TYPE_DEAD) then
        call WC3Poc_Say(p, "The bound scout is unavailable. Use -chart abandon to take this clue again with another scout.")
    else
        set port = WC3PocExploreDestination[n]
        if WC3Poc_FindPortMatching(p, u, port) == 0 then
            call WC3Poc_Say(p, "Your bound scout is not at the clue destination: " + WC3PocPortName[port] + ".")
        elseif WC3PocExploreFound[i*8+n] then
            call WC3Poc_Say(p, "This cache has already paid out.")
        elseif WC3Poc_StoryCost(p, -WC3PocExploreGold[n], -WC3PocExploreLumber[n]) then
            set WC3PocExploreFound[i*8+n] = true
            set WC3PocExploreActive[i] = 0
            set WC3PocExploreScout[i] = null
            call WC3Poc_ExploreRecord(p, i, port)
            call WC3Poc_Say(p, "Recovered " + WC3PocExploreTitle[n] + ": " + I2S(WC3PocExploreGold[n]) + " gold / " + I2S(WC3PocExploreLumber[n]) + " lumber.")
        endif
    endif
    set u = null
endfunction

function WC3Poc_ExploreCommand takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string s = GetEventPlayerChatString()
    local integer n = 1
    if i >= 12 then
        set p = null
        return
    endif
    if s == "-chart" then
        call WC3Poc_Say(p, "-chart visit N | -chart journal | -chart clue 1/2/3 | -chart search | -chart abandon")
        loop
            exitwhen n > 3
            call WC3Poc_Say(p, I2S(n) + ". " + WC3PocExploreTitle[n] + " clue at " + WC3PocPortName[WC3PocExploreOrigin[n]] + ".")
            set n = n+1
        endloop
    elseif s == "-chart journal" then
        loop
            exitwhen n > WC3PocPortCount
            if WC3PocExploreCharted[i*32+n] then
                call WC3Poc_Say(p, "Chart " + I2S(n) + ": " + WC3PocPortName[n])
            endif
            set n = n+1
        endloop
        set n = 1
        loop
            exitwhen n > 3
            if WC3PocExploreFound[i*8+n] then
                call WC3Poc_Say(p, "Recovered: " + WC3PocExploreTitle[n])
            endif
            set n = n+1
        endloop
        set n = WC3PocExploreActive[i]
        if n > 0 then
            call WC3Poc_Say(p, "Active: " + WC3PocExploreClue[n])
        endif
    elseif s == "-chart search" then
        call WC3Poc_ExploreSearch(p, i)
    elseif s == "-chart abandon" then
        set WC3PocExploreActive[i] = 0
        set WC3PocExploreScout[i] = null
        call WC3Poc_Say(p, "Active clue released; no chart records or recovered caches were reset.")
    else
        loop
            exitwhen n > WC3PocPortCount
            if s == "-chart visit " + I2S(n) then
                if WC3Poc_FindPortMatching(p, null, n) == n then
                    call WC3Poc_ExploreRecord(p, i, n)
                else
                    call WC3Poc_Say(p, "Send a land scout to the " + WC3PocPortName[n] + " approach.")
                endif
            elseif n <= 3 and s == "-chart clue " + I2S(n) then
                call WC3Poc_ExploreStart(p, i, n)
            endif
            set n = n+1
        endloop
    endif
    set p = null
endfunction

function WC3Poc_ExploreInit takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set WC3PocExploreOrigin[1] = 1
    set WC3PocExploreDestination[1] = 9
    set WC3PocExploreTitle[1] = "Pearl River tide case"
    set WC3PocExploreClue[1] = "The Guangzhou pilot hid his brass tide table under the customs stair at the Haojing approach."
    set WC3PocExploreGold[1] = 38
    set WC3PocExploreLumber[1] = 4
    set WC3PocExploreOrigin[2] = 2
    set WC3PocExploreDestination[2] = 5
    set WC3PocExploreTitle[2] = "Strait pilot's lockbox"
    set WC3PocExploreClue[2] = "The Quanzhou surveyor's lockbox went ashore at the Tainan approach, beside the grain tally."
    set WC3PocExploreGold[2] = 31
    set WC3PocExploreLumber[2] = 9
    set WC3PocExploreOrigin[3] = 6
    set WC3PocExploreDestination[3] = 11
    set WC3PocExploreTitle[3] = "Northern dispatch chest"
    set WC3PocExploreClue[3] = "The Ryukyu courier left his cedar dispatch chest with the watch at the Nagasaki approach."
    set WC3PocExploreGold[3] = 46
    set WC3PocExploreLumber[3] = 6
    loop
        exitwhen i >= 12
        call TriggerRegisterPlayerChatEvent(t, Player(i), "-chart", false)
        set i = i+1
    endloop
    call TriggerAddAction(t, function WC3Poc_ExploreCommand)
    set t = null
endfunction
