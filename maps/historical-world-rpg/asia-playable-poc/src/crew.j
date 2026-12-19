function WC3Poc_CrewAlive takes unit u, player p returns boolean
    return u != null and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_DEAD)
endfunction

function WC3Poc_CrewRecruit takes player p, integer n, integer key returns nothing
    local integer port = WC3PocCrewPort[n]
    local unit u = null
    if WC3PocCrewUnit[key] != null then
        call WC3Poc_Say(p, "Already recruited. A fallen companion cannot be bought twice.")
    elseif WC3Poc_FindPortMatching(p, null, port) == 0 or WC3PocPortRespect[GetPlayerId(p)*32+port] < WC3PocCrewRespect[n] then
        call WC3Poc_Say(p, "Recruit at " + WC3PocPortName[port] + " with " + I2S(WC3PocCrewRespect[n]) + " standing.")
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

function WC3Poc_CrewEquip takes player p, integer n, integer key, integer setId, boolean coat returns nothing
    local unit u = WC3PocCrewUnit[key]
    local integer port = WC3PocCrewPort[n]
    local integer oldCoat = WC3PocCrewCoat[key]
    local integer oldKit = WC3PocCrewKit[key]
    local integer newCoat = oldCoat
    local integer newKit = oldKit
    local integer deltaStr = 0
    local integer deltaAgi = 0
    if not WC3Poc_CrewAlive(u, p) or WC3Poc_FindPortMatching(p, u, port) == 0 then
        call WC3Poc_Say(p, "Bring your living companion to their recruitment port to equip.")
    elseif (coat and oldCoat == setId) or (not coat and oldKit == setId) then
        call WC3Poc_Say(p, "That piece is already equipped.")
    elseif GetHeroLevel(u) < WC3PocCrewMinLevel or WC3PocPortRespect[GetPlayerId(p)*32+port] < WC3PocCrewRespect[n] then
        call WC3Poc_Say(p, "Equipment requires hero level 2 and local recruitment standing.")
    elseif not WC3Poc_StoryCost(p, WC3PocEquipmentGold[setId], WC3PocEquipmentLumber[setId]) then
        call WC3Poc_Say(p, "Equipment costs " + I2S(WC3PocEquipmentGold[setId]) + " gold and " + I2S(WC3PocEquipmentLumber[setId]) + " lumber.")
    else
        if coat then
            set newCoat = setId
        else
            set newKit = setId
        endif
        if oldCoat == 1 then
            set deltaStr = deltaStr - WC3PocEquipmentPiece[oldCoat]
        elseif oldCoat == 2 then
            set deltaAgi = deltaAgi - WC3PocEquipmentPiece[oldCoat]
        endif
        if oldKit == 1 then
            set deltaStr = deltaStr - WC3PocEquipmentPiece[oldKit]
        elseif oldKit == 2 then
            set deltaAgi = deltaAgi - WC3PocEquipmentPiece[oldKit]
        endif
        if oldCoat == oldKit and oldCoat == 1 then
            set deltaStr = deltaStr - WC3PocEquipmentPair[oldCoat]
        elseif oldCoat == oldKit and oldCoat == 2 then
            set deltaAgi = deltaAgi - WC3PocEquipmentPair[oldCoat]
        endif
        if newCoat == 1 then
            set deltaStr = deltaStr + WC3PocEquipmentPiece[newCoat]
        elseif newCoat == 2 then
            set deltaAgi = deltaAgi + WC3PocEquipmentPiece[newCoat]
        endif
        if newKit == 1 then
            set deltaStr = deltaStr + WC3PocEquipmentPiece[newKit]
        elseif newKit == 2 then
            set deltaAgi = deltaAgi + WC3PocEquipmentPiece[newKit]
        endif
        if newCoat == newKit and newCoat == 1 then
            set deltaStr = deltaStr + WC3PocEquipmentPair[newCoat]
        elseif newCoat == newKit and newCoat == 2 then
            set deltaAgi = deltaAgi + WC3PocEquipmentPair[newCoat]
        endif
        call SetHeroStr(u, GetHeroStr(u, false) + deltaStr, true)
        call SetHeroAgi(u, GetHeroAgi(u, false) + deltaAgi, true)
        set WC3PocCrewCoat[key] = newCoat
        set WC3PocCrewKit[key] = newKit
        call WC3Poc_Say(p, "Equipped. Set codes: 1 = Marine (+STR), 2 = Pilot (+AGI); matching pair grants +3 extra.")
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
        call WC3Poc_Say(p, "-crew recruit N | -crew coat N 1/2 | -crew kit N 1/2. Marine set: STR; Pilot set: AGI. Pieces replace the occupied slot. -crew request N / finish N / oath N.")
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
