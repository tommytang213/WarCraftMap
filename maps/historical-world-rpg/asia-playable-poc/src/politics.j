function WC3Poc_PiracyRecord takes player p, integer i, integer port, integer weight returns nothing
    local integer k = i * 32 + port
    set WC3PocPirateRaidSpent[k] = true
    set WC3PocPirateInfamy[i] = IMinBJ(30, WC3PocPirateInfamy[i] + weight)
    set WC3PocPirateBanUntil[k] = WC3PocCouncilRounds + 8
    set WC3PocPiracyRiskUntil[port] = IMinBJ(WC3PocCouncilRounds + 10, IMaxBJ(WC3PocCouncilRounds + 4, WC3PocPiracyRiskUntil[port] + 3))
    set WC3PocPortRespect[k] = IMaxBJ(0, WC3PocPortRespect[k] - weight)
    call WC3Poc_Say(p, "Piracy recorded. Local trust fell and the victim harbor closes its services to you for 8 rounds.")
endfunction

function WC3Poc_PiracySuppress takes player p, integer port returns boolean
    if WC3PocPiracyRiskUntil[port] <= WC3PocCouncilRounds or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    set WC3PocPiracyRiskUntil[port] = IMaxBJ(WC3PocCouncilRounds, WC3PocPiracyRiskUntil[port] - 3)
    return true
endfunction

function WC3Poc_WorldAnnounce takes string msg returns nothing
    local integer i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call WC3Poc_Say(Player(i), msg)
        endif
        set i = i + 1
    endloop
endfunction

function WC3Poc_ChooseWarGoal takes integer f, integer rival returns integer
    local integer port = 1
    local integer goal = 0
    local integer score = 0
    local integer seat = WC3PocFactionSeat[f]
    local integer best = 0
    local boolean land = false
    local boolean bestLand = false
    if f <= 0 or rival <= 0 or f == rival or seat <= 0 or WC3PocPoliticalOwner[seat] != f then
        return 0
    endif
    loop
        exitwhen port > WC3PocPortCount
        // A cheap target without a verified inland post cannot become a front.
        if WC3PocPoliticalOwner[port] == rival and port != WC3PocFactionSeat[rival] and port != seat and (WC3PocFrontLandingX[port] != WC3PocFrontPostX[port] or WC3PocFrontLandingY[port] != WC3PocFrontPostY[port]) then
            set score = WC3PocFactionPower[f] - WC3PocPoliticalDefense[port] - WC3Poc_GarrisonStrength(port, rival)
            set land = WC3PocMarchCount[WC3Poc_MarchKey(f, port)] > 0
            if score > best or (score > 0 and score == best and land and not bestLand) then
                set goal = port
                set best = score
                set bestLand = land
            endif
        endif
        set port = port + 1
    endloop
    return goal
endfunction

function WC3Poc_FlotillaLive takes unit flotilla returns boolean
    return flotilla != null and GetUnitTypeId(flotilla) != 0 and GetWidgetLife(flotilla) > 0.405 and GetOwningPlayer(flotilla) == Player(PLAYER_NEUTRAL_PASSIVE) and not IsUnitHidden(flotilla) and not IsUnitLoaded(flotilla)
endfunction

function WC3Poc_FlotillaClear takes integer faction returns nothing
    local unit flotilla = WC3PocFactionFlotilla[faction]
    set WC3PocFactionFlotilla[faction] = null
    if flotilla != null and GetUnitTypeId(flotilla) != 0 and GetOwningPlayer(flotilla) == Player(PLAYER_NEUTRAL_PASSIVE) then
        call RemoveUnit(flotilla)
    endif
    set flotilla = null
endfunction

function WC3Poc_FlotillaDispatch takes integer faction, integer goal returns nothing
    local integer seat = WC3PocFactionSeat[faction]
    local unit flotilla = null
    if seat == 0 or goal == 0 or WC3PocFactionFlotilla[faction] != null then
        return
    endif
    if not IsTerrainPathable(WC3PocPortBerthX[seat], WC3PocPortBerthY[seat], PATHING_TYPE_FLOATABILITY) and not IsTerrainPathable(WC3PocPortRoadsteadX[goal], WC3PocPortRoadsteadY[goal], PATHING_TYPE_FLOATABILITY) then
        set flotilla = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'hbot', WC3PocPortBerthX[seat], WC3PocPortBerthY[seat], 270.0)
        if flotilla != null then
            call BlzSetUnitName(flotilla, WC3PocFactionName[faction] + " Supply Flotilla")
            call SetUnitInvulnerable(flotilla, true)
            call SetUnitMoveSpeed(flotilla, RMinBJ(522.0, GetUnitMoveSpeed(flotilla) + WC3Poc_EffectiveService(WC3PocFactionSeaService[faction]) * WC3PocFactionFlotillaSpeedPerService))
            if IssuePointOrder(flotilla, "move", WC3PocPortRoadsteadX[goal], WC3PocPortRoadsteadY[goal]) then
                set WC3PocFactionFlotilla[faction] = flotilla
            else
                call RemoveUnit(flotilla)
            endif
        endif
    endif
    set flotilla = null
endfunction

function WC3Poc_FlotillaBonus takes integer faction, integer port returns integer
    local unit flotilla = WC3PocFactionFlotilla[faction]
    local real dx = 0.0
    local real dy = 0.0
    local integer result = 0
    if WC3Poc_FlotillaLive(flotilla) then
        set dx = GetUnitX(flotilla) - WC3PocPortRoadsteadX[port]
        set dy = GetUnitY(flotilla) - WC3PocPortRoadsteadY[port]
        if dx * dx + dy * dy <= 16384.0 then
            set result = 1
        endif
    endif
    set flotilla = null
    return result
endfunction

function WC3Poc_FlotillaResume takes integer f returns nothing
    local integer rival = WC3PocCoastalWar[f]
    local integer port = WC3PocFactionCampaignGoal[f]
    local unit flotilla = WC3PocFactionFlotilla[f]
    if rival > 0 and port > 0 and WC3PocCoastalWar[rival] == f and WC3PocPoliticalOwner[port] == rival and WC3Poc_FlotillaLive(flotilla) and GetUnitCurrentOrder(flotilla) == 0 and WC3Poc_FlotillaBonus(f, port) == 0 then
        call IssuePointOrder(flotilla, "move", WC3PocPortRoadsteadX[port], WC3PocPortRoadsteadY[port])
    endif
    set flotilla = null
endfunction

function WC3Poc_FlotillaTick takes nothing returns nothing
    local integer f = 1
    loop
        exitwhen f > WC3PocFactionCount
        call WC3Poc_FlotillaResume(f)
        set f = f + 1
    endloop
endfunction

function WC3Poc_FactionWar takes integer f, integer rival returns nothing
    local integer goal = 0
    if f == 0 or rival == 0 or WC3PocCoastalWar[f] != 0 or WC3PocCoastalWar[rival] != 0 then
        return
    endif
    if WC3PocFactionWarChest[f] < 12 or WC3Poc_AccordLeft(f, rival, 2) > 0 then
        return
    endif
    set goal = WC3Poc_ChooseWarGoal(f, rival)
    if goal == 0 then
        return
    endif
    call WC3Poc_AccordTradeEnd(f, rival)
    set WC3PocFactionCampaignGoal[f] = goal
    set WC3PocFactionCampaignGoal[rival] = 0
    set WC3PocFactionExhaustion[f] = 0
    set WC3PocFactionSeaWinRecorded[f] = false
    set WC3PocFactionExhaustion[rival] = 0
    set WC3PocWarSequence = WC3PocWarSequence + 1
    set WC3PocWarEpisode[f] = WC3PocWarSequence
    set WC3PocWarEpisode[rival] = WC3PocWarSequence
    set WC3PocCoastalWar[f] = rival
    set WC3PocCoastalWar[rival] = f
    set WC3PocCoastalBulletin[f] = "War aim: take the trade administration of " + WC3PocPortName[goal] + "."
    set WC3PocCoastalBulletin[rival] = "War with " + WC3PocFactionName[f] + ". Rival markets bar commissioned members."
    if WC3PocMarchCount[WC3Poc_MarchKey(f, goal)] == 0 then
        call WC3Poc_FlotillaDispatch(f, goal)
    endif
    call WC3Poc_WorldAnnounce(WC3PocFactionName[f] + " and " + WC3PocFactionName[rival] + " are in a coastal war. Neutral captains may still trade.")
endfunction

function WC3Poc_PetitionWar takes player p, integer i, integer port returns boolean
    local integer f = WC3PocAllegiance[i]
    local integer rival = WC3PocFactionRival[f]
    if f == 0 or port == 0 or port != WC3PocFactionSeat[f] or WC3PocPoliticalOwner[port] != f or WC3PocPortRespect[i * 32 + port] < 12 or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "An envoy petitions only at their own open faction seat with 12 local trust.")
        return false
    endif
    if rival == 0 or WC3PocCouncilRounds < 4 or WC3PocCoastalWar[f] != 0 or WC3PocCoastalWar[rival] != 0 or WC3PocCouncilRounds <= WC3PocCoastalTruce[f] or WC3PocCouncilRounds <= WC3PocCoastalTruce[rival] or WC3Poc_AccordLeft(f, rival, 2) > 0 then
        call WC3Poc_Say(p, "The council cannot open a war during a truce or pact, while either side is at war, or without a designated rival.")
        return false
    endif
    if WC3PocFactionWarChest[f] < 12 or WC3Poc_ChooseWarGoal(f, rival) == 0 then
        call WC3Poc_Say(p, "The council needs 12 treasury credits and a vulnerable rival port before opening a front.")
        return false
    endif
    if not WC3Poc_StoryCost(p, 55, 10) then
        call WC3Poc_Say(p, "A war petition costs 55 gold and 10 lumber.")
        return false
    endif
    call WC3Poc_FactionWar(f, rival)
    return true
endfunction

// Donated rice has already left the carrier. Demobilization brings unused
// supplies back to the faction's lawfully held seat, never to a new owner.
function WC3Poc_DemobilizeRice takes integer f returns nothing
    local integer seat = WC3PocFactionSeat[f]
    local integer stock = seat * 16 + 1
    local integer reserve = WC3PocFactionSupplyReserve[f]
    local integer released = 0
    set WC3PocFactionSupplyReserve[f] = 0
    if reserve > 0 and seat > 0 and WC3PocPoliticalOwner[seat] == f then
        set released = IMaxBJ(0, IMinBJ(reserve, WC3PocOfferCap[stock] - WC3PocMarketOffer[stock]))
        if released > 0 then
            set WC3PocMarketOffer[stock] = WC3PocMarketOffer[stock] + released
            call WC3Poc_WorldAnnounce(WC3PocPortName[seat] + ": unused campaign rice returned to market, lots: " + I2S(released) + ".")
        endif
    endif
endfunction

function WC3Poc_FactionPeace takes integer f, integer rival returns nothing
    local integer port = 1
    local integer i = 0
    if f == 0 or rival == 0 or WC3PocCoastalWar[f] != rival then
        return
    endif
    call WC3Poc_FlotillaClear(f)
    call WC3Poc_FlotillaClear(rival)
    call WC3Poc_FrontClear(f)
    call WC3Poc_FrontClear(rival)
    set WC3PocCoastalWar[f] = 0
    set WC3PocCoastalWar[rival] = 0
    set WC3PocFactionCampaignGoal[f] = 0
    set WC3PocFactionCampaignGoal[rival] = 0
    call WC3Poc_DemobilizeRice(f)
    call WC3Poc_DemobilizeRice(rival)
    set WC3PocCoastalTruce[f] = WC3PocCouncilRounds + 8
    set WC3PocCoastalTruce[rival] = WC3PocCouncilRounds + 8
    set WC3PocCoastalBulletin[f] = "Truce with " + WC3PocFactionName[rival] + "."
    set WC3PocCoastalBulletin[rival] = "Truce with " + WC3PocFactionName[f] + "."
    loop
        exitwhen port > WC3PocPortCount
        if WC3PocPoliticalOwner[port] == f or WC3PocPoliticalOwner[port] == rival then
            set WC3PocPoliticalPressure[port] = 0
        endif
        set port = port + 1
    endloop
    loop
        exitwhen i >= 12
        if WC3PocAllegiance[i] == f or WC3PocAllegiance[i] == rival then
            set WC3PocPrivateer[i] = 0
        endif
        set i = i + 1
    endloop
    call WC3Poc_WorldAnnounce("A truce ends this conflict between " + WC3PocFactionName[f] + " and " + WC3PocFactionName[rival] + ". Other restrictions still apply.")
endfunction

function WC3Poc_CampaignSupply takes integer faction returns boolean
    local integer seat = WC3PocFactionSeat[faction]
    local integer stock = seat * 16 + 1
    if seat == 0 or WC3PocPoliticalOwner[seat] != faction then
        return false
    endif
    if WC3PocFactionSupplyReserve[faction] > 0 then
        set WC3PocFactionSupplyReserve[faction] = WC3PocFactionSupplyReserve[faction] - 1
        return true
    endif
    if WC3PocMarketOffer[stock] <= 0 then
        return false
    endif
    set WC3PocMarketOffer[stock] = WC3PocMarketOffer[stock] - 1
    return true
endfunction

function WC3Poc_TreatyPaymentRound takes nothing returns nothing
    local integer f = 1
    local integer receiver = 0
    loop
        exitwhen f > WC3PocFactionCount
        set receiver = WC3PocFactionTributeTo[f]
        if receiver != 0 then
            if WC3PocCouncilRounds > WC3PocFactionTributeUntil[f] then
                set WC3PocFactionTributeTo[f] = 0
                set WC3PocFactionTributeUntil[f] = 0
            elseif WC3PocFactionWarChest[f] > 0 and WC3PocFactionWarChest[receiver] < 20 then
                set WC3PocFactionWarChest[f] = WC3PocFactionWarChest[f] - 1
                set WC3PocFactionWarChest[receiver] = WC3PocFactionWarChest[receiver] + 1
            endif
        endif
        set f = f + 1
    endloop
endfunction

function WC3Poc_PeaceTerms takes player p, integer i, integer port, integer term returns nothing
    local integer f = WC3PocAllegiance[i]
    local integer rival = WC3PocCoastalWar[f]
    local integer g = 95
    local integer l = 10
    if f == 0 or rival == 0 or WC3PocCoastalWar[rival] != f or port == 0 or port != WC3PocFactionSeat[f] or WC3PocPoliticalOwner[port] != f or WC3PocPortRespect[i * 32 + port] < 8 then
        call WC3Poc_Say(p, "Negotiate from your own faction seat during war with 8 local trust.")
        return
    endif
    if not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, port))
        return
    endif
    if term == 2 then
        set g = 145
        set l = 18
    elseif term == 3 then
        if WC3PocFactionCampaignGoal[rival] == 0 or WC3PocFactionExhaustion[rival] < 2 or WC3PocFactionTributeTo[f] != 0 then
            call WC3Poc_Say(p, "Tribute is offered only by the defending faction after 2 attack rounds and cannot overlap an existing tribute.")
            return
        endif
        set g = 55
        set l = 6
    elseif term != 1 then
        return
    endif
    if not WC3Poc_StoryCost(p, g, l) then
        call WC3Poc_Say(p, "That peace bond costs " + I2S(g) + " gold and " + I2S(l) + " lumber.")
        return
    endif
    call WC3Poc_FactionPeace(f, rival)
    if term == 2 then
        set WC3PocCoastalTruce[f] = WC3PocCouncilRounds + 16
        set WC3PocCoastalTruce[rival] = WC3PocCouncilRounds + 16
        call WC3Poc_Say(p, "Extended armistice signed for 16 council rounds.")
    elseif term == 3 then
        set WC3PocFactionTributeTo[f] = rival
        set WC3PocFactionTributeUntil[f] = WC3PocCouncilRounds + 6
        call WC3Poc_Say(p, "Tribute peace signed: 1 treasury credit per round for 6 rounds, if available.")
    endif
endfunction

function WC3Poc_PoliticalMinute takes nothing returns nothing
    local integer f = 1
    local integer rival = 0
    local integer port = 0
    local integer pressure = 0
    local integer landed = 0
    local boolean supplied = false
    local boolean occupies = false
    set WC3PocCouncilRounds = WC3PocCouncilRounds + 1
    loop
        exitwhen f > WC3PocFactionCount
        if WC3PocCoastalWar[f] == 0 then
            set WC3PocFactionWarChest[f] = IMinBJ(20, WC3PocFactionWarChest[f] + 1)
        endif
        set f = f + 1
    endloop
    call WC3Poc_TreatyPaymentRound()
    call WC3Poc_ReserveMinute()
    set f = 1
    loop
        exitwhen f > WC3PocFactionCount
        set rival = WC3PocCoastalWar[f]
        set port = WC3PocFactionCampaignGoal[f]
        if rival != 0 and port != 0 then
            if WC3PocFrontStage[f] == 4 then
                call WC3Poc_FactionPeace(f, rival)
                set WC3PocCoastalBulletin[f] = "The field column withdrew. The campaign closed without a capture."
            elseif WC3PocPoliticalOwner[port] != rival or WC3PocFactionWarChest[f] < 2 or WC3PocFactionExhaustion[f] >= 6 then
                call WC3Poc_FactionPeace(f, rival)
            else
                set WC3PocFactionWarChest[f] = WC3PocFactionWarChest[f] - 2
                set WC3PocFactionExhaustion[f] = WC3PocFactionExhaustion[f] + 1
                set supplied = WC3Poc_CampaignSupply(f)
                set landed = 0
                if WC3PocMarchCount[WC3Poc_MarchKey(f, port)] == 0 then
                    set landed = WC3Poc_FlotillaBonus(f, port)
                endif
                set occupies = WC3Poc_FrontRound(f, rival, port, supplied, landed)
                if WC3PocFrontStage[f] == 4 then
                    set pressure = -1
                elseif supplied then
                    set pressure = WC3PocFactionPower[f] - WC3PocPoliticalDefense[port] - WC3Poc_GarrisonStrength(port, rival) + landed
                    set pressure = pressure - WC3Poc_AlliedRelief(rival, f, port, pressure)
                else
                    set pressure = -1
                endif
                set WC3PocPoliticalPressure[port] = IMinBJ(9, IMaxBJ(0, WC3PocPoliticalPressure[port] + pressure))
                if WC3PocPoliticalPressure[port] >= 9 and occupies then
                    call WC3Poc_OfficeVacate(port)
                    set WC3PocPoliticalOwner[port] = f
                    set WC3PocOccupationOwner[port] = f
                    set WC3PocOccupationChoice[port] = 0
                    set WC3PocPoliticalDefense[port] = 3
                    set WC3PocPortRepairEpisode[port] = WC3PocPortRepairEpisode[port] + 1
                    set WC3PocPortRepairUntil[port] = IMaxBJ(WC3PocPortRepairUntil[port], WC3PocCouncilRounds + 4)
                    // A real change of control delays merchant departures
                    // independently of the old faction's direct embargo.
                    set WC3PocPiracyRiskUntil[port] = IMaxBJ(WC3PocPiracyRiskUntil[port], WC3PocCouncilRounds + 7)
                    set WC3PocLocalReserve[port] = 0
                    set WC3PocReserveLastWave[port] = WC3PocCouncilRounds
                    set WC3PocFactionLandService[f] = WC3PocFactionLandService[f] + 1
                    call WC3Poc_WorldAnnounce(WC3PocFactionName[f] + " captured the inland post and took over trade administration in " + WC3PocPortName[port] + ".")
                    call WC3Poc_FactionPeace(f, rival)
                endif
            endif
        elseif rival == 0 and WC3PocCouncilRounds >= 4 then
            set rival = WC3PocFactionRival[f]
            if rival != 0 and WC3PocCouncilRounds > WC3PocCoastalTruce[f] and WC3PocCouncilRounds > WC3PocCoastalTruce[rival] and ModuloInteger(WC3PocCouncilRounds + f, 5) == 0 then
                call WC3Poc_FactionWar(f, rival)
            endif
        endif
        set f = f + 1
    endloop
    call WC3Poc_CommonwealthRiceRound()
endfunction

function WC3Poc_ChooseOrigin takes player p, integer kind returns nothing
    local integer i = GetPlayerId(p)
    if WC3PocBackground[i] != 0 then
        call WC3Poc_Say(p, "Your starting background is already recorded.")
    elseif WC3PocCouncilRounds >= 3 then
        call WC3Poc_Say(p, "Backgrounds must be selected in the first 3 minutes.")
    else
        set WC3PocBackground[i] = kind
        if kind == 1 then
            call WC3Poc_StoryCost(p, -50, -5)
            call WC3Poc_Say(p, "Merchant background: 50 gold and 5 lumber as startup capital.")
        elseif kind == 2 then
            call WC3Poc_StoryCost(p, -18, -15)
            set WC3PocPortRespect[i * 32 + 6] = WC3PocPortRespect[i * 32 + 6] + 2
            call WC3Poc_Say(p, "Pilot background: 18 gold, 15 lumber and 2 trust in Ryukyu.")
        else
            call WC3Poc_StoryCost(p, -25, -10)
            set WC3PocPortRespect[i * 32 + 1] = WC3PocPortRespect[i * 32 + 1] + 3
            call WC3Poc_Say(p, "Factor background: 25 gold, 10 lumber and 3 trust in Guangzhou.")
        endif
    endif
endfunction

function WC3Poc_WarObjective takes integer faction returns integer
    local integer rival = WC3PocCoastalWar[faction]
    local integer port = WC3PocFactionCampaignGoal[faction]
    if faction <= 0 or rival <= 0 or faction == rival or WC3PocCoastalWar[rival] != faction then
        return 0
    endif
    if port != 0 and WC3PocPoliticalOwner[port] == rival then
        return port
    endif
    set port = WC3PocFactionCampaignGoal[rival]
    if port != 0 and WC3PocPoliticalOwner[port] == faction then
        return port
    endif
    return 0
endfunction

// The general objective favors our offensive front if there are two.
function WC3Poc_DefensiveObjective takes integer faction returns integer
    local integer rival = WC3PocCoastalWar[faction]
    local integer port = WC3PocFactionCampaignGoal[rival]
    if faction <= 0 or rival <= 0 or rival == faction or WC3PocCoastalWar[rival] != faction or port <= 0 or port > WC3PocPortCount or WC3PocPoliticalOwner[port] != faction or WC3PocFrontStage[rival] == 4 then
        return 0
    endif
    return port
endfunction

function WC3Poc_WarBrief takes player p, integer faction returns nothing
    local integer rival = WC3PocCoastalWar[faction]
    local integer port = WC3Poc_WarObjective(faction)
    local integer attacker = faction
    local string role = "Assign an assault"
    local integer defenders = 0
    local integer stage = 0
    local integer left = 0
    local integer defense = WC3Poc_DefensiveObjective(faction)
    if port == 0 then
        return
    endif
    if WC3PocPoliticalOwner[port] == faction then
        set attacker = rival
        set role = "Assign relief"
    endif
    call WC3Poc_Say(p, "War objective: " + WC3PocPortName[port] + " | pressure " + I2S(WC3PocPoliticalPressure[port]) + "/9 | attacker treasury " + I2S(WC3PocFactionWarChest[attacker]) + " | campaign rounds left " + I2S(IMaxBJ(0, 6 - WC3PocFactionExhaustion[attacker])) + ".")
    set stage = WC3PocFrontStage[attacker]
    set left = IMaxBJ(0, 6 - WC3PocFactionExhaustion[attacker])
    if WC3PocFactionWarChest[attacker] / 2 < left then
        call WC3Poc_Say(p, "At 2 treasury per round, the current treasury funds only " + I2S(WC3PocFactionWarChest[attacker] / 2) + " more rounds.")
    endif
    call WC3Poc_Say(p, "Use the route records to mark the harbor or inland post. " + role + " with a supplied local company.")
    if WC3Poc_FlotillaBonus(attacker, port) == 1 then
        call WC3Poc_Say(p, "The supply flotilla reached the roadstead: +1 pressure on supplied council rounds.")
    elseif WC3PocFactionFlotilla[attacker] != null then
        call WC3Poc_Say(p, "The supply flotilla is underway. It adds no pressure until it reaches the roadstead.")
    endif
    call WC3Poc_Say(p, WC3Poc_FrontStatus(stage, WC3PocMarchCount[WC3Poc_MarchKey(attacker, port)] > 0))
    set defenders = WC3Poc_FrontGarrison(port, WC3PocPoliticalOwner[port])
    if defenders > 0 and stage > 0 and stage < 4 then
        call WC3Poc_Say(p, "Supplied companies at the inland post: " + I2S(defenders) + ". They block the occupation count while they hold it.")
    elseif stage == 3 then
        call WC3Poc_Say(p, "The column holds the post. Capture still needs pressure 9 and another supplied, unopposed council round.")
    endif
    if defense > 0 and defense != port then
        call WC3Poc_Say(p, "Separate defensive front at " + WC3PocPortName[defense] + ": use -route defense for its inland post.")
    endif
    if attacker == faction then
        call WC3Poc_Say(p, "Rice reserve: " + I2S(WC3PocFactionSupplyReserve[faction]) + "/3. If empty, each round draws 1 rice lot from the faction seat. Deliver unreserved rice there with -company convoy.")
        call WC3Poc_Say(p, "Two original infantry at the inland post can use 1 extra reserve rice lot to aid an assault, only if the supplied column still faces resistance and has no company support.")
    endif
endfunction

function WC3Poc_PoliticsBoard takes player p, integer port returns nothing
    local integer i = GetPlayerId(p)
    local integer f = WC3PocAllegiance[i]
    local integer office = WC3PocPoliticalOwner[port]
    if WC3PocBackground[i] == 0 and WC3PocCouncilRounds < 3 then
        call WC3Poc_Say(p, "Pick 1 background during the first 3 minutes: -pact merchant (capital), pilot (Ryukyu standing), or factor (Guangzhou standing).")
    endif
    if f == 0 then
        call WC3Poc_Say(p, "No political commission. Remain neutral, or use -pact join at a faction seat with 5 local trust.")
    else
        call WC3Poc_Say(p, "Commission: " + WC3PocFactionTitle[f] + " | Service of " + WC3PocFactionName[f] + ". " + WC3PocCoastalBulletin[f])
        call WC3Poc_WarBrief(p, f)
        call WC3Poc_AllianceStatus(p, f)
        call WC3Poc_AccordStatus(p, f)
        if WC3PocCoastalWar[f] != 0 and port == WC3PocFactionSeat[f] then
            call WC3Poc_Say(p, "Peace terms: -pact truce (95 gold/10 lumber, 8 rounds) or -pact armistice (145/18, 16 rounds). A pressured defender can use -pact tribute (55/6 plus faction payments).")
        endif
        if WC3PocFactionTributeTo[f] != 0 then
            call WC3Poc_Say(p, "Your faction owes temporary tribute to " + WC3PocFactionName[WC3PocFactionTributeTo[f]] + ".")
        endif
    endif
    if port != 0 then
        call WC3Poc_Say(p, WC3PocPortName[port] + ": " + WC3PocFactionName[office] + ", defense " + I2S(WC3PocPoliticalDefense[port]) + ", company defense +" + I2S(WC3Poc_GarrisonStrength(port, office)) + ", pressure " + I2S(WC3PocPoliticalPressure[port]) + "/9.")
        call WC3Poc_Say(p, "Local reserve: " + I2S(WC3PocLocalReserve[port]) + "/" + I2S(WC3Poc_ReserveCap(port)) + " | campaign losses: " + I2S(WC3PocReserveLosses[port]))
        if WC3PocGranaryReady[port] > 0 and WC3PocGranaryReady[port] <= WC3PocCouncilRounds then
            call WC3Poc_Say(p, "The granary adds 1 slot, not a free reserve. In peace, each replacement uses 2 local rice lots and 1 point from the current controller's war chest.")
        endif
        if WC3PocPiracyRiskUntil[port] > WC3PocCouncilRounds then
            call WC3Poc_Say(p, "Shipping risk at this harbor: " + I2S(WC3PocPiracyRiskUntil[port] - WC3PocCouncilRounds) + " rounds left. New departures wait at or above this threshold: " + I2S(WC3Poc_ConvoyRiskCutoff(port)) + ".")
        endif
        call WC3Poc_Say(p, "-pact fortify (stewards), -pact truce (commission at seat), -pact letter (issue), -pact letters (status).")
        if WC3PocFreeFormerFaction[port] != 0 then
            call WC3Poc_CommonwealthStatus(p, i, port)
            call WC3Poc_Say(p, "Independent trade administration. Steward options: -pact reserve / open / return.")
        else
            call WC3Poc_Say(p, "-pact free negotiates a compact (160 gold, 30 lumber; tier 2 works, 12 trust, neutral steward).")
        endif
    endif
endfunction

function WC3Poc_FreePortAction takes player p, integer i, integer port, integer action returns nothing
    local integer owner = WC3PocPoliticalOwner[port]
    if port == 0 or WC3PocSteward[port] != i + 1 then
        call WC3Poc_Say(p, "Only the steward present at the harbor may act.")
    elseif action != 2 and not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "This port must be open to you to sign a compact or change its market reserve.")
    elseif action == 1 then
        if WC3PocFreePort[i] != 0 or WC3PocAllegiance[i] != 0 or owner == 0 or port == WC3PocFactionSeat[owner] or WC3PocCoastalWar[owner] != 0 then
            call WC3Poc_Say(p, "An unaffiliated steward can negotiate 1 free port, only at a non-seat of a faction at peace.")
        elseif WC3PocCivicLevel[port] < 2 or WC3PocPortRespect[i * 32 + port] < 12 then
            call WC3Poc_Say(p, "Independence requires tier 2 works and 12 local trust.")
        elseif WC3Poc_StoryCost(p, 160, 30) then
            set WC3PocFreePort[i] = port
            set WC3PocFreeFormerFaction[port] = owner
            set WC3PocFreeReserve[port] = false
            call WC3Poc_OfficeVacate(port)
            set WC3PocPoliticalOwner[port] = 0
            set WC3PocPoliticalPressure[port] = 0
            call WC3Poc_WorldAnnounce(WC3PocPortName[port] + " signed a free-port compact and now trades independently of coastal factions.")
        else
            call WC3Poc_Say(p, "The compact requires 160 gold and 30 lumber.")
        endif
    elseif action >= 3 and WC3Poc_CommonwealthGoverns(i, port) then
        set WC3PocFreeReserve[port] = action == 3
        call WC3Poc_Say(p, "Commonwealth reserve policy changed at this port.")
    elseif WC3PocFreePort[i] != port or WC3PocFreeFormerFaction[port] == 0 then
        call WC3Poc_Say(p, "You don't govern a free port here.")
    elseif action == 2 then
        set owner = WC3PocFreeFormerFaction[port]
        if WC3PocCommonwealthMember[i] != 0 then
            call WC3Poc_Say(p, "Release the federation member before returning the capital.")
        elseif WC3PocCoastalWar[owner] != 0 then
            call WC3Poc_Say(p, "The former controller will not accept a return during a war.")
        else
            call WC3Poc_OfficeVacate(port)
            set WC3PocPoliticalOwner[port] = owner
            call WC3Poc_CommonwealthClose(i)
            set WC3PocFreePort[i] = 0
            set WC3PocFreeFormerFaction[port] = 0
            set WC3PocFreeReserve[port] = false
            call WC3Poc_WorldAnnounce(WC3PocPortName[port] + " returned to " + WC3PocFactionName[owner] + ". The compact fee is not refunded.")
        endif
    else
        set WC3PocFreeReserve[port] = action == 3
        if action == 3 then
            call WC3Poc_Say(p, "Market reserve enabled: 1 extra lot of the local specialty per production tick for 2 gold less steward revenue.")
        else
            call WC3Poc_Say(p, "Market reserve ended: restore ordinary supplies and steward revenue.")
        endif
    endif
endfunction

function WC3Poc_LetterValid takes integer i, integer owner returns boolean
    local integer f = WC3PocAllegiance[i]
    return f > 0 and owner > 0 and WC3PocPrivateer[i] == 1 and WC3PocLetterIssuer[i] == f and WC3PocLetterTarget[i] == owner and WC3PocCoastalWar[f] == owner and WC3PocCoastalWar[owner] == f and WC3PocCouncilRounds < WC3PocLetterExpires[i]
endfunction

function WC3Poc_LetterIssue takes player p, integer i, integer port returns nothing
    local integer f = WC3PocAllegiance[i]
    local integer rival = WC3PocCoastalWar[f]
    if f == 0 or rival == 0 or WC3PocCoastalWar[rival] != f or port == 0 or port != WC3PocFactionSeat[f] or WC3PocPoliticalOwner[port] != f or WC3PocPrivateer[i] != 0 or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "A letter is available only once per war at your own open faction seat.")
    elseif WC3Poc_StoryCost(p, 35, 0) then
        set WC3PocPrivateer[i] = 1
        set WC3PocLetterIssuer[i] = f
        set WC3PocLetterTarget[i] = rival
        set WC3PocLetterExpires[i] = WC3PocCouncilRounds + 8
        set WC3PocLetterSerial[i] = WC3PocLetterSerial[i] + 1
        call WC3Poc_Say(p, "Letter acquired. Target faction: " + WC3PocFactionName[rival] + ". Expires at council round " + I2S(WC3PocLetterExpires[i]) + ". Win a qualifying patrol for one 60 gold bounty, or spend the letter on boarding.")
    else
        call WC3Poc_Say(p, "A letter costs 35 gold.")
    endif
endfunction

function WC3Poc_LetterStatus takes player p, integer i returns nothing
    local integer rival = WC3PocLetterTarget[i]
    if WC3Poc_LetterValid(i, rival) then
        call WC3Poc_Say(p, "Active letter against " + WC3PocFactionName[rival] + " until council round " + I2S(WC3PocLetterExpires[i]) + " (exclusive).")
    elseif WC3PocPrivateer[i] == 2 then
        call WC3Poc_Say(p, "Your letter of marque has been spent.")
    elseif WC3PocPrivateer[i] == 1 and WC3PocCouncilRounds >= WC3PocLetterExpires[i] then
        call WC3Poc_Say(p, "Your letter of marque expired. No replacement during this war.")
    elseif WC3PocLetterSerial[i] > 0 then
        call WC3Poc_Say(p, "Your previous letter is no longer valid.")
    else
        call WC3Poc_Say(p, "No letter of marque.")
    endif
endfunction

function WC3Poc_JoinCommission takes player p, integer i, integer port returns nothing
    local integer office = WC3PocPoliticalOwner[port]
    if WC3PocFreePort[i] != 0 then
        call WC3Poc_Say(p, "Return your free port before accepting a faction commission.")
    elseif WC3PocAllegiance[i] != 0 or port == 0 or office == 0 or port != WC3PocFactionSeat[office] or WC3PocPortRespect[i * 32 + port] < 5 then
        call WC3Poc_Say(p, "Join only at a faction seat, with 5 local trust and no current commission.")
    elseif not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, port))
    elseif WC3Poc_StoryCost(p, 35, 0) then
        set WC3PocAllegiance[i] = office
        call WC3Poc_Say(p, "Appointed " + WC3PocFactionTitle[office] + ". Enemy ports may now deny trade.")
    else
        call WC3Poc_Say(p, "A commission costs 35 gold.")
    endif
endfunction

function WC3Poc_ResignCommission takes player p, integer i, integer port returns nothing
    local integer f = WC3PocAllegiance[i]
    if f == 0 or port != WC3PocFactionSeat[f] or WC3PocCoastalWar[f] != 0 then
        call WC3Poc_Say(p, "Resign at your faction seat when it is at peace.")
    else
        set WC3PocAllegiance[i] = 0
        if WC3PocCoastEnvoy == i + 1 and WC3PocCoastActive == 0 then
            set WC3PocCoastUntil = 0
            set WC3PocCoastSerial = WC3PocCoastSerial + 1
        endif
        set WC3PocPrivateer[i] = 0
        call WC3Poc_Say(p, "Returned to neutral status.")
    endif
endfunction

function WC3Poc_FortifyPort takes player p, integer i, integer port returns nothing
    if port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocSteward[port] != i + 1 or WC3PocPoliticalDefense[port] >= 6 then
        call WC3Poc_Say(p, "A local steward can raise existing defenses up to 6.")
    elseif WC3Poc_StoryCost(p, 40, 16) then
        set WC3PocPoliticalDefense[port] = WC3PocPoliticalDefense[port] + 1
        call WC3Poc_Say(p, "Port defenses raised to " + I2S(WC3PocPoliticalDefense[port]) + ".")
    else
        call WC3Poc_Say(p, "Fortification costs 40 gold and 16 lumber.")
    endif
endfunction

function WC3Poc_PoliticsChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string cmd = GetEventPlayerChatString()
    local integer port = WC3Poc_LocalPort(p)
    local integer f = WC3PocAllegiance[i]
    local integer form = 0
    if cmd == "-pact" then
        call WC3Poc_PoliticsBoard(p, port)
        if f > 0 and port > 0 and port == WC3PocFactionSeat[f] then
            call WC3Poc_Say(p, "-pact petition asks your council to open a lawful front against its rival (55 gold, 10 lumber, 12 local trust).")
        endif
    elseif cmd == "-pact found" then
        call WC3Poc_CommonwealthFound(p, i, port, 1, false)
    elseif SubString(cmd, 0, 12) == "-pact found " then
        set form = S2I(SubString(cmd, 12, StringLength(cmd)))
        if cmd == "-pact found " + I2S(form) then
            call WC3Poc_CommonwealthFound(p, i, port, form, false)
        endif
    elseif SubString(cmd, 0, 12) == "-pact amend " then
        set form = S2I(SubString(cmd, 12, StringLength(cmd)))
        if cmd == "-pact amend " + I2S(form) then
            call WC3Poc_CommonwealthAmend(p, i, port, form)
        endif
    elseif SubString(cmd, 0, 18) == "-pact piratefound " then
        set form = S2I(SubString(cmd, 18, StringLength(cmd)))
        if cmd == "-pact piratefound " + I2S(form) then
            call WC3Poc_CommonwealthFound(p, i, port, form, true)
        endif
    elseif cmd == "-pact recognize" then
        call WC3Poc_RecognitionSign(p, i, port)
    elseif cmd == "-pact federate" then
        call WC3Poc_CommonwealthFederate(p, i, port)
    elseif cmd == "-pact secede" then
        call WC3Poc_CommonwealthSecede(p, i, port)
    elseif cmd == "-pact granary auto on" then
        call WC3Poc_CommonwealthRiceOrders(p, i, port, true)
    elseif cmd == "-pact granary auto off" then
        call WC3Poc_CommonwealthRiceOrders(p, i, port, false)
    elseif cmd == "-pact granary transfer" then
        call WC3Poc_CommonwealthRiceTransfer(p, i, port)
    elseif cmd == "-pact granary" then
        call WC3Poc_CommonwealthRelief(p, i, port)
    elseif cmd == "-pact trade" then
        if WC3Poc_AccordSign(p, i, port, 1) then
            call WC3Poc_Say(p, "Trade accord signed: members save 1 gold per purchased lot at each other's open markets for 12 rounds.")
        else
            call WC3Poc_Say(p, "New accords require a commission, an open foreign seat, peace, 8 home trust, 6 trust here and the posted fee.")
        endif
    elseif cmd == "-pact nonaggression" then
        if WC3Poc_AccordSign(p, i, port, 2) then
            call WC3Poc_Say(p, "Non-aggression signed for 14 rounds. Neither faction can start a war against the other while it holds.")
        else
            call WC3Poc_Say(p, "New accords require a commission, an open foreign seat, peace, 8 home trust, 6 trust here and the posted fee.")
        endif
    elseif cmd == "-pact renewtrade" or cmd == "-pact renewnonaggression" then
        set form = 1
        if cmd == "-pact renewnonaggression" then
            set form = 2
        endif
        if WC3Poc_AccordTerm(p, i, port, form, true) then
            call WC3Poc_Say(p, "Accord renewed. Its existing rounds and the full new term both count.")
        else
            call WC3Poc_Say(p, "Renew in the final 3 rounds at the same foreign seat. Both seats must be open, both factions at peace, and the usual fee and trust still apply.")
        endif
    elseif cmd == "-pact petition" then
        call WC3Poc_PetitionWar(p, i, port)
    elseif cmd == "-pact ally" then
        call WC3Poc_AllianceSign(p, i, port)
    elseif cmd == "-pact renewalliance" then
        call WC3Poc_AllianceRenew(p, i, port)
    elseif cmd == "-pact endalliance" then
        call WC3Poc_AllianceWithdraw(p, i, port)
    elseif cmd == "-pact merchant" then
        call WC3Poc_ChooseOrigin(p, 1)
    elseif cmd == "-pact pilot" then
        call WC3Poc_ChooseOrigin(p, 2)
    elseif cmd == "-pact factor" then
        call WC3Poc_ChooseOrigin(p, 3)
    elseif cmd == "-pact free" then
        call WC3Poc_FreePortAction(p, i, port, 1)
    elseif cmd == "-pact return" then
        call WC3Poc_FreePortAction(p, i, port, 2)
    elseif cmd == "-pact reserve" then
        call WC3Poc_FreePortAction(p, i, port, 3)
    elseif cmd == "-pact open" then
        call WC3Poc_FreePortAction(p, i, port, 4)
    elseif cmd == "-pact join" then
        call WC3Poc_JoinCommission(p, i, port)
    elseif cmd == "-pact resign" then
        call WC3Poc_ResignCommission(p, i, port)
    elseif cmd == "-pact truce" then
        call WC3Poc_PeaceTerms(p, i, port, 1)
    elseif cmd == "-pact armistice" then
        call WC3Poc_PeaceTerms(p, i, port, 2)
    elseif cmd == "-pact tribute" then
        call WC3Poc_PeaceTerms(p, i, port, 3)
    elseif cmd == "-pact letter" then
        call WC3Poc_LetterIssue(p, i, port)
    elseif cmd == "-pact letters" then
        call WC3Poc_LetterStatus(p, i)
    elseif cmd == "-pact fortify" then
        call WC3Poc_FortifyPort(p, i, port)
    endif
    set p = null
endfunction

function WC3Poc_PoliticsIntro takes nothing returns nothing
    call WC3Poc_WorldAnnounce("Choose your starting background in the first 3 minutes. Visit a wharf and choose Choose a starting background.")
    call DestroyTimer(GetExpiredTimer())
endfunction

function WC3Poc_PoliticsInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    call WC3Poc_PolityFormsInit()
    // @POLITIC_CATALOG@
    loop
        exitwhen i > WC3PocPortCount
        if i > 0 then
            set WC3PocLocalReserve[i] = WC3Poc_ReserveCap(i)
        endif
        set i = i + 1
    endloop
    set i = 0
    call WC3Poc_MarchesInit()
    set WC3PocFactionName[0] = "Independent"
    loop
        exitwhen i > WC3PocFactionCount
        set WC3PocFactionWarChest[i] = 8 + WC3PocFactionPower[i]
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-pact", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_PoliticsChat)
    call TimerStart(CreateTimer(), 12.0, false, function WC3Poc_PoliticsIntro)
    call TimerStart(CreateTimer(), 60.0, true, function WC3Poc_PoliticalMinute)
    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_MarchTick)
    call TimerStart(CreateTimer(), 5.0, true, function WC3Poc_FlotillaTick)
    set chat = null
endfunction
