function WC3Poc_HistoryPrepared takes integer port, integer condition returns boolean
    local integer owner = WC3PocPoliticalOwner[port]
    if condition == 1 then
        return WC3PocCivicLevel[port] >= 2
    elseif condition == 2 then
        return owner == 0 or WC3PocCoastalWar[owner] == 0
    endif
    return WC3PocPoliticalDefense[port] >= 4 or WC3Poc_GarrisonStrength(port, owner) >= 1
endfunction

function WC3Poc_HistoryLegacyReady takes integer n returns boolean
    local integer branch = WC3PocHistoryLegacyBranch[n]
    local integer port = WC3PocHistoryPort[n]
    return branch > 0 and WC3PocStoryWorldBranch[branch / 2] == branch and WC3Poc_HistoryPrepared(port, WC3PocHistoryCondition[n])
endfunction

function WC3Poc_HistoryDate takes nothing returns integer
    local integer year = udg_Date[0]
    local integer month = udg_Date[1]
    local integer day = udg_Date[2]
    if year < 1591 or year > 9999 or month < 1 or month > 12 or day < 1 or day > 30 then
        return 0
    endif
    return 10000 * year + 100 * month + day
endfunction

function WC3Poc_HistoryDateText takes integer date returns string
    return I2S(date / 10000) + " year " + I2S(ModuloInteger(date / 100, 100)) + " month " + I2S(ModuloInteger(date, 100)) + " day"
endfunction

function WC3Poc_HistoryTick takes nothing returns nothing
    local integer n = 1
    local integer port = 0
    local integer k = 0
    local integer date = WC3Poc_HistoryDate()
    if date == 0 then
        return
    endif
    loop
        exitwhen n > WC3PocHistoryCount
        set port = WC3PocHistoryPort[n]
        set k = port * 16 + WC3PocHistoryGood[n]
        if WC3PocHistoryOutcome[n] == 0 and WC3PocCouncilRounds >= WC3PocHistoryRound[n] and date >= WC3PocHistoryStartDate[n] then
            set WC3PocHistoryOccurredOn[n] = date
            if WC3Poc_HistoryLegacyReady(n) then
                set WC3PocHistoryOutcome[n] = 3
                set WC3PocHistoryAsk[n] = WC3PocHistoryLegacyAsk[n]
                set WC3PocHistoryBid[n] = WC3PocHistoryLegacyBid[n]
            elseif WC3PocHistoryRecoveryPolicy[n] > 0 and WC3PocOccupationChoice[port] == WC3PocHistoryRecoveryPolicy[n] and WC3PocOccupationOwner[port] == WC3PocPoliticalOwner[port] and WC3PocOccupationOwner[port] > 0 then
                set WC3PocHistoryOutcome[n] = 4
                set WC3PocHistoryAsk[n] = WC3PocHistoryRecoveryAsk[n]
                set WC3PocHistoryBid[n] = WC3PocHistoryRecoveryBid[n]
            elseif WC3Poc_HistoryPrepared(port, WC3PocHistoryCondition[n]) then
                set WC3PocHistoryOutcome[n] = 1
                set WC3PocHistoryAsk[n] = WC3PocHistoryNormalAsk[n]
                set WC3PocHistoryBid[n] = WC3PocHistoryNormalBid[n]
            else
                set WC3PocHistoryOutcome[n] = 2
                set WC3PocHistoryAsk[n] = WC3PocHistoryDivertedAsk[n]
                set WC3PocHistoryBid[n] = WC3PocHistoryDivertedBid[n]
            endif
            set WC3PocHistoryUntil[n] = WC3PocCouncilRounds + WC3PocHistoryDuration[n]
            set WC3PocGazetteAskNow[k] = WC3PocGazetteAskNow[k] + WC3PocHistoryAsk[n]
            set WC3PocGazetteBidNow[k] = WC3PocGazetteBidNow[k] + WC3PocHistoryBid[n]
            call WC3Poc_WorldAnnounce("Chronicle milestone: " + WC3PocHistoryTitle[n] + ". Open Dated chronicle in your captain's logbook.")
        elseif WC3PocHistoryUntil[n] != 0 and WC3PocCouncilRounds >= WC3PocHistoryUntil[n] then
            set WC3PocHistoryUntil[n] = 0
            set WC3PocGazetteAskNow[k] = WC3PocGazetteAskNow[k] - WC3PocHistoryAsk[n]
            set WC3PocGazetteBidNow[k] = WC3PocGazetteBidNow[k] - WC3PocHistoryBid[n]
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_HistoryPage takes player p, integer page returns nothing
    local integer n = WC3PocHistoryCount
    local integer seen = 0
    local integer start = (page - 1) * 4
    local string outcome = ""
    local integer date = WC3Poc_HistoryDate()
    local string title = ""
    if date > 0 then
        call WC3Poc_Say(p, "Harbor chronicle | current campaign date: " + WC3Poc_HistoryDateText(date))
    else
        call WC3Poc_Say(p, "The original campaign calendar has not started.")
    endif
    loop
        exitwhen n < 1
        if WC3PocHistoryOutcome[n] != 0 then
            set seen = seen + 1
            if seen > start and seen <= start + 4 then
                set outcome = WC3PocHistoryClosed[n]
                if WC3PocHistoryOutcome[n] == 1 then
                    set outcome = WC3PocHistoryOpen[n]
                elseif WC3PocHistoryOutcome[n] == 3 then
                    set outcome = WC3PocHistoryLegacyText[n]
                elseif WC3PocHistoryOutcome[n] == 4 then
                    set outcome = WC3PocHistoryRecoveryText[n]
                endif
                set title = WC3PocHistoryTitle[n]
                if WC3PocHistoryYear[n] < 1591 then
                    set title = "Revisiting the history of " + I2S(WC3PocHistoryYear[n]) + ": " + title
                endif
                call WC3Poc_Say(p, WC3Poc_HistoryDateText(WC3PocHistoryOccurredOn[n]) + " | " + title + ": " + outcome)
                if WC3PocHistoryUntil[n] > WC3PocCouncilRounds then
                    call WC3Poc_Say(p, WC3PocPortName[WC3PocHistoryPort[n]] + " | Active buy/sell price change: " + I2S(WC3PocHistoryAsk[n]) + "/" + I2S(WC3PocHistoryBid[n]) + ".")
                endif
            endif
        endif
        set n = n - 1
    endloop
    if seen == 0 then
        call WC3Poc_Say(p, "No dated milestones have resolved yet.")
    elseif seen <= start then
        call WC3Poc_Say(p, "No such chronicle page. Last page: " + I2S((seen + 3) / 4) + ".")
    else
        call WC3Poc_Say(p, "Chronicle page " + I2S(page) + "/" + I2S((seen + 3) / 4) + ".")
        if seen > start + 4 then
            call WC3Poc_Say(p, "Older entries are available from Dated chronicle.")
        endif
    endif
endfunction

function WC3Poc_HistoryRead takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local string cmd = GetEventPlayerChatString()
    local integer page = 0
    if cmd == "-chronicle" then
        call WC3Poc_HistoryPage(p, 1)
    elseif SubString(cmd, 0, 11) == "-chronicle " then
        set page = S2I(SubString(cmd, 11, StringLength(cmd)))
        if page >= 1 and page <= (WC3PocHistoryCount + 3) / 4 and cmd == "-chronicle " + I2S(page) then
            call WC3Poc_HistoryPage(p, page)
        else
            call WC3Poc_Say(p, "Use -chronicle followed by a visible chronicle page number.")
        endif
    endif
    set p = null
endfunction

function WC3Poc_HistoryInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    // @HISTORY_CATALOG@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-chronicle", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_HistoryRead)
    call TimerStart(CreateTimer(), 10.0, true, function WC3Poc_HistoryTick)
    set chat = null
endfunction
