function WC3Poc_FaithRelief takes integer i, integer kind, integer price returns integer
    local integer support = WC3PocFaithSupport[i]
    if WC3PocFaith[i] == kind and support > 0 then
        // 5% at the first tier, 8% at the second, and never below 1 gold.
        return IMaxBJ(1, price - price * (2 + 3 * support) / 100)
    endif
    return price
endfunction

function WC3Poc_FaithChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer port = WC3Poc_LocalPort(p)
    local integer current = WC3PocFaith[i]
    local integer host = WC3PocFaithHost[port]
    local integer supported = WC3PocFaithSupport[i]
    local string cmd = GetEventPlayerChatString()
    if cmd == "-faith" then
        if current == 0 then
            call WC3Poc_Say(p, "You are unaffiliated. Affiliation is voluntary and does not gate trade or research.")
        else
            call WC3Poc_Say(p, "Affiliation: " + WC3PocFaithName[current] + ". Support tier " + I2S(supported) + "/2.")
        endif
        if host != 0 then
            call WC3Poc_Say(p, WC3PocFaithName[host] + " meets here. Type -faith join, support, or leave. Enroll or support with 5 local trust.")
        endif
        // @FAITH_HELP@
    elseif cmd == "-faith leave" then
        if current != 0 then
            set WC3PocFaith[i] = 0
            set WC3PocFaithSupport[i] = 0
            call WC3Poc_Say(p, "You are unaffiliated. Former support is not transferable or refundable.")
        endif
    elseif cmd == "-faith join" or cmd == "-faith support" then
        if host == 0 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocPortRespect[i * 32 + port] < 5 then
            call WC3Poc_Say(p, "You need access to a host port and 5 local trust.")
        elseif cmd == "-faith join" then
            if current == 0 then
                set WC3PocFaith[i] = host
                call WC3Poc_Say(p, "Joined " + WC3PocFaithName[host] + ". Support is optional.")
            else
                call WC3Poc_Say(p, "Already affiliated. Leave before joining a different network.")
            endif
        elseif current != host or supported >= 2 then
            call WC3Poc_Say(p, "Support only your own network, up to tier 2.")
        elseif WC3Poc_StoryCost(p, 5 + 5 * supported, 0) then
            set WC3PocFaithSupport[i] = supported + 1
            call WC3Poc_Say(p, "Support recorded. Relief " + I2S(5 + 3 * supported) + "% on eligible gold costs.")
        else
            call WC3Poc_Say(p, "Support costs " + I2S(5 + 5 * supported) + " gold.")
        endif
    endif
    set p = null
endfunction

function WC3Poc_FaithInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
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
