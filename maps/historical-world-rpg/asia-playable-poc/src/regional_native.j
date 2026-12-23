// Actual stock-sale token dispatch. The original 11-port stock actions
// are not registered on these unit handles, so no cross-lane fallthrough.
function WC3Poc_RegionTokenGood takes integer raw, integer action returns integer
    if action == 1 then
        if raw == 'ZLG1' then
            return 1
        elseif raw == 'ZLG2' then
            return 2
        elseif raw == 'ZLG3' then
            return 3
        elseif raw == 'ZLG4' then
            return 4
        elseif raw == 'ZLG6' then
            return 6
        endif
    elseif action == 2 then
        if raw == 'ZLT1' then
            return 1
        elseif raw == 'ZLT2' then
            return 2
        elseif raw == 'ZLT3' then
            return 3
        elseif raw == 'ZLT4' then
            return 4
        elseif raw == 'ZLT6' then
            return 6
        endif
    elseif action == 3 then
        if raw == 'ZLW1' then
            return 1
        elseif raw == 'ZLW2' then
            return 2
        elseif raw == 'ZLW3' then
            return 3
        elseif raw == 'ZLW4' then
            return 4
        elseif raw == 'ZLW6' then
            return 6
        endif
    elseif action == 4 then
        if raw == 'ZLX1' then
            return 1
        elseif raw == 'ZLX2' then
            return 2
        elseif raw == 'ZLX3' then
            return 3
        elseif raw == 'ZLX4' then
            return 4
        elseif raw == 'ZLX6' then
            return 6
        endif
    endif
    return 0
endfunction

function WC3Poc_RegionStatus takes player p, integer i, integer site, unit hero, integer role returns nothing
    local integer region = WC3Poc_RegionOfSite(site)
    local integer row = WC3Poc_RegionLandRow(WC3Poc_SatchelIndexForHero(p, hero, false))
    local integer store = WC3Poc_RegionWarehouseRow(i, region)
    local integer good = 1
    local integer slot = 0
    local integer held = 0
    local integer stored = 0
    if not WC3Poc_RegionActorReady(p, i, site, hero, role) then
        return
    endif
    if role == 2 then
        call WC3Poc_RegionRestock(region)
    endif
    call WC3Poc_Say(p, WC3PocRegionName[region] + "｜" + GetUnitName(hero) + " 陸貨 / 本地私人倉，各八批")
    loop
        exitwhen good > 6
        if good != 5 then
            set slot = 0
            set held = 0
            set stored = 0
            loop
                exitwhen slot >= 8
                if WC3Poc_RegionLotGood(row, slot) == good then
                    set held = held + 1
                endif
                if WC3Poc_RegionLotGood(store, slot) == good then
                    set stored = stored + 1
                endif
                set slot = slot + 1
            endloop
            if role == 2 then
                call WC3Poc_Say(p, WC3PocGoodName[good] + "｜攜帶 " + I2S(held) + "／本地倉 " + I2S(stored) + "｜市存 " + I2S(WC3PocRegionStock[region * 8 + good]) + "｜買入 " + I2S(WC3Poc_RegionPrice(region, good, true)) + "／售出 " + I2S(WC3Poc_RegionPrice(region, good, false)))
            else
                call WC3Poc_Say(p, WC3PocGoodName[good] + "｜攜帶 " + I2S(held) + "／本地倉 " + I2S(stored))
            endif
        endif
        set good = good + 1
    endloop
endfunction

function WC3Poc_RegionServiceCommand takes unit contact, unit hero, item sold returns boolean
    local integer site = WC3Poc_RegionSiteAt(contact)
    local integer role = WC3Poc_RegionSiteRole(site)
    local integer raw = 0
    local integer bag = 0
    local integer good = 0
    local integer action = 0
    local player p = null
    local integer i = 0
    local boolean ok = false
    if sold == null or site == 0 then
        return false
    endif
    set raw = GetItemTypeId(sold)
    set bag = WC3Poc_NativeBagNumber(raw)
    if raw != 'ZQOF' and bag <= 0 and raw != 'ZLCO' and raw != 'ZLHR' and raw != 'ZLST' and WC3Poc_RegionTokenGood(raw, 1) == 0 and WC3Poc_RegionTokenGood(raw, 2) == 0 and WC3Poc_RegionTokenGood(raw, 3) == 0 and WC3Poc_RegionTokenGood(raw, 4) == 0 then
        return false
    endif
    // Private zero-value command token never becomes an inventory good.
    call RemoveItem(sold)
    if hero == null then
        return false
    endif
    set p = GetOwningPlayer(hero)
    set i = GetPlayerId(p)
    if not WC3Poc_RegionActorReady(p, i, site, hero, role) or WC3PocUiPage[i] != null then
        set p = null
        return false
    endif
    if role == 1 and (raw == 'ZQOF' or bag > 0) then
        // Keep the same paid bag/custody system and exact quote on this hero.
        set WC3PocRegionBagSite[i] = site
        set WC3PocRegionBagActor[i] = hero
        set WC3PocWorldBoundSite[i] = 0
        set WC3PocWorldBoundActor[i] = null
        set WC3PocWorldBoundVessel[i] = null
        set WC3PocWorldBoundCompany[i] = null
        call WC3Poc_RegionClearQuote(i)
        if bag > 0 then
            set ok = WC3Poc_NativeBagAction(p, i, site, hero, bag)
        else
            call WC3Poc_NativeBagClear(i)
            call WC3Poc_BagVendorShow(p, i, site, hero, 0)
            set ok = true
        endif
    elseif role == 4 and raw == 'ZLCO' then
        call WC3Poc_RegionClearQuote(i)
        set ok = WC3Poc_RegionCouncilInfo(p, i, site, hero)
    elseif role == 4 and raw == 'ZLHR' then
        set ok = WC3Poc_RegionCouncilDonate(p, i, site, hero)
    elseif (role == 2 or role == 3) and raw == 'ZLST' then
        call WC3Poc_RegionClearQuote(i)
        call WC3Poc_RegionStatus(p, i, site, hero, role)
        set ok = true
    else
        set action = 1
        loop
            exitwhen action > 4
            set good = WC3Poc_RegionTokenGood(raw, action)
            if good > 0 then
                if role == 2 and action <= 2 then
                    set ok = WC3Poc_RegionMarket(p, i, site, hero, good, action == 1)
                elseif role == 3 and action >= 3 then
                    set ok = WC3Poc_RegionStorage(p, i, site, hero, good, action == 3)
                endif
                set p = null
                return ok
            endif
            set action = action + 1
        endloop
    endif
    set p = null
    return ok
endfunction

function WC3Poc_RegionSale takes nothing returns nothing
    call WC3Poc_RegionServiceCommand(GetSellingUnit(), GetBuyingUnit(), GetSoldItem())
endfunction

function WC3Poc_RegionPlace takes integer region, integer role, integer art, real x, real y returns nothing
    local integer site = 1024 + region * 8 + role
    local unit contact = null
    local trigger sold = null
    local string title = WC3PocRegionName[region]
    if WC3Poc_RegionOfSite(site) != region or WC3Poc_RegionSiteRole(site) != role or WC3PocRegionSite[site] != null or WC3PocRegionObjects == null or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set WC3PocRegionFailed = WC3PocRegionFailed + 1
        return
    endif
    set contact = BlzCreateUnitWithSkin(Player(PLAYER_NEUTRAL_PASSIVE), 'nvil', x, y, 270., art)
    if contact == null or BlzGetUnitSkin(contact) != art or GetUnitTypeId(contact) != 'nvil' or RAbsBJ(GetUnitX(contact) - x) > 16.0 or RAbsBJ(GetUnitY(contact) - y) > 16.0 or GetUnitAbilityLevel(contact, 'Aneu') != 0 or GetUnitAbilityLevel(contact, 'Apit') != 0 then
        if contact != null then
            call RemoveUnit(contact)
        endif
        set WC3PocRegionFailed = WC3PocRegionFailed + 1
        set contact = null
        return
    endif
    if not UnitAddAbility(contact, 'Aneu') or not UnitAddAbility(contact, 'Apit') then
        call RemoveUnit(contact)
        set WC3PocRegionFailed = WC3PocRegionFailed + 1
        set contact = null
        return
    endif
    set sold = CreateTrigger()
    if sold == null or TriggerRegisterUnitEvent(sold, contact, EVENT_UNIT_SELL_ITEM) == null or TriggerAddAction(sold, function WC3Poc_RegionSale) == null then
        if sold != null then
            call DestroyTrigger(sold)
        endif
        call RemoveUnit(contact)
        set WC3PocRegionFailed = WC3PocRegionFailed + 1
        set contact = null
        set sold = null
        return
    endif
    // Match established native port services: do not occupy the approach,
    // and leave the registered shop unpaused for native stock interaction.
    call SetUnitPathing(contact, false)
    call SetUnitInvulnerable(contact, true)
    call PauseUnit(contact, false)
    call SetUnitScale(contact, 1., 1., 1.)
    // 10 inventory commands + one status fits the native 11-stock layout.
    if role == 1 then
        set title = title + "｜行裝及陸路補給商"
        call AddItemToStock(contact, 'ZQB1', 1, 1)
        call AddItemToStock(contact, 'ZQB2', 1, 1)
        call AddItemToStock(contact, 'ZQB3', 1, 1)
        call AddItemToStock(contact, 'ZQB4', 1, 1)
        call AddItemToStock(contact, 'ZQB5', 1, 1)
        call AddItemToStock(contact, 'ZQB6', 1, 1)
        call AddItemToStock(contact, 'ZQOF', 1, 1)
    elseif role == 2 then
        set title = title + "｜陸路貨物商行"
        call AddItemToStock(contact, 'ZLG1', 1, 1)
        call AddItemToStock(contact, 'ZLG2', 1, 1)
        call AddItemToStock(contact, 'ZLG3', 1, 1)
        call AddItemToStock(contact, 'ZLG4', 1, 1)
        call AddItemToStock(contact, 'ZLG6', 1, 1)
        call AddItemToStock(contact, 'ZLT1', 1, 1)
        call AddItemToStock(contact, 'ZLT2', 1, 1)
        call AddItemToStock(contact, 'ZLT3', 1, 1)
        call AddItemToStock(contact, 'ZLT4', 1, 1)
        call AddItemToStock(contact, 'ZLT6', 1, 1)
        call AddItemToStock(contact, 'ZLST', 1, 1)
    elseif role == 3 then
        set title = title + "｜陸路私人貨倉"
        call AddItemToStock(contact, 'ZLW1', 1, 1)
        call AddItemToStock(contact, 'ZLW2', 1, 1)
        call AddItemToStock(contact, 'ZLW3', 1, 1)
        call AddItemToStock(contact, 'ZLW4', 1, 1)
        call AddItemToStock(contact, 'ZLW6', 1, 1)
        call AddItemToStock(contact, 'ZLX1', 1, 1)
        call AddItemToStock(contact, 'ZLX2', 1, 1)
        call AddItemToStock(contact, 'ZLX3', 1, 1)
        call AddItemToStock(contact, 'ZLX4', 1, 1)
        call AddItemToStock(contact, 'ZLX6', 1, 1)
        call AddItemToStock(contact, 'ZLST', 1, 1)
    else
        set title = title + "｜地方治所"
        call AddItemToStock(contact, 'ZLCO', 1, 1)
        if WC3PocRegionKind[region] == 2 then
            call AddItemToStock(contact, 'ZLHR', 1, 1)
        endif
    endif
    call BlzSetUnitName(contact, title)
    set WC3PocRegionSite[site] = contact
    call SaveInteger(WC3PocRegionObjects, GetHandleId(contact), 0, site)
    set WC3PocRegionPlaced = WC3PocRegionPlaced + 1
    set contact = null
    set sold = null
endfunction

function WC3Poc_RegionCatalogRow takes integer region, string title, integer kind, integer profile, integer authorityCount returns nothing
    local integer good = 1
    set WC3PocRegionName[region] = title
    set WC3PocRegionKind[region] = kind
    set WC3PocRegionProfile[region] = profile
    set WC3PocRegionAuthorityCount[region] = authorityCount
    set WC3PocRegionRestockRound[region] = WC3PocCouncilRounds
    if kind == 2 then
        loop
            exitwhen good > 6
            if good != 5 then
                if WC3Poc_RegionProducer(region, good) then
                    set WC3PocRegionStock[region * 8 + good] = 8
                else
                    set WC3PocRegionStock[region * 8 + good] = 4
                endif
            endif
            set good = good + 1
        endloop
    endif
endfunction

// @REGION_BATCH_FUNCTIONS@

function WC3Poc_RegionTick takes nothing returns nothing
    local integer i = 0
    local integer site = 0
    if not WC3PocBootComplete then
        return
    endif
    if WC3PocRegionBootBatch < WC3PocRegionBatchCount then
        call WC3Poc_RegionLoadBatch(WC3PocRegionBootBatch)
        set WC3PocRegionBootBatch = WC3PocRegionBootBatch + 1
        if WC3PocRegionBootBatch == WC3PocRegionBatchCount and WC3PocRegionFailed > 0 then
            loop
                exitwhen i >= 12
                if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
                    call WC3Poc_Say(Player(i), "陸路服務定位未能完成：" + I2S(WC3PocRegionFailed) + " 個；未建立的服務不會收款或被其他城市取代。")
                endif
                set i = i + 1
            endloop
        endif
        return
    endif
    loop
        exitwhen i >= 12
        set site = WC3PocRegionQuoteSite[i]
        if site > 0 and (not WC3Poc_RegionActorReady(Player(i), i, site, WC3PocRegionQuoteActor[i], WC3Poc_RegionSiteRole(site)) or WC3PocUiPage[i] != null) then
            call WC3Poc_RegionClearQuote(i)
        endif
        set i = i + 1
    endloop
endfunction

function WC3Poc_RegionInit takes nothing returns nothing
    if WC3PocRegionObjects != null then
        return
    endif
    set WC3PocRegionObjects = InitHashtable()
    set WC3PocRegionLots = InitHashtable()
    call TimerStart(CreateTimer(), 0.25, true, function WC3Poc_RegionTick)
endfunction

