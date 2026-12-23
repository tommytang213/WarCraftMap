function WC3Poc_CompanyName takes integer role returns string
    if role == 1 then
        return "Harbor Guard"
    elseif role == 3 then
        return "Road Lancers"
    endif
    return "Coastal Bowman"
endfunction

// Release the exact outgoing company and discard owner-scoped modifiers.
function WC3Poc_CompanyRelease takes integer key, unit exact returns nothing
    if exact == null or WC3PocCompanyUnit[key] != exact then
        return
    endif
    if GetUnitTypeId(exact) != 0 and GetWidgetLife(exact) > 0.405 then
        call SetUnitMoveSpeed(exact, WC3PocCompanySpeed[key])
        call BlzSetUnitArmor(exact, WC3PocCompanyLaunchArmor[key])
        call BlzSetUnitBaseDamage(exact, WC3PocCompanyLaunchDamage[key], 0)
    endif
    set WC3PocCompanyUnit[key] = null
    set WC3PocCompanyRations[key] = 0
    set WC3PocCompanyFieldWork[key] = false
    set WC3PocCompanyKit[key] = 0
endfunction

function WC3Poc_CompanyOwnerChanged takes nothing returns nothing
    local unit exact = GetTriggerUnit()
    local player former = GetChangingUnitPrevOwner()
    local integer i = GetPlayerId(former)
    local integer key = i * 8 + 1
    if exact != null and i >= 0 and i < 12 and GetOwningPlayer(exact) != former then
        loop
            exitwhen key > i * 8 + 4
            if WC3PocCompanyUnit[key] == exact then
                call WC3Poc_CompanyRelease(key, exact)
                exitwhen true
            endif
            set key = key + 1
        endloop
    endif
    set exact = null
    set former = null
endfunction

function WC3Poc_CompanyHire takes player p, integer offer returns nothing
    local integer i = GetPlayerId(p)
    local integer port = WC3Poc_LocalPort(p)
    local integer n = 1
    local integer key = 0
    local integer role = offer
    local integer variant = 0
    local integer gold = 45
    local integer lumber = 9
    local integer raw = 'hfoo'
    local integer initialRations = 5
    local unit u = null
    local unit previous = null
    if port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocPortRespect[i * 32 + port] < 2 then
        call WC3Poc_Say(p, "Recruit from a friendly or neutral harbor with 2 local trust.")
        return
    endif
    // A company must be raised by the actual local muster visitor, not
    // by any other owned unit at a qualifying harbor.
    if WC3PocWorldLive and WC3Poc_CrewRecruitVisitor(p, i, port) == null then
        call WC3Poc_Say(p, "Muster companies at Guangzhou, Quanzhou, Ryukyu or Manila.")
        return
    endif
    loop
        exitwhen n > WC3PocCrewCount
        exitwhen WC3PocCrewPort[n] == port
        set n = n + 1
    endloop
    if n > WC3PocCrewCount then
        call WC3Poc_Say(p, "Muster companies at Guangzhou, Quanzhou, Ryukyu or Manila.")
        return
    endif
    if offer >= 4 then
        if offer > WC3PocCompanyOfferLast then
            return
        endif
        set variant = offer
        if port != WC3PocCompanyOfferPort[variant] or not WC3Poc_BranchStudyReady(i, variant) or WC3PocOriginalRank[i] < WC3PocCompanyOfferRank[variant] or WC3PocResearchStage[i] < WC3PocCompanyOfferStudy[variant] or WC3PocPortRespect[i * 32 + port] < WC3PocCompanyOfferTrust[variant] or not WC3Poc_SponsorPetition(i, WC3PocCompanyOfferSponsor[variant]) then
            call WC3Poc_Say(p, "This company is not available to you yet. Check its requirements with the local muster officer and ask at the school about the required study.")
            return
        endif
        set role = WC3PocCompanyOfferRole[variant]
    elseif offer < 1 then
        return
    endif
    set key = i * 8 + 1
    loop
        exitwhen key > i * 8 + 4
        exitwhen not WC3Poc_CrewAlive(WC3PocCompanyUnit[key], p)
        set key = key + 1
    endloop
    if key > i * 8 + 4 then
        call WC3Poc_Say(p, "You already command 4 companies.")
        return
    endif
    if role == 2 then
        set raw = 'earc'
        set gold = 60
        set lumber = 12
    endif
    if role == 3 then
        set raw = 'hkni'
        set gold = 105
        set lumber = 18
        set initialRations = 8
        if variant == 0 and ((port != 1 and port != 8) or WC3PocResearchStage[i] < 2 or WC3PocPortRespect[i * 32 + port] < 5) then
            call WC3Poc_Say(p, "Road Lancers muster at Guangzhou or Manila with Coastal Pilotage and 5 local trust.")
            return
        endif
    endif
    if variant > 0 then
        set gold = WC3PocCompanyOfferGold[variant]
        set lumber = WC3PocCompanyOfferLumber[variant]
        set initialRations = WC3PocCompanyOfferRations[variant]
    endif
    if IsTerrainPathable(WC3PocCrewLandX[n], WC3PocCrewLandY[n], PATHING_TYPE_WALKABILITY) then
        call WC3Poc_Say(p, "The muster point is not walkable. Nothing charged.")
        return
    endif
    if not WC3Poc_StoryCost(p, gold, lumber) then
        call WC3Poc_Say(p, "Muster needs " + I2S(gold) + " gold and " + I2S(lumber) + " lumber.")
        return
    endif
    set u = CreateUnit(p, raw, WC3PocCrewLandX[n], WC3PocCrewLandY[n], 270.0)
    if u == null then
        call WC3Poc_StoryCost(p, -gold, -lumber)
        call WC3Poc_Say(p, "Company did not muster. Payment refunded.")
    else
        // Do not change the old unit or its rations unless its replacement actually exists.
        set previous = WC3PocCompanyUnit[key]
        call WC3Poc_CompanyRelease(key, previous)
        set WC3PocCompanyUnit[key] = u
        set WC3PocCompanyFieldWork[key] = false
        set WC3PocCompanyKit[key] = 0
        set WC3PocScoutReportAfter[key] = 0
        set WC3PocCompanyRole[key] = role
        set WC3PocCompanyVariant[key] = variant
        if variant > 0 then
            call SetUnitMoveSpeed(u, GetUnitMoveSpeed(u) + I2R(WC3PocCompanyOfferSpeed[variant]))
            call BlzSetUnitArmor(u, BlzGetUnitArmor(u) + I2R(WC3PocCompanyOfferArmor[variant]))
            call BlzSetUnitBaseDamage(u, BlzGetUnitBaseDamage(u, 0) + WC3PocCompanyOfferDamage[variant], 0)
        endif
        set WC3PocCompanySpeed[key] = GetUnitMoveSpeed(u)
        set WC3PocCompanyLaunchArmor[key] = BlzGetUnitArmor(u)
        set WC3PocCompanyLaunchDamage[key] = BlzGetUnitBaseDamage(u, 0)
        set WC3PocCompanyRations[key] = initialRations
        call WC3Poc_DoctrineLandApply(i, key)
        if variant == 0 then
            call BlzSetUnitName(u, WC3Poc_CompanyName(role) + " " + I2S(key - i * 8))
        endif
        if variant > 0 then
            call BlzSetUnitName(u, WC3PocCompanyOfferName[variant] + " " + I2S(key - i * 8))
            call WC3Poc_Say(p, "Sponsor company mustered with " + I2S(initialRations) + " rations. Select the new company to view its orders.")
        elseif role == 3 then
            call WC3Poc_Say(p, "Mustered " + GetUnitName(u) + " with 8 rations. Mounted troops consume 2 rations each minute.")
        else
            call WC3Poc_Say(p, "Mustered " + GetUnitName(u) + " with 5 rations. The company consumes 1 ration each minute.")
        endif
    endif
    set previous = null
    set u = null
endfunction

// Paid original supply research improves how much a fresh lot yields;
// it never changes prices, the 10-ration cap, or the field reserve itself.
function WC3Poc_CompanyResupplyGain takes player p, integer current returns integer
    if GetPlayerTechCount(p, 'R008', true) > 0 and current < 5 then
        return 6
    endif
    return 5
endfunction

function WC3Poc_CompanyResupplyCaption takes player p, integer current returns string
    local integer gain = WC3Poc_CompanyResupplyGain(p, current)
    if gain > 5 then
        return "One rice lot provides: " + I2S(gain) + " (Supply Strengthening +1)"
    endif
    return "One rice lot provides: " + I2S(gain)
endfunction

function WC3Poc_CompanyFeed takes player p, integer i, integer key, unit u returns nothing
    if WC3PocCompanyRations[key] == 0 then
        call SetUnitMoveSpeed(u, WC3PocCompanySpeed[key])
    endif
    set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] + WC3Poc_CompanyResupplyGain(p, WC3PocCompanyRations[key])
    call WC3Poc_DoctrineLandApply(i, key)
    call WC3Poc_Say(p, "Company rations remaining: " + I2S(WC3PocCompanyRations[key]) + ".")
endfunction

function WC3Poc_CompanySupply takes player p, integer key returns nothing
    local unit u = WC3PocCompanyUnit[key]
    local integer i = GetPlayerId(p)
    local integer port = 0
    local integer stock = 0
    if WC3Poc_CrewAlive(u, p) then
        set port = WC3Poc_FindPort(p, u)
    endif
    set stock = port * 16 + 1
    if port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Bring that living company to an open harbor.")
    elseif WC3PocCompanyRations[key] > 5 then
        call WC3Poc_Say(p, "This company can buy rice when it has 5 or fewer rations left.")
    elseif WC3PocMarketOffer[stock] < 1 then
        call WC3Poc_Say(p, "The harbor is out of rice.")
    elseif not WC3Poc_StoryCost(p, WC3Poc_BuyPrice(i, port, stock), 0) then
        call WC3Poc_Say(p, "Not enough gold for 1 lot of rice.")
    else
        set WC3PocMarketOffer[stock] = WC3PocMarketOffer[stock] - 1
        call WC3Poc_CompanyFeed(p, i, key, u)
    endif
    set u = null
endfunction

function WC3Poc_CompanyCargoSupply takes player p, integer i, integer key returns nothing
    local unit u = WC3PocCompanyUnit[key]
    local unit carrier = WC3PocCarrier[i]
    local integer port = 0
    local integer dispatch = WC3PocDispatchActive[i]
    local integer reserved = 0
    if WC3Poc_CrewAlive(u, p) then
        set port = WC3Poc_FindPort(p, u)
    endif
    if dispatch != 0 and WC3PocDispatchGood[dispatch] == 1 then
        set reserved = WC3PocDispatchLots[dispatch]
    endif
    if port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) or not WC3Poc_CrewAlive(carrier, p) or WC3Poc_FindPortMatching(p, carrier, port) != port then
        call WC3Poc_Say(p, "Bring the company and your exact cargo carrier to the same open harbor.")
    elseif WC3PocCompanyRations[key] > 5 then
        call WC3Poc_Say(p, "The company already has more than 5 rations. No rice used.")
    elseif WC3PocCargoUsed[i] <= 0 or not WC3Poc_LawfulCargoAt(i, 1, reserved) then
        call WC3Poc_Say(p, "Bring lawful rice not reserved for a dispatch. Bonded and marked lots cannot feed the company.")
    else
        call WC3Poc_LotUseRange(p, i, 1, reserved, 1, 0, 0)
        set WC3PocCargo[i * 16 + 1] = WC3PocCargo[i * 16 + 1] - 1
        set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] - 1
        if WC3PocCargoUsed[i] == 0 then
            set WC3PocCarrier[i] = null
        endif
        call WC3Poc_CompanyFeed(p, i, key, u)
    endif
    set carrier = null
    set u = null
endfunction

function WC3Poc_CompanyStoreSupply takes player p, integer key returns nothing
    local integer i = GetPlayerId(p)
    local integer port = 0
    local integer row = 0
    local unit u = WC3PocCompanyUnit[key]
    if WC3Poc_CrewAlive(u, p) and not IsUnitLoaded(u) and not IsUnitHidden(u) then
        set port = WC3Poc_FindPort(p, u)
    endif
    if not WC3Poc_WarehouseAccess(p, i, port) then
        call WC3Poc_Say(p, "Bring the company to an open harbor where you have warehouse access.")
    elseif WC3PocCompanyRations[key] > 5 then
        call WC3Poc_Say(p, "The company already has more than 5 rations. No rice used.")
    else
        set row = WC3Poc_WarehouseRow(i, port)
        if WC3Poc_WarehouseKindCount(row, 1) == 0 then
            call WC3Poc_Say(p, "Your private warehouse at this harbor has no rice.")
        else
            call WC3Poc_WarehouseSpend(row, 1, 1)
            call WC3Poc_CompanyFeed(p, i, key, u)
        endif
    endif
    set u = null
endfunction

function WC3Poc_HarborWatchOrder takes player p, integer i, integer key returns boolean
    local unit u = WC3PocCompanyUnit[key]
    local integer port = 0
    if WC3Poc_CrewAlive(u, p) then
        set port = WC3Poc_FindPort(p, u)
    endif
    if key <= i * 8 or key > i * 8 + 4 or port <= 0 or WC3PocSteward[port] != i + 1 or WC3PocPoliticalPressure[port] >= 5 or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Assign your living company at an open, unblocked harbor where you are steward.")
    elseif WC3PocPiracyRiskUntil[port] <= WC3PocCouncilRounds or WC3PocHarborWatchAfter[port] > WC3PocCouncilRounds or WC3PocHarborWatchPort[i] != 0 then
        call WC3Poc_Say(p, "No harbor watch is available: shipping risk must be active and the local watch must be ready.")
    elseif WC3PocCompanyRations[key] < 4 then
        call WC3Poc_Say(p, "A harbor watch needs at least 4 rations and spends 2 now.")
    else
        set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - 2
        set WC3PocHarborWatchCompany[i] = u
        set WC3PocHarborWatchKey[i] = key
        set WC3PocHarborWatchPort[i] = port
        set WC3PocHarborWatchReview[i] = WC3PocCouncilRounds + 1
        set WC3PocHarborWatchAfter[port] = WC3PocCouncilRounds + 3
        call WC3Poc_Say(p, "Harbor watch provisioned. Keep the named company local and supplied at the next review.")
        set u = null
        return true
    endif
    set u = null
    return false
endfunction

function WC3Poc_HarborWatchReview takes player p, integer i returns nothing
    local integer port = WC3PocHarborWatchPort[i]
    local integer key = WC3PocHarborWatchKey[i]
    local unit u = WC3PocHarborWatchCompany[i]
    if port > 0 and WC3PocCouncilRounds >= WC3PocHarborWatchReview[i] then
        set WC3PocHarborWatchPort[i] = 0
        set WC3PocHarborWatchKey[i] = 0
        set WC3PocHarborWatchReview[i] = 0
        set WC3PocHarborWatchCompany[i] = null
        if u != null and u == WC3PocCompanyUnit[key] and WC3Poc_CrewAlive(u, p) and WC3PocCompanyRations[key] > 0 and WC3PocSteward[port] == i + 1 and WC3PocPoliticalPressure[port] < 5 and WC3Poc_FindPortMatching(p, u, port) == port and WC3Poc_PiracySuppress(p, port) then
            set WC3PocCompanyFieldWork[key] = true
            call WC3Poc_Say(p, "The harbor watch reduced shipping risk by up to 3 rounds. No bounty paid.")
        else
            call WC3Poc_Say(p, "The harbor watch ended without reducing risk. Assigned rations were already used.")
        endif
    endif
    set u = null
endfunction

function WC3Poc_RationBurn takes integer role returns integer
    if role == 3 then
        return 2
    endif
    return 1
endfunction

// Upkeep is evaluated at the shared minute tick, not from the time the
// company was last fed. Label this in checks rather than wall-clock minutes.
function WC3Poc_CompanyRationNotice takes player p, integer n, integer key returns nothing
    local integer ration = WC3PocCompanyRations[key]
    local integer rate = WC3Poc_RationBurn(WC3PocCompanyRole[key])
    local unit u = WC3PocCompanyUnit[key]
    if ration <= 0 then
        call WC3Poc_Say(p, I2S(n) + ". " + GetUnitName(u) + " | out of rice; movement -20%.")
    else
        call WC3Poc_Say(p, I2S(n) + ". " + GetUnitName(u) + " | " + I2S(ration) + " rations; " + I2S(rate) + " per upkeep check. Runs out in " + I2S((ration + rate - 1) / rate) + " checks if no other rations are used.")
    endif
    set u = null
endfunction

function WC3Poc_CompanyMinute takes nothing returns nothing
    local integer i = 0
    local integer n = 0
    local integer key = 0
    local unit u = null
    loop
        exitwhen i >= 12
        call WC3Poc_HarborWatchReview(Player(i), i)
        set n = 1
        loop
            exitwhen n > 4
            set key = i * 8 + n
            set u = WC3PocCompanyUnit[key]
            if u != null then
                if not WC3Poc_CrewAlive(u, Player(i)) then
                    call WC3Poc_CompanyRelease(key, u)
                elseif WC3PocCompanyRations[key] > 0 then
                    set WC3PocCompanyRations[key] = IMaxBJ(0, WC3PocCompanyRations[key] - WC3Poc_RationBurn(WC3PocCompanyRole[key]))
                    if WC3PocCompanyRations[key] == 0 then
                        call SetUnitMoveSpeed(u, WC3PocCompanySpeed[key] * 0.80)
                        call WC3Poc_DoctrineLandApply(i, key)
                        call WC3Poc_Say(Player(i), GetUnitName(u) + " is out of rice and moving 20% slower.")
                    endif
                endif
            endif
            set n = n + 1
        endloop
        set i = i + 1
    endloop
    set u = null
endfunction

function WC3Poc_CompanyWarOrder takes player p, integer key, boolean assault returns nothing
    local integer i = GetPlayerId(p)
    local integer faction = WC3PocAllegiance[i]
    local integer rival = WC3PocCoastalWar[faction]
    local integer port = 0
    local integer round = WC3PocCouncilRounds + 1
    local unit u = WC3PocCompanyUnit[key]
    if faction != 0 and rival != 0 and WC3PocCoastalWar[rival] == faction and WC3Poc_CrewAlive(u, p) then
        set port = WC3Poc_FindPort(p, u)
    endif
    if port == 0 or WC3PocCompanyRations[key] < 3 then
        call WC3Poc_Say(p, "War orders require a local commissioned company with at least 3 rations and an active coastal war.")
    elseif assault then
        if WC3PocFactionCampaignGoal[faction] != port or WC3PocPoliticalOwner[port] != rival then
            call WC3Poc_Say(p, "Your faction has no offensive objective at this port.")
        elseif WC3PocPoliticalSortieRound[port] == round or WC3PocFrontSupportRound[faction] == round or WC3PocPoliticalPressure[port] >= 8 then
            call WC3Poc_Say(p, "No additional assault is available before council review.")
        else
            set WC3PocPoliticalSortieRound[port] = round
            set WC3PocPoliticalPressure[port] = IMinBJ(8, WC3PocPoliticalPressure[port] + 2)
            set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - 2
            set WC3PocCompanyFieldWork[key] = true
            call WC3Poc_Say(p, "Company secured the harbor road for 2 rations. Only the next council review can change trade control.")
        endif
    elseif WC3PocFactionCampaignGoal[rival] != port or WC3PocPoliticalOwner[port] != faction then
        call WC3Poc_Say(p, "Relief is only available at a friendly harbor under a rival campaign.")
    elseif WC3PocPoliticalReliefRound[port] == round or WC3PocPoliticalPressure[port] <= 0 then
        call WC3Poc_Say(p, "No further relief is needed or available before council review.")
    else
        set WC3PocPoliticalReliefRound[port] = round
        set WC3PocPoliticalPressure[port] = IMaxBJ(0, WC3PocPoliticalPressure[port] - 3)
        set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - 2
        set WC3PocCompanyFieldWork[key] = true
        call WC3Poc_Say(p, "Company delivered relief for 2 rations. Rival pressure fell, but the campaign continues.")
    endif
    set u = null
endfunction

function WC3Poc_CompanyFrontSupport takes player p, integer key returns boolean
    local integer i = GetPlayerId(p)
    local integer f = WC3PocAllegiance[i]
    local integer rival = WC3PocCoastalWar[f]
    local integer port = WC3PocFactionCampaignGoal[f]
    local integer round = WC3PocCouncilRounds + 1
    local unit u = WC3PocCompanyUnit[key]
    local integer cost = WC3Poc_RationBurn(WC3PocCompanyRole[key]) + 1
    if WC3PocCompanyVariant[key] > 0 then
        set cost = WC3PocCompanyOfferSupportCost[WC3PocCompanyVariant[key]]
    endif
    if key / 8 != i or f == 0 or rival == 0 or port == 0 or WC3PocCoastalWar[rival] != f or WC3PocPoliticalOwner[port] != rival or WC3PocFrontStage[f] != 2 or WC3PocFrontSupportRound[f] == round or WC3PocPoliticalSortieRound[port] == round or WC3PocCompanyRations[key] < 2 * cost or not WC3Poc_OperatingCompany(key, u, f, port) then
        set u = null
        return false
    endif
    set WC3PocFrontSupportKey[f] = key
    set WC3PocFrontSupportUnit[f] = u
    set WC3PocFrontSupportRound[f] = round
    set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - cost
    set u = null
    return true
endfunction

function WC3Poc_CompanySupplySeat takes integer faction, integer seat returns boolean
    return faction > 0 and seat > 0 and WC3PocPoliticalOwner[seat] == faction and WC3PocCoastalWar[faction] != 0 and WC3PocFactionCampaignGoal[faction] > 0 and WC3Poc_WarObjective(faction) == WC3PocFactionCampaignGoal[faction]
endfunction

// Donations from shared land-company desks require the exact active seat
// visit. Legacy standalone play retains its original port witnesses.
function WC3Poc_CompanySupplyLocal takes player p, integer i, integer seat returns boolean
    local integer site = 0
    if not WC3PocWorldLive then
        return true
    endif
    if i < 0 or i >= 12 or i != GetPlayerId(p) or seat <= 0 then
        return false
    endif
    set site = WC3PocWorldBoundSite[i]
    return site > 0 and WC3PocWorldPort[site] == seat and (WC3PocWorldRole[site] == WC3PocWorldCouncil or WC3PocWorldRole[site] == WC3PocWorldMuster) and WC3PocWorldBoundVessel[i] == null and WC3PocWorldBoundCompany[i] == null and WC3PocWorldBoundActor[i] != null and WC3Poc_LocalPort(p) == seat and WC3PocPortVisitor[i] == WC3PocWorldBoundActor[i]
endfunction

function WC3Poc_CompanyConvoy takes player p, integer i returns nothing
    local integer faction = WC3PocAllegiance[i]
    local integer seat = WC3PocFactionSeat[faction]
    local integer dispatch = WC3PocDispatchActive[i]
    local integer reserved = 0
    local integer cargo = i * 16 + 1
    local unit carrier = WC3PocCarrier[i]
    if dispatch != 0 and WC3PocDispatchGood[dispatch] == 1 then
        set reserved = WC3PocDispatchLots[dispatch]
    endif
    if not WC3Poc_CompanySupplySeat(faction, seat) then
        call WC3Poc_Say(p, "Your commission has no active offensive campaign to supply.")
    elseif not WC3Poc_CompanySupplyLocal(p, i, seat) then
        call WC3Poc_Say(p, "Visit your open faction seat to donate campaign rice.")
    elseif not WC3Poc_PoliticalTradeOpen(p, seat) then
        call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, seat))
    elseif WC3PocFactionSupplyReserve[faction] >= 3 then
        call WC3Poc_Say(p, "The campaign reserve is full.")
    elseif WC3PocCargo[cargo] <= reserved or WC3PocCargoUsed[i] <= 0 or carrier == null or WC3Poc_FindPortMatching(p, carrier, seat) != seat then
        call WC3Poc_Say(p, "Bring your exact cargo carrier and 1 unreserved rice lot to " + WC3PocPortName[seat] + ".")
    elseif not WC3Poc_LawfulCargoAt(i, 1, reserved) then
        call WC3Poc_Say(p, "Your first unreserved rice lot is contraband. The campaign reserve will not take it.")
    else
        call WC3Poc_LotUseRange(p, i, 1, reserved, 1, 0, 0)
        set WC3PocCargo[cargo] = WC3PocCargo[cargo] - 1
        set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] - 1
        if WC3PocCargoUsed[i] == 0 then
            set WC3PocCarrier[i] = null
        endif
        set WC3PocFactionSupplyReserve[faction] = WC3PocFactionSupplyReserve[faction] + 1
        call WC3Poc_Say(p, "Donated 1 lot of rice to the campaign reserve. No trade or freight rewards apply.")
    endif
    set carrier = null
endfunction

// One sealed lot per captain. It is removed from their private warehouse at
// pickup; it never becomes normal cargo, rations, treasury income or a pursuit reward.
function WC3Poc_FieldSupplyCampaign takes integer f, integer rival, integer source, integer target, integer epoch, unit front returns boolean
    return f > 0 and rival > 0 and source > 0 and target > 0 and source != target and WC3PocFactionSeat[f] == source and WC3PocPoliticalOwner[source] == f and WC3PocPoliticalOwner[target] == rival and WC3PocCoastalWar[f] == rival and WC3PocCoastalWar[rival] == f and WC3PocWarEpisode[f] == epoch and WC3PocFactionCampaignGoal[f] == target and WC3PocFrontStage[f] > 0 and WC3PocFrontAssault[f] == front and WC3Poc_FrontAlive(front)
endfunction

function WC3Poc_FieldSupplyPickup takes player p, integer i, integer key, integer source, integer target, integer epoch, unit front returns boolean
    local integer f = WC3PocAllegiance[i]
    local integer rival = WC3PocCoastalWar[f]
    local integer row = WC3Poc_WarehouseRow(i, source)
    local unit u = WC3PocCompanyUnit[key]
    if p != Player(i) or key <= i * 8 or key > i * 8 + 4 or WC3PocFieldSupplyTarget[i] != 0 or not WC3Poc_FieldSupplyCampaign(f, rival, source, target, epoch, front) or not WC3Poc_CrewAlive(u, p) or IsUnitIllusion(u) or IsUnitLoaded(u) or IsUnitHidden(u) or WC3PocCompanyRations[key] <= 0 or WC3Poc_FindPort(p, u) != source or not WC3Poc_WarehouseAccess(p, i, source) or WC3Poc_WarehouseKindCount(row, 1) < 1 then
        set u = null
        return false
    endif
    call WC3Poc_WarehouseSpend(row, 1, 1)
    set WC3PocFieldSupplySource[i] = source
    set WC3PocFieldSupplyTarget[i] = target
    set WC3PocFieldSupplyFaction[i] = f
    set WC3PocFieldSupplyRival[i] = rival
    set WC3PocFieldSupplyEpoch[i] = epoch
    set WC3PocFieldSupplyKey[i] = key
    set WC3PocFieldSupplyCourier[i] = u
    set WC3PocFieldSupplyFront[i] = front
    set u = null
    return true
endfunction

function WC3Poc_FieldSupplyClear takes integer i returns nothing
    set WC3PocFieldSupplySource[i] = 0
    set WC3PocFieldSupplyTarget[i] = 0
    set WC3PocFieldSupplyFaction[i] = 0
    set WC3PocFieldSupplyRival[i] = 0
    set WC3PocFieldSupplyEpoch[i] = 0
    set WC3PocFieldSupplyKey[i] = 0
    set WC3PocFieldSupplyCourier[i] = null
    set WC3PocFieldSupplyFront[i] = null
endfunction

function WC3Poc_FieldSupplyDeliver takes player p, integer i, integer key returns boolean
    local integer f = WC3PocFieldSupplyFaction[i]
    local integer port = WC3PocFieldSupplyTarget[i]
    local unit u = WC3PocFieldSupplyCourier[i]
    if p != Player(i) or f == 0 or WC3PocAllegiance[i] != f or key <= i * 8 or key > i * 8 + 4 or key != WC3PocFieldSupplyKey[i] or not WC3Poc_FieldSupplyCampaign(f, WC3PocFieldSupplyRival[i], WC3PocFieldSupplySource[i], port, WC3PocFieldSupplyEpoch[i], WC3PocFieldSupplyFront[i]) or WC3PocFrontStage[f] < 2 or WC3PocFactionSupplyReserve[f] >= 3 or not WC3Poc_OperatingCompany(key, u, f, port) or IsUnitIllusion(u) then
        set u = null
        return false
    endif
    call WC3Poc_FieldSupplyClear(i)
    set WC3PocFactionSupplyReserve[f] = WC3PocFactionSupplyReserve[f] + 1
    set WC3PocCompanyFieldWork[key] = true
    set u = null
    return true
endfunction

// Use local pre-positioned warehouse stock, never a bonded lot or public rice.
function WC3Poc_CompanyConvoyStore takes player p, integer i returns nothing
    local integer faction = WC3PocAllegiance[i]
    local integer seat = WC3PocFactionSeat[faction]
    local integer row = WC3Poc_WarehouseRow(i, seat)
    if not WC3Poc_CompanySupplySeat(faction, seat) then
        call WC3Poc_Say(p, "Your commission has no active offensive campaign to supply.")
    elseif not WC3Poc_CompanySupplyLocal(p, i, seat) or not WC3Poc_WarehouseAccess(p, i, seat) or (not WC3PocWorldLive and WC3Poc_FindPortMatching(p, null, seat) != seat) then
        call WC3Poc_Say(p, "Visit your open faction seat to use rice in your private warehouse.")
    elseif WC3PocFactionSupplyReserve[faction] >= 3 then
        call WC3Poc_Say(p, "The campaign reserve is full.")
    elseif WC3Poc_WarehouseKindCount(row, 1) < 1 then
        call WC3Poc_Say(p, "No rice lot in your local private warehouse.")
    else
        call WC3Poc_WarehouseSpend(row, 1, 1)
        set WC3PocFactionSupplyReserve[faction] = WC3PocFactionSupplyReserve[faction] + 1
        call WC3Poc_Say(p, "Donated 1 stored rice lot to the campaign reserve. No trade or freight rewards apply.")
    endif
endfunction

// Physical transfer only; neither unit can spend the same ration twice.
function WC3Poc_CompanyShare takes player p, integer fromSlot, integer toSlot returns boolean
    local integer i = GetPlayerId(p)
    local integer src = i * 8 + fromSlot
    local integer dst = i * 8 + toSlot
    local unit donor = null
    local unit receiver = null
    local integer amount = 0
    if fromSlot >= 1 and fromSlot <= 4 and toSlot >= 1 and toSlot <= 4 and src != dst then
        set donor = WC3PocCompanyUnit[src]
        set receiver = WC3PocCompanyUnit[dst]
        if WC3Poc_CrewAlive(donor, p) and WC3Poc_CrewAlive(receiver, p) and donor != receiver and not IsUnitHidden(donor) and not IsUnitHidden(receiver) and not IsUnitLoaded(donor) and not IsUnitLoaded(receiver) and IsUnitInRange(donor, receiver, 300.0) then
            set amount = IMinBJ(3, IMinBJ(WC3PocCompanyRations[src] - WC3Poc_RationBurn(WC3PocCompanyRole[src]), 10 - WC3PocCompanyRations[dst]))
            if amount > 0 then
                if WC3PocCompanyRations[dst] == 0 then
                    call SetUnitMoveSpeed(receiver, WC3PocCompanySpeed[dst])
                endif
                set WC3PocCompanyRations[src] = WC3PocCompanyRations[src] - amount
                set WC3PocCompanyRations[dst] = WC3PocCompanyRations[dst] + amount
                call WC3Poc_DoctrineLandApply(i, src)
                call WC3Poc_DoctrineLandApply(i, dst)
                call WC3Poc_Say(p, "Rations handed over: " + I2S(amount) + ".")
                set donor = null
                set receiver = null
                return true
            endif
            call WC3Poc_Say(p, "Cannot share: keep one minute of food with the donor and do not exceed 10 rations at the recipient.")
            set donor = null
            set receiver = null
            return false
        endif
    endif
    call WC3Poc_Say(p, "Bring two visible, living companies you own within 300 range and unload them first.")
    set donor = null
    set receiver = null
    return false
endfunction

function WC3Poc_CompanyRoster takes player p returns nothing
    local integer n = 4
    call WC3Poc_Say(p, "Sponsor companies need your current bilateral original sponsor relationship. Speak to the muster officer at the listed harbor to recruit.")
    loop
        exitwhen n > WC3PocCompanyOfferLast
        call WC3Poc_Say(p, I2S(n) + ". " + WC3PocCompanyOfferName[n] + " | " + WC3PocPortName[WC3PocCompanyOfferPort[n]] + " | preferred year / rank / school / trust: " + I2S(WC3PocCompanyOfferYear[n]) + "/" + I2S(WC3PocCompanyOfferRank[n]) + "/" + I2S(WC3PocCompanyOfferStudy[n]) + "/" + I2S(WC3PocCompanyOfferTrust[n]))
        call WC3Poc_Say(p, "Gold / timber / initial rations: " + I2S(WC3PocCompanyOfferGold[n]) + "/" + I2S(WC3PocCompanyOfferLumber[n]) + "/" + I2S(WC3PocCompanyOfferRations[n]) + " | base armor / damage / speed change: " + I2S(WC3PocCompanyOfferArmor[n]) + "/" + I2S(WC3PocCompanyOfferDamage[n]) + "/" + I2S(WC3PocCompanyOfferSpeed[n]))
        call WC3Poc_Say(p, "Front support strength / rations spent: " + R2SW(0.25 * I2R(WC3PocCompanyOfferSupport[n]), 1, 2) + " / " + I2S(WC3PocCompanyOfferSupportCost[n]))
        set n = n + 1
    endloop
endfunction

// A purchasing credit, not a transfer of experience or a second stat buff.
function WC3Poc_CompanyOutfitPrice takes player p, integer role returns integer
    local integer i = GetPlayerId(p)
    local integer track = 0
    local integer tech = 0
    if i < 0 or i > 5 then
        return 65
    endif
    if role == 1 then
        set track = 1
    elseif role == 2 then
        set track = 3
    elseif role == 3 then
        set track = 2
    else
        return 65
    endif
    set tech = udg_KeJiLeiXing[track]
    if tech != 0 and GetPlayerTechCount(p, tech, true) >= 2 then
        return 55
    endif
    return 65
endfunction

function WC3Poc_CompanyFit takes player p, integer key, integer kit returns boolean
    local integer i = GetPlayerId(p)
    local integer port = 0
    local integer price = 65
    local unit u = WC3PocCompanyUnit[key]
    if key <= i * 8 or key > i * 8 + 4 or (kit != 1 and kit != 2) or not WC3Poc_CrewAlive(u, p) then
        set u = null
        return false
    endif
    set port = WC3Poc_FindPort(p, u)
    set price = WC3Poc_CompanyOutfitPrice(p, WC3PocCompanyRole[key])
    if port == 0 or WC3PocSteward[port] != i + 1 or WC3PocPoliticalPressure[port] >= 5 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocResearchStage[i] < 2 or not WC3PocCompanyFieldWork[key] or WC3PocCompanyRations[key] < 3 or WC3PocCompanyKit[key] != 0 then
        call WC3Poc_Say(p, "Equip a supplied veteran once at your open charter. Requires Coastal Pilotage and actual service by that company: relief, assault, inland support or harbor watch.")
    elseif WC3Poc_StoryCost(p, price, 12) then
        set WC3PocCompanyKit[key] = kit
        call WC3Poc_DoctrineLandApply(i, key)
        call WC3Poc_Say(p, "Company outfit issued. It works only while this company has rations.")
        set u = null
        return true
    else
        call WC3Poc_Say(p, "A permanent company outfit costs " + I2S(price) + " gold and 12 lumber.")
    endif
    set u = null
    return false
endfunction

// These jobs use the same rations, existing repair window, and faction
// supply ledger as ordinary orders. They never create a parallel reserve.
// A field issue deliberately loses one ration versus dispatch cavalry's
// four-ration deposit. The last front reserve always remains for the army.
function WC3Poc_FrontRationEligible takes player p, integer i, integer key, integer port returns boolean
    local integer f = WC3PocAllegiance[i]
    local integer rival = WC3PocCoastalWar[f]
    local unit u = WC3PocCompanyUnit[key]
    local boolean ready = false
    if p == Player(i) and key > i * 8 and key <= i * 8 + 4 and WC3PocBranchStudyDone[i * 32 + 6] and port > 0 and f > 0 and rival > 0 and WC3PocFactionCampaignGoal[f] == port and WC3PocCoastalWar[rival] == f and WC3PocPoliticalOwner[port] == rival then
        if (WC3PocFrontStage[f] == 2 or WC3PocFrontStage[f] == 3) and WC3PocFactionSupplyReserve[f] >= 2 and WC3PocFrontRationAfter[f] <= WC3PocCouncilRounds and WC3PocCompanyRations[key] >= 1 and WC3PocCompanyRations[key] <= 4 and WC3Poc_OperatingCompany(key, u, f, port) and not IsUnitIllusion(u) then
            set ready = true
        endif
    endif
    set u = null
    return ready
endfunction

function WC3Poc_FrontRationIssue takes player p, integer i, integer key, integer port returns boolean
    local integer f = WC3PocAllegiance[i]
    if not WC3Poc_FrontRationEligible(p, i, key, port) then
        call WC3Poc_Say(p, "Field issue needs the Works School, a nearby company with 1 to 4 rations, and 2 or more campaign reserves.")
        return false
    endif
    set WC3PocFactionSupplyReserve[f] = WC3PocFactionSupplyReserve[f] - 1
    set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] + 3
    set WC3PocFrontRationAfter[f] = WC3PocCouncilRounds + 2
    call WC3Poc_DoctrineLandApply(i, key)
    call WC3Poc_Say(p, "Issued 3 rations from 1 campaign reserve. The front retains its last reserve and can issue again in 2 rounds.")
    return true
endfunction

// Existing Building Craft research provides one extra round, without closing
// an ongoing occupation-policy window or granting a second payment.
function WC3Poc_EngineerRecovery takes player p, integer port returns integer
    if GetPlayerTechCount(p, 'R007', true) >= 1 and WC3PocPortRepairUntil[port] >= WC3PocCouncilRounds + 3 then
        return 2
    endif
    return 1
endfunction

function WC3Poc_CompanySpecial takes player p, integer i, integer key, integer expectedPort returns boolean
    local unit u = WC3PocCompanyUnit[key]
    local integer variant = WC3PocCompanyVariant[key]
    local integer f = WC3PocAllegiance[i]
    local integer rival = WC3PocCoastalWar[f]
    local integer port = WC3PocFactionCampaignGoal[f]
    local integer row = 0
    local integer recovery = 0
    local boolean done = false
    if key <= i * 8 or key > i * 8 + 4 or not WC3Poc_CrewAlive(u, p) or IsUnitHidden(u) or IsUnitLoaded(u) or IsUnitIllusion(u) then
        set u = null
        return false
    endif
    if variant == 7 then
        set port = WC3Poc_FindPort(p, u)
        if port <= 0 or port != expectedPort or f <= 0 or WC3PocPoliticalOwner[port] != f or WC3PocOccupationOwner[port] != f or WC3PocSteward[port] != i + 1 or WC3PocPoliticalPressure[port] >= 5 or not WC3Poc_WarehouseAccess(p, i, port) or WC3PocPortRepairUntil[port] < WC3PocCouncilRounds + 2 or WC3PocEngineerWorksAfter[port] > WC3PocCouncilRounds or WC3PocCompanyRations[key] < 3 then
            call WC3Poc_Say(p, "Field works need supplied engineers at your open captured harbor with at least 2 recovery rounds left.")
        else
            set row = WC3Poc_WarehouseRow(i, port)
            if WC3Poc_WarehouseKindCount(row, 6) < 1 then
                call WC3Poc_Say(p, "Field works require 1 hardwood lot in your local warehouse.")
            else
                set recovery = WC3Poc_EngineerRecovery(p, port)
                call WC3Poc_WarehouseSpend(row, 6, 1)
                set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - 2
                set WC3PocPortRepairUntil[port] = WC3PocPortRepairUntil[port] - recovery
                set WC3PocEngineerWorksAfter[port] = WC3PocCouncilRounds + 3
                set WC3PocCompanyFieldWork[key] = true
                call WC3Poc_Say(p, "Engineer work shortened reconstruction by " + I2S(recovery) + " rounds. No charter choice, reserve or bounty was granted.")
                set done = true
            endif
        endif
    elseif variant == 8 or variant == 6 then
        if port <= 0 or port != expectedPort or f <= 0 or rival <= 0 or WC3PocCoastalWar[rival] != f or WC3PocPoliticalOwner[port] != rival or (WC3PocFrontStage[f] != 2 and WC3PocFrontStage[f] != 3) or not WC3Poc_OperatingCompany(key, u, f, port) then
            call WC3Poc_Say(p, "Bring the assigned company to your current active inland front.")
        elseif variant == 8 then
            if WC3PocCompanyRations[key] >= 2 and WC3PocScoutReportAfter[key] <= WC3PocCouncilRounds then
                set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - 1
                set WC3PocScoutReportAfter[key] = WC3PocCouncilRounds + 2
                call PingMinimapForPlayer(p, WC3PocFrontPostX[port], WC3PocFrontPostY[port], 5.0)
                call WC3Poc_Say(p, WC3PocPortName[port] + " | Inland resistance: " + R2S(WC3PocFrontResistance[f]) + " | Defender reserves: " + I2S(WC3PocLocalReserve[port]))
                set done = true
            else
                call WC3Poc_Say(p, "A scout report needs 2 rations on hand and a ready scout company.")
            endif
        elseif WC3PocCompanyRations[key] >= 6 and WC3PocFactionSupplyReserve[f] < 3 and WC3PocCourierSupplyAfter[f] <= WC3PocCouncilRounds then
            set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - 4
            set WC3PocFactionSupplyReserve[f] = WC3PocFactionSupplyReserve[f] + 1
            set WC3PocCourierSupplyAfter[f] = WC3PocCouncilRounds + 2
            call WC3Poc_Say(p, "Dispatch cavalry converted 4 company rations into 1 existing campaign reserve. No trade reward.")
            set done = true
        else
            call WC3Poc_Say(p, "A field supply run needs 6 rations, room in the campaign reserve, and a ready supply route.")
        endif
    endif
    set u = null
    return done
endfunction

function WC3Poc_CompanyChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer n = 1
    local integer key = 0
    local integer target = 0
    local string cmd = GetEventPlayerChatString()
    if cmd == "-company" then
        call WC3Poc_Say(p, "Land companies: -company guard (45 gold/9 lumber), -company bow (60 gold/12 lumber), -company supply N (1 local rice lot). Wartime: -company assault N / relief N (2 rations).")
        loop
            exitwhen n > 4
            set key = i * 8 + n
            if WC3Poc_CrewAlive(WC3PocCompanyUnit[key], p) then
                call WC3Poc_CompanyRationNotice(p, n, key)
                if WC3PocCompanyKit[key] == 1 then
                    call WC3Poc_Say(p, "Outfit: protection. More armor, less base damage while supplied.")
                elseif WC3PocCompanyKit[key] == 2 then
                    call WC3Poc_Say(p, "Outfit: skirmishing. More base damage, less armor while supplied.")
                elseif WC3PocCompanyFieldWork[key] then
                    call WC3Poc_Say(p, "Field service earned. Outfit quote: " + I2S(WC3Poc_CompanyOutfitPrice(p, WC3PocCompanyRole[key])) + " gold and 12 lumber.")
                    call WC3Poc_Say(p, "Original tier 2 training for this troop role reduces the price by 10 gold; the field-service rules still apply.")
                endif
            endif
            set n = n + 1
        endloop
        call WC3Poc_Say(p, "Contested inland post: -company reinforce N. Guards and bows need 4 rations and spend 2; bows add more pressure. Lancers need 6 and spend 3. -route front marks the target.")
        call WC3Poc_Say(p, "-company cargo N uses 1 unreserved rice lot from your carrier at the same open harbor.")
        call WC3Poc_Say(p, "-company share A B hands up to 3 rations from nearby company A to company B.")
        call WC3Poc_Say(p, "-company store N uses 1 rice lot from your private warehouse at this harbor.")
        call WC3Poc_Say(p, "-company convoy store donates 1 stored rice lot at your faction seat during an offensive campaign.")
        call WC3Poc_Say(p, "Stewards can use -company harbor N to reduce live shipping risk at the next review.")
        if WC3PocHarborWatchPort[i] > 0 then
            call WC3Poc_Say(p, "Harbor watch assigned at " + WC3PocPortName[WC3PocHarborWatchPort[i]] + ".")
        endif
        call WC3Poc_Say(p, "-company lancer: fast mounted company, 105 gold / 18 lumber, double ration use.")
        call WC3Poc_Say(p, "Ask the local muster officer which sponsor companies your rank has unlocked.")
        call WC3Poc_Say(p, "-company protect N: +2 armor, -3 base damage. -company skirmish N: +5 base damage, -1 armor. One outfit per veteran.")
    elseif cmd == "-company roster" then
        call WC3Poc_CompanyRoster(p)
    elseif SubString(cmd, 0, 14) == "-company hire " then
        set n = S2I(SubString(cmd, 14, StringLength(cmd)))
        if n >= 4 and n <= WC3PocCompanyOfferLast and cmd == "-company hire " + I2S(n) then
            call WC3Poc_CompanyHire(p, n)
        endif
    elseif cmd == "-company guard" then
        call WC3Poc_CompanyHire(p, 1)
    elseif cmd == "-company bow" then
        call WC3Poc_CompanyHire(p, 2)
    elseif cmd == "-company lancer" then
        call WC3Poc_CompanyHire(p, 3)
    elseif cmd == "-company convoy" then
        call WC3Poc_CompanyConvoy(p, i)
    elseif cmd == "-company convoy store" then
        call WC3Poc_CompanyConvoyStore(p, i)
    elseif StringLength(cmd) == 18 and SubString(cmd, 0, 15) == "-company share " and SubString(cmd, 16, 17) == " " then
        set n = S2I(SubString(cmd, 15, 16))
        set target = S2I(SubString(cmd, 17, 18))
        call WC3Poc_CompanyShare(p, n, target)
    else
        loop
            exitwhen n > 4
            if cmd == "-company supply " + I2S(n) then
                call WC3Poc_CompanySupply(p, i * 8 + n)
                exitwhen true
            elseif cmd == "-company cargo " + I2S(n) then
                call WC3Poc_CompanyCargoSupply(p, i, i * 8 + n)
                exitwhen true
            elseif cmd == "-company store " + I2S(n) then
                call WC3Poc_CompanyStoreSupply(p, i * 8 + n)
                exitwhen true
            elseif cmd == "-company harbor " + I2S(n) then
                call WC3Poc_HarborWatchOrder(p, i, i * 8 + n)
                exitwhen true
            elseif cmd == "-company protect " + I2S(n) then
                call WC3Poc_CompanyFit(p, i * 8 + n, 1)
                exitwhen true
            elseif cmd == "-company skirmish " + I2S(n) then
                call WC3Poc_CompanyFit(p, i * 8 + n, 2)
                exitwhen true
            elseif cmd == "-company assault " + I2S(n) then
                call WC3Poc_CompanyWarOrder(p, i * 8 + n, true)
                exitwhen true
            elseif cmd == "-company reinforce " + I2S(n) then
                if WC3Poc_CompanyFrontSupport(p, i * 8 + n) then
                    call WC3Poc_Say(p, "Reinforcements pledged. Keep that company at the contested inland post until the next council review.")
                else
                    call WC3Poc_Say(p, "Reinforcements require an active offensive front, the exact company at the post and enough rations. Only one order per review.")
                endif
                exitwhen true
            elseif cmd == "-company relief " + I2S(n) then
                call WC3Poc_CompanyWarOrder(p, i * 8 + n, false)
                exitwhen true
            endif
            set n = n + 1
        endloop
    endif
    set p = null
endfunction

function WC3Poc_CompanyInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local trigger transfers = CreateTrigger()
    local integer i = 0
    // @COMPANY_ROSTER@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-company", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_CompanyChat)
    call TriggerRegisterAnyUnitEventBJ(transfers, EVENT_PLAYER_UNIT_CHANGE_OWNER)
    call TriggerAddAction(transfers, function WC3Poc_CompanyOwnerChanged)
    set transfers = null
    call TimerStart(CreateTimer(), 60.0, true, function WC3Poc_CompanyMinute)
    set chat = null
endfunction
