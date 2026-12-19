function WC3Poc_CaptiveClear takes integer i returns nothing
    set WC3PocCaptiveEscort[i] = null
    set WC3PocCaptiveSource[i] = 0
    set WC3PocCaptiveBroker[i] = 0
    set WC3PocCaptivePayer[i] = 0
    set WC3PocCaptiveUntil[i] = 0
    set WC3PocCaptiveAuthority[i] = 0
endfunction

function WC3Poc_CaptiveBrokerFor takes player p, integer port returns integer
    local integer j = 1
    local integer best = 0
    local integer owner = WC3PocPoliticalOwner[port]
    local real distance = 0.0
    local real bestDistance = 0.0
    local real dx = 0.0
    local real dy = 0.0
    if owner <= 0 then
        return 0
    endif
    loop
        exitwhen j > WC3PocPortCount
        if j != port and WC3PocPoliticalOwner[j] != owner and WC3Poc_Shipyard(j, 2) and WC3Poc_PoliticalTradeOpen(p, j) then
            set dx = WC3PocPortX[j] - WC3PocPortX[port]
            set dy = WC3PocPortY[j] - WC3PocPortY[port]
            set distance = dx * dx + dy * dy
            if best == 0 or distance < bestDistance then
                set best = j
                set bestDistance = distance
            endif
        endif
        set j = j + 1
    endloop
    return best
endfunction

function WC3Poc_CaptiveAboard takes player p, integer i returns boolean
    local unit escort = WC3PocCaptiveEscort[i]
    local boolean alive = escort != null and GetUnitTypeId(escort) != 0 and GetOwningPlayer(escort) == p and GetWidgetLife(escort) > 0.405 and not IsUnitLoaded(escort) and not IsUnitHidden(escort)
    set escort = null
    return alive and WC3PocCouncilRounds < WC3PocCaptiveUntil[i]
endfunction

function WC3Poc_CaptiveTick takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= 12
        if WC3PocCaptiveBroker[i] != 0 and not WC3Poc_CaptiveAboard(Player(i), i) then
            call WC3Poc_CaptiveClear(i)
            call WC3Poc_Say(Player(i), "The prisoner is no longer available: the deadline passed or the assigned Escort was lost.")
        endif
        set i = i + 1
    endloop
endfunction

function WC3Poc_CaptiveResolve takes player p, integer i, integer term returns nothing
    local integer broker = WC3PocCaptiveBroker[i]
    local integer payer = WC3PocCaptivePayer[i]
    local integer source = WC3PocCaptiveSource[i]
    local integer gold = 45
    local integer credit = 2
    local integer trust = i * 32 + broker
    if broker == 0 or not WC3Poc_CaptiveAboard(p, i) then
        call WC3Poc_CaptiveClear(i)
        call WC3Poc_Say(p, "There is no live prisoner agreement aboard your Escort.")
        return
    endif
    if WC3Poc_FindPortMatching(p, WC3PocCaptiveEscort[i], broker) != broker or not WC3Poc_PoliticalTradeOpen(p, broker) or WC3PocPoliticalOwner[broker] == payer then
        call WC3Poc_Say(p, "Bring the assigned Escort to the named broker while the port is open and outside the payer's control.")
        return
    endif
    if term == 0 then
        if WC3PocCaptiveAuthority[i] < 3 then
            set WC3PocPortRespect[trust] = WC3PocPortRespect[trust] + 2
        endif
        call WC3Poc_CaptiveClear(i)
        call WC3Poc_Say(p, "Prisoner released at the broker. No ransom was paid.")
        return
    endif
    if payer == 0 or WC3PocPoliticalOwner[source] != payer then
        call WC3Poc_Say(p, "The original authority no longer controls the source harbor. It cannot fund a ransom; parole remains open.")
        return
    endif
    if term == 2 then
        set gold = 75
        set credit = 3
        if WC3PocPortRespect[trust] < 5 then
            call WC3Poc_Say(p, "The higher demand needs 5 trust at the broker. You may take the standard offer instead.")
            return
        endif
    elseif term != 1 then
        return
    endif
    if WC3PocFactionWarChest[payer] < credit then
        call WC3Poc_Say(p, "The treasury cannot fund that demand. The prisoner agreement remains open.")
        return
    endif
    if WC3Poc_StoryCost(p, -gold, 0) then
        set WC3PocFactionWarChest[payer] = WC3PocFactionWarChest[payer] - credit
        if WC3PocCaptiveAuthority[i] == 3 then
            set WC3PocPiratePrizeProceeds[i] = WC3PocPiratePrizeProceeds[i] + gold
        endif
        call WC3Poc_CaptiveClear(i)
        call WC3Poc_Say(p, "Ransom settled. Received gold: " + I2S(gold) + ".")
    endif
endfunction

function WC3Poc_CaptiveStatus takes player p, integer i returns nothing
    local integer broker = WC3PocCaptiveBroker[i]
    if broker != 0 and WC3Poc_CaptiveAboard(p, i) then
        call WC3Poc_Say(p, "Prisoner aboard " + GetUnitName(WC3PocCaptiveEscort[i]) + " | Exchange at " + WC3PocPortName[broker] + " | Council rounds left: " + I2S(WC3PocCaptiveUntil[i] - WC3PocCouncilRounds) + ".")
        call WC3Poc_Say(p, "At the broker: -prize ransom (45 gold), -prize demand (75 gold if backed), or -prize parole (release without payment).")
    endif
endfunction
