// Regional services are independent of the 11 maritime-port tables.
// Region IDs are source-bound; encoded service keys are 1024+region*8+role.
// Native original units remain the current political authority.
function WC3Poc_RegionOfSite takes integer site returns integer
    local integer region = (site - 1024) / 8
    if site < 1033 or region < 1 or region > 96 or ModuloInteger(site - 1024, 8) < 1 or ModuloInteger(site - 1024, 8) > 4 then
        return 0
    endif
    return region
endfunction

function WC3Poc_RegionSiteRole takes integer site returns integer
    if WC3Poc_RegionOfSite(site) == 0 then
        return 0
    endif
    return ModuloInteger(site - 1024, 8)
endfunction

function WC3Poc_RegionSiteAt takes unit contact returns integer
    local integer site = 0
    if contact == null or WC3PocRegionObjects == null or GetUnitTypeId(contact) != 'nvil' or GetWidgetLife(contact) <= 0.405 or IsUnitHidden(contact) or GetOwningPlayer(contact) != Player(PLAYER_NEUTRAL_PASSIVE) then
        return 0
    endif
    set site = LoadInteger(WC3PocRegionObjects, GetHandleId(contact), 0)
    if WC3Poc_RegionOfSite(site) == 0 or WC3PocRegionSite[site] != contact then
        return 0
    endif
    return site
endfunction

function WC3Poc_RegionTradeOpen takes player p, integer region returns boolean
    local integer n = 1
    local unit seat = null
    local integer live = 0
    if region < 1 or region > 96 or WC3PocRegionKind[region] < 2 or WC3PocRegionKind[region] > 4 then
        return false
    endif
    // An actual mapped seat/shop/defensive facility cannot be bypassed by
    // the neutral vendor's owner. Vacant named towns only have civilian trade.
    loop
        exitwhen n > WC3PocRegionAuthorityCount[region]
        set seat = WC3PocRegionAuthority[region * 4 + n]
        if seat != null and GetUnitTypeId(seat) != 0 and GetWidgetLife(seat) > 0.405 then
            set live = live + 1
            if IsUnitEnemy(seat, p) then
                set seat = null
                return false
            endif
        endif
        set n = n + 1
    endloop
    set seat = null
    return WC3PocRegionAuthorityCount[region] == 0 or live > 0
endfunction

function WC3Poc_RegionActorReady takes player p, integer i, integer site, unit hero, integer role returns boolean
    local integer region = WC3Poc_RegionOfSite(site)
    local unit contact = null
    local real dx = 0.
    local real dy = 0.
    if i < 0 or i >= 12 or i != GetPlayerId(p) or not WC3PocBootComplete or region == 0 or WC3Poc_RegionSiteRole(site) != role or not WC3Poc_RegionTradeOpen(p, region) then
        return false
    endif
    set contact = WC3PocRegionSite[site]
    if contact == null or WC3Poc_RegionSiteAt(contact) != site or hero == null or GetOwningPlayer(hero) != p or not IsUnitType(hero, UNIT_TYPE_HERO) or not WC3Poc_PortVisitorValid(hero) or WC3Poc_UsesBerth(hero) then
        set contact = null
        return false
    endif
    if GetPlayerController(p) != MAP_CONTROL_USER or GetPlayerSlotState(p) != PLAYER_SLOT_STATE_PLAYING or WC3PocCivicSelectionCount[i] != 1 or (WC3PocCivicWoodActor[i] != hero and WC3PocCivicWoodActor[i] != contact) then
        set contact = null
        return false
    endif
    set dx = GetUnitX(hero) - GetUnitX(contact)
    set dy = GetUnitY(hero) - GetUnitY(contact)
    set contact = null
    return dx * dx + dy * dy <= 25600.
endfunction

function WC3Poc_RegionBagAllowed takes player p, integer i, integer site, unit hero returns boolean
    if i < 0 or i >= 12 or not WC3PocInvInputReady or WC3PocInvViewRoot == null then
        return false
    endif
    return WC3PocRegionBagSite[i] == site and WC3PocRegionBagActor[i] == hero and WC3Poc_RegionActorReady(p, i, site, hero, 1)
endfunction

function WC3Poc_RegionOutfitterName takes integer site returns string
    if WC3Poc_RegionSiteRole(site) == 1 then
        return WC3PocRegionName[WC3Poc_RegionOfSite(site)] + "｜陸路行裝及補給"
    endif
    return WC3PocPortName[WC3PocWorldPort[site]] + "｜碼頭行裝"
endfunction

// Land lots are paid virtual freight (not physical legacy items or ship cargo).
// Disjoint sparse rows: warehouse region*12+i (12..1163); hero 2048+heroIndex.
function WC3Poc_RegionLandRow takes integer heroIndex returns integer
    if heroIndex < 1 or heroIndex > 336 then
        return 0
    endif
    return 2048 + heroIndex
endfunction

function WC3Poc_RegionWarehouseRow takes integer i, integer region returns integer
    if region < 1 or region > 96 or i < 0 or i >= 12 then
        return 0
    endif
    return region * 12 + i
endfunction

function WC3Poc_RegionLotGood takes integer row, integer slot returns integer
    if row <= 0 or slot < 0 or slot >= 8 or WC3PocRegionLots == null then
        return -1
    endif
    return LoadInteger(WC3PocRegionLots, row, slot * 4)
endfunction

function WC3Poc_RegionLotFind takes integer row, integer good returns integer
    local integer slot = 0
    if row <= 0 or good < 0 or good > 6 then
        return -1
    endif
    loop
        exitwhen slot >= 8
        if WC3Poc_RegionLotGood(row, slot) == good then
            return slot
        endif
        set slot = slot + 1
    endloop
    return -1
endfunction

function WC3Poc_RegionLotWrite takes integer row, integer slot, integer good, integer basis, integer origin returns nothing
    call SaveInteger(WC3PocRegionLots, row, slot * 4, good)
    call SaveInteger(WC3PocRegionLots, row, slot * 4 + 1, basis)
    call SaveInteger(WC3PocRegionLots, row, slot * 4 + 2, origin)
endfunction

function WC3Poc_RegionLotMove takes integer originRow, integer source, integer targetRow, integer dest returns boolean
    local integer good = WC3Poc_RegionLotGood(originRow, source)
    local integer basis = 0
    local integer origin = 0
    if originRow <= 0 or targetRow <= 0 or originRow == targetRow or source < 0 or source >= 8 or dest < 0 or dest >= 8 or good < 1 or good > 6 or good == 5 or WC3Poc_RegionLotGood(targetRow, dest) != 0 then
        return false
    endif
    set basis = LoadInteger(WC3PocRegionLots, originRow, source * 4 + 1)
    set origin = LoadInteger(WC3PocRegionLots, originRow, source * 4 + 2)
    if basis <= 0 or origin < 1 or origin > 96 then
        return false
    endif
    call WC3Poc_RegionLotWrite(targetRow, dest, good, basis, origin)
    call WC3Poc_RegionLotWrite(originRow, source, 0, 0, 0)
    return true
endfunction

function WC3Poc_RegionProducer takes integer region, integer good returns boolean
    local integer profile = WC3PocRegionProfile[region]
    if profile == 1 then
        return good == 1 or good == 2
    elseif profile == 2 then
        return good == 1 or good == 3
    elseif profile == 3 then
        return good == 4 or good == 6
    elseif profile == 4 then
        return good == 1 or good == 6
    endif
    return good == 6
endfunction

function WC3Poc_RegionPrice takes integer region, integer good, boolean buying returns integer
    local integer basePrice = 12
    local integer price = 0
    if region < 1 or region > 96 or WC3PocRegionKind[region] != 2 or good < 1 or good > 6 or good == 5 then
        return 0
    endif
    if good == 2 then
        set basePrice = 24
    elseif good == 3 then
        set basePrice = 20
    elseif good == 4 then
        set basePrice = 16
    elseif good == 5 then
        set basePrice = 30
    elseif good == 6 then
        set basePrice = 18
    endif
    set price = basePrice + 2 * (6 - WC3PocRegionStock[region * 8 + good])
    if WC3Poc_RegionProducer(region, good) then
        set price = price - 3
    endif
    if not buying then
        set price = price - 5
    endif
    return IMaxBJ(1, price)
endfunction

function WC3Poc_RegionRestock takes integer region returns nothing
    local integer good = 1
    local integer key = 0
    if region < 1 or region > 96 or WC3PocRegionKind[region] != 2 or WC3PocCouncilRounds < WC3PocRegionRestockRound[region] + 4 then
        return
    endif
    set WC3PocRegionRestockRound[region] = WC3PocCouncilRounds
    loop
        exitwhen good > 6
        set key = region * 8 + good
        if good != 5 and WC3PocRegionStock[key] < 8 and WC3Poc_RegionProducer(region, good) then
            set WC3PocRegionStock[key] = WC3PocRegionStock[key] + 1
        elseif good != 5 and WC3PocRegionStock[key] < 4 and WC3PocRegionTreasury[region] >= 2 then
            set WC3PocRegionTreasury[region] = WC3PocRegionTreasury[region] - 2
            set WC3PocRegionStock[key] = WC3PocRegionStock[key] + 1
        endif
        set good = good + 1
    endloop
endfunction

function WC3Poc_RegionClearQuote takes integer i returns nothing
    set WC3PocRegionQuoteSite[i] = 0
    set WC3PocRegionQuoteActor[i] = null
    set WC3PocRegionQuoteGood[i] = 0
    set WC3PocRegionQuotePrice[i] = 0
    set WC3PocRegionQuoteAction[i] = 0
    set WC3PocRegionQuoteLot[i] = -1
endfunction

// Legitimate interregional land sales advance the same merchant standing.
// A negative, full-width route key is disjoint from the original sea key.
function WC3Poc_RegionTradeRecord takes player p, integer i, integer region, integer good, integer basis, integer origin, integer price returns nothing
    local integer route = -(origin * 1024 + region * 8 + good)
    local integer repetitions = 0
    local integer points = 0
    local integer profit = price - basis
    if basis <= 0 or origin < 1 or origin > 96 or WC3PocMerchantRoutes == null then
        return
    endif
    set WC3PocMerchantProfit[i] = WC3PocMerchantProfit[i] + profit
    if origin != region and profit > 0 then
        set repetitions = LoadInteger(WC3PocMerchantRoutes, i, route)
        set points = IMaxBJ(0, IMinBJ(3, 1 + profit / 4) - repetitions)
        call SaveInteger(WC3PocMerchantRoutes, i, route, IMinBJ(3, repetitions + 1))
        if points > 0 then
            set WC3PocMerchantScore[i] = IMinBJ(200, WC3PocMerchantScore[i] + points)
        endif
    endif
endfunction

function WC3Poc_RegionMarket takes player p, integer i, integer site, unit hero, integer good, boolean buying returns boolean
    local integer region = WC3Poc_RegionOfSite(site)
    local integer heroIndex = 0
    local integer row = 0
    local integer slot = -1
    local integer key = region * 8 + good
    local integer price = 0
    local integer action = 1
    local integer basis = 0
    local integer origin = 0
    if good < 1 or good > 6 or good == 5 or not WC3Poc_RegionActorReady(p, i, site, hero, 2) or WC3PocRegionBusy[i] then
        return false
    endif
    call WC3Poc_RegionRestock(region)
    set price = WC3Poc_RegionPrice(region, good, buying)
    set heroIndex = WC3Poc_SatchelIndexForHero(p, hero, false)
    if not buying then
        set action = 2
    endif
    set row = WC3Poc_RegionLandRow(heroIndex)
    if row == 0 and not buying then
        return false
    endif
    if buying then
        if row == 0 then
            set slot = 0
        else
            set slot = WC3Poc_RegionLotFind(row, 0)
        endif
        if WC3PocRegionStock[key] <= 0 or GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) < price then
            return false
        endif
    else
        set slot = WC3Poc_RegionLotFind(row, good)
        if WC3PocRegionStock[key] >= 12 then
            return false
        endif
    endif
    if slot < 0 or price <= 0 then
        call WC3Poc_Say(p, "陸路貨物不足、貨位已滿，或本地無貨；沒有付款。")
        return false
    endif
    if WC3PocRegionQuoteSite[i] != site or WC3PocRegionQuoteActor[i] != hero or WC3PocRegionQuoteGood[i] != good or WC3PocRegionQuotePrice[i] != price or WC3PocRegionQuoteAction[i] != action or WC3PocRegionQuoteLot[i] != slot then
        call WC3Poc_RegionClearQuote(i)
        set WC3PocRegionQuoteSite[i] = site
        set WC3PocRegionQuoteActor[i] = hero
        set WC3PocRegionQuoteGood[i] = good
        set WC3PocRegionQuotePrice[i] = price
        set WC3PocRegionQuoteAction[i] = action
        set WC3PocRegionQuoteLot[i] = slot
        call WC3Poc_Say(p, WC3PocRegionName[region] + "｜陸貨 " + WC3PocGoodName[good] + " 每批 " + I2S(price) + " 銀；再按原指令確認，船貨不受影響。")
        return true
    endif
    call WC3Poc_RegionClearQuote(i)
    set WC3PocRegionBusy[i] = true
    if buying then
        if row == 0 then
            set row = WC3Poc_RegionLandRow(WC3Poc_SatchelIndexForHero(p, hero, true))
        endif
        if row == 0 or WC3Poc_RegionLotGood(row, slot) != 0 then
            set WC3PocRegionBusy[i] = false
            return false
        endif
        if WC3Poc_StoryCost(p, price, 0) then
            call WC3Poc_RegionLotWrite(row, slot, good, price, region)
            set WC3PocRegionStock[key] = WC3PocRegionStock[key] - 1
        else
            set WC3PocRegionBusy[i] = false
            return false
        endif
    else
        set basis = LoadInteger(WC3PocRegionLots, row, slot * 4 + 1)
        set origin = LoadInteger(WC3PocRegionLots, row, slot * 4 + 2)
        if basis <= 0 or origin < 1 or origin > 96 or not WC3Poc_StoryCost(p, -price, 0) then
            set WC3PocRegionBusy[i] = false
            return false
        endif
        call WC3Poc_RegionLotWrite(row, slot, 0, 0, 0)
        set WC3PocRegionStock[key] = WC3PocRegionStock[key] + 1
        call WC3Poc_RegionTradeRecord(p, i, region, good, basis, origin, price)
    endif
    set WC3PocRegionBusy[i] = false
    call WC3Poc_Say(p, "陸路交易完成：" + WC3PocGoodName[good] + " 一批。")
    return true
endfunction

function WC3Poc_RegionStorage takes player p, integer i, integer site, unit hero, integer good, boolean deposit returns boolean
    local integer region = WC3Poc_RegionOfSite(site)
    local integer heroIndex = 0
    local integer src = 0
    local integer dst = 0
    local integer fromSlot = -1
    local integer toSlot = -1
    local boolean moved = false
    if good < 1 or good > 6 or good == 5 or not WC3Poc_RegionActorReady(p, i, site, hero, 3) or WC3PocRegionBusy[i] then
        return false
    endif
    set heroIndex = WC3Poc_SatchelIndexForHero(p, hero, false)
    if heroIndex == 0 then
        if deposit then
            return false
        endif
        if WC3Poc_RegionLotFind(WC3Poc_RegionWarehouseRow(i, region), good) < 0 then
            return false
        endif
        set heroIndex = WC3Poc_SatchelIndexForHero(p, hero, true)
        if heroIndex == 0 then
            return false
        endif
    endif
    if deposit then
        set src = WC3Poc_RegionLandRow(heroIndex)
        set dst = WC3Poc_RegionWarehouseRow(i, region)
    else
        set src = WC3Poc_RegionWarehouseRow(i, region)
        set dst = WC3Poc_RegionLandRow(heroIndex)
    endif
    set fromSlot = WC3Poc_RegionLotFind(src, good)
    set toSlot = WC3Poc_RegionLotFind(dst, 0)
    if fromSlot < 0 or toSlot < 0 then
        call WC3Poc_Say(p, "未有可轉移的陸貨，或八批貨位已滿。")
        return false
    endif
    call WC3Poc_RegionClearQuote(i)
    set WC3PocRegionBusy[i] = true
    set moved = WC3Poc_RegionLotMove(src, fromSlot, dst, toSlot)
    set WC3PocRegionBusy[i] = false
    if moved then
        call WC3Poc_Say(p, WC3PocRegionName[region] + "｜本地私人陸貨倉成功轉移 " + WC3PocGoodName[good] + " 一批。")
    endif
    return moved
endfunction

function WC3Poc_RegionCouncilInfo takes player p, integer i, integer site, unit hero returns boolean
    local integer region = WC3Poc_RegionOfSite(site)
    local integer n = 1
    local unit seat = null
    if not WC3Poc_RegionActorReady(p, i, site, hero, 4) then
        return false
    endif
    call WC3Poc_Say(p, WC3PocRegionName[region] + "｜原有治所及地方公庫 " + I2S(WC3PocRegionTreasury[region]) + " 銀。")
    loop
        exitwhen n > WC3PocRegionAuthorityCount[region]
        set seat = WC3PocRegionAuthority[region * 4 + n]
        if seat != null and GetWidgetLife(seat) > 0.405 then
            call WC3Poc_Say(p, GetUnitName(seat) + "：" + GetPlayerName(GetOwningPlayer(seat)))
        endif
        set n = n + 1
    endloop
    set seat = null
    call WC3Poc_GlobalDiplomacyShow(p, i, 66)
    return true
endfunction

function WC3Poc_RegionCouncilDonate takes player p, integer i, integer site, unit hero returns boolean
    local integer region = WC3Poc_RegionOfSite(site)
    if not WC3Poc_RegionActorReady(p, i, site, hero, 4) or WC3PocRegionKind[region] != 2 or WC3PocRegionBusy[i] or WC3PocRegionTreasury[region] > 10000 then
        return false
    endif
    if WC3PocRegionQuoteSite[i] != site or WC3PocRegionQuoteActor[i] != hero or WC3PocRegionQuoteAction[i] != 3 then
        call WC3Poc_RegionClearQuote(i)
        set WC3PocRegionQuoteSite[i] = site
        set WC3PocRegionQuoteActor[i] = hero
        set WC3PocRegionQuoteAction[i] = 3
        call WC3Poc_Say(p, "捐贈 10 銀，用作本地市場缺貨補給；再按原指令確認。")
        return true
    endif
    call WC3Poc_RegionClearQuote(i)
    set WC3PocRegionBusy[i] = true
    if not WC3Poc_StoryCost(p, 10, 0) then
        set WC3PocRegionBusy[i] = false
        return false
    endif
    set WC3PocRegionTreasury[region] = WC3PocRegionTreasury[region] + 10
    set WC3PocRegionBusy[i] = false
    call WC3Poc_Say(p, "地方補給公庫增加 10 銀；沒有取得額外貨物或聲望。")
    return true
endfunction

