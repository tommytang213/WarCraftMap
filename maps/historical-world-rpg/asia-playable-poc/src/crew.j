function WC3Poc_CrewAlive takes unit u, player p returns boolean
    return u != null and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_DEAD)
endfunction

// Recruitment and recovery belong to the local muster and its exact visitor, not any
// remote player unit that happens to stand in a different companion's town.
function WC3Poc_CrewRecruitVisitor takes player p, integer i, integer home returns unit
    local integer site = 0
    local unit prior = WC3PocPortVisitor[i]
    local unit visitor = null
    if home <= 0 or i != GetPlayerId(p) then
        set prior = null
        return null
    endif
    if WC3PocWorldLive then
        set site = WC3PocWorldBoundSite[i]
        if site > 0 and WC3PocWorldRole[site] == WC3PocWorldMuster and WC3PocWorldPort[site] == home and WC3PocWorldBoundVessel[i] == null and WC3PocWorldBoundCompany[i] == null and WC3PocWorldBoundActor[i] != null and WC3Poc_LocalPort(p) == home and WC3PocPortVisitor[i] == WC3PocWorldBoundActor[i] then
            set visitor = WC3PocWorldBoundActor[i]
        endif
    elseif WC3Poc_FindPortMatching(p, null, home) == home then
        set visitor = WC3PocPortVisitor[i]
    endif
    set WC3PocPortVisitor[i] = prior
    set prior = null
    return visitor
endfunction

function WC3Poc_CrewRecruit takes player p, integer n, integer key returns nothing
    local integer port = WC3PocCrewPort[n]
    local integer i = GetPlayerId(p)
    local integer site = WC3PocWorldBoundSite[i]
    local unit u = null
    if WC3PocWorldLive and (site <= 0 or WC3PocWorldRole[site] != WC3PocWorldMuster or WC3PocWorldPort[site] != port or WC3PocWorldBoundActor[i] == null or WC3Poc_LocalPort(p) != port) then
        call WC3Poc_Say(p, "Recruit at " + WC3PocPortName[port] + " with " + I2S(WC3PocCrewRespect[n]) + " standing.")
        return
    endif
    if WC3PocCrewUnit[key] != null then
        call WC3Poc_Say(p, "Already recruited. A fallen companion cannot be bought twice.")
    elseif WC3Poc_FindPortMatching(p, null, port) == 0 or WC3PocPortRespect[GetPlayerId(p)*32+port] < WC3PocCrewRespect[n] then
        call WC3Poc_Say(p, "Recruit at " + WC3PocPortName[port] + " with " + I2S(WC3PocCrewRespect[n]) + " standing.")
    elseif not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, port))
    elseif not WC3Poc_StoryCost(p, WC3PocCrewGold[n], WC3PocCrewLumber[n]) then
        call WC3Poc_Say(p, "Insufficient supplies for recruitment.")
    else
        set u = CreateUnit(p, WC3PocCrewType[n], WC3PocCrewLandX[n], WC3PocCrewLandY[n], 270.0)
        if u == null or not IsUnitType(u, UNIT_TYPE_HERO) then
            if u != null then
                call RemoveUnit(u)
            endif
            if WC3Poc_StoryCost(p, -WC3PocCrewGold[n], -WC3PocCrewLumber[n]) then
                call WC3Poc_Say(p, "Recruit unavailable on this map; supplies refunded.")
            endif
        else
            call BlzSetHeroProperName(u, WC3PocCrewName[n])
            set WC3PocCrewUnit[key] = u
            call WC3Poc_Say(p, "Recruited " + WC3PocCrewName[n] + ". You can command multiple companions.")
        endif
    endif
    set u = null
endfunction

function WC3Poc_GearStat takes integer coat, integer kit, integer setId returns integer
    local integer bonus = 0
    if coat == setId then
        set bonus = bonus + WC3PocEquipmentPiece[setId]
    endif
    if kit == setId then
        set bonus = bonus + WC3PocEquipmentPiece[setId]
        if coat == kit then
            set bonus = bonus + WC3PocEquipmentPair[setId]
        endif
    endif
    return bonus
endfunction

function WC3Poc_GearKey takes integer key, integer setId, boolean coat returns integer
    if coat then
        return key * 4 + setId - 1
    endif
    return key * 4 + setId + 1
endfunction

function WC3Poc_GearCompare takes player p, integer key returns nothing
    local integer coat = WC3PocCrewCoat[key]
    local integer kit = WC3PocCrewKit[key]
    local integer id = 1
    local string name = ""
    local string coatOwned = ""
    local string kitOwned = ""
    if not WC3Poc_CrewAlive(WC3PocCrewUnit[key], p) then
        call WC3Poc_Say(p, "Comparison is available for your living recruited companion.")
        return
    endif
    call WC3Poc_Say(p, "Current gear alone grants STR +" + I2S(WC3Poc_GearStat(coat, kit, 1)) + ", AGI +" + I2S(WC3Poc_GearStat(coat, kit, 2)) + ". Candidate totals include matching pairs.")
    loop
        exitwhen id > 2
        if id == 1 then
            set name = "Marine, 1"
        else
            set name = "Pilot, 2"
        endif
        set coatOwned = I2S(WC3PocEquipmentGold[id]) + "g / " + I2S(WC3PocEquipmentLumber[id]) + " lumber"
        set kitOwned = coatOwned
        if WC3PocCrewGearOwned[WC3Poc_GearKey(key, id, true)] then
            set coatOwned = "owned"
        endif
        if WC3PocCrewGearOwned[WC3Poc_GearKey(key, id, false)] then
            set kitOwned = "owned"
        endif
        call WC3Poc_Say(p, name + ": coat (" + coatOwned + ") -> STR +" + I2S(WC3Poc_GearStat(id, kit, 1)) + " / AGI +" + I2S(WC3Poc_GearStat(id, kit, 2)) + "; kit (" + kitOwned + ") -> STR +" + I2S(WC3Poc_GearStat(coat, id, 1)) + " / AGI +" + I2S(WC3Poc_GearStat(coat, id, 2)) + ".")
        set id = id + 1
    endloop
endfunction

function WC3Poc_CrewEquip takes player p, integer n, integer key, integer setId, boolean coat returns nothing
    local unit u = WC3PocCrewUnit[key]
    local integer port = WC3PocCrewPort[n]
    local integer oldCoat = WC3PocCrewCoat[key]
    local integer oldKit = WC3PocCrewKit[key]
    local integer newCoat = oldCoat
    local integer newKit = oldKit
    local integer owned = WC3Poc_GearKey(key, setId, coat)
    if not WC3Poc_CrewAlive(u, p) or WC3Poc_FindPortMatching(p, u, port) == 0 then
        call WC3Poc_Say(p, "Bring your living companion to their recruitment port to change gear.")
    elseif not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, WC3Poc_MarketClosedMessage(p, port))
    elseif (coat and oldCoat == setId) or (not coat and oldKit == setId) then
        call WC3Poc_Say(p, "That slot does not need changing.")
    elseif setId != 0 and not WC3PocCrewGearOwned[owned] and (GetHeroLevel(u) < WC3PocCrewMinLevel or WC3PocPortRespect[GetPlayerId(p)*32+port] < WC3PocCrewRespect[n]) then
        call WC3Poc_Say(p, "New equipment requires hero level 2 and local recruitment standing.")
    elseif setId != 0 and not WC3PocCrewGearOwned[owned] and not WC3Poc_StoryCost(p, WC3PocEquipmentGold[setId], WC3PocEquipmentLumber[setId]) then
        call WC3Poc_Say(p, "Equipment costs " + I2S(WC3PocEquipmentGold[setId]) + " gold and " + I2S(WC3PocEquipmentLumber[setId]) + " lumber.")
    else
        if setId != 0 then
            set WC3PocCrewGearOwned[owned] = true
        endif
        if coat then
            set newCoat = setId
        else
            set newKit = setId
        endif
        call SetHeroStr(u, GetHeroStr(u, false) + WC3Poc_GearStat(newCoat, newKit, 1) - WC3Poc_GearStat(oldCoat, oldKit, 1), true)
        call SetHeroAgi(u, GetHeroAgi(u, false) + WC3Poc_GearStat(newCoat, newKit, 2) - WC3Poc_GearStat(oldCoat, oldKit, 2), true)
        set WC3PocCrewCoat[key] = newCoat
        set WC3PocCrewKit[key] = newKit
        call WC3Poc_Say(p, "Gear changed. The replaced piece stays in the companion's wardrobe.")
    endif
    set u = null
endfunction

function WC3Poc_CrewCommand takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local string s = GetEventPlayerChatString()
    local integer n = 1
    local integer key = 0
    local string id = ""
    if s == "-crew" then
        call WC3Poc_Say(p, "-crew recruit N | -crew coat N 0/1/2 | -crew kit N 0/1/2 | -crew gear N. Marine set: STR; Pilot set: AGI. 0 removes a piece without losing it. -crew request N / finish N / oath N.")
    endif
    loop
        exitwhen n > WC3PocCrewCount
        set key = GetPlayerId(p)*8+n
        set id = I2S(n)
        if s == "-crew" then
            if WC3PocCrewUnit[key] == null then
                call WC3Poc_Say(p, id + ". " + WC3PocCrewName[n] + ": " + WC3PocPortName[WC3PocCrewPort[n]] + ", standing " + I2S(WC3PocCrewRespect[n]) + ", " + I2S(WC3PocCrewGold[n]) + " gold / " + I2S(WC3PocCrewLumber[n]) + " lumber.")
            else
                call WC3Poc_Say(p, id + ". " + WC3PocCrewName[n] + " recruited; coat / kit: " + I2S(WC3PocCrewCoat[key]) + " / " + I2S(WC3PocCrewKit[key]) + " | " + WC3Poc_CrewBondLabel(key) + " " + I2S(WC3PocCrewTrust[key]) + "/8")
            endif
        elseif s == "-crew recruit " + id then
            call WC3Poc_CrewRecruit(p, n, key)
        elseif s == "-crew gear " + id then
            call WC3Poc_GearCompare(p, key)
        elseif s == "-crew coat " + id + " 0" then
            call WC3Poc_CrewEquip(p, n, key, 0, true)
        elseif s == "-crew kit " + id + " 0" then
            call WC3Poc_CrewEquip(p, n, key, 0, false)
        elseif s == "-crew coat " + id + " 1" then
            call WC3Poc_CrewEquip(p, n, key, 1, true)
        elseif s == "-crew coat " + id + " 2" then
            call WC3Poc_CrewEquip(p, n, key, 2, true)
        elseif s == "-crew kit " + id + " 1" then
            call WC3Poc_CrewEquip(p, n, key, 1, false)
        elseif s == "-crew kit " + id + " 2" then
            call WC3Poc_CrewEquip(p, n, key, 2, false)
        endif
        set n = n + 1
    endloop
    set p = null
endfunction

function WC3Poc_CrewInit takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    // @CREW_CATALOG@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(t, Player(i), "-crew", false)
        endif
        set i = i+1
    endloop
    call TriggerAddAction(t, function WC3Poc_CrewCommand)
    set t = null
endfunction
