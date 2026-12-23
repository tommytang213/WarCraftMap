function WC3Poc_CivicClaim takes player p, integer port returns nothing
    local integer i = GetPlayerId(p)
    if WC3PocSteward[port] != 0 then
        call WC3Poc_Say(p, "This charter is already held by " + GetPlayerName(Player(WC3PocSteward[port] - 1)) + ".")
    elseif WC3PocPortRespect[i * 32 + port] < 6 then
        call WC3Poc_Say(p, "A steward charter requires 6 local trust.")
    elseif WC3Poc_StoryCost(p, 70, 15) then
        set WC3PocSteward[port] = i + 1
        call WC3Poc_Say(p, WC3PocCouncilName[port] + " appoints you harbor steward. This is a civic charter, not ownership of the base map settlement.")
    else
        call WC3Poc_Say(p, "A steward charter costs 70 gold and 15 lumber.")
    endif
endfunction

function WC3Poc_CivicImprove takes player p, integer port returns nothing
    local integer i = GetPlayerId(p)
    local integer level = WC3PocCivicLevel[port]
    local integer good = WC3PocCivicGood[port]
    local integer marketKey = port * 16 + good
    if WC3PocSteward[port] != i + 1 then
        call WC3Poc_Say(p, "Only the local steward can improve the works.")
    elseif level >= 3 then
        call WC3Poc_Say(p, "This site's production is fully improved.")
    elseif WC3PocPortRepairUntil[port] > WC3PocCouncilRounds or WC3PocPoliticalPressure[port] >= 5 then
        call WC3Poc_Say(p, "Works cannot expand during reconstruction or a blockade. Your funds and any sponsor warrant were not used.")
    elseif WC3PocResearchStage[i] < level + 1 then
        call WC3Poc_Say(p, "Fund " + WC3PocTechTitle[level + 1] + " first.")
    elseif WC3Poc_SponsorWorksPay(p, good, 60 + 35 * level, 15 + 8 * level) then
        set WC3PocCivicLevel[port] = level + 1
        set WC3PocOfferCap[marketKey] = WC3PocOfferCap[marketKey] + 2
        set WC3PocMarketOffer[marketKey] = WC3PocMarketOffer[marketKey] + 1
        call WC3Poc_Say(p, WC3PocCivicWorkName[port] + " is now tier " + I2S(level + 1) + ". Larger "+ WC3PocGoodName[WC3PocCivicGood[port]] + " stocks and faster replenishment.")
    else
        call WC3Poc_Say(p, "Works require " + I2S(WC3Poc_SponsorWorksPrice(p, good, 60 + 35 * level)) + " gold and " + I2S(15 + 8 * level) + " lumber.")
    endif
endfunction

function WC3Poc_PilotageCredit takes player p, integer tier returns integer
    local integer naval = udg_KeJiLeiXing[0]
    if tier == 2 and naval != 0 and GetPlayerTechCount(p, naval, true) >= 2 then
        return 12
    endif
    return 0
endfunction

function WC3Poc_CivicStudyPrice takes player p, integer tier returns integer
    local integer base = WC3PocTechGold[tier]
    return IMinBJ(WC3Poc_FaithRelief(GetPlayerId(p), 1, base), base - WC3Poc_PilotageCredit(p, tier))
endfunction

function WC3Poc_CivicStudyLocalPrice takes player p, integer tier, integer port returns integer
    return IMinBJ(WC3Poc_CivicStudyPrice(p, tier), IMaxBJ(1, WC3PocTechGold[tier] - WC3Poc_SchoolFundCredit(p, port)))
endfunction

function WC3Poc_CivicStudyNotice takes player p, integer tier returns nothing
    local integer i = GetPlayerId(p)
    local integer base = WC3PocTechGold[tier]
    local integer faith = base - WC3Poc_FaithRelief(i, 1, base)
    local integer navalCredit = WC3Poc_PilotageCredit(p, tier)
    if WC3PocResearchStage[i] >= tier then
        call WC3Poc_Say(p, "This institution is already funded. Nothing else is due.")
    elseif navalCredit > 0 and navalCredit >= faith then
        call WC3Poc_Say(p, "Your original naval technology applies a tuition credit of " + I2S(navalCredit) + " gold. Discounts do not stack.")
    elseif faith > 0 then
        call WC3Poc_Say(p, "Your faith network applies a tuition credit of " + I2S(faith) + " gold. Discounts do not stack.")
    elseif tier == 2 then
        call WC3Poc_Say(p, "Original naval technology tier 2 qualifies for a 12-gold pilotage credit. Only the better research discount applies.")
    endif
endfunction

function WC3Poc_CivicStudy takes player p, integer port returns nothing
    local integer i = GetPlayerId(p)
    local integer n = WC3PocCivicSchool[port]
    local integer usual = WC3Poc_CivicStudyPrice(p, n)
    local integer gold = WC3Poc_CivicStudyLocalPrice(p, n, port)
    if not WC3Poc_SchoolVisitReady(p, i, port) then
        call WC3Poc_Say(p, "Use the listed school in an open harbor.")
    elseif n == 0 then
        call WC3Poc_Say(p, "This council does not host a research institution.")
    elseif WC3PocResearchStage[i] >= n then
        call WC3Poc_Say(p, WC3PocTechTitle[n] + " is already funded.")
    elseif WC3PocResearchStage[i] < WC3PocTechRequires[n] then
        call WC3Poc_Say(p, "Prerequisite: " + WC3PocTechTitle[WC3PocTechRequires[n]] + ".")
    elseif WC3PocPortRespect[i * 32 + port] < WC3PocTechTrust[n] then
        call WC3Poc_Say(p, "The school requires " + I2S(WC3PocTechTrust[n]) + " local trust.")
    elseif WC3Poc_StoryCost(p, gold, WC3PocTechLumber[n]) then
        if gold < usual then
            set WC3PocSchoolFundDonor[port] = 0
            call WC3Poc_Say(p, "The local school scholarship covered part of your tuition.")
        endif
        set WC3PocResearchStage[i] = n
        call WC3Poc_Say(p, "Funded " + WC3PocTechTitle[n] + ". You can now commission tier " + I2S(n) + " port works.")
    else
        call WC3Poc_Say(p, "Research requires " + I2S(gold) + " gold and " + I2S(WC3PocTechLumber[n]) + " lumber.")
    endif
endfunction

// The original monthly interest/debt policy is deliberately not applied to civic savings.
function WC3Poc_OriginalBankPlayer takes integer i returns boolean
    return i >= 0 and i <= 5
endfunction

function WC3Poc_OriginalBalance takes integer i returns integer
    if WC3Poc_OriginalBankPlayer(i) then
        return udg_ChunKuang[i]
    endif
    return 0
endfunction

function WC3Poc_FinanceStatement takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer port = 1
    local integer amount = 0
    local integer count = 0
    call WC3Poc_Say(p, "Personal cash: " + I2S(GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD)) + " gold.")
    if WC3Poc_OriginalBankPlayer(i) then
        call WC3Poc_Say(p, "Original bank balance (negative means debt): " + I2S(WC3Poc_OriginalBalance(i)) + ". Use the original bank for its funds.")
    else
        call WC3Poc_Say(p, "No verified original bank account for this player slot.")
    endif
    loop
        exitwhen port > WC3PocPortCount
        set amount = WC3PocCivicSavings[i * 32 + port]
        if amount > 0 then
            set count = count + 1
            call WC3Poc_Say(p, WC3PocPortName[port] + " | civic savings: " + I2S(amount) + " gold, withdraw at that harbor.")
        endif
        set port = port + 1
    endloop
    if count == 0 then
        call WC3Poc_Say(p, "No personal civic deposits.")
    endif
    if WC3Poc_CommonwealthGoverns(i, WC3PocFreePort[i]) then
        call WC3Poc_Say(p, "Commonwealth public treasury: " + I2S(WC3PocCommonwealthTreasury[i]) + " gold. Not personal savings.")
    endif
endfunction

function WC3Poc_CivicBank takes player p, integer port, integer amount, boolean deposit returns nothing
    local integer key = GetPlayerId(p) * 32 + port
    if amount <= 0 or amount > 10000 then
        call WC3Poc_Say(p, "Use an amount from 1 to 10000 gold.")
    elseif deposit then
        if WC3PocCivicSavings[key] + amount > 10000 then
            call WC3Poc_Say(p, "This harbor ledger accepts no more than 10000 gold.")
        elseif WC3Poc_StoryCost(p, amount, 0) then
            set WC3PocCivicSavings[key] = WC3PocCivicSavings[key] + amount
            call WC3Poc_Say(p, "Deposited " + I2S(amount) + " gold. Withdraw it at this harbor.")
        else
            call WC3Poc_Say(p, "Insufficient gold; nothing transferred.")
        endif
    elseif WC3PocCivicSavings[key] < amount then
        call WC3Poc_Say(p, "Only " + I2S(WC3PocCivicSavings[key]) + " gold is on deposit here.")
    else
        set WC3PocCivicSavings[key] = WC3PocCivicSavings[key] - amount
        call WC3Poc_StoryCost(p, -amount, 0)
        call WC3Poc_Say(p, "Withdrew " + I2S(amount) + " gold.")
    endif
endfunction

function WC3Poc_CivicCanRebuild takes player p, integer port returns boolean
    return port >= 1 and port <= WC3PocPortCount and WC3PocSteward[port] == GetPlayerId(p) + 1 and WC3PocPortRepairUntil[port] > WC3PocCouncilRounds and WC3PocCivicLevel[port] > 0 and WC3Poc_PoliticalTradeOpen(p, port) and WC3PocPoliticalPressure[port] < 5
endfunction

function WC3Poc_CivicRebuild takes player p, integer port returns nothing
    if not WC3Poc_CivicCanRebuild(p, port) then
        call WC3Poc_Say(p, "Early reconstruction needs the steward, disrupted works, open services and no active blockade.")
    elseif WC3Poc_StoryCost(p, 35, 8) then
        set WC3PocPortRepairUntil[port] = WC3PocCouncilRounds
        call WC3Poc_Say(p, "Reconstruction funded. Normal production resumes on the next work cycle.")
    else
        call WC3Poc_Say(p, "Early reconstruction costs 35 gold and 8 lumber. Otherwise the works reopen when the recovery period ends.")
    endif
endfunction

// A council click selects the building, not the exact visiting unit.
// Use the same current-visitor check as every other localized service.
function WC3Poc_CivicTimberActor takes player p, integer i, integer port returns unit
    local unit carrier = WC3PocCivicWoodActor[i]
    local integer site = WC3PocWorldBoundSite[i]
    if i != GetPlayerId(p) or WC3PocCivicSelectionCount[i] != 1 then
        set carrier = null
        return null
    endif
    if site > 0 then
        if WC3PocWorldRole[site] != WC3PocWorldCouncil or WC3PocWorldBoundCompany[i] != null or WC3PocWorldBoundVessel[i] != null or WC3Poc_LocalPort(p) != port then
            set carrier = null
            return null
        endif
        set carrier = WC3PocWorldBoundActor[i]
    endif
    if carrier == null or GetOwningPlayer(carrier) != p or GetUnitTypeId(carrier) == 0 or GetWidgetLife(carrier) <= 0.405 or WC3Poc_FindPortMatching(p, carrier, port) != port then
        set carrier = null
        return null
    endif
    return carrier
endfunction

function WC3Poc_CivicSelectedTimber takes player p, integer i, integer port returns item
    local unit carrier = WC3Poc_CivicTimberActor(p, i, port)
    local item wood = null
    local integer slot = 0
    if carrier == null then
        set carrier = null
        return null
    endif
    loop
        exitwhen slot >= UnitInventorySize(carrier)
        set wood = UnitItemInSlot(carrier, slot)
        exitwhen wood != null and GetItemTypeId(wood) == 'I00H' and GetItemCharges(wood) <= 1
        set wood = null
        set slot = slot + 1
    endloop
    set carrier = null
    return wood
endfunction

function WC3Poc_CivicRebuildWoodExact takes player p, integer port, unit actor, item exact returns nothing
    local integer i = GetPlayerId(p)
    if not WC3Poc_CivicCanRebuild(p, port) then
        call WC3Poc_Say(p, "Early reconstruction needs the steward, disrupted works, open services and no active blockade.")
    elseif actor == null or actor != WC3Poc_CivicTimberActor(p, i, port) or exact == null or exact != WC3Poc_CivicSelectedTimber(p, i, port) then
        call WC3Poc_Say(p, "The current visitor has no single original timber item. Ledger freight is not accepted here.")
    elseif WC3Poc_StoryCost(p, 35, 6) then
        call RemoveItem(exact)
        set WC3PocPortRepairUntil[port] = WC3PocCouncilRounds
        call WC3Poc_Say(p, "Reconstruction funded with 1 original timber item, 35 gold and 6 lumber. The item is no longer in your bag.")
    else
        call WC3Poc_Say(p, "This reconstruction needs 1 original timber item, 35 gold and 6 lumber. Nothing was taken.")
    endif
endfunction

function WC3Poc_CivicRebuildWood takes player p, integer port returns nothing
    local integer i = GetPlayerId(p)
    call WC3Poc_CivicRebuildWoodExact(p, port, WC3Poc_CivicTimberActor(p, i, port), WC3Poc_CivicSelectedTimber(p, i, port))
endfunction

function WC3Poc_CivicRebuildStore takes player p, integer port returns nothing
    local integer i = GetPlayerId(p)
    local integer row = WC3Poc_WarehouseRow(i, port)
    if not WC3Poc_CivicCanRebuild(p, port) then
        call WC3Poc_Say(p, "Early reconstruction needs the steward, disrupted works, open services and no active blockade.")
    elseif not WC3Poc_WarehouseAccess(p, i, port) or WC3Poc_WarehouseKindCount(row, 6) < 1 then
        call WC3Poc_Say(p, "Use an accessible private warehouse with 1 hardwood lot here. No freight or original items are taken.")
    elseif WC3Poc_StoryCost(p, 35, 6) then
        call WC3Poc_WarehouseSpend(row, 6, 1)
        set WC3PocPortRepairUntil[port] = WC3PocCouncilRounds
        call WC3Poc_Say(p, "Reconstruction funded with 1 stored hardwood lot, 35 gold and 6 lumber.")
    else
        call WC3Poc_Say(p, "Warehouse reconstruction costs 1 stored hardwood lot, 35 gold and 6 lumber. Nothing taken.")
    endif
endfunction

// Admission is checked by the manual or standing public order.
function WC3Poc_CivicPublicRepairCommit takes integer i, integer port, integer charge returns nothing
    local integer wood = port * 16 + 6
    set WC3PocCommonwealthTreasury[i] = WC3PocCommonwealthTreasury[i] - charge
    set WC3PocMarketOffer[wood] = WC3PocMarketOffer[wood] - 1
    set WC3PocPortRepairUntil[port] = WC3PocCouncilRounds
endfunction

function WC3Poc_CivicRebuildPublic takes player p, integer port returns boolean
    local integer i = GetPlayerId(p)
    local integer wood = port * 16 + 6
    local integer charge = WC3PocPolityFormRepairGold[WC3PocCommonwealthForm[i]]
    if not WC3Poc_CivicCanRebuild(p, port) or not WC3Poc_CommonwealthGoverns(i, port) then
        call WC3Poc_Say(p, "Public reconstruction needs disrupted works at an open port governed by your commonwealth.")
    elseif charge <= 0 or WC3PocCommonwealthTreasury[i] < charge or WC3PocMarketOffer[wood] <= 0 then
        call WC3Poc_Say(p, "Public reconstruction needs " + I2S(charge) + " treasury gold and 1 hardwood lot on sale here. Nothing taken.")
    else
        call WC3Poc_CivicPublicRepairCommit(i, port, charge)
        call WC3Poc_Say(p, "Public reconstruction paid: " + I2S(charge) + " treasury gold and 1 local hardwood lot. Production resumes on the next work cycle.")
        return true
    endif
    return false
endfunction

function WC3Poc_CivicPublicRepairOrder takes player p, integer i, integer capital, boolean enabled returns nothing
    local integer member = WC3PocCommonwealthMember[i]
    if not enabled then
        set WC3PocCommonwealthAutoRepair[i] = false
        call WC3Poc_Say(p, "The standing reconstruction order is cancelled.")
    elseif capital != WC3PocFreePort[i] or not WC3Poc_CommonwealthPortsOpen(p, i, capital, member) then
        call WC3Poc_Say(p, "Authorize reconstruction at your open capital with an open member port.")
    else
        set WC3PocCommonwealthAutoRepair[i] = true
        call WC3Poc_Say(p, "Standing reconstruction enabled. Early repairs preserve 5 public gold and 1 local hardwood lot.")
    endif
endfunction

function WC3Poc_CivicPublicRepairRound takes nothing returns nothing
    local integer i = 0
    local integer capital = 0
    local integer member = 0
    local integer charge = 0
    loop
        exitwhen i >= 12
        if WC3PocCommonwealthAutoRepair[i] then
            set capital = WC3PocFreePort[i]
            set member = WC3PocCommonwealthMember[i]
            set charge = WC3PocPolityFormRepairGold[WC3PocCommonwealthForm[i]]
            if not WC3Poc_CommonwealthGoverns(i, capital) or not WC3Poc_CommonwealthGoverns(i, member) then
                set WC3PocCommonwealthAutoRepair[i] = false
            elseif WC3Poc_CommonwealthPortsOpen(Player(i), i, capital, member) and WC3Poc_CivicCanRebuild(Player(i), member) and WC3PocPortRepairUntil[member] >= WC3PocCouncilRounds + 2 and charge > 0 and WC3PocCommonwealthTreasury[i] >= charge + 5 and WC3PocMarketOffer[member * 16 + 6] >= 2 then
                call WC3Poc_CivicPublicRepairCommit(i, member, charge)
                call WC3Poc_Say(Player(i), "The council rebuilt the member port with " + I2S(charge) + " public gold and 1 local hardwood lot: " + WC3PocPortName[member] + ".")
            endif
        endif
        set i = i + 1
    endloop
endfunction

// The completed granary is port infrastructure, not the builder's property.
// Add space once without filling it or paying any production revenue.
function WC3Poc_CivicGranaryOpen takes integer port returns nothing
    local integer rice = port * 16 + 1
    local integer bonus = 0
    if WC3PocGranaryReady[port] > 0 and WC3PocGranaryReady[port] <= WC3PocCouncilRounds and WC3PocGranaryStorage[port] == 0 and WC3PocPoliticalPressure[port] < 5 and WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds then
        set bonus = IMinBJ(3, IMaxBJ(1, WC3PocOfferCap[rice] / 5))
        set WC3PocGranaryStorage[port] = bonus
        set WC3PocOfferCap[rice] = WC3PocOfferCap[rice] + bonus
    endif
endfunction

// The local works pay for handling; neither private gold nor customs levies are duplicated.
function WC3Poc_GrainQualifies takes integer i, integer port returns boolean
    if i < 0 or i >= 12 or port <= 0 or port > WC3PocPortCount then
        return false
    endif
    return WC3PocCivicGood[port] == 1 and WC3PocCivicLevel[port] >= 2 and WC3PocGranaryStorage[port] > 0 and WC3PocResearchStage[i] >= 1 and WC3PocSteward[port] == i + 1 and WC3Poc_OfficeOnDuty(port) > 0 and WC3Poc_PoliticalTradeOpen(Player(i), port) and WC3PocPoliticalPressure[port] < 5 and WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds
endfunction

function WC3Poc_GrainPolicy takes player p, integer i, integer port, boolean active returns boolean
    if port <= 0 or port > WC3PocPortCount or WC3PocSteward[port] != i + 1 then
        call WC3Poc_Say(p, "Only the local steward may set the grain works order.")
    elseif not active then
        set WC3PocGrainCaptain[port] = 0
        call WC3Poc_Say(p, "The grain works order is off.")
        return true
    elseif not WC3Poc_GrainQualifies(i, port) then
        call WC3Poc_Say(p, "A grain works order needs Warehouse Accounts, tier 2 rice works, a working granary, an on-duty deputy and an open stable harbor.")
    else
        set WC3PocGrainCaptain[port] = i + 1
        set WC3PocGrainController[port] = WC3PocPoliticalOwner[port]
        set WC3PocGrainOffice[port] = WC3PocOfficeTurnover[port]
        call WC3Poc_Say(p, "Grain works order set. At most every 3 rounds, spend 2 stored works gold and 1 local hardwood lot for 2 public rice lots. Keeps 2 works gold and 1 hardwood lot in reserve.")
        return true
    endif
    return false
endfunction

function WC3Poc_GrainWork takes integer port, integer remaining returns integer
    local integer i = WC3PocGrainCaptain[port] - 1
    local integer timber = port * 16 + 6
    if i < 0 then
        return 0
    endif
    if WC3PocSteward[port] != i + 1 or WC3PocPoliticalOwner[port] != WC3PocGrainController[port] or WC3PocOfficeTurnover[port] != WC3PocGrainOffice[port] then
        set WC3PocGrainCaptain[port] = 0
    elseif remaining >= 2 and WC3PocCouncilRounds >= WC3PocGrainNext[port] and not WC3PocFreeReserve[port] and WC3Poc_GrainQualifies(i, port) and WC3PocCivicCredits[port] >= 4 and WC3PocMarketOffer[timber] >= 2 then
        set WC3PocCivicCredits[port] = WC3PocCivicCredits[port] - 2
        set WC3PocMarketOffer[timber] = WC3PocMarketOffer[timber] - 1
        set WC3PocGrainNext[port] = WC3PocCouncilRounds + 3
        return 2
    endif
    return 0
endfunction

function WC3Poc_CivicMinute takes nothing returns nothing
    local integer port = 1
    local integer g = 0
    local integer key = 0
    local integer cap = 0
    local integer output = 0
    local integer credits = 0
    local integer stock = 0
    local integer admitted = 0
    loop
        exitwhen port > WC3PocPortCount
        if WC3PocCivicLevel[port] > 0 then
            set g = WC3PocCivicGood[port]
            if g == 1 then
                call WC3Poc_CivicGranaryOpen(port)
            endif
            set key = port * 16 + g
            set cap = WC3PocOfferCap[key]
            set stock = WC3PocMarketOffer[key]
            set credits = 0
            if WC3PocPortRepairUntil[port] > WC3PocCouncilRounds then
                // Disrupted works produce less regardless of staffing.
                set admitted = IMaxBJ(0, IMinBJ(WC3PocCivicLevel[port] - 1, cap - stock))
            else
                set output = WC3Poc_OfficeStock(port, WC3PocCivicLevel[port], cap, stock)
                set admitted = IMaxBJ(0, IMinBJ(output, cap - stock))
            endif
            if admitted > 0 and WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds then
                // Credits are earned only by base production actually admitted.
                // Extra office output helps supply, not a second base payout.
                set credits = WC3Poc_OfficeRevenue(port, stock, cap, IMinBJ(admitted, WC3PocCivicLevel[port]) * 3)
                if WC3PocFreeReserve[port] and stock + admitted < cap and credits >= 2 then
                    set admitted = admitted + 1
                    set credits = credits - 2
                endif
            endif
            if g == 1 then
                set admitted = admitted + WC3Poc_GrainWork(port, cap - stock - admitted)
            endif
            if admitted > 0 then
                set WC3PocMarketOffer[key] = stock + admitted
            endif
            set credits = WC3Poc_OfficeReserve(port, credits)
            set credits = WC3Poc_CommonwealthLevy(port, credits)
            set WC3PocCivicCredits[port] = IMinBJ(60, WC3PocCivicCredits[port] + credits)
        endif
        set port = port + 1
    endloop
    call WC3Poc_CivicPublicRepairRound()
endfunction

// Only the authored rice-producing works qualify, not any rice importer.
function WC3Poc_CivicGranary takes player p, integer i, integer port returns nothing
    local integer row = WC3Poc_WarehouseRow(i, port)
    if port <= 0 or port > WC3PocPortCount or WC3PocCivicGood[port] != 1 or WC3PocCivicLevel[port] < 1 or WC3PocResearchStage[i] < 1 or WC3PocSteward[port] != i + 1 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocPoliticalPressure[port] >= 5 or WC3PocPortRepairUntil[port] > WC3PocCouncilRounds then
        call WC3Poc_Say(p, "The granary needs a steward, Warehouse Accounts, an operational rice works and an open harbor.")
    elseif WC3PocGranaryReady[port] != 0 then
        call WC3Poc_Say(p, "This port already has a granary project.")
    elseif WC3Poc_WarehouseKindCount(row, 6) < 2 or not WC3Poc_StoryCost(p, 50, 0) then
        call WC3Poc_Say(p, "Granary construction costs 50 gold and 2 lawful hardwood lots in your local warehouse.")
    else
        call WC3Poc_WarehouseSpend(row, 6, 2)
        set WC3PocGranaryReady[port] = WC3PocCouncilRounds + 2
        call WC3Poc_Say(p, "Granary funded. In 2 rounds it can store 1 extra reserve unit. Once stable, it also adds space to the public rice market, not free rice.")
    endif
endfunction

// One decision per customs conquest without touching sovereign assets,
// existing charters, or private deposits.
function WC3Poc_OccupationPolicy takes player p, integer port, integer choice returns boolean
    local integer i = GetPlayerId(p)
    local integer faction = WC3PocOccupationOwner[port]
    local integer rice = port * 16 + 1
    local integer row = WC3Poc_WarehouseRow(i, port)
    if port < 1 or port > WC3PocPortCount or faction <= 0 or WC3PocPoliticalOwner[port] != faction or WC3PocAllegiance[i] != faction or WC3PocSteward[port] != i + 1 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocPoliticalPressure[port] >= 5 then
        call WC3Poc_Say(p, "Only the aligned steward at the open captured harbor can decide its recovery policy.")
    elseif WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds or WC3PocOccupationChoice[port] != 0 then
        call WC3Poc_Say(p, "Recovery policy is already set or the reconstruction window has ended.")
    elseif choice == 1 then
        if WC3PocCivicLevel[port] <= 0 or not WC3Poc_WarehouseAccess(p, i, port) or WC3Poc_WarehouseKindCount(row, 1) < 1 or WC3PocMarketOffer[rice] >= WC3PocOfferCap[rice] then
            call WC3Poc_Say(p, "Relief needs local works, 1 stored rice lot and room at the rice market.")
        elseif WC3Poc_StoryCost(p, 24, 0) then
            call WC3Poc_WarehouseSpend(row, 1, 1)
            set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] + 1
            set WC3PocPortRepairUntil[port] = IMaxBJ(WC3PocCouncilRounds, WC3PocPortRepairUntil[port] - 2)
            set WC3PocOccupationChoice[port] = 1
            call WC3Poc_Say(p, "Relief charter adopted. Rice released to market; reconstruction advances by up to 2 rounds.")
            return true
        else
            call WC3Poc_Say(p, "Relief costs 24 gold and 1 stored rice lot.")
        endif
    elseif choice == 2 then
        if WC3PocLocalReserve[port] >= WC3Poc_ReserveCap(port) or WC3PocMarketOffer[rice] < 3 then
            call WC3Poc_Say(p, "Reserve policy needs a free reserve slot and at least 3 rice lots on the market.")
        elseif WC3Poc_StoryCost(p, 18, 0) then
            set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] - 2
            set WC3PocLocalReserve[port] = WC3PocLocalReserve[port] + 1
            set WC3PocReserveLastWave[port] = WC3PocCouncilRounds
            set WC3PocOccupationChoice[port] = 2
            call WC3Poc_Say(p, "Reserve charter adopted. Raised 1 local reserve using 2 rice lots; reconstruction is unchanged.")
            return true
        else
            call WC3Poc_Say(p, "Reserve policy costs 18 gold and 2 public rice lots.")
        endif
    endif
    return false
endfunction

function WC3Poc_CivicBoard takes player p, integer port returns nothing
    local integer i = GetPlayerId(p)
    local string held = "open"
    local integer school = WC3PocCivicSchool[port]
    if WC3PocSteward[port] > 0 then
        set held = GetPlayerName(Player(WC3PocSteward[port] - 1))
    endif
    call WC3Poc_Say(p, WC3PocCouncilName[port] + " | steward: " + held + " | local trust " + I2S(WC3PocPortRespect[i * 32 + port]) + ".")
    call WC3Poc_Say(p, WC3PocCivicWorkName[port] + " tier " + I2S(WC3PocCivicLevel[port]) + ". See the harbor council for charter, works and revenue.")
    call WC3Poc_OfficeBoard(p, port)
    if port == 2 then
        call WC3Poc_Say(p, "Ask at the Quanzhou guild exchange about shared storage.")
    endif
    if WC3PocCivicGood[port] == 1 then
        if WC3PocGrainCaptain[port] > 0 then
            call WC3Poc_Say(p, "The public granary policy is active. It pauses without room, supplies, an on-duty deputy or open services.")
        else
            call WC3Poc_Say(p, "Stewards can enable the public granary policy when the granary is in service.")
        endif
        if WC3PocGranaryReady[port] == 0 then
            call WC3Poc_Say(p, "Rice works can add a granary for 50 gold and 2 hardwood lots from your local warehouse.")
        elseif WC3PocGranaryReady[port] > WC3PocCouncilRounds then
            call WC3Poc_Say(p, "Granary construction rounds left: " + I2S(WC3PocGranaryReady[port] - WC3PocCouncilRounds) + ".")
        else
            call WC3Poc_Say(p, "Granary in service: room for 1 extra reserve unit, filled by ordinary rice purchases.")
            if WC3PocGranaryStorage[port] > 0 then
                call WC3Poc_Say(p, "Granary extra rice storage: " + I2S(WC3PocGranaryStorage[port]) + " lots.")
            endif
        endif
    endif
    if WC3PocOccupationOwner[port] > 0 and WC3PocOccupationChoice[port] == 0 and WC3PocPortRepairUntil[port] > WC3PocCouncilRounds then
        call WC3Poc_Say(p, "Captured harbor: the local works office offers a relief charter (24 gold and 1 stored rice) or a reserve charter (18 gold and 2 public rice). One policy per conquest.")
    elseif WC3PocOccupationChoice[port] == 1 then
        call WC3Poc_Say(p, "Last conquest policy: relief charter.")
    elseif WC3PocOccupationChoice[port] == 2 then
        call WC3Poc_Say(p, "Last conquest policy: reserve charter.")
    endif
    if WC3PocPortRepairUntil[port] > WC3PocCouncilRounds and WC3PocCivicLevel[port] > 0 then
        call WC3Poc_Say(p, "Works disrupted after capture. Recovery rounds left: " + I2S(WC3PocPortRepairUntil[port] - WC3PocCouncilRounds) + ". Stewards can reconstruct through Local works (35 gold, 8 lumber).")
        call WC3Poc_Say(p, "Reconstruct with selected timber: 1 timber item from that unit, 35 gold and 6 lumber. Keep any timber promised for another quest.")
        call WC3Poc_Say(p, "Reconstruct with stored hardwood: 1 private warehouse lot, 35 gold and 6 lumber.")
        if WC3Poc_CommonwealthGoverns(i, port) then
            call WC3Poc_Say(p, "Public reconstruction uses " + I2S(WC3PocPolityFormRepairGold[WC3PocCommonwealthForm[i]]) + " public gold and 1 lot from the local hardwood market.")
        endif
    endif
    if port == WC3PocFreePort[i] and WC3Poc_CommonwealthGoverns(i, port) and WC3PocCommonwealthMember[i] > 0 then
        if WC3PocCommonwealthAutoRepair[i] then
            call WC3Poc_Say(p, "Standing reconstruction is active. Cancel it under Local works if needed.")
        else
            call WC3Poc_Say(p, "Enable standing reconstruction under Local works to repair member ports when reserves allow.")
        endif
    endif
    if school > 0 then
        if WC3PocResearchStage[i] >= school then
            call WC3Poc_Say(p, "Institution: " + WC3PocTechTitle[school] + ".")
        else
            call WC3Poc_Say(p, "Institution: " + WC3PocTechTitle[school] + ". Local tuition: " + I2S(WC3Poc_CivicStudyLocalPrice(p, school, port)) + " gold / " + I2S(WC3PocTechLumber[school]) + " lumber. Your researched tier: " + I2S(WC3PocResearchStage[i]) + ".")
        endif
        call WC3Poc_CivicStudyNotice(p, school)
    endif
    call WC3Poc_Say(p, "Local bank: " + I2S(WC3PocCivicSavings[i * 32 + port]) + " gold. Use the council bank controls to deposit or withdraw.")
endfunction

function WC3Poc_CivicCollect takes player p, integer port returns nothing
    local integer i = GetPlayerId(p)
    local integer n = 0
    if port <= 0 or not WC3Poc_PoliticalTradeOpen(p, port) then
        return
    endif
    if WC3PocSteward[port] != i + 1 or WC3PocCivicCredits[port] == 0 then
        call WC3Poc_Say(p, "No steward revenue is available to you at this port.")
    else
        set n = WC3PocCivicCredits[port]
        set WC3PocCivicCredits[port] = 0
        call WC3Poc_StoryCost(p, -n, 0)
        call WC3Poc_Say(p, "Collected " + I2S(n) + " gold from local production.")
    endif
endfunction

function WC3Poc_CivicChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local string cmd = GetEventPlayerChatString()
    local integer i = GetPlayerId(p)
    local integer port = WC3Poc_LocalPort(p)
    local integer n = 0
    if SubString(cmd, 0, 15) == "-civic inspect " then
        set n = S2I(SubString(cmd, 15, StringLength(cmd)))
        if cmd == "-civic inspect " + I2S(n) then
            call WC3Poc_BranchStudyInspect(p, n)
        endif
    elseif cmd == "-civic rebuild auto off" then
        call WC3Poc_CivicPublicRepairOrder(p, i, port, false)
    elseif cmd == "-civic rebuild auto on" then
        call WC3Poc_CivicPublicRepairOrder(p, i, port, true)
    elseif port == 0 then
        call WC3Poc_Say(p, "Bring a unit to a harbor to use its council.")
    elseif cmd == "-civic" then
        call WC3Poc_CivicBoard(p, port)
    elseif (cmd == "-civic charter" or cmd == "-civic collect" or cmd == "-civic improve" or cmd == "-civic study") and not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Political services are suspended for rival commissions. Your deposits remain accessible.")
    elseif cmd == "-civic charter" then
        call WC3Poc_CivicClaim(p, port)
    elseif cmd == "-civic grain on" then
        call WC3Poc_GrainPolicy(p, i, port, true)
    elseif cmd == "-civic grain off" then
        call WC3Poc_GrainPolicy(p, i, port, false)
    elseif cmd == "-civic granary" then
        call WC3Poc_CivicGranary(p, i, port)
    elseif cmd == "-civic rebuild" then
        call WC3Poc_CivicRebuild(p, port)
    elseif cmd == "-civic rebuild wood" then
        call WC3Poc_CivicRebuildWood(p, port)
    elseif cmd == "-civic rebuild public" then
        call WC3Poc_CivicRebuildPublic(p, port)
    elseif cmd == "-civic rebuild store" then
        call WC3Poc_CivicRebuildStore(p, port)
    elseif cmd == "-civic relief" then
        call WC3Poc_OccupationPolicy(p, port, 1)
    elseif cmd == "-civic reserve" then
        call WC3Poc_OccupationPolicy(p, port, 2)
    elseif cmd == "-civic improve" then
        call WC3Poc_CivicImprove(p, port)
    elseif cmd == "-civic study" then
        call WC3Poc_CivicStudy(p, port)
    elseif cmd == "-civic research" then
        call WC3Poc_BranchStudyBoard(p)
    elseif SubString(cmd, 0, 16) == "-civic research " then
        set n = S2I(SubString(cmd, 16, StringLength(cmd)))
        if cmd == "-civic research " + I2S(n) then
            call WC3Poc_StudyBranch(p, port, n)
        endif
    elseif cmd == "-civic release" then
        call WC3Poc_OfficeRelease(p, port)
    elseif SubString(cmd, 0, 15) == "-civic appoint " then
        set n = S2I(SubString(cmd, 15, StringLength(cmd)))
        if cmd == "-civic appoint " + I2S(n) then
            if WC3Poc_OfficeAppoint(p, port, n) then
                call WC3Poc_OfficeBoard(p, port)
            else
                call WC3Poc_Say(p, "Appointment needs your charter, open services, 20 gold and your unassigned local companion with 3 trust.")
            endif
        endif
    elseif cmd == "-civic collect" then
        call WC3Poc_CivicCollect(p, port)
    elseif SubString(cmd, 0, 15) == "-civic deposit " then
        set n = S2I(SubString(cmd, 15, StringLength(cmd)))
        if cmd == "-civic deposit " + I2S(n) then
            call WC3Poc_CivicBank(p, port, n, true)
        endif
    elseif SubString(cmd, 0, 16) == "-civic withdraw " then
        set n = S2I(SubString(cmd, 16, StringLength(cmd)))
        if cmd == "-civic withdraw " + I2S(n) then
            call WC3Poc_CivicBank(p, port, n, false)
        endif
    endif
    set p = null
endfunction

// Only the synchronized selection events alter exact per-player membership.
function WC3Poc_CivicSelectionRefresh takes integer i, group picked returns nothing
    set WC3PocCivicSelectionCount[i] = BlzGroupGetSize(picked)
    if WC3PocCivicSelectionCount[i] == 1 then
        set WC3PocCivicWoodActor[i] = FirstOfGroup(picked)
    else
        set WC3PocCivicWoodActor[i] = null
    endif
endfunction

function WC3Poc_CivicWoodSelect takes nothing returns nothing
    local integer i = GetPlayerId(GetTriggerPlayer())
    local unit u = GetTriggerUnit()
    if i >= 0 and i < 12 and u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and WC3PocCivicSelected[i] != null then
        call GroupAddUnit(WC3PocCivicSelected[i], u)
        call WC3Poc_CivicSelectionRefresh(i, WC3PocCivicSelected[i])
    endif
    set u = null
endfunction

function WC3Poc_CivicWoodDeselect takes nothing returns nothing
    local integer i = GetPlayerId(GetTriggerPlayer())
    local unit u = GetTriggerUnit()
    if i >= 0 and i < 12 and u != null and WC3PocCivicSelected[i] != null then
        call GroupRemoveUnit(WC3PocCivicSelected[i], u)
        call WC3Poc_CivicSelectionRefresh(i, WC3PocCivicSelected[i])
    endif
    set u = null
endfunction

function WC3Poc_CivicSelectionDeath takes nothing returns nothing
    local unit gone = GetTriggerUnit()
    local integer i = 0
    if gone != null then
        loop
            exitwhen i >= 12
            if WC3PocCivicSelected[i] != null and IsUnitInGroup(gone, WC3PocCivicSelected[i]) then
                call GroupRemoveUnit(WC3PocCivicSelected[i], gone)
                call WC3Poc_CivicSelectionRefresh(i, WC3PocCivicSelected[i])
            endif
            set i = i + 1
        endloop
    endif
    set gone = null
endfunction

function WC3Poc_CivicInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local trigger selected = CreateTrigger()
    local trigger deselected = CreateTrigger()
    local trigger death = CreateTrigger()
    local integer i = 0
    // @CIVIC_CATALOG@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-civic", false)
            set WC3PocCivicSelected[i] = CreateGroup()
            call TriggerRegisterPlayerUnitEvent(selected, Player(i), EVENT_PLAYER_UNIT_SELECTED, null)
            call TriggerRegisterPlayerUnitEvent(deselected, Player(i), EVENT_PLAYER_UNIT_DESELECTED, null)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_CivicChat)
    call TriggerAddAction(selected, function WC3Poc_CivicWoodSelect)
    call TriggerAddAction(deselected, function WC3Poc_CivicWoodDeselect)
    call TriggerRegisterAnyUnitEventBJ(death, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(death, function WC3Poc_CivicSelectionDeath)
    call TimerStart(CreateTimer(), 60.0, true, function WC3Poc_CivicMinute)
    set chat = null
    set selected = null
    set deselected = null
    set death = null
endfunction
