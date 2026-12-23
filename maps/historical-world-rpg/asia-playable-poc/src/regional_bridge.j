// Intermodal goods move through the existing authorized port warehouse,
// preserving cost basis and exact origin namespace in both directions.
function WC3Poc_RegionLegacyPort takes integer region returns integer
    if region == 34 then
        return 1
    elseif region == 37 then
        return 2
    elseif region == 38 then
        return 3
    elseif region == 39 then
        return 4
    elseif region == 45 then
        return 5
    elseif region == 76 then
        return 6
    elseif region == 88 then
        return 7
    elseif region == 89 then
        return 8
    elseif region == 92 then
        return 9
    elseif region == 93 then
        return 10
    elseif region == 74 then
        return 11
    endif
    return 0
endfunction

function WC3Poc_RegionSeaOrigin takes integer region returns integer
    local integer port = WC3Poc_RegionLegacyPort(region)
    if region < 1 or region > 96 then
        return 0
    endif
    if port > 0 then
        return port
    endif
    return 100 + region
endfunction

function WC3Poc_RegionLandOrigin takes integer origin returns integer
    local integer region = 1
    if origin >= 101 and origin <= 196 then
        if WC3PocRegionKind[origin - 100] != 2 then
            return 0
        endif
        return origin - 100
    endif
    if origin < 1 or origin > 11 then
        return 0
    endif
    loop
        exitwhen region > 96
        if WC3Poc_RegionLegacyPort(region) == origin then
            return region
        endif
        set region = region + 1
    endloop
    return 0
endfunction

function WC3Poc_RegionBridgeGood takes integer raw, boolean deposit returns integer
    if (deposit and raw == 'ZLD1') or (not deposit and raw == 'ZLC1') then
        return 1
    elseif (deposit and raw == 'ZLD2') or (not deposit and raw == 'ZLC2') then
        return 2
    elseif (deposit and raw == 'ZLD3') or (not deposit and raw == 'ZLC3') then
        return 3
    elseif (deposit and raw == 'ZLD4') or (not deposit and raw == 'ZLC4') then
        return 4
    elseif (deposit and raw == 'ZLD6') or (not deposit and raw == 'ZLC6') then
        return 6
    endif
    return 0
endfunction

function WC3Poc_RegionBridgeStock takes unit contact, integer mode returns nothing
    if mode == 2 then
        call AddItemToStock(contact, 'ZLD1', 1, 1)
        call AddItemToStock(contact, 'ZLD2', 1, 1)
        call AddItemToStock(contact, 'ZLD3', 1, 1)
        call AddItemToStock(contact, 'ZLD4', 1, 1)
        call AddItemToStock(contact, 'ZLD6', 1, 1)
    elseif mode == -2 then
        call AddItemToStock(contact, 'ZLC1', 1, 1)
        call AddItemToStock(contact, 'ZLC2', 1, 1)
        call AddItemToStock(contact, 'ZLC3', 1, 1)
        call AddItemToStock(contact, 'ZLC4', 1, 1)
        call AddItemToStock(contact, 'ZLC6', 1, 1)
    endif
endfunction

function WC3Poc_RegionBridge takes unit contact, unit hero, integer good, boolean deposit returns boolean
    local player p = null
    local integer i = 0
    local integer site = WC3Poc_WorldSiteAt(contact)
    local integer port = 0
    local integer sea = 0
    local integer land = 0
    local integer slot = 0
    local integer dest = -1
    local integer basis = 0
    local integer origin = 0
    local integer heroIndex = 0
    if site <= 0 or contact == null or hero == null or good < 1 or good > 6 or good == 5 or not WC3PocBootComplete or not WC3PocWorldLive or not WC3PocNativeServiceEnabled[site] or WC3PocWorldRole[site] != WC3PocWorldWharf or (deposit and WC3PocNativeMarketMode[site] != 2) or (not deposit and WC3PocNativeMarketMode[site] != -2) or not IsUnitType(hero, UNIT_TYPE_HERO) or WC3Poc_UsesBerth(hero) then
        return false
    endif
    set p = GetOwningPlayer(hero)
    set i = GetPlayerId(p)
    set port = WC3PocWorldPort[site]
    if i < 0 or i >= 12 or GetPlayerController(p) != MAP_CONTROL_USER or GetPlayerSlotState(p) != PLAYER_SLOT_STATE_PLAYING or WC3PocRegionBusy[i] or WC3PocRegionBootBatch < WC3PocRegionBatchCount or WC3PocCivicSelectionCount[i] != 1 or (WC3PocCivicWoodActor[i] != hero and WC3PocCivicWoodActor[i] != contact) or WC3PocUiPage[i] != null or not WC3Poc_WorldActorAllowed(p, site, hero) or not WC3Poc_WarehouseAccess(p, i, port) then
        set p = null
        return false
    endif
    set sea = WC3Poc_WarehouseRow(i, port)
    set heroIndex = WC3Poc_SatchelIndexForHero(p, hero, false)
    set land = WC3Poc_RegionLandRow(heroIndex)
    call WC3Poc_RegionClearQuote(i)
    if deposit then
        set slot = WC3Poc_RegionLotFind(land, good)
        set dest = WC3PocWarehouseCount[sea]
        if slot < 0 or dest >= 8 then
            set p = null
            return false
        endif
        set basis = LoadInteger(WC3PocRegionLots, land, slot * 4 + 1)
        set origin = WC3Poc_RegionSeaOrigin(LoadInteger(WC3PocRegionLots, land, slot * 4 + 2))
        if basis <= 0 or origin == 0 then
            set p = null
            return false
        endif
        set WC3PocRegionBusy[i] = true
        set WC3PocWarehouseGood[sea * 8 + dest] = good
        set WC3PocWarehouseBasis[sea * 8 + dest] = basis
        set WC3PocWarehouseOrigin[sea * 8 + dest] = origin
        set WC3PocWarehouseCount[sea] = dest + 1
        call WC3Poc_RegionLotWrite(land, slot, 0, 0, 0)
    else
        loop
            exitwhen slot >= WC3PocWarehouseCount[sea]
            if WC3PocWarehouseGood[sea * 8 + slot] == good then
                set basis = WC3PocWarehouseBasis[sea * 8 + slot]
                set origin = WC3Poc_RegionLandOrigin(WC3PocWarehouseOrigin[sea * 8 + slot])
                if basis > 0 and origin > 0 then
                    exitwhen true
                endif
            endif
            set slot = slot + 1
        endloop
        if slot >= WC3PocWarehouseCount[sea] then
            set p = null
            return false
        endif
        if land == 0 then
            set land = WC3Poc_RegionLandRow(WC3Poc_SatchelIndexForHero(p, hero, true))
        endif
        set dest = WC3Poc_RegionLotFind(land, 0)
        if dest < 0 then
            set p = null
            return false
        endif
        set WC3PocRegionBusy[i] = true
        call WC3Poc_RegionLotWrite(land, dest, good, basis, origin)
        call WC3Poc_WarehouseRemove(sea, slot)
    endif
    set WC3PocRegionBusy[i] = false
    call WC3Poc_Say(p, WC3PocPortName[port] + "｜陸海轉運完成一批：" + WC3PocGoodName[good] + "。原產地及成本獲保留，沒有付款或聲望獎勵。")
    set p = null
    return true
endfunction

