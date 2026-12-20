function WC3Poc_ExploreRecord takes player p, integer i, integer port returns nothing
    local integer key = i*32+port
    if not WC3PocExploreCharted[key] then
        set WC3PocExploreCharted[key] = true
        call WC3Poc_Say(p, "Chart recorded: " + WC3PocPortName[port] + ".")
    endif
endfunction

function WC3Poc_ExploreStartFor takes player p, integer i, integer n, unit visitor returns nothing
    local integer port = WC3PocExploreOrigin[n]
    if WC3PocExploreFound[i*16+n] then
        call WC3Poc_Say(p, "This cache has already paid out.")
    elseif WC3PocExploreActive[i] != 0 then
        call WC3Poc_Say(p, "Finish or release your existing clue from Charts and clues.")
    elseif WC3Poc_FindPortMatching(p, visitor, port) == 0 then
        call WC3Poc_Say(p, "Read this clue at " + WC3PocPortName[port] + ".")
    else
        set WC3PocExploreActive[i] = n
        set WC3PocExploreWaypointSeen[i] = false
        if visitor == null then
            set WC3PocExploreScout[i] = WC3PocPortVisitor[i]
        else
            set WC3PocExploreScout[i] = visitor
        endif
        call WC3Poc_ExploreRecord(p, i, port)
        call WC3Poc_Say(p, WC3PocExploreTitle[n] + ": " + WC3PocExploreClue[n])
        call WC3Poc_Say(p, "Bring the same scout to the next approach, then search from Charts and clues.")
    endif
endfunction

function WC3Poc_ExploreStart takes player p, integer i, integer n returns nothing
    call WC3Poc_ExploreStartFor(p, i, n, null)
endfunction

function WC3Poc_ExploreNextPort takes integer i, integer n returns integer
    if WC3PocExploreWaypoint[n] != 0 and not WC3PocExploreWaypointSeen[i] then
        return WC3PocExploreWaypoint[n]
    endif
    return WC3PocExploreDestination[n]
endfunction

function WC3Poc_ExploreSearch takes player p, integer i returns nothing
    local integer n = WC3PocExploreActive[i]
    local integer port = 0
    local unit u = WC3PocExploreScout[i]
    if n == 0 then
        call WC3Poc_Say(p, "No clue active. Open Charts and clues for the board.")
    elseif u == null or GetOwningPlayer(u) != p or GetWidgetLife(u) <= 0.405 or IsUnitType(u, UNIT_TYPE_DEAD) then
        call WC3Poc_Say(p, "The bound scout is unavailable. Release the clue from Charts and clues to start again with another scout.")
    else
        set port = WC3Poc_ExploreNextPort(i, n)
        if WC3Poc_FindPortMatching(p, u, port) == 0 then
            call WC3Poc_Say(p, "Your bound scout is not at the next clue approach: " + WC3PocPortName[port] + ".")
        elseif port == WC3PocExploreWaypoint[n] then
            set WC3PocExploreWaypointSeen[i] = true
            call WC3Poc_ExploreRecord(p, i, port)
            call WC3Poc_Say(p, WC3PocExploreWaypointText[n])
        elseif WC3PocExploreFound[i*16+n] then
            call WC3Poc_Say(p, "This cache has already paid out.")
        elseif WC3Poc_StoryCost(p, -WC3PocExploreGold[n], -WC3PocExploreLumber[n]) then
            set WC3PocExploreFound[i*16+n] = true
            set WC3PocExploreActive[i] = 0
            set WC3PocExploreWaypointSeen[i] = false
            set WC3PocExploreScout[i] = null
            call WC3Poc_ExploreRecord(p, i, port)
            call WC3Poc_Say(p, "Recovered " + WC3PocExploreTitle[n] + ": " + I2S(WC3PocExploreGold[n]) + " gold / " + I2S(WC3PocExploreLumber[n]) + " lumber.")
        endif
    endif
    set u = null
endfunction

function WC3Poc_ExploreCancel takes player p, integer i returns nothing
    set WC3PocExploreActive[i] = 0
    set WC3PocExploreWaypointSeen[i] = false
    set WC3PocExploreScout[i] = null
    call WC3Poc_Say(p, "Active clue released; no chart records or recovered caches were reset.")
endfunction

function WC3Poc_ExploreJournal takes player p, integer i returns nothing
    local integer n = 1
    loop
        exitwhen n > WC3PocPortCount
        if WC3PocExploreCharted[i*32+n] then
            call WC3Poc_Say(p, "Chart " + I2S(n) + ": " + WC3PocPortName[n])
        endif
        set n = n+1
    endloop
    set n = 1
    loop
        exitwhen n > WC3PocExploreCount
        if WC3PocExploreFound[i*16+n] then
            call WC3Poc_Say(p, "Recovered: " + WC3PocExploreTitle[n])
        endif
        set n = n+1
    endloop
    set n = WC3PocExploreActive[i]
    if n > 0 then
        call WC3Poc_Say(p, "Active: " + WC3PocExploreTitle[n] + ". Next approach: " + WC3PocPortName[WC3Poc_ExploreNextPort(i, n)] + ".")
    endif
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
        call WC3Poc_Say(p, "-chart visit N | -chart journal | -chart clue N | -chart search | -chart abandon")
        loop
            exitwhen n > WC3PocExploreCount
            call WC3Poc_Say(p, I2S(n) + ". " + WC3PocExploreTitle[n] + " clue at " + WC3PocPortName[WC3PocExploreOrigin[n]] + ".")
            set n = n+1
        endloop
        call WC3Poc_Say(p, "For paid survey circuits, use -chart survey.")
    elseif s == "-chart survey" then
        call WC3Poc_SurveyBoard(p, i)
    elseif s == "-chart survey 1" then
        call WC3Poc_SurveyStart(p, i, 1)
    elseif s == "-chart survey 2" then
        call WC3Poc_SurveyStart(p, i, 2)
    elseif s == "-chart survey 3" then
        call WC3Poc_SurveyStart(p, i, 3)
    elseif s == "-chart survey check" then
        call WC3Poc_SurveyCheck(p, i)
    elseif s == "-chart survey abandon" then
        call WC3Poc_SurveyCancel(i)
        call WC3Poc_Say(p, "Survey released. No service or refund was awarded.")
    elseif s == "-chart journal" then
        call WC3Poc_ExploreJournal(p, i)
    elseif s == "-chart search" then
        call WC3Poc_ExploreSearch(p, i)
    elseif s == "-chart abandon" then
        call WC3Poc_ExploreCancel(p, i)
    else
        loop
            exitwhen n > WC3PocPortCount
            if s == "-chart visit " + I2S(n) then
                if WC3Poc_FindPortMatching(p, null, n) == n then
                    call WC3Poc_ExploreRecord(p, i, n)
                else
                    call WC3Poc_Say(p, "Send a land scout to the " + WC3PocPortName[n] + " approach.")
                endif
            elseif n <= WC3PocExploreCount and s == "-chart clue " + I2S(n) then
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
    set WC3PocExploreOrigin[4] = 3
    set WC3PocExploreWaypoint[4] = 4
    set WC3PocExploreDestination[4] = 2
    set WC3PocExploreTitle[4] = "Two Halves of the Seal"
    set WC3PocExploreClue[4] = "A Wenzhou clerk gave only half the tally to a boatman. Ask the scale keepers at Hangzhou."
    set WC3PocExploreWaypointText[4] = "Hangzhou confirms the countersign. Take the same scout to the Quanzhou approach for the matching half."
    set WC3PocExploreGold[4] = 55
    set WC3PocExploreLumber[4] = 8
    set WC3PocExploreOrigin[5] = 7
    set WC3PocExploreWaypoint[5] = 9
    set WC3PocExploreDestination[5] = 1
    set WC3PocExploreTitle[5] = "The Missing Weight"
    set WC3PocExploreClue[5] = "A Hue rice syndicate hidden in the old ledger names a customs stair at the Haojing approach."
    set WC3PocExploreWaypointText[5] = "The stone weight has a Pearl River mark. A Guangzhou tallyman left the original case at the approach."
    set WC3PocExploreGold[5] = 43
    set WC3PocExploreLumber[5] = 13
    set WC3PocExploreOrigin[6] = 10
    set WC3PocExploreWaypoint[6] = 8
    set WC3PocExploreDestination[6] = 5
    set WC3PocExploreTitle[6] = "A Ledger Without Names"
    set WC3PocExploreClue[6] = "Pasalun's harbor master wants the cloth seal checked at the Manila approach, without exposing the crew."
    set WC3PocExploreWaypointText[6] = "The Manila tally lists lots, not people. Recover the sealed duplicate at the Tainan approach."
    set WC3PocExploreGold[6] = 60
    set WC3PocExploreLumber[6] = 6
    loop
        exitwhen i >= 12
        call TriggerRegisterPlayerChatEvent(t, Player(i), "-chart", false)
        set i = i+1
    endloop
    call TriggerAddAction(t, function WC3Poc_ExploreCommand)
    set t = null
endfunction
