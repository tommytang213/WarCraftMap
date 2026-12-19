function WC3Poc_OriginalTradeRestricted takes player p, integer port returns boolean
    local player landowner = WC3Poc_OriginalSovereign(port)
    local boolean blocked = false
    if landowner != null and landowner != p and GetPlayerId(p) >= 0 and GetPlayerId(p) < 12 and GetPlayerId(landowner) >= 0 and GetPlayerId(landowner) < 12 then
        set blocked = WC3PocOriginalDeclaredWar[GetPlayerId(p) * 16 + GetPlayerId(landowner)] and (IsPlayerEnemy(p, landowner) or IsPlayerEnemy(landowner, p))
    endif
    set landowner = null
    return blocked
endfunction

// Return the first controlling reason without reading market prices or stock.
function WC3Poc_TradeRestriction takes player p, integer port returns integer
    local integer f = WC3PocAllegiance[GetPlayerId(p)]
    local integer owner = WC3PocPoliticalOwner[port]
    if WC3PocPirateBanUntil[GetPlayerId(p) * 32 + port] > WC3PocCouncilRounds then
        return 1
    endif
    if WC3Poc_OriginalTradeRestricted(p, port) then
        return 2
    endif
    if f > 0 and owner > 0 and owner != f and WC3PocCoastalWar[f] == owner then
        return 3
    endif
    return 0
endfunction

function WC3Poc_PoliticalTradeOpen takes player p, integer port returns boolean
    return WC3Poc_TradeRestriction(p, port) == 0
endfunction

function WC3Poc_MarketClosedMessage takes player p, integer port returns string
    local integer reason = WC3Poc_TradeRestriction(p, port)
    if reason == 1 then
        return "This market is closed by a local piracy ban. Council rounds remaining: " + I2S(WC3PocPirateBanUntil[GetPlayerId(p) * 32 + port] - WC3PocCouncilRounds) + "."
    elseif reason == 2 then
        return "The original city owner bars trade after a declaration of war. A one-sided alliance does not reopen it."
    elseif reason == 3 then
        return "Your commission is at war with the local trade authority. An expansion truce can lift this restriction."
    endif
    return "This market is currently closed to your captain."
endfunction
