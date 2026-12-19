function WC3Poc_CommonwealthCapital takes integer i, integer port returns boolean
    return port != 0 and WC3PocFreePort[i] == port and WC3PocFreeFormerFaction[port] > 0 and WC3PocPoliticalOwner[port] == 0 and WC3PocSteward[port] == i + 1 and WC3PocAllegiance[i] == 0
endfunction

function WC3Poc_CommonwealthGoverns takes integer i, integer port returns boolean
    local integer capital = WC3PocFreePort[i]
    if capital <= 0 or port <= 0 or not WC3PocCommonwealth[i] or not WC3Poc_CommonwealthCapital(i, capital) then
        return false
    endif
    return port == capital or (port == WC3PocCommonwealthMember[i] and WC3PocSteward[port] == i + 1 and WC3PocPoliticalOwner[port] == 0 and WC3PocFreeFormerFaction[port] > 0)
endfunction

function WC3Poc_CommonwealthFederate takes player p, integer i, integer port returns nothing
    local integer owner = WC3PocPoliticalOwner[port]
    local integer capital = WC3PocFreePort[i]
    if port == 0 or not WC3Poc_CommonwealthGoverns(i, capital) or WC3PocCommonwealthMember[i] != 0 or port == capital or WC3PocSteward[port] != i + 1 then
        call WC3Poc_Say(p, "Federation needs a current commonwealth and your presence as steward at a second charter. Only one member port can join.")
    elseif owner == 0 or port == WC3PocFactionSeat[owner] or WC3PocCoastalWar[owner] != 0 or WC3PocPirateBanUntil[i * 32 + port] > WC3PocCouncilRounds then
        call WC3Poc_Say(p, "Only an open peripheral harbor under a faction at peace can enter the federation.")
    elseif WC3PocCivicLevel[port] < 2 or WC3PocPortRespect[i * 32 + port] < 14 then
        call WC3Poc_Say(p, "A member port needs tier 2 works and 14 local trust.")
    elseif WC3Poc_StoryCost(p, 140, 24) then
        set WC3PocCommonwealthMember[i] = port
        set WC3PocFreeFormerFaction[port] = owner
        set WC3PocFreeReserve[port] = false
        call WC3Poc_OfficeVacate(port)
        set WC3PocPoliticalOwner[port] = 0
        set WC3PocPoliticalPressure[port] = 0
        call WC3Poc_Say(p, WC3PocPortName[port] + " joined your commonwealth as a member harbor. The two ports share public revenue and relief.")
    else
        call WC3Poc_Say(p, "Federation costs 140 gold and 24 lumber.")
    endif
endfunction

function WC3Poc_CommonwealthSecede takes player p, integer i, integer port returns nothing
    local integer owner = WC3PocFreeFormerFaction[port]
    if not WC3Poc_CommonwealthGoverns(i, port) or port != WC3PocCommonwealthMember[i] or owner == 0 then
        call WC3Poc_Say(p, "Release a member port only while present in that port.")
    elseif WC3PocCoastalWar[owner] != 0 then
        call WC3Poc_Say(p, "The former authority will not take the member port back while at war.")
    else
        call WC3Poc_OfficeVacate(port)
        set WC3PocPoliticalOwner[port] = owner
        set WC3PocPoliticalPressure[port] = 0
        set WC3PocFreeFormerFaction[port] = 0
        set WC3PocFreeReserve[port] = false
        set WC3PocCommonwealthMember[i] = 0
        call WC3Poc_Say(p, "The member port returned to its former authority. The commonwealth capital and its treasury remain.")
    endif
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
    if i < 0 or i >= 12 or credits <= 0 or not WC3Poc_CommonwealthGoverns(i, port) then
        return credits
    endif
    set levy = IMaxBJ(0, IMinBJ(IMinBJ(2, credits), 18 - WC3PocCommonwealthTreasury[i]))
    set WC3PocCommonwealthTreasury[i] = WC3PocCommonwealthTreasury[i] + levy
    return credits - levy
endfunction

function WC3Poc_CommonwealthRelief takes player p, integer i, integer port returns nothing
    local integer k = port * 16 + 1
    local integer added = 0
    if not WC3Poc_CommonwealthGoverns(i, port) or WC3PocPirateBanUntil[i * 32 + port] > WC3PocCouncilRounds then
        call WC3Poc_Say(p, "Proclaim rice relief in a port governed by your commonwealth and open to you.")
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
    if WC3Poc_CommonwealthGoverns(i, port) then
        call WC3Poc_Say(p, "Commonwealth treasury: " + I2S(WC3PocCommonwealthTreasury[i]) + "/18. Use -pact granary for up to 2 lots of rice at 3 treasury gold each.")
        if WC3PocCommonwealthMember[i] != 0 then
            call WC3Poc_Say(p, "Commonwealth member: " + WC3PocPortName[WC3PocCommonwealthMember[i]] + ". Use -pact secede while there to return it.")
        else
            call WC3Poc_Say(p, "Use -pact federate at a second chartered peripheral port to admit it.")
        endif
    elseif WC3Poc_CommonwealthCapital(i, port) then
        call WC3Poc_Say(p, "Use -pact found to found a commonwealth (185 gold and 40 lumber; tier 3 works and 16 trust).")
    endif
endfunction
