function WC3Poc_OriginalTradeRestricted takes player p, integer port returns boolean
    local player landowner = WC3Poc_OriginalSovereign(port)
    local boolean blocked = false
    if landowner != null and landowner != p and GetPlayerId(p) >= 0 and GetPlayerId(p) < 12 and GetPlayerId(landowner) >= 0 and GetPlayerId(landowner) < 12 then
        set blocked = WC3PocOriginalDeclaredWar[GetPlayerId(p) * 16 + GetPlayerId(landowner)] and (IsPlayerEnemy(p, landowner) or IsPlayerEnemy(landowner, p))
    endif
    set landowner = null
    return blocked
endfunction

function WC3Poc_PoliticalTradeOpen takes player p, integer port returns boolean
    local integer f = WC3PocAllegiance[GetPlayerId(p)]
    local integer owner = WC3PocPoliticalOwner[port]
    if WC3PocPirateBanUntil[GetPlayerId(p) * 32 + port] > WC3PocCouncilRounds then
        return false
    endif
    if WC3Poc_OriginalTradeRestricted(p, port) then
        return false
    endif
    return f == 0 or owner == f or WC3PocCoastalWar[f] != owner or owner == 0
endfunction
