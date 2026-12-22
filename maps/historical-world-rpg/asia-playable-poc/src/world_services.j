// In-world service endpoints own their location and exact unit identity.
// Keep the effects in existing validated gameplay handlers.
function WC3Poc_WorldSiteAt takes unit which returns integer
    local integer n = 0
    if which == null or WC3PocWorldObject == null or GetUnitTypeId(which) == 0 or GetWidgetLife(which) <= 0.405 or IsUnitHidden(which) then
        return 0
    endif
    set n = LoadInteger(WC3PocWorldObject, GetHandleId(which), 0)
    if n <= 0 or n > WC3PocWorldCount or WC3PocWorldSite[n] != which then
        return 0
    endif
    if GetOwningPlayer(which) != Player(PLAYER_NEUTRAL_PASSIVE) and (WC3PocWorldRole[n] != WC3PocWorldYard or WC3PocOriginalYard[WC3PocWorldPort[n]] != which) then
        return 0
    endif
    return n
endfunction

function WC3Poc_WorldRegister takes unit which, integer port, integer role, string label returns integer
    local integer n = WC3PocWorldCount + 1
    if which == null or WC3PocWorldObject == null or port < 1 or port > WC3PocPortCount or role < WC3PocWorldQuest or role > WC3PocWorldOutfitter or n > 96 then
        return 0
    endif
    // Visibility and ownership can temporarily disable a site without
    // unbinding it. Neither may authorize a second role or port on the handle.
    if LoadInteger(WC3PocWorldObject, GetHandleId(which), 0) != 0 then
        return 0
    endif
    if GetOwningPlayer(which) != Player(PLAYER_NEUTRAL_PASSIVE) and (role != WC3PocWorldYard or which != WC3PocOriginalYard[port] or GetUnitTypeId(which) != 'h00Y') then
        return 0
    endif
    set WC3PocWorldCount = n
    set WC3PocWorldSite[n] = which
    set WC3PocWorldPort[n] = port
    set WC3PocWorldRole[n] = role
    set WC3PocWorldName[n] = label
    call SaveInteger(WC3PocWorldObject, GetHandleId(which), 0, n)
    return n
endfunction

function WC3Poc_WorldActorAllowed takes player p, integer site, unit actor returns boolean
    local integer port = WC3PocWorldPort[site]
    local integer role = WC3PocWorldRole[site]
    local boolean naval = false
    local real dx = 0.0
    local real dy = 0.0
    if site <= 0 or WC3Poc_WorldSiteAt(WC3PocWorldSite[site]) != site or actor == null or GetOwningPlayer(actor) != p or not WC3Poc_PortVisitorValid(actor) or WC3Poc_FindPortMatching(p, actor, port) != port then
        return false
    endif
    if role == WC3PocWorldYard and WC3PocWorldSite[site] == WC3PocOriginalYard[port] and not WC3Poc_OriginalYardAccess(p, port, WC3PocWorldSite[site]) then
        return false
    endif
    if role == WC3PocWorldOutfitter and not IsUnitType(actor, UNIT_TYPE_HERO) then
        return false
    endif
    set naval = WC3Poc_UsesBerth(actor)
    if naval then
        // Shore-facing services are only reachable from the actual berth,
        // not by any vessel elsewhere in the 400-unit harbor region.
        return role < WC3PocWorldCouncil and WC3Poc_PortDistance(actor, port, true) <= 32400.0
    endif
    set dx = GetUnitX(actor) - GetUnitX(WC3PocWorldSite[site])
    set dy = GetUnitY(actor) - GetUnitY(WC3PocWorldSite[site])
    return dx * dx + dy * dy <= 25600.0
endfunction

function WC3Poc_WorldBestActor takes player p, integer site, boolean readyShip, boolean needHero returns unit
    local group scan = null
    local unit u = null
    local unit best = null
    local boolean ship = false
    local boolean bestShip = false
    local integer port = WC3PocWorldPort[site]
    local real distance = 0.0
    local real bestDistance = 1000000.0
    local real dx = 0.0
    local real dy = 0.0
    if site <= 0 then
        return null
    endif
    set scan = CreateGroup()
    call GroupEnumUnitsOfPlayer(scan, p, null)
    loop
        set u = FirstOfGroup(scan)
        exitwhen u == null
        call GroupRemoveUnit(scan, u)
        if (not needHero or IsUnitType(u, UNIT_TYPE_HERO)) and WC3Poc_WorldActorAllowed(p, site, u) then
            set ship = WC3Poc_UsesBerth(u)
            if ship then
                set distance = WC3Poc_PortDistance(u, port, true)
            else
                set dx = GetUnitX(u) - GetUnitX(WC3PocWorldSite[site])
                set dy = GetUnitY(u) - GetUnitY(WC3PocWorldSite[site])
                set distance = dx * dx + dy * dy
            endif
            if best == null or (readyShip and ship and not bestShip) or ((not readyShip or ship == bestShip) and (distance < bestDistance or (distance == bestDistance and GetHandleId(u) < GetHandleId(best)))) then
                set best = u
                set bestDistance = distance
                set bestShip = ship
            endif
        endif
    endloop
    call DestroyGroup(scan)
    set scan = null
    return best
endfunction

function WC3Poc_WorldSelectActor takes player p, integer site returns unit
    local integer i = GetPlayerId(p)
    local unit booked = WC3PocStoryTraveler[i]
    local unit exact = WC3PocCarrier[i]
    local integer port = WC3PocWorldPort[site]
    local integer role = WC3PocWorldRole[site]
    if role == WC3PocWorldQuest and WC3PocCurrentBranch[i] != 0 and WC3PocStoryDestination[WC3PocCurrentBranch[i]] == port then
        // Keep exact priority for delivery, but other visitors can still
        // speak to this contact. StoryClose has its own no-substitution check.
        if WC3Poc_WorldActorAllowed(p, site, booked) then
            return booked
        endif
    endif
    if role == WC3PocWorldQuest or role == WC3PocWorldOutfitter then
        // Visiting a person selects the NPC, not the visitor. Prefer the
        // player's last chosen local hero, rather than an unrelated closer unit.
        set exact = WC3PocWorldSelectedHero[i]
        if exact != null and IsUnitType(exact, UNIT_TYPE_HERO) and WC3Poc_WorldActorAllowed(p, site, exact) then
            return exact
        endif
        set exact = WC3Poc_WorldBestActor(p, site, false, true)
        if exact != null or role == WC3PocWorldOutfitter then
            return exact
        endif
    endif
    if role == WC3PocWorldWharf and WC3PocCargoUsed[i] > 0 then
        set exact = WC3PocCarrier[i]
        if WC3Poc_WorldActorAllowed(p, site, exact) then
            return exact
        endif
        // Other local visitors can consult the chart desk, but may not transact.
    endif
    set exact = WC3PocWorldSelectedShip[i]
    if (role == WC3PocWorldYard or role == WC3PocWorldWharf) and WC3Poc_WorldActorAllowed(p, site, exact) then
        return exact
    endif
    set exact = null
    set booked = null
    return WC3Poc_WorldBestActor(p, site, role == WC3PocWorldYard or role == WC3PocWorldWharf, false)
endfunction

function WC3Poc_WorldActionAdd takes integer i, integer action, string label returns nothing
    set WC3PocWorldContextAction[i * 16 + action] = WC3Poc_UiDialogButton(WC3PocWorldContextPage[i], label, 0)
endfunction

function WC3Poc_WorldHasSchool takes integer port returns boolean
    local integer n = 1
    if WC3PocCivicSchool[port] > 0 then
        return true
    endif
    loop
        exitwhen n > WC3PocBranchStudyCount
        if WC3PocBranchStudyPort[n] == port then
            return true
        endif
        set n = n + 1
    endloop
    return false
endfunction

// The actual wharf offers an early background without opening faction business at sea.
function WC3Poc_WorldOriginReady takes player p, integer i, integer site, unit actor returns boolean
    return i >= 0 and i < 12 and GetPlayerId(p) == i and WC3PocWorldRole[site] == WC3PocWorldWharf and WC3PocBackground[i] == 0 and WC3PocCouncilRounds < 3 and WC3Poc_WorldActorAllowed(p, site, actor)
endfunction

function WC3Poc_WorldSiteView takes player p, integer i, integer site, unit actor returns nothing
    local integer role = WC3PocWorldRole[site]
    local integer port = WC3PocWorldPort[site]
    local integer n = 0
    local dialog page = WC3PocWorldContextPage[i]
    call WC3Poc_UiDialogClear(page)
    loop
        exitwhen n > 15
        set WC3PocWorldContextAction[i * 16 + n] = null
        set n = n + 1
    endloop
    set WC3PocWorldContextSite[i] = site
    set WC3PocWorldContextActor[i] = actor
    call WC3Poc_UiDialogTitle(page, WC3PocPortName[port] + " | " + WC3PocWorldName[site])
    if role == WC3PocWorldWharf then
        if WC3PocCargoUsed[i] <= 0 or WC3PocCarrier[i] == actor then
            if WC3Poc_PoliticalTradeOpen(p, port) then
                call WC3Poc_WorldActionAdd(i, 1, "Buy from market")
                call WC3Poc_WorldActionAdd(i, 2, "Sell at market")
            else
                call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, port))
            endif
            // A trade closure must not hide bonded cargo return or records.
            call WC3Poc_WorldActionAdd(i, 3, "Freight offers")
            call WC3Poc_WorldActionAdd(i, 4, "Private warehouse")
            call WC3Poc_WorldActionAdd(i, 14, "Inspect cargo and relics")
            call WC3Poc_WorldActionAdd(i, 15, "Starter contracts")
        endif
        call WC3Poc_WorldActionAdd(i, 5, "Charts and clues")
        if WC3Poc_WorldOriginReady(p, i, site, actor) then
            call WC3Poc_WorldActionAdd(i, 13, "Choose a starting background")
        endif
    elseif role == WC3PocWorldYard then
        call WC3Poc_WorldActionAdd(i, 6, "Visit the local shipyard")
        if port == 6 and WC3PocSurveyCourse[i] > 0 then
            call WC3Poc_WorldActionAdd(i, 15, "Close an unfinished coastal survey")
        endif
        if WC3Poc_UsesBerth(actor) then
            call WC3Poc_WorldActionAdd(i, 7, "Use services for this ship")
            if port == 8 and WC3Poc_OriginalSponsor(i) == 11 and WC3Poc_CountryCommendationPort(i, 11) > 0 then
                call WC3Poc_WorldActionAdd(i, 14, "Country commendations")
            endif
        endif
    elseif role == WC3PocWorldCouncil then
        call WC3Poc_WorldActionAdd(i, 8, "Port council and treasury")
        call WC3Poc_WorldActionAdd(i, 9, "Diplomacy and commissions")
        call WC3Poc_WorldActionAdd(i, 11, "Campaign supply and orders")
        call WC3Poc_WorldActionAdd(i, 13, "Faith and community")
        if WC3Poc_CountryCommendationPort(i, WC3Poc_OriginalSponsor(i)) == port then
            call WC3Poc_WorldActionAdd(i, 14, "Country commendations")
        endif
    elseif role == WC3PocWorldSchool and WC3Poc_WorldHasSchool(port) then
        call WC3Poc_WorldActionAdd(i, 12, "Local school and institutions")
    elseif role == WC3PocWorldMuster then
        call WC3Poc_WorldActionAdd(i, 10, "Local companions")
        call WC3Poc_WorldActionAdd(i, 11, "Muster local companies")
    endif
    call WC3Poc_WorldActionAdd(i, 0, "Back to the map")
    call WC3Poc_UiDisplay(p, page, true)
    set page = null
endfunction

function WC3Poc_WorldOpen takes player p, integer site, unit actor returns boolean
    local integer i = GetPlayerId(p)
    local integer port = WC3PocWorldPort[site]
    local integer role = WC3PocWorldRole[site]
    if i < 0 or i >= 12 or not WC3PocWorldLive or not WC3Poc_WorldActorAllowed(p, site, actor) then
        return false
    endif
    // Bind the personal record to here, without granting ownership or moving units.
    set WC3PocWorldBoundCompany[i] = null
    set WC3PocWorldBoundVessel[i] = null
    set WC3PocWorldBoundSite[i] = site
    set WC3PocWorldBoundActor[i] = actor
    set WC3PocWorldLastLocation[i] = port
    set WC3PocWorldLastRole[i] = role
    set WC3PocWorldLastContact[i] = WC3PocWorldName[site]
    if role == WC3PocWorldQuest then
        return WC3Poc_QuestNpcInteract(p, WC3PocWorldSite[site], actor, port)
    endif
    call WC3Poc_WorldSiteView(p, i, site, actor)
    return true
endfunction

function WC3Poc_WorldDockVessel takes player p, integer i, integer port, unit actor returns boolean
    local integer n = 1
    loop
        exitwhen n > 6
        if WC3PocShip[i * 8 + n] == actor then
            call WC3Poc_DockShow(p, i, n, 0)
            return true
        endif
        set n = n + 1
    endloop
    if WC3Poc_OriginalShipDock(p, actor, port) then
        call WC3Poc_DockShow(p, i, 7, 0)
        return true
    endif
    return false
endfunction

function WC3Poc_WorldHelmSlot takes player p, integer i, unit actor returns integer
    local integer n = 1
    if i < 0 or i >= 12 or actor == null or WC3PocCivicSelectionCount[i] != 1 or WC3PocCivicWoodActor[i] != actor or GetOwningPlayer(actor) != p or not WC3Poc_PortVisitorValid(actor) or not WC3Poc_UsesBerth(actor) then
        return 0
    endif
    loop
        exitwhen n > 6
        if WC3PocShip[i * 8 + n] == actor then
            return n
        endif
        set n = n + 1
    endloop
    if WC3Poc_OriginalShipAtBerth(p, actor, WC3Poc_ExactVesselPort(p, actor)) then
        return 7
    endif
    return 0
endfunction

function WC3Poc_WorldHelmOpen takes player p, integer i, unit actor returns boolean
    local integer slot = WC3Poc_WorldHelmSlot(p, i, actor)
    if slot == 0 then
        return false
    endif
    if slot == 7 and not WC3Poc_OriginalShipDock(p, actor, WC3Poc_ExactVesselPort(p, actor)) then
        return false
    endif
    set WC3PocWorldBoundSite[i] = 0
    set WC3PocWorldBoundActor[i] = null
    set WC3PocWorldBoundCompany[i] = null
    set WC3PocWorldBoundVessel[i] = actor
    set WC3PocShipSelected[i] = i * 8 + slot
    call WC3Poc_DockShow(p, i, slot, 0)
    return true
endfunction

// Pins the first live wharf from each inherited berth; it creates no order,
// movement, cargo, visitor authority, standing or reward.
function WC3Poc_StarterSailingLead takes player p, integer i, unit ship returns boolean
    local real x = GetUnitX(ship)
    local real y = GetUnitY(ship)
    local integer port = 0
    local integer site = 1
    if i < 2 and x >= -5168. and x <= -4656. and y >= 3216. and y <= 3728. then
        set port = 4
    elseif i < 4 and i >= 2 and x >= -9680. and x <= -9168. and y >= -17776. and y <= -17264. then
        set port = 7
    elseif i >= 4 and x >= -14144. and x <= -13632. and y >= -11952. and y <= -11440. then
        set port = 7
    endif
    if port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    loop
        exitwhen site > WC3PocWorldCount
        if WC3PocWorldPort[site] == port and WC3PocWorldRole[site] == WC3PocWorldWharf and WC3Poc_WorldSiteAt(WC3PocWorldSite[site]) == site then
            call PingMinimapForPlayer(p, WC3PocPortBerthX[port], WC3PocPortBerthY[port], 5.0)
            call WC3Poc_Say(p, WC3PocPortName[port] + " | " + WC3PocWorldName[site] + ": " + "Moor at the marked berth, then select the wharf to inspect local freight.")
            return true
        endif
        set site = site + 1
    endloop
    return false
endfunction

// Keep the original hull's real inventory, passengers and voyage state.
function WC3Poc_StarterHullAction takes player p, integer i, unit ship returns boolean
    local integer slot = 0
    local integer n = 0
    local integer size = 0
    local integer stock = 0
    local item cargo = null
    if i < 0 or i >= 6 or GetPlayerId(p) != i or ship == null or ship != WC3PocStarterHull[i] or GetOwningPlayer(ship) != p or not WC3Poc_PortVisitorValid(ship) or not WC3Poc_UsesBerth(ship) or IsUnitType(ship, UNIT_TYPE_HERO) then
        return false
    endif
    set slot = WC3Poc_WorldHelmSlot(p, i, ship)
    if slot == 7 and WC3Poc_WorldHelmOpen(p, i, ship) then
        return true
    endif
    call WC3Poc_Say(p, GetUnitName(ship) + " | " + "Hull condition " + I2S(R2I(GetWidgetLife(ship))) + "/" + I2S(BlzGetUnitMaxHP(ship)))
    set stock = WC3Poc_OriginalShipPhysicalLots(ship)
    if stock > 0 then
        call WC3Poc_Say(p, "Original goods aboard reserve freight space: " + I2S(stock))
    endif
    set size = UnitInventorySize(ship)
    loop
        exitwhen n >= size or n >= 6
        set cargo = UnitItemInSlot(ship, n)
        if cargo != null then
            call WC3Poc_Say(p, I2S(n + 1) + ": " + GetItemName(cargo))
        endif
        set n = n + 1
    endloop
    if WC3PocCarrier[i] == ship and WC3PocCargoUsed[i] > 0 then
        call WC3Poc_Manifest(p)
    else
        call WC3Poc_Say(p, "This ship has no freight on its manifest.")
        call WC3Poc_StarterSailingLead(p, i, ship)
    endif
    set cargo = null
    return true
endfunction

function WC3Poc_StarterHullCast takes nothing returns nothing
    local player p = GetTriggerPlayer()
    if GetSpellAbilityId() == 'ZQ02' and WC3PocWorldLive then
        call WC3Poc_StarterHullAction(p, GetPlayerId(p), GetTriggerUnit())
    endif
    set p = null
endfunction

function WC3Poc_WorldCompanySlot takes player p, integer i, unit actor returns integer
    local integer n = 1
    if i < 0 or i >= 12 or actor == null or WC3PocCivicSelectionCount[i] != 1 or WC3PocCivicWoodActor[i] != actor or GetOwningPlayer(actor) != p or not WC3Poc_PortVisitorValid(actor) or WC3Poc_UsesBerth(actor) then
        return 0
    endif
    loop
        exitwhen n > 4
        if WC3PocCompanyUnit[i * 8 + n] == actor then
            return n
        endif
        set n = n + 1
    endloop
    return 0
endfunction

function WC3Poc_WorldCompanyOpen takes player p, integer i, unit actor returns boolean
    local integer slot = WC3Poc_WorldCompanySlot(p, i, actor)
    if slot == 0 then
        return false
    endif
    set WC3PocWorldBoundSite[i] = 0
    set WC3PocWorldBoundActor[i] = null
    set WC3PocWorldBoundVessel[i] = null
    set WC3PocWorldBoundCompany[i] = actor
    call WC3Poc_CompanyMenuShow(p, i, slot, 0)
    return true
endfunction

function WC3Poc_WorldAction takes player p, integer i, integer action returns boolean
    local integer site = WC3PocWorldContextSite[i]
    local integer port = WC3PocWorldPort[site]
    local integer role = WC3PocWorldRole[site]
    local unit actor = WC3PocWorldContextActor[i]
    if not WC3Poc_WorldActorAllowed(p, site, actor) then
        set actor = null
        return false
    endif
    if action == 0 then
        set actor = null
        return true
    elseif role == WC3PocWorldWharf and action == 13 then
        if WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != actor or not WC3Poc_WorldOriginReady(p, i, site, actor) then
            set actor = null
            return false
        endif
        call WC3Poc_DiplomacyShow(p, i, 62)
    elseif role == WC3PocWorldWharf and action == 5 then
        // Consulting a chart does not change the commercial actor or move freight.
        if WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != actor then
            set actor = null
            return false
        endif
        if WC3Poc_WorldActorAllowed(p, site, WC3PocExploreScout[i]) then
            set WC3PocWorldBoundActor[i] = WC3PocExploreScout[i]
        endif
        call WC3Poc_ChartMenuShow(p, i, false)
    elseif role == WC3PocWorldWharf and ((action >= 1 and action <= 4) or action == 14 or action == 15) then
        // Keep the one existing cargo carrier; never transfer or create a lot
        // as a consequence of opening the physical wharf.
        if WC3PocCargoUsed[i] > 0 and WC3PocCarrier[i] != actor then
            set actor = null
            return false
        endif
        if action <= 2 and not WC3Poc_PoliticalTradeOpen(p, port) then
            call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, port))
            set actor = null
            return false
        endif
        set WC3PocPreferredCarrier[i] = actor
        if action <= 2 then
            call WC3Poc_MarketMenuShow(p, i, action == 1)
        elseif action == 3 then
            call WC3Poc_FreightMenuShow(p, i, 1, 0, false)
        elseif action == 4 then
            call WC3Poc_WarehouseMenuShow(p, i, 0)
        elseif action == 14 then
            call WC3Poc_AccessoryShow(p, i, 0, 0, 0, 0)
        else
            call WC3Poc_LedgerShow(p, i, 0, 0)
        endif
    elseif role == WC3PocWorldYard and action == 6 and WC3Poc_LocalPort(p) == port then
        call WC3Poc_DockShow(p, i, 0, 1)
    elseif role == WC3PocWorldYard and action == 15 and port == 6 and WC3Poc_LocalPort(p) == port and WC3PocSurveyCourse[i] > 0 then
        call WC3Poc_DockShow(p, i, 0, 6)
    elseif role == WC3PocWorldYard and action == 7 then
        if not WC3Poc_WorldDockVessel(p, i, port, actor) then
            set actor = null
            return false
        endif
    elseif role == WC3PocWorldYard and action == 14 and port == 8 and WC3Poc_UsesBerth(actor) and WC3Poc_OriginalSponsor(i) == 11 and WC3Poc_CountryCommendationPort(i, 11) > 0 and WC3Poc_LocalPort(p) == port then
        call WC3Poc_RecordsShow(p, i, 5, 1)
    elseif role == WC3PocWorldSchool and action == 12 and WC3Poc_LocalPort(p) == port and WC3Poc_WorldHasSchool(port) then
        call WC3Poc_ResearchMenuShow(p, i, 0)
    elseif role == WC3PocWorldMuster and WC3Poc_LocalPort(p) == port and (action == 10 or action == 11) then
        if action == 10 then
            call WC3Poc_CrewMenuShow(p, i, 0, 0)
        else
            call WC3Poc_CompanyMenuShow(p, i, 0, 1)
        endif
    elseif role == WC3PocWorldCouncil and action >= 8 and action <= 14 and WC3Poc_LocalPort(p) == port then
        if action == 8 then
            call WC3Poc_CouncilMenuShow(p, i, 0, 0)
        elseif action == 9 then
            call WC3Poc_DiplomacyShow(p, i, 0)
        elseif action == 11 then
            call WC3Poc_CompanyMenuShow(p, i, 0, 0)
        elseif action == 13 then
            call WC3Poc_FaithMenuShow(p, i, 0, port)
        elseif action == 14 and WC3Poc_CountryCommendationPort(i, WC3Poc_OriginalSponsor(i)) == port then
            call WC3Poc_RecordsShow(p, i, 5, 1)
        else
            set actor = null
            return false
        endif
    else
        set actor = null
        return false
    endif
    set actor = null
    return true
endfunction

function WC3Poc_WorldRoute takes nothing returns nothing
    local player p = WC3PocWorldDispatchPlayer
    local integer i = GetPlayerId(p)
    local integer n = 0
    local integer sibling = 0
    local button selected = WC3PocWorldDispatchButton
    if i >= 0 and i < 12 and selected != null and WC3PocWorldContextPage[i] != null and WC3PocUiPage[i] == WC3PocWorldContextPage[i] then
        loop
            exitwhen n > 15
            if selected == WC3PocWorldContextAction[i * 16 + n] then
                // This page represents one visit by one exact actor. Consume
                // every sibling before opening a child view or returning to play.
                loop
                    exitwhen sibling > 15
                    set WC3PocWorldContextAction[i * 16 + sibling] = null
                    set sibling = sibling + 1
                endloop
                call WC3Poc_UiDisplay(p, WC3PocWorldContextPage[i], false)
                if WC3PocWorldContextSite[i] != WC3PocWorldBoundSite[i] or WC3PocWorldContextActor[i] != WC3PocWorldBoundActor[i] or not WC3Poc_WorldAction(p, i, n) then
                    call WC3Poc_Say(p, "Return to this site with your original traveler or ship.")
                endif
                exitwhen true
            endif
            set n = n + 1
        endloop
    endif
    set p = null
    set selected = null
endfunction

function WC3Poc_InspectOriginalBank takes player p, unit actor, unit bank returns boolean
    local integer i = GetPlayerId(p)
    local real dx = 0.0
    local real dy = 0.0
    if not WC3Poc_OriginalBankPlayer(i) or bank == null or GetUnitTypeId(bank) != 'n003' or GetWidgetLife(bank) <= 0.405 or IsUnitHidden(bank) or (GetOwningPlayer(bank) != Player(PLAYER_NEUTRAL_PASSIVE) and not IsUnitAlly(bank, p)) or actor == null or GetOwningPlayer(actor) != p or not WC3Poc_PortVisitorValid(actor) or not IsUnitType(actor, UNIT_TYPE_HERO) then
        return false
    endif
    set dx = GetUnitX(actor) - GetUnitX(bank)
    set dy = GetUnitY(actor) - GetUnitY(bank)
    if dx * dx + dy * dy > 50176.0 then
        return false
    endif
    // The bank's stock and original handlers still perform every transfer.
    call WC3Poc_FinanceStatement(p)
    return true
endfunction

// A real smart order on a mapped contact can open only that contact,
// with the exact selected visitor. An en-route order still just moves.
function WC3Poc_WorldServiceOrder takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local unit actor = GetTriggerUnit()
    local unit yard = GetOrderTargetUnit()
    local integer site = 0
    if i >= 0 and i < 12 and yard != null and GetIssuedOrderId() == OrderId("smart") and WC3PocWorldLive then
        set site = WC3Poc_WorldSiteAt(yard)
        if site > 0 then
            if WC3PocCivicSelectionCount[i] == 1 and actor == WC3PocCivicWoodActor[i] then
                call WC3Poc_WorldOpen(p, site, actor)
            endif
        else
            call WC3Poc_InspectOriginalBank(p, actor, yard)
        endif
    endif
    set actor = null
    set yard = null
    set p = null
endfunction

// Selecting the original starter hull can surface the real destination
// without opening a window or starting movement. A failed lookup can retry.
function WC3Poc_StarterSelectionLead takes player p, integer i, unit ship returns nothing
    if i < 0 or i >= 6 or GetPlayerId(p) != i or WC3PocStarterLeadSeen[i] or not WC3PocWorldLive or ship == null or ship != WC3PocStarterHull[i] or GetOwningPlayer(ship) != p or not WC3Poc_PortVisitorValid(ship) then
        return
    endif
    if WC3Poc_StarterSailingLead(p, i, ship) then
        set WC3PocStarterLeadSeen[i] = true
    endif
endfunction

// Once the original captain has genuinely arrived ashore, identify the
// existing town contact without starting or accepting a quest.
function WC3Poc_StarterCaptainLead takes player p, integer i, unit captain returns nothing
    local integer port = 0
    local unit contact = null
    local integer site = 0
    if i < 0 or i >= 6 or GetPlayerId(p) != i or WC3PocStarterCaptainLeadSeen[i] or not WC3PocWorldLive or WC3PocCurrentBranch[i] != 0 or captain == null or captain != WC3PocStarterCaptain[i] or GetOwningPlayer(captain) != p or not WC3Poc_PortVisitorValid(captain) then
        return
    endif
    set port = WC3Poc_FindPort(p, captain)
    if port <= 0 then
        return
    endif
    set contact = WC3PocQuestNpcUnit[port]
    set site = WC3Poc_WorldSiteAt(contact)
    if site > 0 and WC3PocWorldRole[site] == WC3PocWorldQuest and WC3PocWorldPort[site] == port then
        call PingMinimapForPlayer(p, GetUnitX(contact), GetUnitY(contact), 5.0)
        call WC3Poc_Say(p, WC3PocPortName[port] + " | " + WC3PocWorldName[site] + ": " + "Bring your captain to the marked contact for local work.")
        set WC3PocStarterCaptainLeadSeen[i] = true
    endif
    set contact = null
endfunction

// A captain can reach a port without another selection event. Recheck only
// captains that have been selected, independently of the contextual frame.
function WC3Poc_StarterArrivalTick takes nothing returns nothing
    local integer i = 0
    if not WC3PocWorldLive then
        return
    endif
    loop
        exitwhen i >= 6
        if not WC3PocStarterCaptainLeadSeen[i] and WC3PocStarterCaptain[i] != null and WC3PocWorldSelectedHero[i] == WC3PocStarterCaptain[i] then
            call WC3Poc_StarterCaptainLead(Player(i), i, WC3PocStarterCaptain[i])
        endif
        set i = i + 1
    endloop
endfunction

function WC3Poc_WorldSelect takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local unit target = GetTriggerUnit()
    local integer site = WC3Poc_WorldSiteAt(target)
    if i >= 0 and i < 12 then
        // Native selection is still available while a contact panel is open.
        // Leaving the contact or its visitor should close that panel without
        // interrupting an unrelated page (for example, the logbook).
        if WC3PocWorldContextPage[i] != null and WC3PocUiPage[i] == WC3PocWorldContextPage[i] and target != WC3PocWorldContextActor[i] and target != WC3PocWorldSite[WC3PocWorldContextSite[i]] then
            call WC3Poc_UiDisplay(p, WC3PocWorldContextPage[i], false)
        endif
        if site <= 0 and target != null and GetOwningPlayer(target) == p then
            if WC3Poc_UsesBerth(target) then
                set WC3PocWorldSelectedShip[i] = target
                call WC3Poc_StarterSelectionLead(p, i, target)
            elseif IsUnitType(target, UNIT_TYPE_HERO) and WC3Poc_PortVisitorValid(target) then
                set WC3PocWorldSelectedHero[i] = target
                call WC3Poc_StarterCaptainLead(p, i, target)
            endif
        endif
    endif
    set target = null
    set p = null
endfunction

function WC3Poc_WorldUpdatePrompt takes nothing returns nothing
    local integer i = 0
    local player p = null
    local unit actor = null
    local integer site = 0
    local string label = ""
    if WC3PocWorldPrompt == null or not WC3PocWorldLive then
        return
    endif
    loop
        exitwhen i >= 12
        set p = Player(i)
        set actor = WC3PocCivicWoodActor[i]
        set label = ""
        if WC3PocCivicSelectionCount[i] == 1 and actor != null then
            set site = WC3Poc_WorldSiteAt(actor)
            if site > 0 then
                set label = WC3PocWorldName[site]
            elseif WC3Poc_OldClueForHero(p, i, actor) > 0 then
                set label = "Reply here"
            elseif WC3Poc_WorldHelmSlot(p, i, actor) > 0 then
                set label = "This ship"
            elseif WC3Poc_WorldCompanySlot(p, i, actor) > 0 then
                set label = "This company"
            endif
        endif
        // Snapshot the actor offered by this label on every peer. A click
        // arriving before the next refresh must not open a different actor.
        set WC3PocWorldPromptActor[i] = null
        if label != "" then
            set WC3PocWorldPromptActor[i] = actor
        endif
        if GetLocalPlayer() == p then
            if label != "" then
                call BlzFrameSetText(WC3PocWorldPrompt, label)
            endif
            call BlzFrameSetVisible(WC3PocWorldPrompt, label != "")
        endif
        set i = i + 1
    endloop
    set actor = null
    set p = null
endfunction

function WC3Poc_WorldPromptClick takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer site = 0
    local unit traveler = null
    local integer reply = 0
    if i >= 0 and i < 12 and WC3PocWorldLive and WC3PocCivicSelectionCount[i] == 1 and WC3PocWorldPromptActor[i] != null and WC3PocWorldPromptActor[i] == WC3PocCivicWoodActor[i] and BlzGetTriggerFrame() == WC3PocWorldPrompt then
        set site = WC3Poc_WorldSiteAt(WC3PocCivicWoodActor[i])
        if site > 0 then
            set traveler = WC3Poc_WorldSelectActor(p, site)
            if not WC3Poc_WorldOpen(p, site, traveler) then
                if WC3PocWorldRole[site] == WC3PocWorldOutfitter then
                    call WC3Poc_Say(p, "Bring your captain ashore to the outfitter to buy or enlarge a backpack.")
                else
                    call WC3Poc_Say(p, "Bring your captain or the assigned ship to this location first.")
                endif
            endif
        else
            set reply = WC3Poc_OldClueForHero(p, i, WC3PocCivicWoodActor[i])
            if reply > 0 then
                call WC3Poc_OldClueShow(p, i, reply)
            elseif not WC3Poc_WorldHelmOpen(p, i, WC3PocCivicWoodActor[i]) then
                call WC3Poc_WorldCompanyOpen(p, i, WC3PocCivicWoodActor[i])
            endif
        endif
    endif
    set traveler = null
    set p = null
endfunction

// Art bindings are private package inputs. No authoritative building capture
// rules are installed on these scenery-skinned service anchors.
function WC3Poc_WorldPlace takes integer port, integer role, real x, real y, real facing, string label returns nothing
    local unit contact = null
    local integer slot = 0
    local integer art = WC3PocWorldSkin[role]
    local boolean fallback = false
    if role == WC3PocWorldQuest then
        set art = WC3PocWorldNpcSkin[port]
    endif
    // An art-free compatibility build keeps the original world unchanged.
    if art == 0 then
        return
    endif
    set contact = BlzCreateUnitWithSkin(Player(PLAYER_NEUTRAL_PASSIVE), 'nvil', x, y, facing, art)
    if contact != null and (GetUnitTypeId(contact) != 'nvil' or BlzGetUnitSkin(contact) != art) then
        call RemoveUnit(contact)
        set contact = null
    endif
    // A rejected skin may not remove a real town service. Use a named
    // neutral attendant at the same audited position, not a global menu.
    if contact == null then
        set contact = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'nvil', x, y, facing)
        set fallback = true
    endif
    if contact != null and GetUnitTypeId(contact) == 'nvil' then
        call SetUnitPathing(contact, false)
        call SetUnitInvulnerable(contact, true)
        call PauseUnit(contact, true)
        call BlzSetUnitName(contact, label)
        set slot = WC3Poc_WorldRegister(contact, port, role, label)
        if slot > 0 then
            if role == WC3PocWorldQuest then
                set WC3PocQuestNpcUnit[port] = contact
            endif
            if fallback then
                set WC3PocWorldFallbackSites = WC3PocWorldFallbackSites + 1
            endif
        endif
    endif
    if slot == 0 and contact != null then
        call RemoveUnit(contact)
    endif
    set contact = null
endfunction

function WC3Poc_WorldAttachYard takes integer port returns nothing
    local integer site = 0
    local unit yard = WC3PocOriginalYard[port]
    if yard != null and GetUnitTypeId(yard) == 'h00Y' then
        set site = WC3Poc_WorldRegister(yard, port, WC3PocWorldYard, GetUnitName(yard))
    endif
    set yard = null
endfunction

function WC3Poc_WorldPlaceSites takes nothing returns nothing
    // @WORLD_SERVICE_ART@
    // @WORLD_SERVICE_SITE_CATALOG@
endfunction

// Cosmetic sites follow their real public ledger. Never use an effect
// handle as authority or to establish a footing/pathing obstruction.
function WC3Poc_WorldLandmarks takes nothing returns nothing
    if WC3PocWorldLandmarkArt then
        if WC3PocWorldLandmark[0] == null and WC3PocGranaryStorage[1] > 0 then
            set WC3PocWorldLandmark[0] = AddSpecialEffect("war3mapImported\\HarborTrials\\pearl_river_granary.mdx", -5924., -7124.)
        endif
        if WC3PocWorldLandmark[1] == null and WC3PocCivilianSignalWatch[1] then
            set WC3PocWorldLandmark[1] = AddSpecialEffect("war3mapImported\\HarborTrials\\night_register_signal_station.mdx", -6084., -7124.)
        endif
        if WC3PocWorldLandmark[2] == null and WC3PocCivilianSignalWatch[2] then
            set WC3PocWorldLandmark[2] = AddSpecialEffect("war3mapImported\\HarborTrials\\night_register_signal_station.mdx", -820., -7812.)
            if WC3PocWorldLandmark[2] != null then
                call BlzSetSpecialEffectYaw(WC3PocWorldLandmark[2], 1.570796)
            endif
        endif
    endif
endfunction

function WC3Poc_WorldHasSites takes integer expected, integer count returns boolean
    return expected > 0 and count > 0 and count <= expected
endfunction

function WC3Poc_WorldServicesInit takes nothing returns nothing
    local integer i = 0
    local trigger pick = CreateTrigger()
    local trigger use = CreateTrigger()
    local trigger yardOrders = CreateTrigger()
    local trigger starterOrders = CreateTrigger()
    set WC3PocWorldObject = InitHashtable()
    call WC3Poc_WorldPlaceSites()
    // Partial registration must not disable unrelated ports. Only registered
    // sites can drive the exact location and visitor checks.
    set WC3PocWorldLive = WC3Poc_WorldHasSites(WC3PocWorldExpected, WC3PocWorldCount)
    set WC3PocQuestNpcReady = WC3PocWorldLive
    if WC3PocWorldLive then
        call TimerStart(CreateTimer(), 1., true, function WC3Poc_StarterArrivalTick)
    endif
    if WC3PocWorldLandmarkArt then
        call TimerStart(CreateTimer(), 2., true, function WC3Poc_WorldLandmarks)
    endif
    set WC3PocWorldRouteHook = CreateTrigger()
    call TriggerAddAction(WC3PocWorldRouteHook, function WC3Poc_WorldRoute)
    if WC3PocUiHeading != null and use != null then
        set WC3PocWorldPrompt = BlzCreateFrame("ScriptDialogButton", BlzGetOriginFrame(ORIGIN_FRAME_GAME_UI, 0), 0, 98)
    endif
    if WC3PocWorldPrompt != null then
        call BlzFrameSetAbsPoint(WC3PocWorldPrompt, FRAMEPOINT_BOTTOM, 0.413, 0.159)
        call BlzFrameSetSize(WC3PocWorldPrompt, 0.19, 0.034)
        call BlzFrameSetVisible(WC3PocWorldPrompt, false)
        if BlzTriggerRegisterFrameEvent(use, WC3PocWorldPrompt, FRAMEEVENT_CONTROL_CLICK) != null and TriggerAddAction(use, function WC3Poc_WorldPromptClick) != null then
            call TimerStart(CreateTimer(), 0.25, true, function WC3Poc_WorldUpdatePrompt)
        else
            call BlzDestroyFrame(WC3PocWorldPrompt)
            set WC3PocWorldPrompt = null
        endif
    endif
    if WC3PocWorldPrompt == null and use != null then
        call DestroyTrigger(use)
    endif
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            set WC3PocWorldContextPage[i] = DialogCreate()
            call TriggerRegisterPlayerUnitEvent(pick, Player(i), EVENT_PLAYER_UNIT_SELECTED, null)
            call TriggerRegisterPlayerUnitEvent(yardOrders, Player(i), EVENT_PLAYER_UNIT_ISSUED_TARGET_ORDER, null)
            call TriggerRegisterPlayerUnitEvent(starterOrders, Player(i), EVENT_PLAYER_UNIT_SPELL_EFFECT, null)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(pick, function WC3Poc_WorldSelect)
    call TriggerAddAction(yardOrders, function WC3Poc_WorldServiceOrder)
    call TriggerAddAction(starterOrders, function WC3Poc_StarterHullCast)
    set starterOrders = null
    set yardOrders = null
    set pick = null
    set use = null
endfunction
