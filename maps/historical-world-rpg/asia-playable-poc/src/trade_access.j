function WC3Poc_PoliticalTradeOpen takes player p, integer port returns boolean
    local integer f = WC3PocAllegiance[GetPlayerId(p)]
    local integer owner = WC3PocPoliticalOwner[port]
    if WC3PocPirateBanUntil[GetPlayerId(p) * 32 + port] > WC3PocCouncilRounds then
        return false
    endif
    return f == 0 or owner == f or WC3PocCoastalWar[f] != owner or owner == 0
endfunction
