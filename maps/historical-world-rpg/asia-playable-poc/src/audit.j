function WC3Poc_BoolAsInt takes boolean flag returns integer
    if flag then
        return 1
    endif
    return 0
endfunction

function WC3Poc_AuditRow takes player p, integer kind, integer key, string payload returns nothing
    set WC3PocAuditRows = WC3PocAuditRows + 1
    call WC3Poc_Say(p, "[#40] " + I2S(kind) + ":" + I2S(key) + ":" + payload)
endfunction

function WC3Poc_AuditShipSlot takes integer i, unit u returns integer
    local integer n = 1
    if u == null then
        return 0
    endif
    loop
        exitwhen n > 6
        if WC3PocShip[i * 8 + n] == u and GetOwningPlayer(u) == Player(i) and GetWidgetLife(u) > 0.405 then
            return n
        endif
        set n = n + 1
    endloop
    return -1
endfunction

// Keep pending survey identity separate from completed service and from
// temporary berth access. A lost or replaced hull is explicitly stale.
function WC3Poc_AuditSurvey takes player p, integer i returns nothing
    local integer course = WC3PocSurveyCourse[i]
    local integer slot = 0
    local integer stage = 0
    local integer key = WC3PocSurveyKey[i]
    if course > 0 then
        set stage = 1 + WC3Poc_BoolAsInt(WC3PocSurveyOutbound[i]) + WC3Poc_BoolAsInt(WC3PocSurveySecond[i])
        set slot = WC3Poc_AuditShipSlot(i, WC3PocSurveyHull[i])
        if slot <= 0 or key != i * 8 + slot or WC3PocShipVariant[key] != 5 then
            set slot = -1
        endif
    endif
    call WC3Poc_AuditRow(p, 48, 0, I2S(course) + "," + I2S(stage) + "," + I2S(slot) + "," + I2S(WC3Poc_BoolAsInt(WC3PocSurveyDone[i * 4 + 1])) + "," + I2S(WC3Poc_BoolAsInt(WC3PocSurveyDone[i * 4 + 2])) + "," + I2S(WC3Poc_BoolAsInt(WC3PocSurveyDone[i * 4 + 3])))
endfunction

function WC3Poc_AuditGranaryStorage takes player p returns nothing
    local integer port = 1
    local string slots = ""
    loop
        exitwhen port > WC3PocPortCount
        set slots = slots + I2S(WC3PocGranaryStorage[port])
        set port = port + 1
    endloop
    call WC3Poc_AuditRow(p, 49, 0, slots)
endfunction

function WC3Poc_AuditActor takes integer i, unit u returns integer
    local integer slot = WC3Poc_AuditShipSlot(i, u)
    local integer c = 1
    if slot >= 0 then
        return slot
    endif
    loop
        exitwhen c > WC3PocCrewCount
        if WC3PocCrewUnit[i * 8 + c] == u and GetOwningPlayer(u) == Player(i) and GetWidgetLife(u) > 0.405 then
            return 10 + c
        endif
        set c = c + 1
    endloop
    return -1
endfunction

function WC3Poc_AuditTradeAuthority takes player p, integer port returns nothing
    local player holder = WC3Poc_OriginalSovereign(port)
    local integer nativeId = -1
    if holder != null then
        set nativeId = GetPlayerId(holder)
    endif
    call WC3Poc_AuditRow(p, 26, port, I2S(nativeId) + "," + I2S(WC3PocPoliticalOwner[port]) + "," + I2S(WC3Poc_BoolAsInt(WC3Poc_OriginalTradeRestricted(p, port))) + "," + I2S(WC3Poc_TradeRestriction(p, port)))
    set holder = null
endfunction

// One exact 66-digit row per origin. Group destinations in port order,
// and the six cargo types in good order. Zeros are significant.
function WC3Poc_AuditMerchantRoutes takes player p, integer i returns nothing
    local integer origin = 1
    local integer dest = 1
    local integer good = 1
    local string counts = ""
    loop
        exitwhen origin > WC3PocPortCount
        set dest = 1
        set counts = ""
        loop
            exitwhen dest > WC3PocPortCount
            set good = 1
            loop
                exitwhen good > WC3PocMarketGoods
                set counts = counts + I2S(LoadInteger(WC3PocMerchantRoutes, i, origin * 256 + dest * 8 + good))
                set good = good + 1
            endloop
            set dest = dest + 1
        endloop
        call WC3Poc_AuditRow(p, 27, origin, counts)
        set origin = origin + 1
    endloop
    call WC3Poc_AuditRow(p, 28, 0, I2S(WC3PocMerchantProfit[i]))
endfunction

// Match the authoritative index for each replay or completion receipt.
function WC3Poc_AuditPersonalProgress takes player p, integer i returns nothing
    local integer n = 1
    local integer key = 0
    local string charts = ""
    local string watches = ""
    local string patrols = ""
    local string caches = ""
    local string bonds = ""
    loop
        exitwhen n > WC3PocPortCount
        set key = i * 32 + n
        set charts = charts + I2S(WC3Poc_BoolAsInt(WC3PocExploreCharted[key]))
        set watches = watches + I2S(WC3Poc_BoolAsInt(WC3PocWatchPaid[key]))
        set patrols = patrols + I2S(WC3Poc_BoolAsInt(WC3PocPatrolCleared[key]))
        set n = n + 1
    endloop
    set n = 1
    loop
        exitwhen n > WC3PocExploreCount
        set caches = caches + I2S(WC3Poc_BoolAsInt(WC3PocExploreFound[i * 16 + n]))
        set n = n + 1
    endloop
    set n = 1
    loop
        exitwhen n > WC3PocDispatchCount
        set bonds = bonds + I2S(WC3Poc_BoolAsInt(WC3PocDispatchClosed[i * 64 + n]))
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 32, 0, charts + "," + caches + "," + watches + "," + patrols + "," + bonds)
    call WC3Poc_AuditRow(p, 33, 0, I2S(WC3PocExploreActive[i]) + "," + I2S(WC3Poc_BoolAsInt(WC3PocExploreWaypointSeen[i])) + "," + I2S(WC3Poc_AuditActor(i, WC3PocExploreScout[i])))
endfunction

function WC3Poc_AuditStandingFreight takes player p, integer i returns nothing
    local integer n = 1
    local integer key = i * 64
    local string done = ""
    local string dates = ""
    loop
        exitwhen n > WC3PocDispatchCount
        set done = done + I2S(WC3Poc_BoolAsInt(WC3PocDispatchFulfilled[key + n]))
        set dates = dates + "," + I2S(WC3PocDispatchRenewAfter[key + n])
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 34, 0, I2S(WC3Poc_BoolAsInt(WC3PocDispatchRenewing[i])) + "," + done + dates)
endfunction

// Preserve the scheduled slot and whether the originally assigned handle
// still matches that slot. A dead or replaced company can remain pending
// until its review, so do not infer a valid order from the slot alone.
function WC3Poc_AuditHarborWatch takes player p, integer i returns nothing
    local integer port = WC3PocHarborWatchPort[i]
    local integer key = WC3PocHarborWatchKey[i]
    local integer n = 1
    local unit u = WC3PocHarborWatchCompany[i]
    if port > 0 then
        call WC3Poc_AuditRow(p, 36, 0, I2S(port) + "," + I2S(key - i * 8) + "," + I2S(WC3PocHarborWatchReview[i]) + "," + I2S(WC3Poc_BoolAsInt(u != null and u == WC3PocCompanyUnit[key])) + "," + I2S(WC3Poc_BoolAsInt(u != null and WC3Poc_CrewAlive(u, p))))
    else
        call WC3Poc_AuditRow(p, 36, 0, "0,0,0,0,0")
    endif
    loop
        exitwhen n > WC3PocPortCount
        call WC3Poc_AuditRow(p, 37, n, I2S(WC3PocHarborWatchAfter[n]) + "," + I2S(WC3PocPiracyRiskUntil[n]))
        set n = n + 1
    endloop
    set u = null
endfunction

function WC3Poc_AuditAlliances takes player p returns nothing
    local integer f = 1
    loop
        exitwhen f > WC3PocFactionCount
        call WC3Poc_AuditRow(p, 38, f, I2S(WC3PocFactionAlly[f]) + "," + I2S(WC3PocFactionAllyUntil[f]) + "," + I2S(WC3PocFactionAidSpent[f]) + "," + I2S(WC3Poc_AllyOf(f)))
        set f = f + 1
    endloop
endfunction

function WC3Poc_AuditMastery takes player p, integer i returns nothing
    local integer n = 1
    local integer key = 0
    local unit u = null
    loop
        exitwhen n > WC3PocCrewCount
        set key = i * 8 + n
        set u = WC3PocCrewUnit[key]
        if u != null and GetUnitTypeId(u) != 0 and GetOwningPlayer(u) == p then
            call WC3Poc_AuditRow(p, 39, n, I2S(GetHeroLevel(u)) + "," + I2S(WC3PocProgressStr[key]) + "," + I2S(WC3PocProgressAgi[key]) + "," + I2S(WC3PocProgressInt[key]) + "," + I2S(WC3PocProgressMastery[key]) + "," + I2S(GetHeroStr(u, false)) + "," + I2S(GetHeroAgi(u, false)) + "," + I2S(GetHeroInt(u, false)))
        else
            call WC3Poc_AuditRow(p, 39, n, "0,0,0,0,0,0,0,0")
        endif
        set n = n + 1
    endloop
    set u = null
endfunction

function WC3Poc_AuditAccessories takes player p, integer i returns nothing
    local integer n = 1
    local integer key = 0
    local string owned = ""
    local string refined = ""
    local string wear = ""
    loop
        exitwhen n > WC3PocRelicCount
        set key = i * 32 + n
        set owned = owned + I2S(WC3Poc_BoolAsInt(WC3PocRelicOwned[key]))
        set refined = refined + I2S(WC3PocRelicRefined[key])
        set wear = wear + I2S(WC3PocRelicWearer[key])
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 42, 0, owned + "," + refined + "," + wear)
endfunction

function WC3Poc_AuditLandWatch takes player p, integer i returns nothing
    local integer port = WC3PocWatchPort[i]
    local integer n = 1
    local integer slot = 0
    local unit captain = WC3PocWatchCaptain[i]
    local unit threat = WC3PocWatchThreat[i]
    local string attempts = ""
    if port > 0 then
        set slot = -1
        loop
            exitwhen n > 4
            if captain != null and captain == WC3PocCompanyUnit[i * 8 + n] then
                set slot = n
                exitwhen true
            endif
            set n = n + 1
        endloop
        call WC3Poc_AuditRow(p, 40, 0, I2S(port) + "," + I2S(WC3PocWatchSeconds[i]) + "," + I2S(slot) + "," + I2S(WC3Poc_BoolAsInt(threat != null and GetUnitTypeId(threat) != 0 and GetWidgetLife(threat) > 0.405)))
    else
        call WC3Poc_AuditRow(p, 40, 0, "0,0,0,0")
    endif
    set n = 1
    loop
        exitwhen n > WC3PocPortCount
        set attempts = attempts + I2S(WC3PocWatchAttempts[i * 32 + n])
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 41, 0, attempts)
    set captain = null
    set threat = null
endfunction

function WC3Poc_AuditCampaignLogistics takes player p returns nothing
    local integer f = 1
    loop
        exitwhen f > WC3PocFactionCount
        call WC3Poc_AuditRow(p, 43, f, I2S(WC3PocCoastalWar[f]) + "," + I2S(WC3PocFactionCampaignGoal[f]) + "," + I2S(WC3PocFactionWarChest[f]) + "," + I2S(WC3PocFactionSupplyReserve[f]) + "," + I2S(WC3PocFactionExhaustion[f]))
        set f = f + 1
    endloop
endfunction

function WC3Poc_AuditCompany takes player p, integer n, integer key, unit u returns nothing
    call WC3Poc_AuditRow(p, 17, n, I2S(WC3PocCompanyRole[key]) + "," + I2S(WC3PocCompanyRations[key]) + "," + I2S(R2I(GetUnitMoveSpeed(u))))
    call WC3Poc_AuditRow(p, 47, n, I2S(WC3PocCompanyVariant[key]) + "," + I2S(WC3Poc_BoolAsInt(WC3PocCompanyFieldWork[key])) + "," + I2S(WC3PocCompanyKit[key]) + "," + I2S(R2I(BlzGetUnitArmor(u) * 1000.0)) + "," + I2S(BlzGetUnitBaseDamage(u, 0)))
endfunction

function WC3Poc_AuditInstitutions takes player p, integer i returns nothing
    local integer n = 1
    local string funded = ""
    loop
        exitwhen n > WC3PocBranchStudyCount
        set funded = funded + I2S(WC3Poc_BoolAsInt(WC3PocBranchStudyDone[i * 32 + n]))
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 44, 0, funded)
endfunction

function WC3Poc_Audit takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer n = 1
    local integer key = 0
    local integer result = 0
    local integer basin = 0
    local integer slot = 0
    local integer row = 0
    local string chunk = ""
    local unit u = null
    set WC3PocAuditRows = 0
    call WC3Poc_AuditRow(p, 0, 0, I2S(i) + "," + I2S(WC3PocCouncilRounds))
    call WC3Poc_AuditRow(p, 1, 0, I2S(WC3PocCurrentStory[i]) + "," + I2S(WC3PocCurrentBranch[i]) + "," + I2S(WC3Poc_AuditActor(i, WC3PocStoryTraveler[i])))
    call WC3Poc_AuditRow(p, 2, 0, I2S(WC3PocDispatchActive[i]) + "," + I2S(WC3Poc_AuditActor(i, WC3PocDispatchCarrier[i])) + "," + I2S(WC3PocDispatchDeadline[i]) + "," + I2S(WC3PocCargoUsed[i]) + "," + I2S(WC3Poc_AuditActor(i, WC3PocCarrier[i])) + "," + I2S(WC3Poc_AuditActor(i, WC3PocPreferredCarrier[i])) + "," + I2S(WC3Poc_HoldCapacity(i, WC3PocCarrier[i])))
    call WC3Poc_AuditRow(p, 3, 0, I2S(WC3PocAllegiance[i]) + "," + I2S(WC3PocResearchStage[i]) + "," + I2S(WC3PocFreePort[i]) + "," + I2S(WC3PocCommonwealthMember[i]) + "," + I2S(WC3PocCommonwealthTreasury[i]) + "," + I2S(WC3PocMerchantScore[i]) + "," + I2S(WC3PocPirateInfamy[i]) + "," + I2S(WC3PocHavenPort[i]) + "," + I2S(WC3PocPiratePrizeCases[i]) + "," + I2S(WC3PocPiratePrizeProceeds[i]))
    call WC3Poc_AuditRow(p, 4, 0, I2S(WC3PocCaptiveBroker[i]) + "," + I2S(WC3Poc_AuditShipSlot(i, WC3PocCaptiveEscort[i])) + "," + I2S(WC3PocCaptiveUntil[i]))
    loop
        exitwhen n > 6
        set key = i * 8 + n
        set u = WC3PocShip[key]
        if u != null and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 then
            call WC3Poc_AuditRow(p, 5, n, I2S(WC3PocShipClass[key]) + "," + I2S(R2I(GetWidgetLife(u))) + "," + I2S(BlzGetUnitMaxHP(u)) + "," + I2S(WC3PocShipXP[key]) + "," + I2S(WC3PocShipFreight[key]) + "," + I2S(WC3Poc_BoolAsInt(WC3PocShipBraced[key])) + "," + I2S(WC3Poc_BoolAsInt(WC3PocShipRigged[key])) + "," + I2S(WC3Poc_BoolAsInt(WC3PocShipDrilled[key])))
            call WC3Poc_AuditRow(p, 46, n, I2S(WC3PocShipVariant[key]) + "," + I2S(WC3PocShipMerchantFit[key]))
        endif
        set n = n + 1
    endloop
    set n = 1
    loop
        exitwhen n > WC3PocCrewCount
        set key = i * 8 + n
        set u = WC3PocCrewUnit[key]
        if u != null and GetOwningPlayer(u) == p then
            call WC3Poc_AuditRow(p, 6, n, I2S(GetHeroLevel(u)) + "," + I2S(WC3PocCrewTrust[key]) + "," + I2S(WC3PocCrewPersonal[key]) + "," + I2S(WC3PocCrewCoat[key]) + "," + I2S(WC3PocCrewKit[key]) + "," + I2S(WC3PocRelicAtCrew[key]))
        endif
        set n = n + 1
    endloop
    set n = 1
    loop
        exitwhen n > WC3PocStoryCount
        set result = WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)]
        if result != 0 then
            set chunk = chunk + I2S(n) + "=" + I2S(result) + ","
        endif
        if ModuloInteger(n, 10) == 0 or n == WC3PocStoryCount then
            if StringLength(chunk) > 0 then
                call WC3Poc_AuditRow(p, 7, n, chunk + "0")
                set chunk = ""
            endif
        endif
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 10, 0, I2S(WC3PocLandDrills[i]) + "," + I2S(WC3PocSeaDrills[i]))
    set n = 1
    loop
        exitwhen n > WC3PocFactionCount
        call WC3Poc_AuditRow(p, 10, n, I2S(WC3PocFactionLandService[n]) + "," + I2S(WC3PocFactionSeaService[n]) + "," + I2S(WC3Poc_BoolAsInt(WC3PocFactionSeaWinRecorded[n])))
        set basin = WC3PocFactionCampaignGoal[n]
        if basin != 0 then
            call WC3Poc_AuditRow(p, 8, n, I2S(basin) + "," + I2S(WC3PocFrontStage[n]) + "," + I2S(WC3PocFrontMarchStep[n]) + "," + I2S(WC3PocPoliticalPressure[basin]) + "," + I2S(WC3PocFrontStrength[n]) + "," + I2S(R2I(WC3PocFrontResistance[n] * 1000.0)) + "," + I2S(WC3PocFrontReserveWaves[n]) + "," + I2S(WC3PocFrontSupportKey[n]) + "," + I2S(WC3PocFrontSupportRound[n]))
        endif
        set n = n + 1
    endloop
    set n = 1
    set chunk = ""
    loop
        exitwhen n > WC3PocHistoryCount
        set chunk = chunk + I2S(WC3PocHistoryOutcome[n]) + ","
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 9, 0, chunk + "0")
    call WC3Poc_AuditRow(p, 11, 0, I2S(WC3PocFaith[i]) + "," + I2S(WC3PocFaithSupport[i]) + "," + I2S(WC3PocFaithChanges[i]) + "," + I2S(WC3PocFaithChangedAt[i]))
    set n = 1
    loop
        exitwhen n > WC3PocFactionCount
        call WC3Poc_AuditRow(p, 12, n, I2S(WC3Poc_BoolAsInt(WC3PocFaithPatron[n * 4 + 1])) + "," + I2S(WC3Poc_BoolAsInt(WC3PocFaithPatron[n * 4 + 2])))
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 12, 0, I2S(WC3Poc_FaithInfluence(1)) + "," + I2S(WC3Poc_FaithInfluence(2)))
    set n = IMaxBJ(1, WC3PocFaithChanges[i] - 7)
    loop
        exitwhen n > WC3PocFaithChanges[i]
        set key = (i * 8 + ModuloInteger(n - 1, 8)) * 8
        call WC3Poc_AuditRow(p, 13, n, I2S(WC3PocFaithHistory[key + 1]) + "," + I2S(WC3PocFaithHistory[key + 2]) + "," + I2S(WC3PocFaithHistory[key + 3]) + "," + I2S(WC3PocFaithHistory[key + 4]) + "," + I2S(WC3PocFaithHistory[key + 5]) + "," + I2S(WC3PocFaithHistory[key + 6]))
        set n = n + 1
    endloop
    set n = 1
    loop
        exitwhen n > WC3PocPortCount
        call WC3Poc_AuditRow(p, 14, n, I2S(WC3PocSteward[n]) + "," + I2S(WC3PocOfficeCaptain[n]) + "," + I2S(WC3PocOfficeCompanion[n]) + "," + I2S(WC3PocOfficeTurnover[n]) + "," + I2S(WC3PocOfficeSince[n]) + "," + I2S(WC3PocLocalReserve[n]) + "," + I2S(WC3PocReserveLosses[n]) + "," + I2S(WC3PocReserveLastWave[n]) + "," + I2S(WC3PocPortRepairUntil[n]) + "," + I2S(WC3PocPiracyRiskUntil[n]) + "," + I2S(WC3PocPortRespect[i * 32 + n]) + "," + I2S(WC3PocCivicSavings[i * 32 + n]))
        set n = n + 1
    endloop
    set n = 1
    loop
        exitwhen n > WC3PocPortCount
        set row = WC3Poc_WarehouseRow(i, n)
        set slot = 0
        loop
            exitwhen slot >= WC3PocWarehouseCount[row]
            set key = row * 8 + slot
            call WC3Poc_AuditRow(p, 15, n * 8 + slot, I2S(WC3PocWarehouseGood[key]) + "," + I2S(WC3PocWarehouseBasis[key]) + "," + I2S(WC3PocWarehouseOrigin[key]))
            set slot = slot + 1
        endloop
        set n = n + 1
    endloop
    set n = 1
    loop
        exitwhen n > WC3PocFactionCount
        set slot = n + 1
        loop
            exitwhen slot > WC3PocFactionCount
            set row = WC3Poc_AccordKey(n, slot, 1)
            if WC3PocAccordEnd[row] != 0 or WC3PocAccordEnd[row + 1] != 0 then
                call WC3Poc_AuditRow(p, 16, WC3Poc_AccordPair(n, slot), I2S(WC3PocAccordEnd[row]) + "," + I2S(WC3PocAccordEnd[row + 1]))
            endif
            set slot = slot + 1
        endloop
        set n = n + 1
    endloop
    set n = 1
    loop
        exitwhen n > 4
        set key = i * 8 + n
        set u = WC3PocCompanyUnit[key]
        if u != null and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 then
            call WC3Poc_AuditCompany(p, n, key, u)
        endif
        set n = n + 1
    endloop
    set n = 1
    loop
        exitwhen n > WC3PocImportCount
        call WC3Poc_AuditRow(p, 18, n, I2S(WC3PocImportDelivered[n]) + "," + I2S(WC3PocImportLost[n]) + "," + I2S(WC3PocImportLastDispatch[n]) + "," + I2S(WC3PocImportExpires[n]) + "," + I2S(WC3PocImportFromFaction[n]) + "," + I2S(WC3PocImportToFaction[n]))
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 19, 0, I2S(WC3PocPrivateer[i]) + "," + I2S(WC3PocLetterIssuer[i]) + "," + I2S(WC3PocLetterTarget[i]) + "," + I2S(WC3PocLetterExpires[i]) + "," + I2S(WC3PocLetterSerial[i]))
    set n = 1
    set chunk = ""
    loop
        exitwhen n > WC3PocRelicCount
        set key = i * 32 + n
        if WC3PocRelicOwned[key] then
            set chunk = chunk + I2S(n) + "=" + I2S(WC3PocRelicRefined[key]) + ","
        endif
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 20, 0, chunk + "0")
    call WC3Poc_AuditRow(p, 21, 0, I2S(GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD)) + "," + I2S(GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER)))
    set n = WC3PocEscortAssignment[i]
    if n > 0 and WC3PocImportEscortCaptain[n] == i + 1 then
        call WC3Poc_AuditRow(p, 22, 0, I2S(n) + "," + I2S(WC3Poc_AuditShipSlot(i, WC3PocImportEscortHull[n])) + "," + I2S(WC3PocImportEscortSamples[n]) + "," + I2S(WC3PocImportEscortMiss[n]) + "," + I2S(WC3Poc_BoolAsInt(WC3PocImportThreatTried[n])) + "," + I2S(WC3Poc_BoolAsInt(WC3Poc_ImportThreatBeaten(n))))
    else
        call WC3Poc_AuditRow(p, 22, 0, "0,0,0,0,0,0")
    endif
    set n = 1
    set chunk = I2S(WC3PocCommonwealthForm[i]) + "," + I2S(WC3Poc_BoolAsInt(WC3PocPirateCharter[i])) + ","
    loop
        exitwhen n > WC3PocFactionCount
        if WC3PocRecognitionUntil[i * 16 + n] != 0 then
            set chunk = chunk + I2S(n) + "=" + I2S(WC3PocRecognitionUntil[i * 16 + n]) + ","
        endif
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 23, 0, chunk + "0")
    call WC3Poc_AuditRow(p, 24, 0, I2S(WC3PocHavenRepairAfter[i]))
    call WC3Poc_AuditRow(p, 25, 0, I2S(WC3Poc_BoolAsInt(WC3PocFaithCivicGrant[i])) + "," + I2S(WC3Poc_FaithPercent(i, 1)) + "," + I2S(WC3Poc_FaithPercent(i, 2)))
    call WC3Poc_AuditTradeAuthority(p, 1)
    call WC3Poc_AuditTradeAuthority(p, 5)
    call WC3Poc_AuditTradeAuthority(p, 8)
    call WC3Poc_AuditMerchantRoutes(p, i)
    set n = 1
    loop
        exitwhen n > WC3PocPortCount
        call WC3Poc_AuditRow(p, 29, n, I2S(WC3PocGranaryReady[n]) + "," + I2S(WC3Poc_ReserveCap(n)) + "," + I2S(WC3PocMarketOffer[n * 16 + 1]))
        set n = n + 1
    endloop
    call WC3Poc_AuditRow(p, 30, 0, I2S(WC3PocCommonwealthReliefRound[i]))
    set n = i * 4
    call WC3Poc_AuditRow(p, 31, 0, I2S(WC3Poc_BoolAsInt(WC3PocDeedDone[n + 1])) + "," + I2S(WC3PocDeedRound[n + 1]) + "," + I2S(WC3Poc_BoolAsInt(WC3PocDeedDone[n + 2])) + "," + I2S(WC3PocDeedRound[n + 2]) + "," + I2S(WC3Poc_BoolAsInt(WC3PocDeedDone[n + 3])) + "," + I2S(WC3PocDeedRound[n + 3]))
    call WC3Poc_AuditPersonalProgress(p, i)
    call WC3Poc_AuditStandingFreight(p, i)
    call WC3Poc_AuditRow(p, 35, 0, I2S(WC3Poc_BoolAsInt(WC3Poc_OriginalBankPlayer(i))) + "," + I2S(WC3Poc_OriginalBalance(i)))
    call WC3Poc_AuditHarborWatch(p, i)
    call WC3Poc_AuditAlliances(p)
    call WC3Poc_AuditMastery(p, i)
    call WC3Poc_AuditLandWatch(p, i)
    call WC3Poc_AuditAccessories(p, i)
    call WC3Poc_AuditCampaignLogistics(p)
    call WC3Poc_AuditInstitutions(p, i)
    call WC3Poc_AuditRow(p, 45, 0, I2S(WC3Poc_BoolAsInt(WC3PocCommonwealthAutoRice[i])) + "," + I2S(WC3Poc_BoolAsInt(WC3PocCommonwealthAutoRepair[i])) + "," + I2S(WC3Poc_BoolAsInt(WC3PocPatrolPublicWatch[i])))
    call WC3Poc_AuditSurvey(p, i)
    call WC3Poc_AuditGranaryStorage(p)
    call WC3Poc_AuditRow(p, 50, 0, I2S(WC3PocGrainCaptain[1]) + "," + I2S(WC3PocGrainNext[1]) + "," + I2S(WC3PocExchangeSteward[2]) + "," + I2S(WC3PocExchangeUntil[2]) + "," + I2S(WC3Poc_BoolAsInt(WC3Poc_ExchangeActive(2))))
    call WC3Poc_AuditRow(p, 99, 0, "36," + I2S(WC3PocAuditRows))
    set u = null
endfunction
