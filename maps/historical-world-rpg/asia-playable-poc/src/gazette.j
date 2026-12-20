function WC3Poc_GazetteEligible takes integer n returns boolean
    local integer port = WC3PocGazettePort[n]
    local integer owner = WC3PocPoliticalOwner[port]
    local integer condition = WC3PocGazetteCondition[n]
    if condition == 1 then
        return WC3PocCivicLevel[port] > 0
    elseif condition == 2 then
        return owner != 0 and WC3PocCoastalWar[owner] == 0
    elseif condition == 3 then
        return owner != 0 and WC3PocCoastalWar[owner] != 0
    endif
    return WC3PocFreeFormerFaction[port] != 0
endfunction

function WC3Poc_GazetteMinute takes nothing returns nothing
    local integer n = 1
    local integer k = 0
    local integer episode = 0
    local boolean eligible = false
    loop
        exitwhen n > WC3PocGazetteCount
        set k = WC3PocGazettePort[n] * 16 + WC3PocGazetteGood[n]
        set eligible = WC3Poc_GazetteEligible(n)
        set episode = 0
        if eligible and WC3PocGazettePerWar[n] then
            set episode = WC3PocWarEpisode[WC3PocPoliticalOwner[WC3PocGazettePort[n]]]
        endif
        if WC3PocGazetteUntil[n] > 0 then
            if WC3PocCouncilRounds >= WC3PocGazetteUntil[n] or not eligible or (WC3PocGazettePerWar[n] and episode != WC3PocGazetteLastWar[n]) then
                set WC3PocGazetteUntil[n] = 0
                set WC3PocGazetteAskNow[k] = WC3PocGazetteAskNow[k] - WC3PocGazetteAsk[n]
                set WC3PocGazetteBidNow[k] = WC3PocGazetteBidNow[k] - WC3PocGazetteBid[n]
            endif
        endif
        if WC3PocGazetteUntil[n] == 0 and eligible and WC3PocCouncilRounds >= WC3PocGazetteEarliest[n] and ((WC3PocGazettePerWar[n] and episode > WC3PocGazetteLastWar[n]) or (not WC3PocGazettePerWar[n] and not WC3PocGazetteSeen[n])) then
            set WC3PocGazetteLastWar[n] = episode
            set WC3PocGazetteSeen[n] = true
            set WC3PocGazetteUntil[n] = WC3PocCouncilRounds + WC3PocGazetteDuration[n]
            set WC3PocGazetteAskNow[k] = WC3PocGazetteAskNow[k] + WC3PocGazetteAsk[n]
            set WC3PocGazetteBidNow[k] = WC3PocGazetteBidNow[k] + WC3PocGazetteBid[n]
            call WC3Poc_WorldAnnounce("Gazette: " + WC3PocGazetteTitle[n] + ". Open the local gazette in the harbor menu for details.")
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_GazetteRead takes player p returns nothing
    local integer port = WC3Poc_LocalPort(p)
    local integer n = 1
    local boolean seen = false
    loop
        exitwhen n > WC3PocGazetteCount
        if WC3PocGazetteUntil[n] > WC3PocCouncilRounds and WC3PocGazettePort[n] == port then
            set seen = true
            call WC3Poc_Say(p, WC3PocGazetteTitle[n] + ": " + WC3PocGazetteBody[n] + " Current buy/sell price adjustments: " + I2S(WC3PocGazetteAsk[n]) + "/" + I2S(WC3PocGazetteBid[n]) + " gold.")
        endif
        set n = n + 1
    endloop
    if not seen then
        call WC3Poc_Say(p, "No active local bulletin. Visit a harbor named in the gazette to see its current bulletin.")
    endif
endfunction

function WC3Poc_GazetteChat takes nothing returns nothing
    call WC3Poc_GazetteRead(GetTriggerPlayer())
endfunction

function WC3Poc_GazetteInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    // @GAZETTE_CATALOG@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-gazette", true)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_GazetteChat)
    call TimerStart(CreateTimer(), 10.0, true, function WC3Poc_GazetteMinute)
    set chat = null
endfunction
