function WC3Poc_RelicAvailable takes integer i, integer n returns boolean
    if n <= 3 then
        return WC3PocExploreFound[i * 8 + n]
    endif
    return WC3PocWatchPaid[i * 32 + 8]
endfunction

function WC3Poc_RelicStatLabel takes integer n returns string
    if WC3PocRelicStat[n] == 1 then
        return "STR"
    elseif WC3PocRelicStat[n] == 2 then
        return "AGI"
    endif
    return "INT"
endfunction

function WC3Poc_RelicEffect takes unit u, integer n, integer sign returns nothing
    local integer delta = WC3PocRelicValue[n] * sign
    if WC3PocRelicStat[n] == 1 then
        call SetHeroStr(u, GetHeroStr(u, false) + delta, true)
    elseif WC3PocRelicStat[n] == 2 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + delta, true)
    else
        call SetHeroInt(u, GetHeroInt(u, false) + delta, true)
    endif
endfunction

function WC3Poc_RelicClaim takes player p, integer i, integer n returns nothing
    local integer port = WC3PocRelicPort[n]
    if WC3PocRelicOwned[i * 8 + n] then
        call WC3Poc_Say(p, "That accessory is already in your collection.")
    elseif not WC3Poc_RelicAvailable(i, n) or WC3Poc_FindPortMatching(p, null, port) == 0 or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, WC3PocRelicSource[n] + " Claim at " + WC3PocPortName[port] + " when trade is open.")
    else
        set WC3PocRelicOwned[i * 8 + n] = true
        call WC3Poc_Say(p, "Recovered " + WC3PocRelicName[n] + ". Use -relic equip " + I2S(n) + " N to equip companion N.")
    endif
endfunction

function WC3Poc_RelicEquip takes player p, integer i, integer n, integer c returns nothing
    local integer slot = i * 8 + n
    local integer old = WC3PocRelicWearer[slot]
    local integer key = i * 8 + c
    local integer previous = WC3PocRelicAtCrew[key]
    local unit u = WC3PocCrewUnit[key]
    local unit prior = WC3PocCrewUnit[i * 8 + old]
    local integer port = 0
    if WC3Poc_CrewAlive(u, p) then
        set port = WC3Poc_FindPort(p, u)
    endif
    if not WC3PocRelicOwned[slot] then
        call WC3Poc_Say(p, "Claim that accessory before equipping it.")
    elseif old == c then
        call WC3Poc_Say(p, "That companion already wears the accessory.")
    elseif port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) or GetHeroLevel(u) < WC3PocRelicLevel[n] then
        call WC3Poc_Say(p, "Bring the new wearer to an open port. Required hero level: " + I2S(WC3PocRelicLevel[n]) + ".")
    elseif old != 0 and (not WC3Poc_CrewAlive(prior, p) or WC3Poc_FindPortMatching(p, prior, port) != port) then
        call WC3Poc_Say(p, "Both living companions must meet at the same open port for a transfer.")
    else
        if old != 0 then
            call WC3Poc_RelicEffect(prior, n, -1)
            set WC3PocRelicAtCrew[i * 8 + old] = 0
        endif
        if previous != 0 then
            call WC3Poc_RelicEffect(u, previous, -1)
            set WC3PocRelicWearer[i * 8 + previous] = 0
        endif
        set WC3PocRelicAtCrew[key] = n
        set WC3PocRelicWearer[slot] = c
        call WC3Poc_RelicEffect(u, n, 1)
        call WC3Poc_Say(p, WC3PocCrewName[c] + " now wears " + WC3PocRelicName[n] + ". Replaced pieces remain in your collection.")
    endif
    set u = null
    set prior = null
endfunction

function WC3Poc_RelicChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer n = 1
    local integer c = 1
    local string state = ""
    local string cmd = GetEventPlayerChatString()
    if cmd == "-relic" then
        call WC3Poc_Say(p, "Accessories: -relic claim N, or -relic equip N C (companion C). Each companion wears 1 accessory in addition to coat and kit.")
    endif
    loop
        exitwhen n > 4
        if cmd == "-relic" then
            set c = WC3PocRelicWearer[i * 8 + n]
            set state = WC3PocRelicSource[n]
            if c != 0 then
                set state = "Worn by companion " + I2S(c) + "."
            elseif WC3PocRelicOwned[i * 8 + n] then
                set state = "Owned, not equipped."
            elseif WC3Poc_RelicAvailable(i, n) then
                set state = "Collect at " + WC3PocPortName[WC3PocRelicPort[n]] + "."
            endif
            call WC3Poc_Say(p, I2S(n) + ". " + WC3PocRelicName[n] + " (" + WC3PocRelicGrade[n] + ") | hero level " + I2S(WC3PocRelicLevel[n]) + " | +" + I2S(WC3PocRelicValue[n]) + " " + WC3Poc_RelicStatLabel(n) + ". " + state)
        elseif cmd == "-relic claim " + I2S(n) then
            call WC3Poc_RelicClaim(p, i, n)
        else
            set c = 1
            loop
                exitwhen c > WC3PocCrewCount
                if cmd == "-relic equip " + I2S(n) + " " + I2S(c) then
                    call WC3Poc_RelicEquip(p, i, n, c)
                    exitwhen true
                endif
                set c = c + 1
            endloop
        endif
        set n = n + 1
    endloop
    set p = null
endfunction

function WC3Poc_RelicInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    set WC3PocRelicName[1] = "Engraved Tide Table"
    set WC3PocRelicGrade[1] = "Fine"
    set WC3PocRelicSource[1] = "Complete the 1st chart clue."
    set WC3PocRelicPort[1] = 9
    set WC3PocRelicLevel[1] = 2
    set WC3PocRelicStat[1] = 3
    set WC3PocRelicValue[1] = 3
    set WC3PocRelicName[2] = "Surveyor's Brass Rule"
    set WC3PocRelicGrade[2] = "Superior"
    set WC3PocRelicSource[2] = "Complete the 2nd chart clue."
    set WC3PocRelicPort[2] = 5
    set WC3PocRelicLevel[2] = 3
    set WC3PocRelicStat[2] = 2
    set WC3PocRelicValue[2] = 4
    set WC3PocRelicName[3] = "Cedar Courier Seal"
    set WC3PocRelicGrade[3] = "Rare"
    set WC3PocRelicSource[3] = "Complete the 3rd chart clue."
    set WC3PocRelicPort[3] = 11
    set WC3PocRelicLevel[3] = 3
    set WC3PocRelicStat[3] = 3
    set WC3PocRelicValue[3] = 5
    set WC3PocRelicName[4] = "Manila Watch Signet"
    set WC3PocRelicGrade[4] = "Rare"
    set WC3PocRelicSource[4] = "Win Manila's land watch."
    set WC3PocRelicPort[4] = 8
    set WC3PocRelicLevel[4] = 2
    set WC3PocRelicStat[4] = 1
    set WC3PocRelicValue[4] = 3
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-relic", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_RelicChat)
    set chat = null
endfunction
