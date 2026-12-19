function WC3Poc_CommonwealthCapital takes integer i, integer port returns boolean
    return port != 0 and WC3PocFreePort[i] == port and WC3PocFreeFormerFaction[port] > 0 and WC3PocPoliticalOwner[port] == 0 and WC3PocSteward[port] == i + 1 and WC3PocAllegiance[i] == 0
endfunction

function WC3Poc_CommonwealthClose takes integer i returns nothing
    set WC3PocCommonwealth[i] = false
    set WC3PocCommonwealthTreasury[i] = 0
endfunction

function WC3Poc_CommonwealthFound takes player p, integer i, integer port returns nothing
    if not WC3Poc_CommonwealthCapital(i, port) then
        call WC3Poc_Say(p, "Found a commonwealth only as the neutral steward present at your own free port.")
    elseif WC3PocCommonwealth[i] then
        call WC3Poc_Say(p, "This free port already has a commonwealth government.")
    elseif WC3PocCivicLevel[port] < 3 or WC3PocPortRespect[i * 32 + port] < 16 then
        call WC3Poc_Say(p, "Founding requires tier 3 works and 16 local trust.")
    elseif WC3Poc_StoryCost(p, 185, 40) then
        set WC3PocCommonwealth[i] = true
        set WC3PocCommonwealthTreasury[i] = 0
        call WC3Poc_Say(p, "Commonwealth founded. Up to 2 gold per local production tick now goes to its public treasury instead of steward income.")
    else
        call WC3Poc_Say(p, "A commonwealth charter costs 185 gold and 40 lumber.")
    endif
endfunction

function WC3Poc_CommonwealthLevy takes integer port, integer credits returns integer
    local integer i = WC3PocSteward[port] - 1
    local integer levy = 0
    if i < 0 or i >= 12 or credits <= 0 or not WC3PocCommonwealth[i] or not WC3Poc_CommonwealthCapital(i, port) then
        return credits
    endif
    set levy = IMaxBJ(0, IMinBJ(IMinBJ(2, credits), 18 - WC3PocCommonwealthTreasury[i]))
    set WC3PocCommonwealthTreasury[i] = WC3PocCommonwealthTreasury[i] + levy
    return credits - levy
endfunction

function WC3Poc_CommonwealthRelief takes player p, integer i, integer port returns nothing
    local integer k = port * 16 + 1
    local integer added = 0
    if not WC3Poc_CommonwealthCapital(i, port) or not WC3PocCommonwealth[i] or WC3PocPirateBanUntil[i * 32 + port] > WC3PocCouncilRounds then
        call WC3Poc_Say(p, "Proclaim rice relief in your own open commonwealth capital.")
        return
    endif
    if WC3PocCouncilRounds < WC3PocCommonwealthReliefRound[i] then
        call WC3Poc_Say(p, "The relief store will not reopen before the next council review.")
        return
    endif
    set added = IMinBJ(2, WC3PocOfferCap[k] - WC3PocMarketOffer[k])
    if added <= 0 then
        call WC3Poc_Say(p, "Rice stores already meet their capacity. No treasury funds were used.")
    elseif WC3PocCommonwealthTreasury[i] < added * 3 then
        call WC3Poc_Say(p, "The treasury needs 3 gold for each rice lot released.")
    else
        set WC3PocCommonwealthTreasury[i] = WC3PocCommonwealthTreasury[i] - added * 3
        set WC3PocMarketOffer[k] = WC3PocMarketOffer[k] + added
        set WC3PocCommonwealthReliefRound[i] = WC3PocCouncilRounds + 1
        call WC3Poc_Say(p, "Released public rice lots: " + I2S(added) + ".")
    endif
endfunction

function WC3Poc_CommonwealthStatus takes player p, integer i, integer port returns nothing
    if WC3Poc_CommonwealthCapital(i, port) then
        if WC3PocCommonwealth[i] then
            call WC3Poc_Say(p, "Commonwealth treasury: " + I2S(WC3PocCommonwealthTreasury[i]) + "/18. Use -pact granary for up to 2 lots of rice at 3 treasury gold each.")
        else
            call WC3Poc_Say(p, "Use -pact found to found a commonwealth (185 gold and 40 lumber; tier 3 works and 16 trust).")
        endif
    endif
endfunction
