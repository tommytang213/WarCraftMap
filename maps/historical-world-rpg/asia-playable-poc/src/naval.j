function WC3Poc_ShipName takes integer hullClass returns string
    if hullClass == 1 then
        return "Coastal Packet"
    elseif hullClass == 3 then
        return "Ocean Merchant Junk"
    endif
    return "Harbor Escort"
endfunction

function WC3Poc_Shipyard takes integer port, integer hullClass returns boolean
    if hullClass == 1 then
        return port == 1 or port == 2 or port == 4 or port == 5 or port == 7 or port == 8 or port == 9 or port == 10
    elseif hullClass == 3 then
        return port == 2 or port == 8 or port == 9
    endif
    return port == 1 or port == 2 or port == 4 or port == 6 or port == 8 or port == 9 or port == 11
endfunction

// Slot 7 is an exact service handle, never commissioned, rented, renamed,
// promoted or used as a second cargo ledger.
function WC3Poc_OriginalShipAtBerth takes player p, unit u, integer port returns boolean
    return port > 0 and port <= WC3PocPortCount and u != null and GetOwningPlayer(u) == p and WC3Poc_PortVisitorValid(u) and WC3Poc_UsesBerth(u) and not LoadBoolean(WC3PocOriginalHullCustody, GetHandleId(u), 0) and not IsTerrainPathable(GetUnitX(u), GetUnitY(u), PATHING_TYPE_FLOATABILITY) and WC3Poc_PortDistance(u, port, true) <= 14400.0 and WC3Poc_PoliticalTradeOpen(p, port)
endfunction

function WC3Poc_OriginalShipDock takes player p, unit exact, integer expectedPort returns boolean
    local integer i = GetPlayerId(p)
    local integer other = 0
    local integer slot = 0
    local integer convoy = 0
    if i < 0 or i >= 12 or not WC3Poc_OriginalShipAtBerth(p, exact, expectedPort) then
        return false
    endif
    loop
        exitwhen other >= 12
        set slot = 1
        loop
            exitwhen slot > 7
            if WC3PocShip[other * 8 + slot] == exact and (slot != 7 or other != i) then
                return false
            endif
            set slot = slot + 1
        endloop
        set other = other + 1
    endloop
    set convoy = WC3PocEscortAssignment[i]
    if WC3PocShip[i * 8 + 7] != exact and ((WC3PocPatrolPort[i] != 0 and WC3PocPatrolShip[i] == i * 8 + 7) or (convoy > 0 and WC3PocImportEscortKey[convoy] == i * 8 + 7)) then
        return false
    endif
    call SaveBoolean(WC3PocOriginalHullCustody, GetHandleId(exact), 1, true)
    set WC3PocShip[i * 8 + 7] = exact
    set WC3PocShipSelected[i] = i * 8 + 7
    return true
endfunction

function WC3Poc_OriginalShipChanged takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer i = GetPlayerId(GetChangingUnitPrevOwner())
    local integer key = i * 8 + 7
    if i >= 0 and i < 12 and u != null and WC3Poc_UsesBerth(u) then
        call SaveBoolean(WC3PocOriginalHullCustody, GetHandleId(u), 0, true)
        if WC3PocShip[key] == u then
            set WC3PocShip[key] = null
            if WC3PocShipSelected[i] == key then
                set WC3PocShipSelected[i] = 0
            endif
        endif
        if LoadBoolean(WC3PocOriginalHullCustody, GetHandleId(u), 1) then
            if WC3PocPreferredCarrier[i] == u then
                set WC3PocPreferredCarrier[i] = null
            endif
            if WC3PocDispatchCarrier[i] == u then
                // The shared dispatch tick closes it without a return or payout.
                set WC3PocDispatchCarrier[i] = null
            endif
            if WC3PocCarrier[i] == u then
                call WC3Poc_DropCargo(Player(i))
            endif
        endif
    endif
    set u = null
endfunction

function WC3Poc_FindFreeShip takes player p returns integer
    local integer i = GetPlayerId(p)
    local integer base = i * 8
    local integer s = 1
    local unit u = null
    loop
        exitwhen s > 6
        set u = WC3PocShip[base + s]
        // Preserve the exact patrol slot until the encounter is cleaned up.
        // Even a removed hull can still have a live enemy/campaign assignment.
        if (WC3PocPatrolPort[i] == 0 or WC3PocPatrolShip[i] != base + s) and (u == null or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or GetOwningPlayer(u) != p) then
            set u = null
            return base + s
        endif
        set s = s + 1
    endloop
    set u = null
    return 0
endfunction

function WC3Poc_VeteranBonus takes integer service returns integer
    if service <= 4 then
        return 3 * service
    endif
    return IMinBJ(18, 8 + service)
endfunction

function WC3Poc_ConvoySpeedBonus takes integer service returns integer
    return 2 * IMinBJ(service, 4)
endfunction

function WC3Poc_VeteranUpdate takes integer key returns nothing
    local unit u = WC3PocShip[key]
    local real speed = WC3PocShipLaunchSpeed[key]
    local integer damage = WC3PocShipLaunchDamage[key]
    if WC3PocShipClass[key] == 1 or WC3PocShipClass[key] == 3 then
        set speed = speed * (1.0 + 0.01 * I2R(WC3Poc_VeteranBonus(WC3PocShipFreight[key])))
        if WC3PocShipClass[key] == 3 then
            if WC3PocShipMerchantFit[key] == 1 then
                set speed = speed - 24.0
            elseif WC3PocShipMerchantFit[key] == 2 then
                set speed = speed + 28.0
            endif
        endif
    else
        set speed = speed * (1.0 + 0.01 * I2R(WC3Poc_ConvoySpeedBonus(WC3PocShipFreight[key])))
        set damage = damage + damage * WC3Poc_VeteranBonus(WC3PocShipXP[key]) / 100
        // Personal hull history stays with the vessel; command training requires its registered captain.
        if GetPlayerId(GetOwningPlayer(u)) == key / 8 then
            set damage = damage + R2I(WC3Poc_EffectiveService(WC3PocSeaDrills[key / 8]) * WC3PocEscortDamagePerService)
        endif
        if WC3PocShipDrilled[key] then
            set damage = damage + 8
        endif
        call BlzSetUnitBaseDamage(u, damage, 0)
    endif
    if WC3PocShipRigged[key] then
        set speed = speed + 35.0
    endif
    call SetUnitMoveSpeed(u, RMinBJ(522.0, speed))
    set u = null
endfunction

function WC3Poc_ShipOwnerChanged takes nothing returns nothing
    local unit hull = GetTriggerUnit()
    local integer i = 0
    local integer key = 0
    if hull == null or GetUnitTypeId(hull) == 0 or GetWidgetLife(hull) <= 0.405 then
        set hull = null
        return
    endif
    loop
        exitwhen i >= 12
        set key = i * 8 + 1
        loop
            exitwhen key > i * 8 + 6
            if WC3PocShip[key] == hull and WC3PocShipClass[key] == 2 then
                call WC3Poc_VeteranUpdate(key)
                set hull = null
                return
            endif
            set key = key + 1
        endloop
        set i = i + 1
    endloop
    set hull = null
endfunction

function WC3Poc_DoctrineSeaAward takes player p, integer winning returns nothing
    local integer i = GetPlayerId(p)
    local integer key = i * 8 + 1
    local unit u = null
    set WC3PocShipXP[winning] = WC3PocShipXP[winning] + 1
    set WC3PocSeaDrills[i] = WC3PocSeaDrills[i] + 1
    loop
        exitwhen key > i * 8 + 6
        set u = WC3PocShip[key]
        if WC3PocShipClass[key] == 2 and u != null and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 then
            call WC3Poc_VeteranUpdate(key)
        endif
        set key = key + 1
    endloop
    set u = null
endfunction

// Register an already owned, eligible vessel. Callers validate capacity and authorization.
function WC3Poc_RegisterShip takes player p, integer key, unit ship, integer hullClass returns nothing
    local integer i = GetPlayerId(p)
    set WC3PocShip[key] = ship
    set WC3PocShipClass[key] = hullClass
    set WC3PocShipVariant[key] = 0
    set WC3PocShipMerchantFit[key] = 0
    set WC3PocShipXP[key] = 0
    set WC3PocShipFreight[key] = 0
    set WC3PocShipLaunchDamage[key] = BlzGetUnitBaseDamage(ship, 0)
    set WC3PocShipLaunchSpeed[key] = GetUnitMoveSpeed(ship)
    set WC3PocShipBraced[key] = false
    set WC3PocShipRigged[key] = false
    set WC3PocShipDrilled[key] = false
    set WC3PocShipSelected[i] = key
    call WC3Poc_VeteranUpdate(key)
    call BlzSetUnitName(ship, WC3Poc_ShipName(hullClass) + " " + I2S(key - i * 8))
endfunction

function WC3Poc_ShipCommission takes player p, integer hullClass returns nothing
    local integer variant = 0
    local integer i = GetPlayerId(p)
    local integer port = WC3Poc_LocalPort(p)
    local integer key = WC3Poc_FindFreeShip(p)
    local integer raw = 'hbot'
    local integer study = 0
    local integer g = 180
    local integer l = 24
    local unit ship = null
    if hullClass == 4 and port == 8 then
        set variant = 4
        set hullClass = 3
    elseif hullClass == 5 and port == 6 then
        set variant = 5
        set hullClass = 2
        set study = 2
    elseif hullClass == 6 and port == 4 then
        set variant = 6
        set hullClass = 2
    elseif hullClass < 1 or hullClass > 3 then
        call WC3Poc_Say(p, "Specialist hulls are offered only at their home yards.")
        return
    endif
    if port == 0 or not WC3Poc_Shipyard(port, hullClass) then
        call WC3Poc_Say(p, "The current harbor cannot commission that class.")
        return
    endif
    if not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "This harbor has closed its shipyard to you. Nothing charged.")
        return
    endif
    if key == 0 then
        call WC3Poc_Say(p, "Your registry is full. Limit: 6 commissioned ships.")
        return
    endif
    if hullClass == 2 then
        set raw = 'hbsh'
        set g = 360
        set l = 46
        if WC3PocPortRespect[i * 32 + port] < 3 then
            call WC3Poc_Say(p, "An escort commission requires at least 3 local trust.")
            return
        endif
    elseif hullClass == 3 then
        set g = 290
        set l = 35
        if WC3PocPortRespect[i * 32 + port] < 6 or WC3PocResearchStage[i] < 2 then
            call WC3Poc_Say(p, "A Merchant Junk needs open yard services, Coastal Pilotage and 6 local trust.")
            return
        endif
    endif
    if variant == 6 then
        if udg_Date[0] < 1665 or WC3PocResearchStage[i] < 3 or not WC3PocBranchStudyDone[i * 32 + 7] or WC3PocPortRespect[i * 32 + port] < 10 or WC3PocSeaDrills[i] < 2 then
            call WC3Poc_Say(p, "The Hangzhou Guardship needs 1665, Dockyard Logistics, the Ryukyu Relay Office, 10 local trust and 2 naval service marks.")
            return
        endif
        set g = 540
        set l = 72
    elseif variant != 0 then
        if WC3PocPortRespect[i * 32 + port] < 7 or (study > 0 and not WC3PocBranchStudyDone[i * 32 + study]) then
            call WC3Poc_Say(p, "This commission needs its listed requirements and 7 local trust.")
            return
        endif
        if variant == 4 then
            set g = 400
            set l = 48
        else
            set g = 410
            set l = 49
        endif
    endif
    if IsTerrainPathable(WC3PocPortBerthX[port], WC3PocPortBerthY[port], PATHING_TYPE_FLOATABILITY) then
        call WC3Poc_Say(p, "The launch berth is blocked. Nothing charged.")
        return
    endif
    if not WC3Poc_StoryCost(p, g, l) then
        call WC3Poc_Say(p, "The yard needs " + I2S(g) + " gold and " + I2S(l) + " lumber. Nothing charged.")
        return
    endif
    set ship = CreateUnit(p, raw, WC3PocPortBerthX[port], WC3PocPortBerthY[port], 270.0)
    if ship == null then
        call WC3Poc_StoryCost(p, -g, -l)
        call WC3Poc_Say(p, "The ship could not be launched. The yard refunded the order.")
        return
    endif
    if hullClass == 3 then
        call BlzSetUnitMaxHP(ship, BlzGetUnitMaxHP(ship) + 120)
        call SetWidgetLife(ship, I2R(BlzGetUnitMaxHP(ship)))
        call SetUnitMoveSpeed(ship, GetUnitMoveSpeed(ship) * 0.80)
    endif
    if variant == 4 then
        call SetUnitMoveSpeed(ship, GetUnitMoveSpeed(ship) * 0.85)
    elseif variant == 5 then
        call SetUnitMoveSpeed(ship, GetUnitMoveSpeed(ship) * 1.13)
        call BlzSetUnitMaxHP(ship, IMaxBJ(1, BlzGetUnitMaxHP(ship) * 85 / 100))
        call SetWidgetLife(ship, I2R(BlzGetUnitMaxHP(ship)))
    elseif variant == 6 then
        // Slower station ship; the baseline is captured only after yard work.
        call SetUnitMoveSpeed(ship, GetUnitMoveSpeed(ship) * 0.78)
        call BlzSetUnitMaxHP(ship, BlzGetUnitMaxHP(ship) * 130 / 100)
        call SetWidgetLife(ship, I2R(BlzGetUnitMaxHP(ship)))
        call BlzSetUnitBaseDamage(ship, BlzGetUnitBaseDamage(ship, 0) + 8, 0)
    endif
    call WC3Poc_RegisterShip(p, key, ship, hullClass)
    set WC3PocShipVariant[key] = variant
    if variant == 4 then
        call BlzSetUnitName(ship, "Manila Provision Junk " + I2S(key - i * 8))
    elseif variant == 5 then
        call BlzSetUnitName(ship, "Ryukyu Signal Cutter " + I2S(key - i * 8))
    elseif variant == 6 then
        call BlzSetUnitName(ship, "Hangzhou Guardship " + I2S(key - i * 8))
    endif
    call WC3Poc_Say(p, "Launched " + GetUnitName(ship) + ". Select that ship to open its own orders.")
    set ship = null
endfunction

function WC3Poc_VeteranFreight takes player p, unit u returns nothing
    local integer base = GetPlayerId(p) * 8
    local integer key = base + 1
    loop
        exitwhen key > base + 6
        if WC3PocShip[key] == u and (WC3PocShipClass[key] == 1 or WC3PocShipClass[key] == 3) and GetOwningPlayer(u) == p then
            set WC3PocShipFreight[key] = WC3PocShipFreight[key] + 1
            call WC3Poc_VeteranUpdate(key)
            call WC3Poc_Say(p, GetUnitName(u) + " gained navigation experience.")
            return
        endif
        set key = key + 1
    endloop
endfunction

// Validated convoy settlement calls this before releasing the exact assignment.
function WC3Poc_ConvoyService takes player p, integer key, unit escort returns nothing
    local integer base = GetPlayerId(p) * 8
    if key > base and key <= base + 6 and escort != null and WC3PocShip[key] == escort and WC3PocShipClass[key] == 2 and GetOwningPlayer(escort) == p and GetUnitTypeId(escort) != 0 and GetWidgetLife(escort) > 0.405 then
        set WC3PocShipFreight[key] = WC3PocShipFreight[key] + 1
        call WC3Poc_VeteranUpdate(key)
    endif
endfunction

function WC3Poc_InstallBracing takes integer key returns nothing
    local unit u = WC3PocShip[key]
    set WC3PocShipBraced[key] = true
    call BlzSetUnitMaxHP(u, BlzGetUnitMaxHP(u) + 150)
    call BlzSetUnitArmor(u, BlzGetUnitArmor(u) + 1.5)
    set u = null
endfunction

function WC3Poc_InstallRig takes integer key returns nothing
    set WC3PocShipRigged[key] = true
    call WC3Poc_VeteranUpdate(key)
endfunction

function WC3Poc_InstallDeepHold takes integer key returns nothing
    set WC3PocShipMerchantFit[key] = 1
    call WC3Poc_VeteranUpdate(key)
endfunction

function WC3Poc_HavenRig takes player p, integer i returns nothing
    local integer port = WC3PocHavenPort[i]
    local integer key = WC3PocShipSelected[i]
    local unit escort = WC3PocShip[key]
    local integer timber = port * 16 + 6
    if not WC3Poc_HavenMemberAt(p, i, port) then
        call WC3Poc_Say(p, "Rigging requires an active berth in this haven.")
    elseif key <= i * 8 or key > i * 8 + 6 or WC3PocShipClass[key] != 2 or escort == null or GetUnitTypeId(escort) == 0 or GetOwningPlayer(escort) != p or GetWidgetLife(escort) <= 0.405 or IsUnitHidden(escort) or IsUnitLoaded(escort) or WC3Poc_FindPortMatching(p, escort, port) != port then
        call WC3Poc_Say(p, "Bring your selected, living Escort to the haven berth.")
    elseif WC3Poc_ShipAssigned(i, key, escort) then
        call WC3Poc_Say(p, "Finish this Escort's current mission before fitting new rigging.")
    elseif WC3PocShipRigged[key] then
        call WC3Poc_Say(p, "This Escort already has upgraded rigging. Nothing charged.")
    elseif WC3PocMarketOffer[timber] >= 2 and WC3Poc_StoryCost(p, 85, 0) then
        set WC3PocMarketOffer[timber] = WC3PocMarketOffer[timber] - 2
        call WC3Poc_InstallRig(key)
        call WC3Poc_Say(p, "Haven rig fitted: the same +35 speed as standard rigging, up to the game cap.")
    else
        call WC3Poc_Say(p, "Haven rigging needs 85 gold and 2 lots of local hardwood.")
    endif
    set escort = null
endfunction

// Original I06O investments raise the exact native yard's A07N level.
function WC3Poc_OriginalYardRepairDiscount takes player p, integer port returns integer
    local integer level = 0
    local unit yard = null
    if port <= 0 or port > WC3PocPortCount then
        return 0
    endif
    set yard = WC3PocOriginalYard[port]
    if WC3Poc_OriginalYardAccess(p, port, yard) then
        set level = GetUnitAbilityLevel(yard, 'A07N')
    endif
    set yard = null
    if level >= 6 then
        return 2
    elseif level >= 3 then
        return 1
    endif
    return 0
endfunction

function WC3Poc_DockWorkGold takes player p, integer port, integer fitting, integer missing returns integer
    if fitting == 5 then
        if WC3Poc_CoastalHonor(p, 4, port) then
            return 93
        endif
        return 105
    endif
    if WC3Poc_CoastalHonor(p, 5, port) then
        return 4 + (missing + 19) / 20
    endif
    return 8 + (missing + 19) / 20 - WC3Poc_OriginalYardRepairDiscount(p, port)
endfunction

function WC3Poc_Refit takes player p, integer kind returns nothing
    local integer i = GetPlayerId(p)
    local integer key = WC3PocShipSelected[i]
    local unit u = WC3PocShip[key]
    local integer port = 0
    local integer missing = 0
    if key == 0 or u == null or GetWidgetLife(u) <= 0.405 or GetOwningPlayer(u) != p then
        call WC3Poc_Say(p, "Choose a living ship from your registry.")
        set u = null
        return
    endif
    set port = WC3Poc_FindPort(p, u)
    if key == i * 8 + 7 and kind != 4 then
        call WC3Poc_Say(p, "Original hulls keep their native fittings. Only paid repairs are offered here.")
    elseif key == i * 8 + 7 and (not WC3Poc_OriginalShipAtBerth(p, u, port) or GetUnitCurrentOrder(u) != 0 or LoadInteger(WC3PocRecentCombat, GetHandleId(u), 0) > WC3PocRecoveryClock or (WC3PocDispatchActive[i] > 0 and WC3PocDispatchCarrier[i] == u)) then
        call WC3Poc_Say(p, "Stop the original ship at its open berth, out of combat and off bonded freight, before repairing.")
    elseif port == 0 or ((key != i * 8 + 7 or not WC3Poc_Shipyard(port, 1)) and not WC3Poc_Shipyard(port, WC3PocShipClass[key])) then
        call WC3Poc_Say(p, "Bring your selected ship to a yard that supports this class.")
    elseif not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "This harbor has closed its shipyard to you. Nothing charged.")
    elseif WC3Poc_ShipAssigned(i, key, u) then
        call WC3Poc_Say(p, "The assigned Escort cannot refit or repair until its sortie ends.")
    elseif kind == 1 and not WC3PocShipBraced[key] then
        if WC3Poc_SponsorRefitCost(p, 1, 95, 18) then
            call WC3Poc_InstallBracing(key)
            call WC3Poc_Say(p, "Hull braced: +150 max health and +1.5 armor. Repairs are separate.")
        else
            call WC3Poc_Say(p, "Hull bracing requires 95 gold and 18 lumber before an eligible country discount.")
        endif
    elseif kind == 2 and not WC3PocShipRigged[key] then
        if WC3Poc_SponsorRefitCost(p, 2, 65, 9) then
            call WC3Poc_InstallRig(key)
            call WC3Poc_Say(p, "New rig set: +35 movement speed, up to the game cap.")
        else
            call WC3Poc_Say(p, "Rigging requires 65 gold and 9 lumber before an eligible country discount.")
        endif
    elseif kind == 3 and not WC3PocShipDrilled[key] then
        if WC3PocShipClass[key] != 2 or WC3PocShipXP[key] < 1 then
            call WC3Poc_Say(p, "Broadside drill requires an Escort that has defeated a harbor raider.")
        elseif WC3Poc_SponsorRefitCost(p, 3, 110, 12) then
            set WC3PocShipDrilled[key] = true
            call BlzSetUnitAttackCooldown(u, RMaxBJ(0.7, BlzGetUnitAttackCooldown(u, 0) * 0.85), 0)
            call WC3Poc_VeteranUpdate(key)
            call WC3Poc_Say(p, "Crew drilled: +8 base attack damage and up to 15 percent faster reload.")
        else
            call WC3Poc_Say(p, "Broadside drill requires 110 gold and 12 lumber before an eligible country discount.")
        endif
    elseif kind == 5 or kind == 6 then
        if WC3PocShipClass[key] != 3 or IsUnitHidden(u) or IsUnitLoaded(u) or WC3Poc_FindPortMatching(p, u, port) != port or (WC3PocDispatchActive[i] != 0 and WC3PocDispatchCarrier[i] == u) then
            call WC3Poc_Say(p, "Bring the selected merchant junk to the berth without an active dispatch.")
        elseif WC3PocShipMerchantFit[key] != 0 then
            call WC3Poc_Say(p, "This hull already has its permanent merchant fitting.")
        elseif kind == 5 then
            if port != 8 or not WC3PocBranchStudyDone[32 * i + 5] then
                call WC3Poc_Say(p, "Deep holds need the Cargo Survey Office and the Manila shipyard.")
            elseif WC3Poc_StoryCost(p, WC3Poc_DockWorkGold(p, port, 5, 0), 17) then
                call WC3Poc_InstallDeepHold(key)
                call WC3Poc_Say(p, "Deep hold installed: 3 additional lots, 24 less speed.")
            else
                call WC3Poc_Say(p, "Deep hold costs " + I2S(WC3Poc_DockWorkGold(p, port, 5, 0)) + " gold and 17 lumber.")
            endif
        elseif not WC3PocBranchStudyDone[32 * i + 2] or WC3PocShipFreight[key] < 1 then
            call WC3Poc_Say(p, "Packet rig needs Coastal Signal Schools and a delivery by this hull.")
        elseif WC3Poc_StoryCost(p, 92, 14) then
            set WC3PocShipMerchantFit[key] = 2
            call WC3Poc_VeteranUpdate(key)
            call WC3Poc_Say(p, "Packet rig installed: 28 more speed, no additional cargo space.")
        else
            call WC3Poc_Say(p, "A packet rig costs 92 gold and 14 lumber.")
        endif
    elseif kind == 4 then
        set missing = BlzGetUnitMaxHP(u) - R2I(GetWidgetLife(u))
        if missing <= 1 then
            call WC3Poc_Say(p, "Your selected ship is already sound.")
        elseif WC3Poc_StoryCost(p, WC3Poc_DockWorkGold(p, port, 4, missing), 2 + missing / 150) then
            call SetWidgetLife(u, I2R(BlzGetUnitMaxHP(u)))
            call WC3Poc_Say(p, "Repairs completed.")
        else
            call WC3Poc_Say(p, "Insufficient funds for repair.")
        endif
    else
        call WC3Poc_Say(p, "That fitting is already installed.")
    endif
    set u = null
endfunction

function WC3Poc_EndPatrol takes integer i returns nothing
    local unit raider = WC3PocPatrolRaider[i]
    local integer faction = WC3PocPatrolCampaign[i]
    if faction != 0 and WC3PocCampaignChallenger[faction] == i + 1 then
        set WC3PocCampaignChallenger[faction] = 0
    endif
    set WC3PocPatrolCampaign[i] = 0
    set WC3PocPatrolRaid[i] = false
    set WC3PocPatrolPublicWatch[i] = false
    set WC3PocPatrolRaider[i] = null
    set WC3PocPrizeLastHit[i] = null
    set WC3PocPrizeObservedTarget[i] = null
    set WC3PocPrizePreviewTarget[i] = null
    set WC3PocPrizePreviewShip[i] = null
    set WC3PocPrizePreviewCarrier[i] = null
    set WC3PocPrizePreviewAction[i] = 0
    set WC3PocPatrolShip[i] = 0
    set WC3PocPatrolPort[i] = 0
    set WC3PocPatrolSeconds[i] = 0
    set WC3PocPatrolAuthority[i] = 0
    if raider != null and GetWidgetLife(raider) > 0.405 then
        call RemoveUnit(raider)
    endif
    set raider = null
endfunction

function WC3Poc_PatrolAuthorityNow takes player p, integer i, integer port returns integer
    local integer f = WC3PocAllegiance[i]
    local integer owner = WC3PocPoliticalOwner[port]
    if port <= 0 or WC3PocPirateBanUntil[i * 32 + port] > WC3PocCouncilRounds then
        return 0
    endif
    if f != 0 and owner != 0 and WC3PocCoastalWar[f] == owner then
        if WC3Poc_LetterValid(i, owner) then
            return 2
        endif
        return 0
    endif
    if WC3Poc_PoliticalTradeOpen(p, port) then
        return 1
    endif
    return 0
endfunction

function WC3Poc_ActivePatrolAuthority takes player p, integer i, integer port returns integer
    local integer mode = WC3PocPatrolAuthority[i]
    if mode == 0 or WC3PocPatrolPort[i] != port or WC3PocPatrolIssuer[i] != WC3PocAllegiance[i] or WC3PocPatrolJurisdiction[i] != WC3PocPoliticalOwner[port] or WC3Poc_PatrolAuthorityNow(p, i, port) != mode then
        return 0
    endif
    if mode == 2 and WC3PocPatrolLetter[i] != WC3PocLetterSerial[i] then
        return 0
    endif
    return mode
endfunction

// A former bounty patron can commission a civic watch only at real high risk.
function WC3Poc_PublicWatchReady takes player p, integer i, integer port returns boolean
    return port > 0 and WC3PocSteward[port] == i + 1 and WC3PocPoliticalPressure[port] < 5 and WC3PocPiracyRiskUntil[port] - WC3PocCouncilRounds >= 6 and WC3Poc_PoliticalTradeOpen(p, port)
endfunction

function WC3Poc_ShipPatrol takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer key = WC3PocShipSelected[i]
    local unit ship = WC3PocShip[key]
    local unit raider = null
    local integer port = 0
    local integer mode = 0
    local boolean paid = false
    if key != 0 and WC3PocShipClass[key] == 2 and ship != null and GetWidgetLife(ship) > 0.405 then
        set port = WC3Poc_FindPort(p, ship)
    endif
    set mode = WC3Poc_PatrolAuthorityNow(p, i, port)
    set paid = WC3PocPatrolCleared[i * 32 + port]
    if WC3PocEscortAssignment[i] > 0 then
        call WC3Poc_Say(p, "Your convoy escort is still active. Finish it or withdraw from its Naval orders before starting a local sortie.")
    elseif port == 0 or not WC3Poc_Shipyard(port, 2) then
        call WC3Poc_Say(p, "Bring your selected Harbor Escort to a supporting shipyard.")
    elseif mode == 0 then
        call WC3Poc_Say(p, "This patrol needs an open harbor or a valid letter against its wartime controller. Personal bans still apply.")
    elseif WC3PocPatrolPort[i] != 0 then
        call WC3Poc_Say(p, "One sortie at a time.")
    elseif paid and (mode != 1 or not WC3Poc_PublicWatchReady(p, i, port)) then
        call WC3Poc_Say(p, "The bounty here is spent. A steward can run a civic watch when convoy risk is high and services are open.")
    elseif not IsPlayerEnemy(Player(PLAYER_NEUTRAL_AGGRESSIVE), p) then
        call WC3Poc_Say(p, "The raider faction cannot engage under the current diplomacy.")
    elseif IsTerrainPathable(WC3PocPortRoadsteadX[port], WC3PocPortRoadsteadY[port], PATHING_TYPE_FLOATABILITY) then
        call WC3Poc_Say(p, "The patrol roadstead is blocked. No sortie was started.")
    else
        set raider = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'hbsh', WC3PocPortRoadsteadX[port], WC3PocPortRoadsteadY[port], 90.0)
        if raider != null and IssueTargetOrder(raider, "attack", ship) then
            call BlzSetUnitName(raider, "Port Raider")
            call BlzSetUnitMaxHP(raider, 480)
            call SetWidgetLife(raider, 480.0)
            call BlzSetUnitBaseDamage(raider, 16, 0)
            set WC3PocPatrolPort[i] = port
            set WC3PocPatrolPublicWatch[i] = paid
            set WC3PocPatrolRaider[i] = raider
            set WC3PocPatrolAuthority[i] = mode
            set WC3PocPatrolIssuer[i] = WC3PocAllegiance[i]
            set WC3PocPatrolJurisdiction[i] = WC3PocPoliticalOwner[port]
            set WC3PocPatrolLetter[i] = WC3PocLetterSerial[i]
            set WC3PocPatrolShip[i] = key
            set WC3PocPatrolSeconds[i] = 120
            if paid then
                call BlzSetUnitMaxHP(raider, 520)
                call SetWidgetLife(raider, 520.0)
                call BlzSetUnitBaseDamage(raider, 20, 0)
                call WC3Poc_Say(p, "Civic watch: defeat the raider locally to reduce convoy risk by 3 rounds. No gold, trust, prizes or service marks.")
            else
                call WC3Poc_Say(p, "Raider sighted. Land the finishing blow with the commissioned escort within 120 seconds. +85 gold, +3 local trust and ship experience.")
            endif
        elseif raider != null then
            call RemoveUnit(raider)
        endif
    endif
    set ship = null
    set raider = null
endfunction

function WC3Poc_ScreenValid takes integer i, integer attacker, integer port returns boolean
    local integer defender = WC3PocAllegiance[i]
    return attacker != 0 and defender != 0 and defender != attacker and port != 0 and WC3PocPoliticalOwner[port] == defender and WC3PocCoastalWar[defender] == attacker and WC3PocCoastalWar[attacker] == defender and WC3PocFactionCampaignGoal[attacker] == port and WC3Poc_FlotillaBonus(attacker, port) == 1
endfunction

// These are explicitly armed variants of original hulls. A starter,
// merchant hull, unarmed stock ship or temporary ferry is not a warship.
function WC3Poc_OriginalWarship takes unit hull returns boolean
    local integer raw = GetUnitTypeId(hull)
    return raw == 'h01M' or raw == 'h01N' or raw == 'h01R' or raw == 'h01S' or raw == 'h01U' or raw == 'h01X'
endfunction

function WC3Poc_OriginalScreenReady takes player p, integer i, unit hull, integer port returns boolean
    local integer attacker = WC3PocCoastalWar[WC3PocAllegiance[i]]
    return WC3PocPatrolPort[i] == 0 and WC3PocEscortAssignment[i] == 0 and WC3PocCampaignChallenger[attacker] == 0 and hull != null and hull == WC3PocShip[i * 8 + 7] and WC3Poc_OriginalWarship(hull) and WC3Poc_OriginalShipAtBerth(p, hull, port) and WC3Poc_ScreenValid(i, attacker, port)
endfunction

function WC3Poc_ScreenResolve takes player p, integer i, integer attacker, integer port, unit killer returns boolean
    if killer == null or GetOwningPlayer(killer) != p or WC3PocCampaignChallenger[attacker] != i + 1 or not WC3Poc_ScreenValid(i, attacker, port) or WC3Poc_FindPortMatching(p, killer, port) != port then
        return false
    endif
    call WC3Poc_FlotillaClear(attacker)
    set WC3PocFactionSeaService[WC3PocAllegiance[i]] = WC3PocFactionSeaService[WC3PocAllegiance[i]] + 1
    set WC3PocPoliticalPressure[port] = IMaxBJ(0, WC3PocPoliticalPressure[port] - 2)
    set WC3PocPortRespect[i * 32 + port] = WC3PocPortRespect[i * 32 + port] + 2
    return true
endfunction

function WC3Poc_FlotillaGuardWin takes integer i, integer attacker, integer port, integer key, unit killer returns nothing
    local real dx = 0.0
    local real dy = 0.0
    if key == 0 or killer == null or killer != WC3PocPatrolRaider[i] or GetOwningPlayer(killer) != Player(PLAYER_NEUTRAL_AGGRESSIVE) then
        return
    endif
    if WC3PocFactionSeaWinRecorded[attacker] or WC3PocCampaignChallenger[attacker] != i + 1 or not WC3Poc_ScreenValid(i, attacker, port) or GetOwningPlayer(WC3PocShip[key]) != Player(i) then
        return
    endif
    set dx = GetUnitX(killer) - WC3PocPortRoadsteadX[port]
    set dy = GetUnitY(killer) - WC3PocPortRoadsteadY[port]
    if dx * dx + dy * dy <= 409600.0 then
        set WC3PocFactionSeaWinRecorded[attacker] = true
        set WC3PocFactionSeaService[attacker] = WC3PocFactionSeaService[attacker] + 1
    endif
endfunction

function WC3Poc_ShipScreen takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer key = WC3PocShipSelected[i]
    local integer attacker = WC3PocCoastalWar[WC3PocAllegiance[i]]
    local integer port = WC3PocFactionCampaignGoal[attacker]
    local unit ship = WC3PocShip[key]
    local unit rivalEscort = null
    if WC3PocEscortAssignment[i] > 0 then
        call WC3Poc_Say(p, "Your convoy escort is still active. Finish it or withdraw from its Naval orders before starting a local sortie.")
    elseif key <= i * 8 or key > i * 8 + 7 or ship == null or GetOwningPlayer(ship) != p or (key == i * 8 + 7 and not WC3Poc_OriginalScreenReady(p, i, ship, port)) or (key != i * 8 + 7 and WC3PocShipClass[key] != 2) or WC3Poc_FindPortMatching(p, ship, port) != port or not WC3Poc_ScreenValid(i, attacker, port) then
        call WC3Poc_Say(p, "Screening needs your selected escort or eligible original warship at the defended harbor, with the hostile flotilla already in its roadstead.")
    elseif WC3PocPatrolPort[i] != 0 or WC3PocCampaignChallenger[attacker] != 0 then
        call WC3Poc_Say(p, "A sortie for this escort or this flotilla is already underway.")
    elseif not IsPlayerEnemy(Player(PLAYER_NEUTRAL_AGGRESSIVE), p) or IsTerrainPathable(WC3PocPortRoadsteadX[port], WC3PocPortRoadsteadY[port], PATHING_TYPE_FLOATABILITY) then
        call WC3Poc_Say(p, "The screening encounter cannot start under current diplomacy or pathing.")
    else
        set rivalEscort = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'hbsh', WC3PocPortRoadsteadX[port], WC3PocPortRoadsteadY[port], 90.0)
        if rivalEscort != null then
            if IssueTargetOrder(rivalEscort, "attack", ship) then
                call BlzSetUnitName(rivalEscort, "Campaign Flotilla Guard")
                call BlzSetUnitMaxHP(rivalEscort, 560)
                call SetWidgetLife(rivalEscort, 560.0)
                call BlzSetUnitBaseDamage(rivalEscort, 19 + R2I(WC3Poc_EffectiveService(WC3PocFactionSeaService[attacker]) * WC3PocFactionGuardDamagePerService), 0)
                set WC3PocPatrolPort[i] = port
                set WC3PocPatrolRaider[i] = rivalEscort
                set WC3PocPatrolShip[i] = key
                set WC3PocPatrolSeconds[i] = 120
                set WC3PocPatrolCampaign[i] = attacker
                set WC3PocCampaignChallenger[attacker] = i + 1
                call WC3Poc_Say(p, "Screen the harbor: defeat the guard locally in 120 seconds with the assigned ship. Success disperses the flotilla and earns 2 trust.")
            else
                call RemoveUnit(rivalEscort)
            endif
        endif
    endif
    set ship = null
    set rivalEscort = null
endfunction

function WC3Poc_RaidEligible takes integer i, integer port returns boolean
    return (port == 5 or port == 9 or port == 10) and WC3PocAllegiance[i] == 0 and WC3PocPoliticalOwner[port] != 0 and not WC3PocPirateRaidSpent[i * 32 + port]
endfunction

function WC3Poc_ShipRaid takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer key = WC3PocShipSelected[i]
    local unit ship = WC3PocShip[key]
    local unit courier = null
    local integer port = 0
    if key != 0 and WC3PocShipClass[key] == 2 and ship != null then
        set port = WC3Poc_FindPort(p, ship)
    endif
    if WC3PocEscortAssignment[i] > 0 then
        call WC3Poc_Say(p, "Your convoy escort is still active. Finish it or withdraw from its Naval orders before starting a local sortie.")
    elseif not WC3Poc_RaidEligible(i, port) or WC3PocPatrolPort[i] != 0 then
        call WC3Poc_Say(p, "An unaffiliated captain with a local Harbor Escort can raid once each at Tainan, Haojing and Pasalun. Close any current sortie first.")
    elseif WC3PocMarketOffer[port * 16 + 4] == 0 or not IsPlayerEnemy(Player(PLAYER_NEUTRAL_AGGRESSIVE), p) or IsTerrainPathable(WC3PocPortRoadsteadX[port], WC3PocPortRoadsteadY[port], PATHING_TYPE_FLOATABILITY) then
        call WC3Poc_Say(p, "No eligible cargo courier can depart here now.")
    else
        set courier = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'hbsh', WC3PocPortRoadsteadX[port], WC3PocPortRoadsteadY[port], 90.0)
        if courier != null then
            if IssueTargetOrder(courier, "attack", ship) then
                call BlzSetUnitName(courier, "Bonded Sailcloth Courier")
                call BlzSetUnitMaxHP(courier, 400)
                call SetWidgetLife(courier, 400.0)
                call BlzSetUnitBaseDamage(courier, 12, 0)
                set WC3PocPatrolPort[i] = port
                set WC3PocPatrolRaider[i] = courier
                set WC3PocPatrolShip[i] = key
                set WC3PocPatrolSeconds[i] = 90
                set WC3PocPatrolRaid[i] = true
                call WC3Poc_Say(p, "Unlicensed raid: once the courier is disabled, select your raiding ship and review its prize terms or release the courier. Sinking pays nothing and raises infamy.")
            else
                call RemoveUnit(courier)
            endif
        endif
    endif
    set ship = null
    set courier = null
endfunction

function WC3Poc_ShipDeath takes nothing returns nothing
    local integer i = 0
    local integer key = 0
    local integer port = 0
    local unit dead = GetTriggerUnit()
    local unit killer = GetKillingUnit()
    loop
        exitwhen i >= 12
        set key = WC3PocPatrolShip[i]
        set port = WC3PocPatrolPort[i]
        if port != 0 then
            if dead == WC3PocPatrolRaider[i] then
                if WC3PocPatrolRaid[i] then
                    if killer != null and killer == WC3PocShip[key] and GetOwningPlayer(killer) == Player(i) and WC3Poc_RaidEligible(i, port) then
                        call WC3Poc_PiracyRecord(Player(i), i, port, 4)
                    endif
                    call WC3Poc_Say(Player(i), "The courier sank. No cargo, bounty or experience paid.")
                elseif WC3PocPatrolPublicWatch[i] then
                    if killer != null and killer == WC3PocShip[key] and GetOwningPlayer(killer) == Player(i) and WC3Poc_FindPortMatching(Player(i), killer, port) == port and WC3Poc_ActivePatrolAuthority(Player(i), i, port) == 1 and WC3Poc_PublicWatchReady(Player(i), i, port) and WC3Poc_PiracySuppress(Player(i), port) then
                        call WC3Poc_Say(Player(i), "Civic watch succeeded. Convoy risk fell by 3 rounds.")
                    else
                        call WC3Poc_Say(Player(i), "No civic watch credit: the local authority, shipping risk or exact escort changed.")
                    endif
                elseif WC3PocPatrolCampaign[i] != 0 then
                    if killer != null and killer == WC3PocShip[key] and (key != i * 8 + 7 or WC3Poc_OriginalWarship(killer)) and WC3Poc_ScreenResolve(Player(i), i, WC3PocPatrolCampaign[i], port, killer) then
                        if key != i * 8 + 7 then
                            call WC3Poc_DoctrineSeaAward(Player(i), key)
                        endif
                        call WC3Poc_Say(Player(i), "The supply flotilla dispersed. Rival pressure fell and you gained 2 local trust.")
                    else
                        call WC3Poc_Say(Player(i), "The assigned Escort did not win locally during the active campaign. No screening reward.")
                    endif
                elseif killer != null and killer == WC3PocShip[key] and GetOwningPlayer(killer) == Player(i) and WC3Poc_FindPortMatching(Player(i), killer, port) == port and WC3Poc_ActivePatrolAuthority(Player(i), i, port) != 0 then
                    set WC3PocPatrolCleared[i * 32 + port] = true
                    call WC3Poc_DoctrineSeaAward(Player(i), key)
                    set WC3PocPortRespect[i * 32 + port] = WC3PocPortRespect[i * 32 + port] + 3
                    call WC3Poc_StoryCost(Player(i), -85, 0)
                    if WC3PocPatrolAuthority[i] == 2 then
                        set WC3PocPrivateer[i] = 2
                        call WC3Poc_StoryCost(Player(i), -60, 0)
                        call WC3Poc_Say(Player(i), "Wartime bounty redeemed. Your letter is spent.")
                    endif
                    if WC3Poc_PiracySuppress(Player(i), port) then
                        call WC3Poc_Say(Player(i), "The local patrol cut 3 rounds of shipping risk. Personal trade bans are unchanged.")
                    endif
                    call WC3Poc_Say(Player(i), "Patrol paid. Your escort gained experience and the port gained trust in you.")
                else
                    call WC3Poc_Say(Player(i), "The assigned Escort must win at the harbor under the original authority. No experience or reward paid.")
                endif
                call WC3Poc_EndPatrol(i)
            elseif dead == WC3PocShip[key] then
                if WC3PocPatrolCampaign[i] != 0 then
                    call WC3Poc_FlotillaGuardWin(i, WC3PocPatrolCampaign[i], port, key, killer)
                endif
                call WC3Poc_Say(Player(i), "The assigned escort was lost. Patrol failed.")
                call WC3Poc_EndPatrol(i)
            endif
        endif
        set i = i + 1
    endloop
    set dead = null
    set killer = null
endfunction

function WC3Poc_PatrolOwnerChanged takes nothing returns nothing
    local unit changed = GetTriggerUnit()
    local integer i = 0
    if changed != null then
        loop
            exitwhen i >= 12
            if WC3PocPatrolPort[i] != 0 and WC3PocShip[WC3PocPatrolShip[i]] == changed and GetOwningPlayer(changed) != Player(i) then
                call WC3Poc_EndPatrol(i)
                call WC3Poc_Say(Player(i), "Assigned Escort changed hands. The sortie ended without reward.")
            endif
            set i = i + 1
        endloop
    endif
    set changed = null
endfunction

function WC3Poc_ShipTimer takes nothing returns nothing
    local integer i = 0
    local unit u = null
    loop
        exitwhen i >= 12
        if WC3PocPatrolPort[i] != 0 then
            set WC3PocPatrolSeconds[i] = WC3PocPatrolSeconds[i] - 1
            set u = WC3PocShip[WC3PocPatrolShip[i]]
            if WC3PocPatrolCampaign[i] != 0 and (not WC3Poc_ScreenValid(i, WC3PocPatrolCampaign[i], WC3PocPatrolPort[i]) or (WC3PocPatrolShip[i] == i * 8 + 7 and (u == null or not WC3Poc_OriginalWarship(u)))) then
                call WC3Poc_EndPatrol(i)
                call WC3Poc_Say(Player(i), "The campaign or supply presence changed. Screening ended without reward.")
            elseif WC3PocPatrolSeconds[i] <= 0 or u == null or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or GetOwningPlayer(u) != Player(i) then
                call WC3Poc_EndPatrol(i)
                call WC3Poc_Say(Player(i), "Patrol ended without settlement.")
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function WC3Poc_ShipTransfer takes player p, integer i returns boolean
    local integer key = WC3PocShipSelected[i]
    local unit src = WC3PocCarrier[i]
    local unit dst = WC3PocShip[key]
    local integer port = 0
    local integer good = 1
    local boolean legal = true
    if key <= i * 8 or key > i * 8 + 7 or src == null or dst == null or src == dst or WC3PocCargoUsed[i] <= 0 or WC3PocDispatchActive[i] != 0 or WC3PocPatrolPort[i] != 0 or GetOwningPlayer(src) != p or GetOwningPlayer(dst) != p or not WC3Poc_UsesBerth(src) or not WC3Poc_UsesBerth(dst) or GetWidgetLife(src) <= 0.405 or GetWidgetLife(dst) <= 0.405 or GetUnitTypeId(src) == 0 or GetUnitTypeId(dst) == 0 or WC3PocCargoUsed[i] > WC3Poc_HoldCapacity(i, dst) then
        set src = null
        set dst = null
        return false
    endif
    set port = WC3Poc_FindPort(p, src)
    if port == 0 or WC3Poc_FindPortMatching(p, dst, port) != port or not WC3Poc_PoliticalTradeOpen(p, port) or (key == i * 8 + 7 and not WC3Poc_OriginalShipAtBerth(p, dst, port)) then
        set src = null
        set dst = null
        return false
    endif
    loop
        exitwhen good > WC3PocMarketGoods or not legal
        set legal = not WC3Poc_HasIllicitPrefix(i, good, WC3PocCargo[i * 16 + good])
        set good = good + 1
    endloop
    if legal then
        // The lot ledger is already captain-scoped; replace only its carrier.
        set WC3PocCarrier[i] = dst
        set WC3PocPreferredCarrier[i] = dst
    endif
    set src = null
    set dst = null
    return legal
endfunction

function WC3Poc_ShipSpecial takes player p, integer i, integer key, integer expected returns boolean
    local unit hull = WC3PocShip[key]
    local integer variant = WC3PocShipVariant[key]
    local integer row = 0
    local integer rice = expected * 16 + 1
    local boolean used = false
    if key <= i * 8 or key > i * 8 + 6 or expected <= 0 or expected > WC3PocPortCount or hull == null or GetOwningPlayer(hull) != p or GetUnitTypeId(hull) == 0 or GetWidgetLife(hull) <= 0.405 or IsUnitHidden(hull) or IsUnitLoaded(hull) or IsUnitIllusion(hull) or WC3Poc_FindPortMatching(p, hull, expected) != expected or WC3Poc_ShipAssigned(i, key, hull) or not WC3Poc_PoliticalTradeOpen(p, expected) or WC3PocPoliticalPressure[expected] >= 5 or WC3PocFleetServiceAfter[expected] > WC3PocCouncilRounds then
        call WC3Poc_Say(p, "Specialist service needs the same idle ship at an open, unblocked berth with a ready port service.")
    elseif variant == 4 then
        if WC3PocCarrier[i] != hull or WC3PocDispatchActive[i] != 0 or WC3PocCargo[i * 16 + 1] < 2 or WC3PocCargoUsed[i] < 2 or WC3Poc_HasIllicitPrefix(i, 1, 2) or WC3PocMarketOffer[rice] > 1 or WC3PocMarketOffer[rice] + 2 > WC3PocOfferCap[rice] then
            call WC3Poc_Say(p, "Emergency provisioning needs 2 lawful rice lots aboard this junk, no freight bond, and a market with 1 rice lot or less.")
        else
            call WC3Poc_LotUse(p, i, 1, 2, 0, 0)
            set WC3PocCargo[i * 16 + 1] = WC3PocCargo[i * 16 + 1] - 2
            set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] - 2
            if WC3PocCargoUsed[i] == 0 then
                set WC3PocCarrier[i] = null
            endif
            set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] + 2
            call WC3Poc_Say(p, "Provision junk delivered 2 rice lots to the public market. No sale, bounty or trust was awarded.")
            set used = true
        endif
    elseif variant == 6 then
        set row = WC3Poc_WarehouseRow(i, expected)
        if WC3PocSteward[expected] != i + 1 or not WC3Poc_WarehouseAccess(p, i, expected) or WC3Poc_WarehouseKindCount(row, 6) < 1 or WC3PocPiracyRiskUntil[expected] <= WC3PocCouncilRounds then
            call WC3Poc_Say(p, "Guardship station duty needs your own charter, active shipping risk and 1 local stored hardwood.")
        elseif WC3Poc_PiracySuppress(p, expected) then
            call WC3Poc_WarehouseSpend(row, 6, 1)
            call WC3Poc_Say(p, "The guardship took station and cut shipping risk by up to 3 rounds. No patrol bounty or prize was awarded.")
            set used = true
        endif
    endif
    if used then
        set WC3PocFleetServiceAfter[expected] = WC3PocCouncilRounds + 3
    endif
    set hull = null
    return used
endfunction

function WC3Poc_ShipSelect takes player p, integer i, integer n returns boolean
    local integer key = i * 8 + n
    local unit u = WC3PocShip[key]
    if n == 7 then
        if u != null and WC3Poc_OriginalShipDock(p, u, WC3Poc_FindPort(p, u)) then
            set u = null
            return true
        endif
        set u = null
        return false
    endif
    if n > 0 and n <= 6 and u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and GetOwningPlayer(u) == p then
        set WC3PocShipSelected[i] = key
        call WC3Poc_Say(p, "Selected " + GetUnitName(u) + " for dock work.")
        set u = null
        return true
    endif
    call WC3Poc_Say(p, "No living ship under your control at that registry number.")
    set u = null
    return false
endfunction

function WC3Poc_ShipCargoOrder takes player p, integer i, integer order returns nothing
    local integer key = WC3PocShipSelected[i]
    local unit u = WC3PocShip[key]
    if order == 1 then
        if key == i * 8 + 7 and not WC3Poc_OriginalShipAtBerth(p, u, WC3Poc_FindPort(p, u)) then
            call WC3Poc_Say(p, "Bring the selected original ship to its open water berth before assigning cargo.")
            set u = null
            return
        endif
        if WC3PocCargoUsed[i] == 0 and WC3PocDispatchActive[i] == 0 and key > i * 8 and key <= i * 8 + 7 and u != null and GetOwningPlayer(u) == p and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
            set WC3PocPreferredCarrier[i] = u
            call WC3Poc_Say(p, "Future cargo reserved for " + GetUnitName(u) + ". Binding does not move existing cargo.")
        else
            call WC3Poc_Say(p, "Select your own living ship and empty the current cargo before changing carriers.")
        endif
    elseif order == 2 then
        if WC3Poc_ShipTransfer(p, i) then
            call WC3Poc_Say(p, "Cargo moved onto your selected ship. Lot quantities and purchase records are unchanged.")
        else
            call WC3Poc_Say(p, "Transfer needs both living ships at the same open harbor, a large enough hold, lawful cargo, and no active freight or patrol.")
        endif
    elseif order == 3 then
        set WC3PocPreferredCarrier[i] = null
        call WC3Poc_Say(p, "Automatic carrier selection restored for future cargo only.")
    endif
    set u = null
endfunction

function WC3Poc_ShipChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string cmd = GetEventPlayerChatString()
    local integer s = 1
    local integer key = 0
    local integer port = 0
    local unit u = null
    local string badge = ""
    if cmd == "-ship" then
        set port = WC3Poc_LocalPort(p)
        call WC3Poc_Say(p, "-ship use <number> selects a commissioned ship. Refit at its yard: -ship hull / rig / drill / repair. -ship patrol starts an escort fight.")
        if WC3Poc_Shipyard(port, 1) then
            call WC3Poc_Say(p, "Coastal Packet: transport, 180 gold / 24 lumber. -ship packet.")
        endif
        if WC3Poc_Shipyard(port, 2) then
            call WC3Poc_Say(p, "Harbor Escort: cannon ship, 360 gold / 46 lumber; requires 3 local trust. -ship escort.")
        endif
        if WC3Poc_Shipyard(port, 3) then
            call WC3Poc_Say(p, "Ocean Merchant Junk: 16 lots, stronger but slower, 290 gold / 35 lumber. -ship junk.")
        endif
        if port == 8 then
            call WC3Poc_Say(p, "Manila Provision Junk: 22 lots, slower than the Merchant Junk, 400 gold / 48 lumber. Coastal Pilotage and 7 trust. -ship provision")
        elseif port == 4 then
            call WC3Poc_Say(p, "Hangzhou Guardship: 30% more hull, 8 more base damage, 22% slower. 540 gold / 72 lumber. -ship guardship")
            call WC3Poc_Say(p, "The Hangzhou Guardship needs 1665, Dockyard Logistics, the Ryukyu Relay Office, 10 local trust and 2 naval service marks.")
        elseif port == 6 then
            call WC3Poc_Say(p, "Ryukyu Signal Cutter: faster, 15% less hull health than the Escort, 410 gold / 49 lumber. Coastal Signal Schools and 7 trust. -ship cutter")
        endif
        if WC3Poc_Shipyard(port, 3) then
            call WC3Poc_Say(p, "One permanent merchant fitting per junk: -ship deepen in Manila for more space, or -ship packet-rig at a junk yard for more speed.")
        endif
        call WC3Poc_Say(p, "Use -ship bind for the next empty hold, -ship unbind for automatic selection, or -ship transfer to move lawful cargo at an open harbor.")
        loop
            exitwhen s > 6
            set key = i * 8 + s
            set u = WC3PocShip[key]
            if u != null and GetWidgetLife(u) > 0.405 and GetOwningPlayer(u) == p then
                set badge = ""
                if WC3PocShipSelected[i] == key then
                    set badge = " [selected]"
                endif
                if WC3PocShipClass[key] == 1 or WC3PocShipClass[key] == 3 then
                    call WC3Poc_Say(p, I2S(s) + ". " + GetUnitName(u) + badge + " | freight " + I2S(WC3PocShipFreight[key]) + " | navigation +" + I2S(WC3Poc_VeteranBonus(WC3PocShipFreight[key])) + "% base speed.")
                    if WC3PocShipClass[key] == 3 then
                        if WC3PocShipMerchantFit[key] == 1 then
                            call WC3Poc_Say(p, "Merchant fitting: deep hold.")
                        elseif WC3PocShipMerchantFit[key] == 2 then
                            call WC3Poc_Say(p, "Merchant fitting: packet rig.")
                        endif
                        call WC3Poc_Say(p, "Registered hold capacity: " + I2S(WC3Poc_HoldCapacity(i, u)) + ".")
                    endif
                else
                    call WC3Poc_Say(p, "Escorted convoys: " + I2S(WC3PocShipFreight[key]) + " | formation speed +" + I2S(WC3Poc_ConvoySpeedBonus(WC3PocShipFreight[key])) + "%.")
                    call WC3Poc_Say(p, I2S(s) + ". " + GetUnitName(u) + badge + " | patrol victories " + I2S(WC3PocShipXP[key]) + " | gunnery +" + I2S(WC3Poc_VeteranBonus(WC3PocShipXP[key])) + "% base damage before rounding.")
                endif
            endif
            set s = s + 1
        endloop
    elseif cmd == "-ship packet" then
        call WC3Poc_ShipCommission(p, 1)
    elseif cmd == "-ship escort" then
        call WC3Poc_ShipCommission(p, 2)
    elseif cmd == "-ship junk" then
        call WC3Poc_ShipCommission(p, 3)
    elseif cmd == "-ship provision" then
        call WC3Poc_ShipCommission(p, 4)
    elseif cmd == "-ship cutter" then
        call WC3Poc_ShipCommission(p, 5)
    elseif cmd == "-ship guardship" then
        call WC3Poc_ShipCommission(p, 6)
    elseif cmd == "-ship bind" then
        call WC3Poc_ShipCargoOrder(p, i, 1)
    elseif cmd == "-ship transfer" then
        call WC3Poc_ShipCargoOrder(p, i, 2)
    elseif cmd == "-ship unbind" then
        call WC3Poc_ShipCargoOrder(p, i, 3)
    elseif cmd == "-ship hull" then
        call WC3Poc_Refit(p, 1)
    elseif cmd == "-ship rig" then
        call WC3Poc_Refit(p, 2)
    elseif cmd == "-ship drill" then
        call WC3Poc_Refit(p, 3)
    elseif cmd == "-ship repair" then
        call WC3Poc_Refit(p, 4)
    elseif cmd == "-ship deepen" then
        call WC3Poc_Refit(p, 5)
    elseif cmd == "-ship packet-rig" then
        call WC3Poc_Refit(p, 6)
    elseif cmd == "-ship patrol" then
        call WC3Poc_ShipPatrol(p)
    elseif cmd == "-ship screen" then
        call WC3Poc_ShipScreen(p)
    elseif cmd == "-ship raid" then
        call WC3Poc_ShipRaid(p)
    elseif SubString(cmd, 0, 10) == "-ship use " then
        set s = S2I(SubString(cmd, 10, StringLength(cmd)))
        if s > 0 and s <= 6 and cmd == "-ship use " + I2S(s) then
            call WC3Poc_ShipSelect(p, i, s)
        endif
    endif
    set u = null
    set p = null
endfunction

function WC3Poc_NavalInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local trigger deaths = CreateTrigger()
    local trigger transfers = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-ship", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_ShipChat)
    call TriggerRegisterAnyUnitEventBJ(deaths, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(deaths, function WC3Poc_ShipDeath)
    call TriggerRegisterAnyUnitEventBJ(transfers, EVENT_PLAYER_UNIT_CHANGE_OWNER)
    set WC3PocOriginalHullCustody = InitHashtable()
    call TriggerAddAction(transfers, function WC3Poc_ShipOwnerChanged)
    call TriggerAddAction(transfers, function WC3Poc_PatrolOwnerChanged)
    call TriggerAddAction(transfers, function WC3Poc_OriginalShipChanged)
    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_ShipTimer)
    set chat = null
    set deaths = null
    set transfers = null
endfunction
