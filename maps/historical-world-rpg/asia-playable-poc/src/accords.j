function WC3Poc_AccordLeft takes integer f, integer other, integer clause returns integer
    if f <= 0 or other <= 0 or f == other then
        return 0
    endif
    return IMaxBJ(0, WC3PocAccordEnd[WC3Poc_AccordKey(f, other, clause)] - WC3PocCouncilRounds)
endfunction

function WC3Poc_AccordTerm takes player p, integer i, integer port, integer clause, boolean renew returns boolean
    local integer f = WC3PocAllegiance[i]
    local integer other = WC3PocPoliticalOwner[port]
    local integer home = WC3PocFactionSeat[f]
    local integer fee = 70
    local integer lumber = 10
    local integer duration = 12
    local integer key = 0
    local integer remaining = 0
    if clause != 1 and clause != 2 then
        return false
    endif
    if clause == 2 then
        set fee = 85
        set lumber = 12
        set duration = 14
    endif
    if port <= 0 or f <= 0 or other <= 0 or f == other or home <= 0 or port != WC3PocFactionSeat[other] or not WC3Poc_PoliticalTradeOpen(p, port) or not WC3Poc_PoliticalTradeOpen(p, home) or WC3PocPoliticalOwner[home] != f or WC3PocCoastalWar[f] != 0 or WC3PocCoastalWar[other] != 0 or WC3PocPortRespect[i * 32 + home] < 8 or WC3PocPortRespect[i * 32 + port] < 6 then
        return false
    endif
    set remaining = WC3Poc_AccordLeft(f, other, clause)
    if (renew and (remaining <= 0 or remaining > 3)) or (not renew and remaining > 0) then
        return false
    endif
    if not WC3Poc_StoryCost(p, fee, lumber) then
        return false
    endif
    set key = WC3Poc_AccordKey(f, other, clause)
    set WC3PocAccordEnd[key] = WC3PocCouncilRounds + remaining + duration
    return true
endfunction

function WC3Poc_AccordSign takes player p, integer i, integer port, integer clause returns boolean
    return WC3Poc_AccordTerm(p, i, port, clause, false)
endfunction

function WC3Poc_AccordTariff takes integer i, integer port returns integer
    local integer f = WC3PocAllegiance[i]
    local integer other = WC3PocPoliticalOwner[port]
    if WC3Poc_AccordLeft(f, other, 1) > 0 and WC3PocCoastalWar[f] != other and WC3PocCoastalWar[other] != f then
        return 1
    endif
    return 0
endfunction

function WC3Poc_AccordTradeEnd takes integer f, integer other returns nothing
    set WC3PocAccordEnd[WC3Poc_AccordKey(f, other, 1)] = 0
endfunction

function WC3Poc_AccordStatus takes player p, integer f returns nothing
    local integer other = 1
    local integer commercial = 0
    local integer peace = 0
    if f != 0 then
        loop
            exitwhen other > WC3PocFactionCount
            set commercial = WC3Poc_AccordLeft(f, other, 1)
            set peace = WC3Poc_AccordLeft(f, other, 2)
            if commercial > 0 or peace > 0 then
                call WC3Poc_Say(p, WC3PocFactionName[other] + " | trade accord rounds: " + I2S(commercial) + " | non-aggression rounds: " + I2S(peace))
            endif
            set other = other + 1
        endloop
        call WC3Poc_Say(p, "Visit another seat in peacetime: -pact trade (70 gold, 10 lumber) or -pact nonaggression (85 gold, 12 lumber).")
        call WC3Poc_Say(p, "In an accord's final 3 rounds use -pact renewtrade or -pact renewnonaggression at that foreign seat. Same fee; remaining rounds are kept.")
    endif
endfunction
