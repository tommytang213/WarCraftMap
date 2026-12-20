function WC3Poc_SchoolFundClear takes integer i returns nothing
    local integer port = 1
    loop
        exitwhen port > WC3PocPortCount
        if WC3PocSchoolFundDonor[port] == i + 1 then
            set WC3PocSchoolFundDonor[port] = 0
        endif
        set port = port + 1
    endloop
endfunction

function WC3Poc_PolityFormsInit takes nothing returns nothing
    // @POLITY_FORM_CATALOG@
endfunction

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
    elseif owner == 0 or port == WC3PocFactionSeat[owner] or WC3PocCoastalWar[owner] != 0 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocPoliticalPressure[port] >= 5 then
        call WC3Poc_Say(p, "Only an open peripheral harbor under a faction at peace can enter the federation.")
    elseif WC3PocCivicLevel[port] < 2 or WC3PocPortRespect[i * 32 + port] < 14 then
        call WC3Poc_Say(p, "A member port needs tier 2 works and 14 local trust.")
    elseif WC3Poc_StoryCost(p, 140, 24) then
        set WC3PocCommonwealthAutoRice[i] = false
        set WC3PocCommonwealthAutoRepair[i] = false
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
        set WC3PocCommonwealthAutoRice[i] = false
        set WC3PocCommonwealthAutoRepair[i] = false
        set WC3PocCommonwealthMember[i] = 0
        call WC3Poc_Say(p, "The member port returned to its former authority. The commonwealth capital and its treasury remain.")
    endif
endfunction

function WC3Poc_CommonwealthClose takes integer i returns nothing
    local integer f = 1
    set WC3PocPirateCharter[i] = false
    set WC3PocFaithCivicGrant[i] = false
    call WC3Poc_SchoolFundClear(i)
    set WC3PocCommonwealthAutoRice[i] = false
    set WC3PocCommonwealthAutoRepair[i] = false
    set WC3PocCommonwealth[i] = false
    set WC3PocCommonwealthForm[i] = 0
    set WC3PocCommonwealthTreasury[i] = 0
    loop
        exitwhen f > WC3PocFactionCount
        set WC3PocRecognitionUntil[i * 16 + f] = 0
        set f = f + 1
    endloop
endfunction

function WC3Poc_CommonwealthFound takes player p, integer i, integer port, integer form, boolean outlaw returns nothing
    local integer haven = WC3PocHavenPort[i]
    local integer trust = 16
    if outlaw then
        set trust = 14
    endif
    if form <= 0 or form > WC3PocPolityFormCount then
        call WC3Poc_Say(p, "Choose a listed government form.")
    elseif not WC3Poc_CommonwealthCapital(i, port) or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocPoliticalPressure[port] >= 5 then
        call WC3Poc_Say(p, "Found a commonwealth only as the neutral steward at your own open, unblocked free port.")
    elseif WC3PocCommonwealth[i] then
        call WC3Poc_Say(p, "This free port already has a commonwealth government.")
    elseif outlaw and (haven == 0 or not WC3Poc_PoliticalTradeOpen(p, haven) or WC3PocPirateInfamy[i] < 6 or WC3PocPiratePrizeCases[i] < 2 or WC3PocPiratePrizeProceeds[i] < 45) then
        call WC3Poc_Say(p, "A pirate charter needs an open haven berth, an open capital, 6 infamy, 2 recorded prizes and 45 gold in realized prize proceeds.")
    elseif WC3PocCivicLevel[port] < 3 or WC3PocPortRespect[i * 32 + port] < trust then
        call WC3Poc_Say(p, "Founding requires tier 3 works and local trust of " + I2S(trust) + ".")
    elseif WC3Poc_StoryCost(p, 185, 40) then
        set WC3PocCommonwealth[i] = true
        set WC3PocCommonwealthForm[i] = form
        set WC3PocPirateCharter[i] = outlaw
        set WC3PocFaithCivicGrant[i] = false
        set WC3PocCommonwealthTreasury[i] = 0
        call WC3Poc_Say(p, "Commonwealth founded under this charter: " + WC3PocPolityFormName[form] + ". The public levy comes from local production, not personal bank deposits.")
    else
        call WC3Poc_Say(p, "A commonwealth charter costs 185 gold and 40 lumber.")
    endif
endfunction

function WC3Poc_CommonwealthAmend takes player p, integer i, integer port, integer form returns boolean
    local integer trust = 16
    if WC3PocPirateCharter[i] then
        set trust = 14
    endif
    if form <= 0 or form > WC3PocPolityFormCount or form == WC3PocCommonwealthForm[i] then
        call WC3Poc_Say(p, "Choose a different listed government form.")
    elseif not WC3Poc_CommonwealthGoverns(i, port) or WC3PocFreePort[i] != port or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocPoliticalPressure[port] >= 5 or WC3PocCivicLevel[port] < 3 or WC3PocPortRespect[i * 32 + port] < trust then
        call WC3Poc_Say(p, "Amend the charter only at your open, unblocked capital with tier 3 works and founding trust.")
    elseif WC3PocCommonwealthTreasury[i] > WC3PocPolityFormCap[form] then
        call WC3Poc_Say(p, "The new charter holds less public gold. Spend down the treasury through normal relief before amending it.")
    elseif not WC3Poc_StoryCost(p, 70, 12) then
        call WC3Poc_Say(p, "A charter amendment costs 70 personal gold and 12 lumber. Public gold cannot pay the fee.")
    else
        set WC3PocCommonwealthForm[i] = form
        call WC3Poc_Say(p, "Charter amended: " + WC3PocPolityFormName[form] + ". Treasury, treaties and existing relief deadlines remain unchanged.")
        return true
    endif
    return false
endfunction

function WC3Poc_CommonwealthLevy takes integer port, integer credits returns integer
    local integer i = WC3PocSteward[port] - 1
    local integer levy = 0
    local integer form = 0
    // A closed port retains newly produced credits locally; it does not fund the shared treasury.
    if i < 0 or i >= 12 or credits <= 0 or not WC3Poc_CommonwealthGoverns(i, port) or not WC3Poc_PoliticalTradeOpen(Player(i), port) then
        return credits
    endif
    set form = WC3PocCommonwealthForm[i]
    set levy = IMaxBJ(0, IMinBJ(IMinBJ(WC3PocPolityFormLevy[form], credits), WC3PocPolityFormCap[form] - WC3PocCommonwealthTreasury[i]))
    set WC3PocCommonwealthTreasury[i] = WC3PocCommonwealthTreasury[i] + levy
    return credits - levy
endfunction

function WC3Poc_CommonwealthRelief takes player p, integer i, integer port returns nothing
    local integer k = port * 16 + 1
    local integer added = 0
    local integer form = WC3PocCommonwealthForm[i]
    local integer charge = WC3PocPolityFormRiceCost[form]
    if not WC3Poc_CommonwealthGoverns(i, port) or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Proclaim rice relief in a port governed by your commonwealth and open to you.")
        return
    endif
    if WC3PocCouncilRounds < WC3PocCommonwealthReliefRound[i] then
        call WC3Poc_Say(p, "The relief store will not reopen before the next council review.")
        return
    endif
    set added = IMinBJ(WC3PocPolityFormRice[form], WC3PocOfferCap[k] - WC3PocMarketOffer[k])
    if added <= 0 then
        call WC3Poc_Say(p, "Rice stores already meet their capacity. No treasury funds were used.")
    elseif WC3PocCommonwealthTreasury[i] < added * charge then
        call WC3Poc_Say(p, "The treasury needs more gold for this batch of rice.")
    else
        set WC3PocCommonwealthTreasury[i] = WC3PocCommonwealthTreasury[i] - added * charge
        set WC3PocMarketOffer[k] = WC3PocMarketOffer[k] + added
        set WC3PocCommonwealthReliefRound[i] = WC3PocCouncilRounds + 1
        call WC3Poc_Say(p, "Released public rice lots: " + I2S(added) + ".")
    endif
endfunction

function WC3Poc_CommonwealthPortsOpen takes player p, integer i, integer source, integer port returns boolean
    return port > 0 and source > 0 and source != port and WC3Poc_CommonwealthGoverns(i, port) and WC3Poc_CommonwealthGoverns(i, source) and WC3Poc_PoliticalTradeOpen(p, port) and WC3Poc_PoliticalTradeOpen(p, source) and WC3PocPoliticalPressure[port] < 5 and WC3PocPoliticalPressure[source] < 5
endfunction

// The manual and delegated orders debit the same market stock, cash and cooldown.
function WC3Poc_CommonwealthRiceMove takes integer i, integer source, integer port, integer limit, integer reserve returns integer
    local integer fromKey = source * 16 + 1
    local integer destKey = port * 16 + 1
    local integer lots = 0
    if WC3PocCouncilRounds < WC3PocCommonwealthReliefRound[i] then
        return 0
    endif
    set lots = IMinBJ(WC3PocPolityFormRice[WC3PocCommonwealthForm[i]], WC3PocOfferCap[destKey] - WC3PocMarketOffer[destKey])
    set lots = IMinBJ(lots, limit)
    set lots = IMinBJ(lots, WC3PocMarketOffer[fromKey] - 2)
    set lots = IMinBJ(lots, WC3PocCommonwealthTreasury[i] - reserve)
    if lots <= 0 then
        return 0
    endif
    set WC3PocMarketOffer[fromKey] = WC3PocMarketOffer[fromKey] - lots
    set WC3PocMarketOffer[destKey] = WC3PocMarketOffer[destKey] + lots
    set WC3PocCommonwealthTreasury[i] = WC3PocCommonwealthTreasury[i] - lots
    set WC3PocCommonwealthReliefRound[i] = WC3PocCouncilRounds + 1
    return lots
endfunction

function WC3Poc_CommonwealthRiceTransfer takes player p, integer i, integer port returns nothing
    local integer capital = WC3PocFreePort[i]
    local integer source = WC3PocCommonwealthMember[i]
    local integer lots = 0
    if port != capital then
        set source = capital
    endif
    if not WC3Poc_CommonwealthPortsOpen(p, i, source, port) then
        call WC3Poc_Say(p, "Rice transfers need 2 governed open ports outside a blockade. Request the rice at the receiving port.")
    elseif WC3PocCouncilRounds < WC3PocCommonwealthReliefRound[i] then
        call WC3Poc_Say(p, "The relief store will not reopen before the next council review.")
    else
        set lots = WC3Poc_CommonwealthRiceMove(i, source, port, WC3PocPolityFormRice[WC3PocCommonwealthForm[i]], 0)
        if lots == 0 then
            call WC3Poc_Say(p, "No rice moved. The source must keep 2 lots, the receiving market needs room, and transport costs 1 treasury gold per lot.")
        else
            call WC3Poc_Say(p, "Public rice transferred from " + WC3PocPortName[source] + ": " + I2S(lots) + ".")
        endif
    endif
endfunction

function WC3Poc_CommonwealthRiceOrders takes player p, integer i, integer port, boolean enabled returns nothing
    if not enabled then
        set WC3PocCommonwealthAutoRice[i] = false
        call WC3Poc_Say(p, "The standing rice order is cancelled.")
    elseif port != WC3PocFreePort[i] or not WC3Poc_CommonwealthPortsOpen(p, i, port, WC3PocCommonwealthMember[i]) then
        call WC3Poc_Say(p, "Authorize the standing rice order at your open capital with an open member port.")
    else
        set WC3PocCommonwealthAutoRice[i] = true
        call WC3Poc_Say(p, "The council can move capital rice to a short member port. Each lot costs 1 public gold; it keeps 2 capital rice and 3 public gold in reserve.")
    endif
endfunction

function WC3Poc_CommonwealthRiceRound takes nothing returns nothing
    local integer i = 0
    local integer capital = 0
    local integer port = 0
    local integer missing = 0
    local integer lots = 0
    loop
        exitwhen i >= 12
        if WC3PocCommonwealthAutoRice[i] then
            set capital = WC3PocFreePort[i]
            set port = WC3PocCommonwealthMember[i]
            if not WC3Poc_CommonwealthGoverns(i, capital) or not WC3Poc_CommonwealthGoverns(i, port) then
                set WC3PocCommonwealthAutoRice[i] = false
            elseif WC3Poc_CommonwealthPortsOpen(Player(i), i, capital, port) then
                set missing = 2 - WC3PocMarketOffer[port * 16 + 1]
                if missing > 0 then
                    set lots = WC3Poc_CommonwealthRiceMove(i, capital, port, missing, 3)
                    if lots > 0 then
                        call WC3Poc_Say(Player(i), "Council rice sent to " + WC3PocPortName[port] + ": " + I2S(lots) + ".")
                    endif
                endif
            endif
        endif
        set i = i + 1
    endloop
endfunction

function WC3Poc_RecognitionLeft takes integer i, integer f returns integer
    if f <= 0 or f > WC3PocFactionCount or not WC3Poc_CommonwealthGoverns(i, WC3PocFreePort[i]) or WC3PocCoastalWar[f] != 0 or WC3PocPoliticalOwner[WC3PocFactionSeat[f]] != f then
        return 0
    endif
    return IMaxBJ(0, WC3PocRecognitionUntil[i * 16 + f] - WC3PocCouncilRounds)
endfunction

function WC3Poc_RecognitionTariff takes integer i, integer port returns integer
    local integer f = WC3PocPoliticalOwner[port]
    local integer steward = WC3PocSteward[port] - 1
    if f > 0 and WC3Poc_RecognitionLeft(i, f) > 0 then
        return 1
    endif
    if f == 0 and steward >= 0 and steward < 12 and WC3Poc_CommonwealthGoverns(steward, port) and WC3Poc_RecognitionLeft(steward, WC3PocAllegiance[i]) > 0 then
        return 1
    endif
    return 0
endfunction

// Redirect part of an already paid purchase, never an extra charge or
// a transfer from private savings. Requires the foreign buyer's live treaty.
function WC3Poc_CommonwealthTradeRevenue takes integer buyer, integer port, integer paid returns nothing
    local integer steward = WC3PocSteward[port] - 1
    local integer form = 0
    local integer levy = 0
    if paid <= 0 or steward < 0 or steward >= 12 or buyer == steward or WC3PocPoliticalPressure[port] >= 5 or not WC3Poc_CommonwealthGoverns(steward, port) or not WC3Poc_PoliticalTradeOpen(Player(steward), port) or WC3Poc_RecognitionLeft(steward, WC3PocAllegiance[buyer]) <= 0 then
        return
    endif
    set form = WC3PocCommonwealthForm[steward]
    set levy = IMaxBJ(0, IMinBJ(IMinBJ(WC3PocPolityFormTradeRevenue[form], paid), WC3PocPolityFormCap[form] - WC3PocCommonwealthTreasury[steward]))
    set WC3PocCommonwealthTreasury[steward] = WC3PocCommonwealthTreasury[steward] + levy
endfunction

function WC3Poc_RecognitionSign takes player p, integer i, integer port returns nothing
    local integer f = WC3PocPoliticalOwner[port]
    local integer slot = i * 16 + f
    local integer trust = 8
    local integer duration = WC3PocPolityFormRecognitionRounds[WC3PocCommonwealthForm[i]]
    if WC3PocPirateCharter[i] then
        set trust = 12
    endif
    if not WC3Poc_CommonwealthGoverns(i, WC3PocFreePort[i]) or f <= 0 or port != WC3PocFactionSeat[f] or WC3PocCoastalWar[f] != 0 or WC3PocPortRespect[i * 32 + port] < trust or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Recognition needs your established commonwealth and an open foreign seat at peace. Required local trust: " + I2S(trust) + ".")
    elseif WC3PocRecognitionUntil[slot] > WC3PocCouncilRounds then
        call WC3Poc_Say(p, "That faction already recognizes your commonwealth.")
    elseif WC3Poc_StoryCost(p, 28, 4) then
        set WC3PocRecognitionUntil[slot] = WC3PocCouncilRounds + duration
        call WC3Poc_Say(p, "Commercial recognition signed for " + I2S(duration) + " rounds. Both sides save up to 1 gold per lot bought at the other's open markets; war suspends this agreement.")
    else
        call WC3Poc_Say(p, "Seeking recognition costs 28 gold and 4 lumber.")
    endif
endfunction

function WC3Poc_CommonwealthStatus takes player p, integer i, integer port returns nothing
    local integer f = 1
    local integer left = 0
    local integer form = WC3PocCommonwealthForm[i]
    if WC3Poc_CommonwealthGoverns(i, WC3PocFreePort[i]) then
        call WC3Poc_Say(p, "Seek commercial recognition with -pact recognize (28 gold, 4 lumber) at a foreign seat.")
        if port == WC3PocFreePort[i] then
            call WC3Poc_Say(p, "At the capital use -pact amend N to change the government form for 70 personal gold and 12 lumber.")
        endif
        loop
            exitwhen f > WC3PocFactionCount
            if WC3PocRecognitionUntil[i * 16 + f] > WC3PocCouncilRounds then
                set left = WC3Poc_RecognitionLeft(i, f)
                if left > 0 then
                    call WC3Poc_Say(p, WC3PocFactionName[f] + " | recognition rounds left: " + I2S(left))
                else
                    call WC3Poc_Say(p, WC3PocFactionName[f] + " | recognition suspended.")
                endif
            endif
            set f = f + 1
        endloop
    endif
    if WC3Poc_CommonwealthGoverns(i, port) then
        if WC3PocPirateCharter[i] then
            call WC3Poc_Say(p, "Pirate charter: recognition requires 12 trust at the foreign seat. Existing bans remain in force.")
        endif
        call WC3Poc_Say(p, WC3PocPolityFormName[form] + " | treasury: " + I2S(WC3PocCommonwealthTreasury[i]) + "/" + I2S(WC3PocPolityFormCap[form]) + ".")
        if WC3PocPolityFormTradeRevenue[form] > 0 then
            call WC3Poc_Say(p, "The treasury receives 1 gold from each paid purchase by a recognized foreign trader, up to its cap. No extra fee.")
        endif
        call WC3Poc_Say(p, "-pact granary: maximum " + I2S(WC3PocPolityFormRice[form]) + " lots of rice at " + I2S(WC3PocPolityFormRiceCost[form]) + " treasury gold each.")
        if WC3PocCommonwealthMember[i] != 0 then
            if WC3PocCommonwealthAutoRice[i] then
                call WC3Poc_Say(p, "Standing rice order active. Use -pact granary auto off to stop it.")
            elseif port == WC3PocFreePort[i] then
                call WC3Poc_Say(p, "Use -pact granary auto on to keep up to 2 public rice at the member port when possible.")
            endif
            call WC3Poc_Say(p, "-pact granary transfer shifts surplus rice here from the other port instead of buying new stock.")
            call WC3Poc_Say(p, "Commonwealth member: " + WC3PocPortName[WC3PocCommonwealthMember[i]] + ". Use -pact secede while there to return it.")
        else
            call WC3Poc_Say(p, "Use -pact federate at a second chartered peripheral port to admit it.")
        endif
    elseif WC3Poc_CommonwealthCapital(i, port) then
        call WC3Poc_Say(p, "Use -pact found N to choose a charter (185 gold, 40 lumber; tier 3 works and 16 trust).")
        call WC3Poc_Say(p, "With a qualified pirate record use -pact piratefound N instead (14 local trust; stricter foreign recognition).")
    endif
    if WC3Poc_CommonwealthCapital(i, port) then
        set form = 1
        loop
            exitwhen form > WC3PocPolityFormCount
            call WC3Poc_Say(p, I2S(form) + ". " + WC3PocPolityFormName[form] + " | levy " + I2S(WC3PocPolityFormLevy[form]) + " | treasury cap " + I2S(WC3PocPolityFormCap[form]) + " | rice limit and unit cost " + I2S(WC3PocPolityFormRice[form]) + "/" + I2S(WC3PocPolityFormRiceCost[form]) + " | recognition term: " + I2S(WC3PocPolityFormRecognitionRounds[form]) + " | public repair gold: " + I2S(WC3PocPolityFormRepairGold[form]))
            set form = form + 1
        endloop
    endif
endfunction
