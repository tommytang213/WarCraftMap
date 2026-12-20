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

// These five civil commissions belong to the expansion, not the original
// ranks. Each stamp is earned by actually serving one documented freight.
function WC3Poc_CoastalServiceOrder takes integer faction returns integer
    if faction == 1 then
        return 12
    elseif faction == 2 then
        return 22
    elseif faction == 3 then
        return 1
    elseif faction == 4 then
        return 3
    elseif faction == 5 then
        return 5
    endif
    return 0
endfunction

function WC3Poc_CoastalPatron takes player p, integer faction, integer port returns boolean
    local integer i = GetPlayerId(p)
    return faction > 0 and faction <= 5 and port > 0 and WC3PocAllegiance[i] == faction and WC3PocFactionSeat[faction] == port and WC3PocPoliticalOwner[port] == faction and WC3Poc_PoliticalTradeOpen(p, port)
endfunction

function WC3Poc_CoastalHonor takes player p, integer faction, integer port returns boolean
    return WC3Poc_CoastalPatron(p, faction, port) and WC3PocCoastalService[GetPlayerId(p) * 8 + faction]
endfunction

function WC3Poc_StampCoastalService takes player p, integer n, integer port returns nothing
    local integer i = GetPlayerId(p)
    local integer f = WC3PocAllegiance[i]
    local integer k = i * 8 + f
    if n > 0 and n == WC3Poc_CoastalServiceOrder(f) and WC3PocDispatchTo[n] == port and WC3Poc_CoastalPatron(p, f, port) and not WC3PocCoastalService[k] then
        set WC3PocCoastalService[k] = true
        call WC3Poc_Say(p, "Your current coastal commission recorded this delivery. Its local privilege is now listed with your commission.")
    endif
endfunction

function WC3Poc_CoastalHonorBoard takes player p, integer faction returns nothing
    local integer n = WC3Poc_CoastalServiceOrder(faction)
    if n == 0 then
        return
    endif
    if not WC3PocCoastalService[GetPlayerId(p) * 8 + faction] then
        call WC3Poc_Say(p, "Delivery recognized under this commission: " + WC3PocDispatchTitle[n] + ".")
        return
    endif
    if not WC3Poc_CoastalHonor(p, faction, WC3PocFactionSeat[faction]) then
        call WC3Poc_Say(p, "The recorded privilege is paused while your seat cannot honor it.")
    endif
    if faction == 1 then
        call WC3Poc_Say(p, "Guangzhou customs privilege: 2 extra rounds on new bonded freight from the seat.")
    elseif faction == 2 then
        if WC3PocFujianGuaranteeUsed[GetPlayerId(p)] then
            call WC3Poc_Say(p, "The Quanzhou civil bond guarantee has already been used.")
        else
            call WC3Poc_Say(p, "Quanzhou civil bond guarantee: one full refund when an embargoed order qualifies for return at this seat.")
        endif
    elseif faction == 3 then
        call WC3Poc_Say(p, "Ryukyu pilot privilege: 10 gold off a survey outfit.")
    elseif faction == 4 then
        call WC3Poc_Say(p, "Manila cargo privilege: 12 gold off a deep hold at the seat.")
    else
        call WC3Poc_Say(p, "Hue river privilege: 4 gold off a ship repair at the seat.")
    endif
endfunction
