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

// Three independent regional councils: Guangzhou, Ryukyu, and Hue.
function WC3Poc_CoastMember takes integer faction returns boolean
    return faction == 1 or faction == 3 or faction == 5
endfunction

function WC3Poc_CoastSeatsValid takes boolean checkSeal returns boolean
    local integer f = 1
    local integer seat = 0
    local integer prior = 0
    local integer other = 0
    loop
        exitwhen f > 5
        set seat = WC3PocFactionSeat[f]
        if not WC3Poc_CoastMember(f) or seat <= 0 or WC3PocPoliticalOwner[seat] != f or WC3PocCoastalWar[f] != 0 or WC3PocPoliticalPressure[seat] >= 5 or WC3PocPortRepairUntil[seat] > WC3PocCouncilRounds then
            return false
        endif
        if checkSeal and (WC3PocCoastSeat[f] != seat or WC3PocCoastEpisode[f] != WC3PocWarEpisode[f] or WC3PocCoastTurnover[f] != WC3PocOfficeTurnover[seat] or WC3PocCoastSovereignSeal[f] != WC3PocOriginalSeatEpoch[seat]) then
            return false
        endif
        set prior = 1
        loop
            exitwhen prior >= f
            set other = WC3PocFactionSeat[prior]
            if seat == other or WC3PocFactionRival[f] == prior or WC3PocFactionRival[prior] == f then
                return false
            endif
            set prior = prior + 2
        endloop
        set f = f + 2
    endloop
    return true
endfunction

function WC3Poc_CoastLive takes nothing returns boolean
    return WC3PocCoastActive > WC3PocCouncilRounds and WC3PocCoastCount == 3 and WC3PocCoastSigned[1] and WC3PocCoastSigned[3] and WC3PocCoastSigned[5] and WC3Poc_CoastSeatsValid(true)
endfunction

function WC3Poc_CoastPending takes nothing returns boolean
    return WC3PocCoastActive == 0 and WC3PocCoastEnvoy > 0 and WC3PocCoastUntil > WC3PocCouncilRounds and WC3PocAllegiance[WC3PocCoastEnvoy - 1] == WC3PocCoastOrigin and WC3Poc_CoastSeatsValid(true)
endfunction

function WC3Poc_CoastOffer takes player p, integer i, integer port returns integer
    local integer f = WC3PocAllegiance[i]
    local integer delegate = WC3PocPoliticalOwner[port]
    if GetPlayerId(p) != i or port <= 0 or not WC3Poc_CoastMember(f) or not WC3Poc_CoastMember(delegate) or WC3PocFactionSeat[delegate] != port or not WC3Poc_PoliticalTradeOpen(p, port) or WC3Poc_CoastLive() then
        return 0
    endif
    if WC3Poc_CoastPending() then
        if WC3PocCoastEnvoy == i + 1 and not WC3PocCoastSigned[delegate] and WC3PocPortRespect[i * 32 + port] >= 7 and WC3PocMarketOffer[port * 16 + 1] >= 2 then
            return 2
        endif
    elseif f == delegate and WC3PocPortRespect[i * 32 + port] >= 8 and WC3Poc_CoastSeatsValid(false) then
        return 1
    endif
    return 0
endfunction

function WC3Poc_CoastCommit takes player p, integer i, integer port, integer action, integer serial returns boolean
    local integer f = 1
    local integer seat = 0
    if port != WC3Poc_LocalPort(p) or serial != WC3PocCoastSerial or action <= 0 or WC3Poc_CoastOffer(p, i, port) != action then
        return false
    endif
    set WC3PocCoastSerial = WC3PocCoastSerial + 1
    if action == 1 then
        set WC3PocCoastOrigin = WC3PocAllegiance[i]
        set WC3PocCoastEnvoy = i + 1
        set WC3PocCoastUntil = WC3PocCouncilRounds + 18
        set WC3PocCoastActive = 0
        set WC3PocCoastCount = 1
        loop
            exitwhen f > 5
            set seat = WC3PocFactionSeat[f]
            set WC3PocCoastSeat[f] = seat
            set WC3PocCoastEpisode[f] = WC3PocWarEpisode[f]
            set WC3PocCoastTurnover[f] = WC3PocOfficeTurnover[seat]
            set WC3PocCoastSovereignSeal[f] = WC3PocOriginalSeatEpoch[seat]
            set WC3PocCoastSigned[f] = f == WC3PocCoastOrigin
            set f = f + 2
        endloop
        call WC3Poc_Say(p, "Your council signed. Visit both other seats for the independent delegates' assent.")
    else
        if WC3PocCoastCount == 2 and not WC3Poc_StoryCost(p, 90, 12) then
            call WC3Poc_Say(p, "Ratification costs 90 gold and 12 lumber. No signature or payment was recorded.")
            return false
        endif
        set f = WC3PocPoliticalOwner[port]
        set WC3PocCoastSigned[f] = true
        set WC3PocCoastCount = WC3PocCoastCount + 1
        if WC3PocCoastCount == 3 then
            set WC3PocCoastActive = WC3PocCouncilRounds + 18
            call WC3Poc_Say(p, "All three councils ratified the coastal compact. Members receive a 1-gold foreign market credit for 18 rounds.")
        else
            call WC3Poc_Say(p, "The local delegate signed. One independent council still needs to assent.")
        endif
    endif
    return true
endfunction

function WC3Poc_CoastTariff takes integer i, integer port returns integer
    local integer f = WC3PocAllegiance[i]
    local integer other = WC3PocPoliticalOwner[port]
    if f != other and WC3Poc_CoastMember(f) and WC3Poc_CoastMember(other) and WC3Poc_CoastLive() and WC3Poc_PoliticalTradeOpen(Player(i), port) then
        return 1
    endif
    return 0
endfunction

function WC3Poc_AccordTariff takes integer i, integer port returns integer
    local integer f = WC3PocAllegiance[i]
    local integer other = WC3PocPoliticalOwner[port]
    if WC3Poc_AccordLeft(f, other, 1) > 0 and WC3PocCoastalWar[f] != other and WC3PocCoastalWar[other] != f then
        return 1
    endif
    return WC3Poc_CoastTariff(i, port)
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
        call WC3Poc_Say(p, "In the final 3 rounds, visit the same foreign council and choose Renew trade accord or Renew non-aggression. The fee is unchanged and remaining rounds carry over.")
    endif
endfunction
