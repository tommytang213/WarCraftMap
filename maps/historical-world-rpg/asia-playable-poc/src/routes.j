function WC3Poc_RoutePing takes player p, integer port, string label, unit traveler returns nothing
    if port <= 0 or port > WC3PocPortCount then
        call WC3Poc_Say(p, "No destination for that objective.")
    else
        if traveler == null then
            call WC3Poc_Say(p, label + ": " + WC3PocPortName[port] + " marked on your minimap.")
        else
            call WC3Poc_Say(p, label + ": take " + GetUnitName(traveler) + " to " + WC3PocPortName[port] + ". Approach marked on your minimap.")
        endif
        if traveler != null and WC3Poc_UsesBerth(traveler) then
            call PingMinimapForPlayer(p, WC3PocPortBerthX[port], WC3PocPortBerthY[port], 5.0)
        else
            call PingMinimapForPlayer(p, WC3PocPortX[port], WC3PocPortY[port], 5.0)
        endif
    endif
endfunction

function WC3Poc_RouteFreightReturn takes player p, integer i returns nothing
    local integer n = WC3PocDispatchActive[i]
    local integer origin = WC3PocDispatchFrom[n]
    local integer destination = WC3PocDispatchTo[n]
    local integer good = WC3PocDispatchGood[n]
    local integer lots = WC3PocDispatchLots[n]
    local unit carrier = WC3PocDispatchCarrier[i]
    if n <= 0 or WC3PocCouncilRounds >= WC3PocDispatchDeadline[i] or WC3Poc_PoliticalTradeOpen(p, destination) then
        call WC3Poc_Say(p, "No bond return route: the destination must be closed before the delivery deadline.")
    elseif not WC3Poc_PoliticalTradeOpen(p, origin) or carrier == null or carrier != WC3PocCarrier[i] or GetUnitTypeId(carrier) == 0 or GetOwningPlayer(carrier) != p or GetWidgetLife(carrier) <= 0.405 or WC3PocCargo[i * 16 + good] < lots or WC3Poc_HasIllicitPrefix(i, good, lots) then
        call WC3Poc_Say(p, "A return needs the original live carrier, lawful bonded lots and an open booking harbor.")
    else
        call WC3Poc_RoutePing(p, origin, "Freight bond return", carrier)
        call WC3Poc_Say(p, "Take the same loaded ship to the marked harbor and request the bond at its wharf before expiry. Marking the route does not move the ship or refund the bond.")
    endif
    set carrier = null
endfunction

function WC3Poc_RouteFreightDelivery takes player p, integer i returns nothing
    local integer n = WC3PocDispatchActive[i]
    local integer destination = WC3PocDispatchTo[n]
    local integer good = WC3PocDispatchGood[n]
    local integer lots = WC3PocDispatchLots[n]
    local unit carrier = WC3PocDispatchCarrier[i]
    if n <= 0 then
        call WC3Poc_Say(p, "No bonded delivery to mark.")
    elseif WC3PocCouncilRounds >= WC3PocDispatchDeadline[i] then
        call WC3Poc_Say(p, "The delivery deadline has passed. Check the order at the wharf.")
    elseif carrier == null or carrier != WC3PocCarrier[i] or GetUnitTypeId(carrier) == 0 or GetOwningPlayer(carrier) != p or GetWidgetLife(carrier) <= 0.405 or WC3PocCargo[i * 16 + good] < lots or WC3Poc_HasIllicitPrefix(i, good, lots) then
        call WC3Poc_Say(p, "There is no valid delivery route without the original live carrier and lawful bonded lots.")
    elseif not WC3Poc_PoliticalTradeOpen(p, destination) then
        call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, destination))
        call WC3Poc_Say(p, "Check the wharf's freight offers for a return route to the booking harbor.")
    else
        call WC3Poc_RoutePing(p, destination, "Freight", carrier)
    endif
    set carrier = null
endfunction

// A route must not point at a foreign unit after a prize or ownership transfer.
function WC3Poc_RouteStory takes player p, integer i returns nothing
    local integer choice = WC3PocCurrentBranch[i]
    local unit traveler = WC3PocStoryTraveler[i]
    if WC3PocCurrentStory[i] == 0 or choice == 0 then
        call WC3Poc_Say(p, "No committed story.")
    elseif traveler == null or GetUnitTypeId(traveler) == 0 or GetWidgetLife(traveler) <= 0.405 or GetOwningPlayer(traveler) != p then
        call WC3Poc_Say(p, "The committed traveler is lost. Speak to a local contact to abandon the story.")
    else
        call WC3Poc_RoutePing(p, WC3PocStoryDestination[choice], "Story", traveler)
    endif
    set traveler = null
endfunction

function WC3Poc_RouteStartingHarbor takes player p, boolean sea returns nothing
    if sea then
        call PingMinimapForPlayer(p, WC3PocPortBerthX[1], WC3PocPortBerthY[1], 5.0)
        call WC3Poc_Say(p, "Guangzhou's ship berth is marked. Open Local stories once you arrive.")
    else
        call WC3Poc_RoutePing(p, 1, "Starting harbor", null)
        call WC3Poc_Say(p, "Take a land unit to the marked approach, then open Local stories.")
    endif
endfunction

function WC3Poc_RouteInland takes player p, boolean defense returns nothing
    local integer f = WC3PocAllegiance[GetPlayerId(p)]
    local integer port = 0
    if defense then
        set port = WC3Poc_DefensiveObjective(f)
    else
        set port = WC3Poc_WarObjective(f)
    endif
    if port > 0 then
        call PingMinimapForPlayer(p, WC3PocFrontPostX[port], WC3PocFrontPostY[port], 5.0)
        call WC3Poc_Say(p, "Marked the inland post at " + WC3PocPortName[port] + ".")
    elseif defense then
        call WC3Poc_Say(p, "No active defensive objective for your faction commission.")
    else
        call WC3Poc_Say(p, "No current objective for your faction commission.")
    endif
endfunction

function WC3Poc_RouteHarborWatch takes player p, integer i returns nothing
    local integer port = WC3PocHarborWatchPort[i]
    local integer key = WC3PocHarborWatchKey[i]
    local unit u = WC3PocHarborWatchCompany[i]
    if port > 0 and key > i * 8 and key <= i * 8 + 4 and WC3Poc_CrewAlive(u, p) and u == WC3PocCompanyUnit[key] then
        call WC3Poc_RoutePing(p, port, "Harbor watch", u)
    else
        call WC3Poc_Say(p, "No pending harbor watch with its original living company.")
    endif
    set u = null
endfunction

function WC3Poc_RouteCompany takes player p, integer i, integer slot returns nothing
    local unit u = null
    if slot < 1 or slot > 4 then
        return
    endif
    set u = WC3PocCompanyUnit[i * 8 + slot]
    if WC3Poc_CrewAlive(u, p) and not IsUnitLoaded(u) then
        call PingMinimapForPlayer(p, GetUnitX(u), GetUnitY(u), 5.0)
        call WC3Poc_Say(p, "Your company is marked at its current position.")
    else
        call WC3Poc_Say(p, "That company is missing, no longer yours or aboard a transport.")
    endif
    set u = null
endfunction

function WC3Poc_RoutesChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer choice = WC3PocCurrentBranch[i]
    local integer freight = WC3PocDispatchActive[i]
    local integer clue = WC3PocExploreActive[i]
    local integer convoy = WC3PocEscortAssignment[i]
    local unit ship = null
    local integer port = 0
    local integer c = 0
    local string cmd = GetEventPlayerChatString()
    if cmd == "-route" then
        call WC3Poc_Say(p, "Use -route story / freight / convoy / clue / war / front / defense / captive / watch, -route company N / crew N, or -route N for a charted harbor.")
        call WC3Poc_Say(p, "Start with -route start by land or -route start sea aboard ship. Use -route return to check a blocked freight return.")
        if choice > 0 then
            call WC3Poc_Say(p, "Story: " + WC3PocStoryTitle[WC3PocCurrentStory[i]] + " -> " + WC3PocPortName[WC3PocStoryDestination[choice]] + ".")
        endif
        if freight > 0 then
            call WC3Poc_Say(p, "Freight: " + WC3PocPortName[WC3PocDispatchTo[freight]] + ", " + I2S(IMaxBJ(0, WC3PocDispatchDeadline[i] - WC3PocCouncilRounds)) + " minutes left.")
        endif
        if clue > 0 then
            call WC3Poc_Say(p, "Clue: " + WC3PocExploreTitle[clue] + ". The pin marks the port, not the hidden cache.")
        endif
    elseif cmd == "-route start" then
        call WC3Poc_RouteStartingHarbor(p, false)
    elseif cmd == "-route start sea" then
        call WC3Poc_RouteStartingHarbor(p, true)
    elseif cmd == "-route story" then
        call WC3Poc_RouteStory(p, i)
    elseif cmd == "-route freight" then
        call WC3Poc_RouteFreightDelivery(p, i)
    elseif cmd == "-route return" then
        call WC3Poc_RouteFreightReturn(p, i)
    elseif cmd == "-route convoy" then
        if convoy != 0 and WC3PocImportEscortCaptain[convoy] == i + 1 then
            set ship = WC3PocImportShip[convoy]
        endif
        if WC3Poc_ImportLive(ship) and WC3Poc_ImportEscortValid(convoy) then
            call PingMinimapForPlayer(p, GetUnitX(ship), GetUnitY(ship), 5.0)
            call WC3Poc_Say(p, "Your assigned convoy is marked at its current position.")
        else
            call WC3Poc_Say(p, "You do not have a valid sailing convoy to mark.")
        endif
        set ship = null
    elseif cmd == "-route war" then
        set port = WC3Poc_WarObjective(WC3PocAllegiance[i])
        if port != 0 then
            call WC3Poc_RoutePing(p, port, "War objective", null)
        else
            call WC3Poc_Say(p, "No current objective for your faction commission.")
        endif
    elseif cmd == "-route front" or cmd == "-route defense" then
        call WC3Poc_RouteInland(p, cmd == "-route defense")
    elseif cmd == "-route captive" then
        if WC3Poc_CaptiveAboard(p, i) then
            call WC3Poc_RoutePing(p, WC3PocCaptiveBroker[i], "Prisoner exchange", WC3PocCaptiveEscort[i])
        else
            call WC3Poc_Say(p, "No active prisoner exchange.")
        endif
    elseif cmd == "-route clue" then
        call WC3Poc_RoutePing(p, WC3Poc_ExploreNextPort(i, clue), "Clue coast", WC3PocExploreScout[i])
    elseif cmd == "-route watch" then
        call WC3Poc_RouteHarborWatch(p, i)
    elseif StringLength(cmd) == 16 and SubString(cmd, 0, 15) == "-route company " then
        set c = S2I(SubString(cmd, 15, 16))
        if cmd == "-route company " + I2S(c) then
            call WC3Poc_RouteCompany(p, i, c)
        endif
    elseif cmd == "-route survey" then
        set c = WC3PocSurveyKey[i]
        set ship = WC3PocSurveyHull[i]
        set port = WC3Poc_SurveyNext(i)
        if port > 0 and WC3Poc_SurveyHullValid(p, i, c, ship) and WC3Poc_PoliticalTradeOpen(p, port) then
            call WC3Poc_RoutePing(p, port, "Coastal survey", ship)
        else
            call WC3Poc_Say(p, "No open survey berth for your original, unassigned cutter.")
        endif
        set ship = null
    elseif SubString(cmd, 0, 12) == "-route crew " then
        set c = S2I(SubString(cmd, 12, StringLength(cmd)))
        if c >= 1 and c <= WC3PocCrewCount and cmd == "-route crew " + I2S(c) then
            if WC3PocCrewPersonal[i * 8 + c] == 1 then
                call WC3Poc_RoutePing(p, WC3PocCrewPersonalTo[c], "Companion voyage", WC3PocCrewUnit[i * 8 + c])
            else
                call WC3Poc_Say(p, "This companion has no active voyage.")
            endif
        endif
    elseif SubString(cmd, 0, 7) == "-route " then
        set port = S2I(SubString(cmd, 7, StringLength(cmd)))
        if port >= 1 and port <= WC3PocPortCount and cmd == "-route " + I2S(port) then
            if WC3PocExploreCharted[i * 32 + port] then
                call WC3Poc_RoutePing(p, port, "Charted harbor", null)
            else
                call WC3Poc_Say(p, "This harbor isn't charted yet. Visit it and use -chart visit followed by its number.")
            endif
        endif
    endif
    set p = null
endfunction

function WC3Poc_RoutesInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-route", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_RoutesChat)
    set chat = null
endfunction

function WC3Poc_NextChartedStories takes player p, integer i, integer here returns nothing
    local integer port = 1
    local integer n = 1
    local integer shown = 0
    local boolean available = false
    loop
        exitwhen port > WC3PocPortCount or shown >= 3
        if port != here and WC3PocExploreCharted[i * 32 + port] then
            set available = false
            set n = 1
            loop
                exitwhen n > WC3PocStoryCount or available
                set available = WC3PocStoryPort[n] == port and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] == 0 and WC3Poc_StoryIsOffered(n, i)
                set n = n + 1
            endloop
            if available then
                call WC3Poc_Say(p, "Stories at a charted harbor: " + WC3PocPortName[port] + ". Pin it from Charted destinations.")
                set shown = shown + 1
            endif
        endif
        set port = port + 1
    endloop
    if shown == 0 then
        call WC3Poc_Say(p, "No open story found at your other charted harbors. Trade, explore, or visit a new harbor instead of waiting.")
    endif
endfunction

function WC3Poc_NextAction takes player p, integer port returns nothing
    local integer i = GetPlayerId(p)
    local integer freight = WC3PocDispatchActive[i]
    local integer story = WC3PocCurrentStory[i]
    local integer branch = WC3PocCurrentBranch[i]
    local integer clue = WC3PocExploreActive[i]
    local integer convoy = WC3PocEscortAssignment[i]
    local integer count = 0
    local integer n = 1
    if convoy > 0 then
        call WC3Poc_Say(p, "Escort in progress toward " + WC3PocPortName[WC3PocImportTarget[convoy]] + ". Open Ship registry, then Naval orders to mark it.")
    endif
    if freight > 0 then
        call WC3Poc_Say(p, "Freight in progress: " + WC3PocDispatchTitle[freight] + " | rounds left: " + I2S(IMaxBJ(0, WC3PocDispatchDeadline[i] - WC3PocCouncilRounds)) + ". Open Freight offers to mark or deliver it.")
    endif
    if story > 0 and branch > 0 then
        call WC3Poc_Say(p, "Story in progress: " + WC3PocStoryTitle[story] + " -> " + WC3PocPortName[WC3PocStoryDestination[branch]] + ". Open Local stories to track or finish it.")
    elseif story > 0 and WC3PocStoryPort[story] == port and WC3Poc_StoryPlayerGateOpen(story, i) then
        call WC3Poc_Say(p, "Open story: " + WC3PocStoryTitle[story] + ". Open Local stories to review the two paths.")
    endif
    if clue > 0 then
        call WC3Poc_Say(p, "Clue in progress: " + WC3PocExploreTitle[clue] + ". Open Charts and clues to mark the next approach.")
    endif
    if convoy > 0 or freight > 0 or (story > 0 and branch > 0) or clue > 0 then
        return
    endif
    if port == 0 then
        call WC3Poc_Say(p, "New to these waters? Mark Guangzhou by land or sea, then open Local stories when you arrive.")
        return
    endif
    call WC3Poc_Say(p, "At " + WC3PocPortName[port] + ":")
    loop
        exitwhen n > WC3PocStoryCount
        if WC3PocStoryPort[n] == port and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] == 0 and WC3Poc_StoryIsOffered(n, i) then
            set count = count + 1
        endif
        set n = n + 1
    endloop
    if count > 0 then
        call WC3Poc_Say(p, I2S(count) + " open local stories. Browse them from the Local stories button.")
    else
        call WC3Poc_NextChartedStories(p, i, port)
    endif
    if not WC3PocExploreCharted[i * 32 + port] then
        call WC3Poc_Say(p, "This harbor is not charted. Record it from Charts and clues.")
    endif
    if WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Open the market, Freight offers, or Ship registry and Naval orders for live escort routes.")
    else
        call WC3Poc_Say(p, "This market is closed to you. Local stories and charting remain available.")
    endif
endfunction

function WC3Poc_Logbook takes player p, integer mode returns nothing
    local integer i = GetPlayerId(p)
    local integer n = 1
    local integer key = 0
    local integer s = 0
    local integer b = 0
    local integer count = 0
    local string voyage = ""
    local unit u = null
    if mode == 1 then
        call WC3Poc_Say(p, "LOGBOOK | FLEET - ships, crews and active freight")
        loop
            exitwhen n > 6
            set key = i * 8 + n
            set u = WC3PocShip[key]
            if u != null and GetOwningPlayer(u) == p then
                set voyage = " | freight "
                if WC3PocShipClass[key] == 2 then
                    set voyage = " | escorted convoys "
                endif
                call WC3Poc_Say(p, "Ship " + I2S(n) + ": " + GetUnitName(u) + " | hull " + I2S(R2I(GetWidgetLife(u))) + "/" + I2S(BlzGetUnitMaxHP(u)) + voyage + I2S(WC3PocShipFreight[key]) + " | victories " + I2S(WC3PocShipXP[key]) + ".")
            endif
            set n = n + 1
        endloop
        set n = 1
        loop
            exitwhen n > 4
            set key = i * 8 + n
            set u = WC3PocCompanyUnit[key]
            if u != null and GetOwningPlayer(u) == p then
                call WC3Poc_Say(p, "Company " + I2S(n) + ": " + GetUnitName(u) + " | rations " + I2S(WC3PocCompanyRations[key]) + ".")
            endif
            set n = n + 1
        endloop
        set s = WC3PocDispatchActive[i]
        if s > 0 then
            call WC3Poc_Say(p, "Freight: " + WC3PocDispatchTitle[s] + " | deadline round " + I2S(WC3PocDispatchDeadline[i]) + ".")
        else
            call WC3Poc_Say(p, "No active freight bond.")
        endif
    elseif mode == 2 then
        call WC3Poc_Say(p, "LOGBOOK | TERRITORY - active charters and charted harbors")
        loop
            exitwhen n > WC3PocPortCount
            set key = i * 32 + n
            if WC3PocExploreCharted[key] or WC3PocSteward[n] == i + 1 or WC3PocCivicSavings[key] > 0 then
                call WC3Poc_Say(p, WC3PocPortName[n] + " | " + WC3PocFactionName[WC3PocPoliticalOwner[n]] + " | trust " + I2S(WC3PocPortRespect[key]) + " | works " + I2S(WC3PocCivicLevel[n]) + " | savings " + I2S(WC3PocCivicSavings[key]) + ".")
                set count = count + 1
            endif
            set n = n + 1
        endloop
        if count == 0 then
            call WC3Poc_Say(p, "No charted harbors, charters or deposited savings yet.")
        endif
    elseif mode == 3 then
        call WC3Poc_Say(p, "LOGBOOK | COMPANIONS")
        loop
            exitwhen n > WC3PocCrewCount
            set key = i * 8 + n
            set u = WC3PocCrewUnit[key]
            if u != null and GetOwningPlayer(u) == p then
                call WC3Poc_Say(p, GetUnitName(u) + " | level " + I2S(GetHeroLevel(u)) + " | loyalty " + I2S(WC3PocCrewTrust[key]) + " | coat " + I2S(WC3PocCrewCoat[key]) + " | kit " + I2S(WC3PocCrewKit[key]) + " | accessory #" + I2S(WC3PocRelicAtCrew[key]) + ".")
                set count = count + 1
            endif
            set n = n + 1
        endloop
        if count == 0 then
            call WC3Poc_Say(p, "No companions recruited yet.")
        endif
    else
        call WC3Poc_Say(p, "HARBOR LOGBOOK | council round " + I2S(WC3PocCouncilRounds))
        call WC3Poc_Say(p, "Gold " + I2S(GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD)) + " | lumber " + I2S(GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER)) + " | cargo " + I2S(WC3PocCargoUsed[i]) + " | hold limit " + I2S(WC3Poc_HoldCapacity(i, WC3PocCarrier[i])) + ".")
        call WC3Poc_Say(p, WC3PocFactionName[WC3PocAllegiance[i]] + " | research tier " + I2S(WC3PocResearchStage[i]) + " | merchant standing " + I2S(WC3PocMerchantScore[i]) + " | pirate infamy " + I2S(WC3PocPirateInfamy[i]) + ".")
        set s = WC3PocCurrentStory[i]
        set b = WC3PocCurrentBranch[i]
        if s > 0 and b > 0 then
            call WC3Poc_Say(p, "Story: " + WC3PocStoryTitle[s] + " -> " + WC3PocPortName[WC3PocStoryDestination[b]] + ".")
        endif
        set s = WC3PocExploreActive[i]
        if s > 0 then
            call WC3Poc_Say(p, "Active clue: " + WC3PocExploreTitle[s] + " -> " + WC3PocPortName[WC3Poc_ExploreNextPort(i, s)] + ".")
        endif
        call WC3Poc_Say(p, "Read-only pages: -logbook fleet / territory / companions. Use Warcraft's normal Save Game to save.")
    endif
    set u = null
endfunction

function WC3Poc_HarborGuide takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string cmd = GetEventPlayerChatString()
    if cmd == "-logbook" then
        call WC3Poc_Logbook(p, 0)
    elseif cmd == "-logbook audit" then
        call WC3Poc_Audit(p)
    elseif cmd == "-logbook finance" then
        call WC3Poc_FinanceStatement(p)
    elseif cmd == "-logbook fleet" then
        call WC3Poc_Logbook(p, 1)
    elseif cmd == "-logbook territory" then
        call WC3Poc_Logbook(p, 2)
    elseif cmd == "-logbook companions" then
        call WC3Poc_Logbook(p, 3)
    elseif cmd == "-harbor next" then
        call WC3Poc_NextAction(p, WC3Poc_LocalPort(p))
    elseif cmd == "-harbor" then
        call WC3Poc_Say(p, "HARBOR TRIALS | QUICK GUIDE")
        call WC3Poc_Say(p, "Read local stories: -port. Chart discoveries: -chart. Objective pins: -route. Original contracts: -hc.")
        call WC3Poc_Say(p, "Trade goods: -market. Freight bonds: -dispatch. Current market news: -gazette.")
        call WC3Poc_Say(p, "Private port storage: -warehouse. Stock stays at that harbor.")
        call WC3Poc_Say(p, "Ships: -ship. Land companies and rations: -company. Local encounters: -watch. Boarding: -prize. Service doctrine: -doctrine.")
        call WC3Poc_Say(p, "Companions and gear: -crew. Rare accessories: -relic. Hero points and revival: -hero.")
        call WC3Poc_Say(p, "Charters, research, and banks: -civic. Factions and free ports: -pact. Optional affiliation: -faith.")
        call WC3Poc_Say(p, "Check original and civic balances separately with -logbook finance.")
        call WC3Poc_Say(p, "Solo recovery: -god on or -god off. It affects damage only and resets on load.")
        call WC3Poc_Say(p, "Local recovery: -hero unstuck N or -ship unstuck N after stopping and leaving combat.")
        call WC3Poc_Say(p, "For story journeys choose -port hero N or -port ship N before A/B, or let the nearest eligible unit travel.")
        call WC3Poc_Say(p, "The captain's logbook tracks your voyage. Talk to people and visit buildings to act.")
    endif
    set p = null
endfunction
