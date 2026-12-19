function WC3Poc_HistoryPrepared takes integer port, integer condition returns boolean
    local integer owner = WC3PocPoliticalOwner[port]
    if condition == 1 then
        return WC3PocCivicLevel[port] >= 2
    elseif condition == 2 then
        return owner == 0 or WC3PocCoastalWar[owner] == 0
    endif
    return WC3PocPoliticalDefense[port] >= 4 or WC3Poc_GarrisonStrength(port, owner) >= 1
endfunction

function WC3Poc_HistoryTick takes nothing returns nothing
    local integer n = 1
    local integer port = 0
    local integer k = 0
    loop
        exitwhen n > WC3PocHistoryCount
        set port = WC3PocHistoryPort[n]
        set k = port * 16 + WC3PocHistoryGood[n]
        if WC3PocHistoryOutcome[n] == 0 and WC3PocCouncilRounds >= WC3PocHistoryRound[n] then
            if WC3Poc_HistoryPrepared(port, WC3PocHistoryCondition[n]) then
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
            call WC3Poc_WorldAnnounce("Chronicle milestone: " + WC3PocHistoryTitle[n] + ". Use -chronicle to see what happened.")
        elseif WC3PocHistoryUntil[n] != 0 and WC3PocCouncilRounds >= WC3PocHistoryUntil[n] then
            set WC3PocHistoryUntil[n] = 0
            set WC3PocGazetteAskNow[k] = WC3PocGazetteAskNow[k] - WC3PocHistoryAsk[n]
            set WC3PocGazetteBidNow[k] = WC3PocGazetteBidNow[k] - WC3PocHistoryBid[n]
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_HistoryRead takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer n = 1
    local boolean seen = false
    local string outcome = ""
    call WC3Poc_Say(p, "HARBOR CHRONICLE | historical years with alternate outcomes. Council rounds compress time.")
    loop
        exitwhen n > WC3PocHistoryCount
        if WC3PocHistoryOutcome[n] != 0 then
            set seen = true
            set outcome = WC3PocHistoryClosed[n]
            if WC3PocHistoryOutcome[n] == 1 then
                set outcome = WC3PocHistoryOpen[n]
            endif
            call WC3Poc_Say(p, I2S(WC3PocHistoryYear[n]) + " | " + WC3PocHistoryTitle[n] + ": " + outcome)
            if WC3PocHistoryUntil[n] != 0 then
                call WC3Poc_Say(p, WC3PocPortName[WC3PocHistoryPort[n]] + " | Active buy/sell price change: " + I2S(WC3PocHistoryAsk[n]) + "/" + I2S(WC3PocHistoryBid[n]) + ".")
            endif
        endif
        set n = n + 1
    endloop
    if not seen then
        call WC3Poc_Say(p, "No dated milestones have resolved yet.")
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
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-chronicle", true)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_HistoryRead)
    call TimerStart(CreateTimer(), 10.0, true, function WC3Poc_HistoryTick)
    set chat = null
endfunction
