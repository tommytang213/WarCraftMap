function WC3Poc_FaithInfluence takes integer belief returns integer
    local integer port = 1
    local integer f = 1
    local integer total = 0
    local integer i = 0
    local integer capital = 0
    loop
        exitwhen port > WC3PocPortCount
        set total = total + WC3PocFaithShare[port * 4 + belief]
        if WC3PocFaithHost[port] == belief then
            set total = total + 18 + 7 * WC3PocCivicLevel[port]
            if WC3PocPoliticalPressure[port] >= 5 then
                set total = total - 16
            endif
        endif
        set port = port + 1
    endloop
    loop
        exitwhen f > WC3PocFactionCount
        if WC3PocFaithPatron[f * 4 + belief] and WC3PocPoliticalOwner[WC3PocFactionSeat[f]] == f then
            set total = total + 55
        endif
        set f = f + 1
    endloop
    loop
        exitwhen i >= 12
        if WC3PocFaithCivicGrant[i] then
            set capital = WC3PocFreePort[i]
            if WC3Poc_CommonwealthGoverns(i, capital) and WC3PocPoliticalPressure[capital] < 5 then
                set total = total + IMinBJ(24, WC3PocFaithShare[capital * 4 + belief] / 2)
            endif
        endif
        set i = i + 1
    endloop
    return total
endfunction

function WC3Poc_FaithPercent takes integer i, integer belief returns integer
    local integer support = WC3PocFaithSupport[i]
    local integer influence = 0
    if belief == 0 or WC3PocFaith[i] != belief or support == 0 then
        return 0
    endif
    set influence = WC3Poc_FaithInfluence(belief)
    return IMinBJ(WC3PocFaithCap[belief], 12 * support / (support + 2) + 9 * influence / (influence + 480))
endfunction

function WC3Poc_FaithRelief takes integer i, integer kind, integer price returns integer
    return IMaxBJ(1, price - price * WC3Poc_FaithPercent(i, WC3PocFaithReliefProfile[kind]) / 100)
endfunction

// Keep the 8 most recent conversions per captain, including location, costs and prior/new affiliation.
function WC3Poc_FaithChange takes integer i, integer belief, integer port, integer price, integer trust returns nothing
    local integer n = WC3PocFaithChanges[i] + 1
    local integer slot = (i * 8 + ModuloInteger(n - 1, 8)) * 8
    set WC3PocFaithHistory[slot] = n
    set WC3PocFaithHistory[slot + 1] = WC3PocCouncilRounds
    set WC3PocFaithHistory[slot + 2] = WC3PocFaith[i]
    set WC3PocFaithHistory[slot + 3] = belief
    set WC3PocFaithHistory[slot + 4] = port
    set WC3PocFaithHistory[slot + 5] = price
    set WC3PocFaithHistory[slot + 6] = trust
    set WC3PocFaithChanges[i] = n
    set WC3PocFaithChangedAt[i] = WC3PocCouncilRounds
    set WC3PocFaith[i] = belief
    set WC3PocFaithSupport[i] = 0
endfunction

function WC3Poc_FaithSponsor takes player p, integer i, integer port, integer belief, boolean fund returns boolean
    local integer f = WC3PocAllegiance[i]
    local integer k = f * 4 + belief
    if belief < 1 or belief > 2 or f == 0 or port == 0 or port != WC3PocFactionSeat[f] or WC3PocPoliticalOwner[port] != f or WC3PocCoastalWar[f] != 0 or WC3PocPortRespect[i * 32 + port] < 12 or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    if WC3PocFaithPatron[k] == fund then
        return false
    endif
    if fund and not WC3Poc_StoryCost(p, 45, 0) then
        return false
    endif
    set WC3PocFaithPatron[k] = fund
    return true
endfunction

function WC3Poc_FaithCivic takes player p, integer i, integer port, boolean fund returns boolean
    if port == 0 or port != WC3PocFreePort[i] or not WC3Poc_CommonwealthGoverns(i, port) or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Only the founding steward at an open commonwealth capital can change its civic grants.")
        return false
    endif
    if WC3PocFaithCivicGrant[i] == fund then
        return false
    endif
    if fund then
        if WC3PocCommonwealthTreasury[i] < 9 or WC3PocPoliticalPressure[port] >= 5 then
            call WC3Poc_Say(p, "An open civic grant requires 9 public treasury credits and a stable capital.")
            return false
        endif
        set WC3PocCommonwealthTreasury[i] = WC3PocCommonwealthTreasury[i] - 9
        call WC3Poc_Say(p, "The commonwealth funded both local faith networks. No personal affiliations changed.")
    else
        call WC3Poc_Say(p, "The civic grant ended. Previous funding is not refunded.")
    endif
    set WC3PocFaithCivicGrant[i] = fund
    if not fund then
        call WC3Poc_SchoolFundClear(i)
    endif
    return true
endfunction

function WC3Poc_FaithBoard takes player p, integer i, integer port returns nothing
    local integer current = WC3PocFaith[i]
    local integer host = WC3PocFaithHost[port]
    local integer supported = WC3PocFaithSupport[i]
    local integer f = WC3PocAllegiance[i]
    local integer n = 1
    if current == 0 then
        call WC3Poc_Say(p, "You are unaffiliated. Affiliation is voluntary and does not gate trade or research.")
    else
        call WC3Poc_Say(p, "Affiliation: " + WC3PocFaithName[current] + ". Support tier " + I2S(supported) + "/2.")
    endif
    loop
        exitwhen n > 2
        call WC3Poc_Say(p, WC3PocFaithName[n] + " | local community: " + I2S(WC3PocFaithShare[port * 4 + n]) + "% | influence: " + I2S(WC3Poc_FaithInfluence(n)) + " | your relief: " + I2S(WC3Poc_FaithPercent(i, n)) + "% | cap: " + I2S(WC3PocFaithCap[n]) + "%")
        if f != 0 and WC3PocFaithPatron[f * 4 + n] then
            call WC3Poc_Say(p, WC3PocFaithName[n] + " has a grant from " + WC3PocFactionName[f] + ".")
        endif
        set n = n + 1
    endloop
    if host != 0 then
        call WC3Poc_Say(p, WC3PocFaithName[host] + " meets here. With 5 local trust, use the affiliation buttons to join, switch or support. You may also choose Leave your current affiliation.")
    endif
    call WC3Poc_Say(p, "At your open faction seat, use Sponsor or Withdraw for schools or shrines. Choose View affiliation history for recent changes.")
    if port > 0 and port == WC3PocFreePort[i] and WC3Poc_CommonwealthGoverns(i, port) then
        if WC3PocFaithCivicGrant[i] then
            call WC3Poc_Say(p, "Your civic grant is funded. It contributes influence for both networks while the capital is stable.")
        endif
        call WC3Poc_Say(p, "At your capital, choose Fund both networks (9 public gold) or End the commonwealth faith grant.")
    endif
        // @FAITH_HELP@
endfunction

function WC3Poc_FaithHistoryRead takes player p, integer i returns nothing
    local integer n = 1
    local integer slot = 0
    set n = IMaxBJ(1, WC3PocFaithChanges[i] - 7)
    loop
        exitwhen n > WC3PocFaithChanges[i]
        set slot = (i * 8 + ModuloInteger(n - 1, 8)) * 8
        call WC3Poc_Say(p, "Affiliation record " + I2S(n) + " | council round " + I2S(WC3PocFaithHistory[slot + 1]) + " | " + WC3PocFaithName[WC3PocFaithHistory[slot + 2]] + " -> " + WC3PocFaithName[WC3PocFaithHistory[slot + 3]])
        set n = n + 1
    endloop
endfunction

function WC3Poc_FaithPersonal takes player p, integer i, integer port, integer action returns nothing
    local integer current = WC3PocFaith[i]
    local integer host = WC3PocFaithHost[port]
    local integer supported = WC3PocFaithSupport[i]
    if action >= 1 and action <= 3 then
        if WC3PocFaithChanges[i] != 0 and WC3PocCouncilRounds < WC3PocFaithChangedAt[i] + 3 then
            call WC3Poc_Say(p, "Wait 3 council rounds between affiliation changes.")
        elseif action == 3 then
            if current != 0 then
                call WC3Poc_FaithChange(i, 0, port, 0, 0)
                call WC3Poc_Say(p, "You are unaffiliated. Former support is not transferable or refundable.")
            endif
        elseif host == 0 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocPortRespect[i * 32 + port] < 5 then
            call WC3Poc_Say(p, "You need access to a host port and 5 local trust.")
        elseif current == host or (current != 0 and action == 1) or (current == 0 and action == 2) then
            call WC3Poc_Say(p, "Use join if unaffiliated or switch at a different network's host.")
        elseif not WC3Poc_StoryCost(p, 10, 0) then
            call WC3Poc_Say(p, "Joining or switching costs 10 gold.")
        else
            if current != 0 then
                set WC3PocPortRespect[i * 32 + port] = WC3PocPortRespect[i * 32 + port] - 1
                call WC3Poc_FaithChange(i, host, port, 10, 1)
            else
                call WC3Poc_FaithChange(i, host, port, 10, 0)
            endif
            call WC3Poc_Say(p, "Joined " + WC3PocFaithName[host] + ". Support is optional.")
        endif
    elseif action == 4 then
        if host == 0 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocPortRespect[i * 32 + port] < 5 then
            call WC3Poc_Say(p, "You need access to a host port and 5 local trust.")
        elseif current != host or supported >= 2 then
            call WC3Poc_Say(p, "Support only your own network, up to tier 2.")
        elseif WC3Poc_StoryCost(p, 5 + 5 * supported, 0) then
            set WC3PocFaithSupport[i] = supported + 1
            call WC3Poc_Say(p, "Support recorded. Relief " + I2S(WC3Poc_FaithPercent(i, current)) + "% on eligible gold costs.")
        else
            call WC3Poc_Say(p, "Support costs " + I2S(5 + 5 * supported) + " gold.")
        endif
    endif
endfunction

function WC3Poc_FaithGrant takes player p, integer i, integer port, integer n, boolean fund returns nothing
    if WC3Poc_FaithSponsor(p, i, port, n, fund) then
        if fund then
            call WC3Poc_Say(p, "Faction grant recorded. Influence increases without changing anyone's affiliation.")
        else
            call WC3Poc_Say(p, "Faction grant withdrawn. No refund or affiliation change.")
        endif
    elseif fund then
        call WC3Poc_Say(p, "A new grant requires your open faction seat at peace, 12 local trust and 45 gold.")
    else
        call WC3Poc_Say(p, "Withdraw an existing grant at your open faction seat at peace with 12 local trust.")
    endif
endfunction

function WC3Poc_FaithChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer port = WC3Poc_LocalPort(p)
    local string cmd = GetEventPlayerChatString()
    local integer n = 1
    if cmd == "-faith" then
        call WC3Poc_FaithBoard(p, i, port)
    elseif cmd == "-faith civic" or cmd == "-faith civic end" then
        call WC3Poc_FaithCivic(p, i, port, cmd == "-faith civic")
    elseif cmd == "-faith history" then
        call WC3Poc_FaithHistoryRead(p, i)
    elseif cmd == "-faith sponsor 1" or cmd == "-faith sponsor 2" or cmd == "-faith withdraw 1" or cmd == "-faith withdraw 2" then
        if cmd == "-faith sponsor 2" or cmd == "-faith withdraw 2" then
            set n = 2
        endif
        call WC3Poc_FaithGrant(p, i, port, n, cmd == "-faith sponsor 1" or cmd == "-faith sponsor 2")
    elseif cmd == "-faith join" then
        call WC3Poc_FaithPersonal(p, i, port, 1)
    elseif cmd == "-faith switch" then
        call WC3Poc_FaithPersonal(p, i, port, 2)
    elseif cmd == "-faith leave" then
        call WC3Poc_FaithPersonal(p, i, port, 3)
    elseif cmd == "-faith support" then
        call WC3Poc_FaithPersonal(p, i, port, 4)
    endif
    set p = null
endfunction

function WC3Poc_FaithInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    set WC3PocFaithName[0] = "Unaffiliated"
    // @FAITH_CATALOG@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-faith", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_FaithChat)
    set chat = null
endfunction
