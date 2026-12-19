// Sponsor slots are checked against every original promotion condition by build.py.
function WC3Poc_OriginalSponsor takes integer i returns integer
    if i < 0 or i > 5 then
        return -1
    elseif i <= 1 then
        return 7
    elseif i <= 3 then
        return 10
    endif
    return 11
endfunction

function WC3Poc_SponsorWritKind takes player p returns integer
    local integer i = GetPlayerId(p)
    local integer sponsor = WC3Poc_OriginalSponsor(i)
    // A writ is a benefit of a current bilateral alliance, not merely peace.
    if sponsor < 0 or WC3PocOriginalRank[i] < 2 or WC3PocSponsorWritSpent[i] then
        return 0
    endif
    if not IsPlayerAlly(p, Player(sponsor)) or not IsPlayerAlly(Player(sponsor), p) then
        return 0
    endif
    if sponsor == 7 then
        return 1
    elseif sponsor == 10 then
        return 2
    endif
    return 3
endfunction

function WC3Poc_SponsorRefitCost takes player p, integer kind, integer gold, integer lumber returns boolean
    // Only call from the existing refit path after ship, yard, mission, fitting
    // and experience checks. Consume a writ only after the actual debit.
    local boolean useWrit = gold > 15 and kind > 0 and WC3Poc_SponsorWritKind(p) == kind
    if useWrit then
        set gold = gold - 15
    endif
    if not WC3Poc_StoryCost(p, gold, lumber) then
        return false
    endif
    if useWrit then
        set WC3PocSponsorWritSpent[GetPlayerId(p)] = true
        call WC3Poc_Say(p, "Country refit writ redeemed: 15 gold off. No lumber discount.")
    endif
    return true
endfunction

// Rank-three guild privileges bind only when a real bonded freight is booked.
function WC3Poc_SponsorDispatchKind takes player p returns integer
    local integer i = GetPlayerId(p)
    local integer sponsor = WC3Poc_OriginalSponsor(i)
    if sponsor < 0 or WC3PocOriginalRank[i] < 3 then
        return 0
    endif
    if not IsPlayerAlly(p, Player(sponsor)) or not IsPlayerAlly(Player(sponsor), p) then
        return 0
    endif
    if sponsor == 7 then
        return 1
    elseif sponsor == 10 then
        return 3
    endif
    return 5
endfunction

function WC3Poc_DispatchWindow takes player p, integer good returns integer
    if good > 0 and WC3Poc_SponsorDispatchKind(p) == good then
        return 15
    endif
    return 12
endfunction

function WC3Poc_SponsorWorksKind takes player p returns integer
    local integer i = GetPlayerId(p)
    local integer sponsor = WC3Poc_OriginalSponsor(i)
    if sponsor < 0 or WC3PocOriginalRank[i] < 4 or WC3PocSponsorWorksSpent[i] then
        return 0
    endif
    if not IsPlayerAlly(p, Player(sponsor)) or not IsPlayerAlly(Player(sponsor), p) then
        return 0
    endif
    if sponsor == 7 then
        return 6
    elseif sponsor == 10 then
        return 4
    endif
    return 2
endfunction

function WC3Poc_SponsorWorksPrice takes player p, integer good, integer gold returns integer
    if good > 0 and gold > 20 and WC3Poc_SponsorWorksKind(p) == good then
        return gold - 20
    endif
    return gold
endfunction

function WC3Poc_SponsorWorksPay takes player p, integer good, integer gold, integer lumber returns boolean
    local integer quote = WC3Poc_SponsorWorksPrice(p, good, gold)
    if not WC3Poc_StoryCost(p, quote, lumber) then
        return false
    endif
    if quote != gold then
        set WC3PocSponsorWorksSpent[GetPlayerId(p)] = true
        call WC3Poc_Say(p, "Country works warrant redeemed: 20 gold off. No lumber discount.")
    endif
    return true
endfunction
