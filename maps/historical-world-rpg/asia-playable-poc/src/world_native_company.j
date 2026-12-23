// Fixture-only direct company spellbook, actual selected company registry.
// No dialog and no AI permission. All effects remain in shared code.
function WC3Poc_NativeCompanyClear takes integer i returns nothing
    set WC3PocNativeCompanyQuoteActor[i] = null
    set WC3PocNativeCompanyQuotePort[i] = 0
    set WC3PocNativeCompanyQuotePrice[i] = 0
    set WC3PocNativeCompanyQuoteRations[i] = 0
    set WC3PocNativeCompanyQuoteKind[i] = 0
    set WC3PocNativeCompanyQuoteTarget[i] = 0
    set WC3PocNativeCompanyQuoteEpoch[i] = 0
    set WC3PocNativeCompanyQuoteFront[i] = null
    set WC3PocNativeCompanyQuoteFaction[i] = 0
endfunction

function WC3Poc_NativeCompanyCompatible takes unit u returns boolean
    local integer raw = GetUnitTypeId(u)
    // All nine packed ZHL skins inherit the generic basic troop types.
    if raw != 'hfoo' and raw != 'earc' and raw != 'hkni' and raw != 'ZHL1' and raw != 'ZHL2' and raw != 'ZHL3' and raw != 'ZHL4' and raw != 'ZHL5' and raw != 'ZHL6' and raw != 'ZHL7' and raw != 'ZHL8' and raw != 'ZHL9' then
        return false
    endif
    // Fail closed for a modified troop's known spellbook / order conflict.
    return GetUnitAbilityLevel(u, 'A03Z') == 0 and GetUnitAbilityLevel(u, 'A07O') == 0 and GetUnitAbilityLevel(u, 'Absk') == 0 and GetUnitAbilityLevel(u, 'Aroa') == 0 and GetUnitAbilityLevel(u, 'Awrs') == 0 and GetUnitAbilityLevel(u, 'Ahtb') == 0 and GetUnitAbilityLevel(u, 'AHtc') == 0 and GetUnitAbilityLevel(u, 'AOwk') == 0 and GetUnitAbilityLevel(u, 'Acht') == 0 and GetUnitAbilityLevel(u, 'AHds') == 0 and GetUnitAbilityLevel(u, 'A079') == 0 and GetUnitAbilityLevel(u, 'A09D') == 0 and GetUnitAbilityLevel(u, 'A07E') == 0 and GetUnitAbilityLevel(u, 'AEfk') == 0 and GetUnitAbilityLevel(u, 'A07A') == 0 and GetUnitAbilityLevel(u, 'AEsf') == 0 and GetUnitAbilityLevel(u, 'A03V') == 0 and GetUnitAbilityLevel(u, 'AOww') == 0
endfunction

function WC3Poc_NativeCompanyAttach takes player p, integer i, unit u returns boolean
    local integer key = GetHandleId(u)
    local integer slot = WC3Poc_WorldCompanySlot(p, i, u)
    if not WC3PocWorldLive or WC3PocNativeCompanyRegistry == null or u == null then
        return false
    endif
    if slot == 0 or not WC3Poc_NativeCompanyCompatible(u) then
        if LoadUnitHandle(WC3PocNativeCompanyRegistry, key, 0) == u then
            call UnitRemoveAbility(u, 'ZOCB')
            call RemoveSavedHandle(WC3PocNativeCompanyRegistry, key, 0)
        endif
        return false
    endif
    if GetUnitAbilityLevel(u, 'ZOCB') > 0 then
        return LoadUnitHandle(WC3PocNativeCompanyRegistry, key, 0) == u
    endif
    // Only attach valid distinct order IDs on this client; no guessed spell.
    if OrderId("berserk") == 0 or OrderId("roar") == 0 or OrderId("stomp") == 0 or OrderId("howlofterror") == 0 or OrderId("thunderclap") == 0 or OrderId("windwalk") == 0 or OrderId("taunt") == 0 or OrderId("divineshield") == 0 or OrderId("fanofknives") == 0 or OrderId("starfall") == 0 or OrderId("whirlwind") == 0 then
        return false
    endif
    if UnitAddAbility(u, 'ZOCB') then
        if SaveUnitHandle(WC3PocNativeCompanyRegistry, key, 0, u) then
            return true
        endif
        call UnitRemoveAbility(u, 'ZOCB')
    endif
    return false
endfunction

function WC3Poc_NativeCompanyQuoteSelect takes integer i, unit target returns nothing
    if WC3PocNativeCompanyQuoteActor[i] != null and WC3PocNativeCompanyQuoteActor[i] != target then
        call WC3Poc_NativeCompanyClear(i)
    endif
endfunction

function WC3Poc_NativeCompanyFitReady takes player p, integer i, integer key, integer port returns boolean
    return key > i * 8 and key <= i * 8 + 4 and port > 0 and WC3PocSteward[port] == i + 1 and WC3PocPoliticalPressure[port] < 5 and WC3Poc_PoliticalTradeOpen(p, port) and WC3PocResearchStage[i] >= 2 and WC3PocCompanyFieldWork[key] and WC3PocCompanyRations[key] >= 3 and WC3PocCompanyKit[key] == 0
endfunction

function WC3Poc_NativeCompanyPickupReady takes player p, integer i, integer key, integer source, integer target, integer epoch, unit front returns boolean
    local integer f = WC3PocAllegiance[i]
    local integer rival = WC3PocCoastalWar[f]
    local unit u = WC3PocCompanyUnit[key]
    return key > i * 8 and key <= i * 8 + 4 and WC3PocFieldSupplyTarget[i] == 0 and WC3Poc_FieldSupplyCampaign(f, rival, source, target, epoch, front) and WC3Poc_CrewAlive(u, p) and not IsUnitLoaded(u) and not IsUnitHidden(u) and not IsUnitIllusion(u) and WC3PocCompanyRations[key] > 0 and WC3Poc_FindPort(p, u) == source and WC3Poc_WarehouseAccess(p, i, source) and WC3Poc_WarehouseKindCount(WC3Poc_WarehouseRow(i, source), 1) >= 1
endfunction

function WC3Poc_NativeCompanyLogistics takes player p, integer i, integer key, unit u returns boolean
    local integer f = WC3PocAllegiance[i]
    local integer source = WC3PocFactionSeat[f]
    local integer target = WC3PocFactionCampaignGoal[f]
    local integer epoch = WC3PocWarEpisode[f]
    local unit front = WC3PocFrontAssault[f]
    if WC3PocFieldSupplyTarget[i] > 0 then
        call WC3Poc_NativeCompanyClear(i)
        if WC3PocFieldSupplyCourier[i] != u or WC3PocFieldSupplyKey[i] != key or f != WC3PocFieldSupplyFaction[i] or not WC3Poc_FieldSupplyCampaign(f, WC3PocFieldSupplyRival[i], WC3PocFieldSupplySource[i], WC3PocFieldSupplyTarget[i], WC3PocFieldSupplyEpoch[i], WC3PocFieldSupplyFront[i]) then
            call WC3Poc_Say(p, "只有原有受託部隊及同一活躍前線可交付封存糧食。")
            set front = null
            return false
        endif
        if WC3Poc_FieldSupplyDeliver(p, i, key) then
            call WC3Poc_Say(p, "已將一批封存私家米糧交付同一戰役預備糧。")
            set front = null
            return true
        endif
        set target = WC3PocFieldSupplyTarget[i]
        call PingMinimapForPlayer(p, WC3PocFrontPostX[target], WC3PocFrontPostY[target], 5.0)
        call WC3Poc_Say(p, "已標示同一前線據點，須到達實際位置且戰役預備糧有空位。")
        set front = null
        return true
    endif
    if WC3Poc_NativeCompanyPickupReady(p, i, key, source, target, epoch, front) then
        if WC3PocNativeCompanyQuoteKind[i] == 4 and WC3PocNativeCompanyQuoteActor[i] == u and WC3PocNativeCompanyQuotePort[i] == source and WC3PocNativeCompanyQuoteTarget[i] == target and WC3PocNativeCompanyQuoteFaction[i] == f and WC3PocNativeCompanyQuoteEpoch[i] == epoch and WC3PocNativeCompanyQuoteFront[i] == front and WC3PocNativeCompanyQuoteRations[i] == WC3PocCompanyRations[key] then
            call WC3Poc_NativeCompanyClear(i)
            if WC3Poc_FieldSupplyPickup(p, i, key, source, target, epoch, front) then
                call PingMinimapForPlayer(p, WC3PocFrontPostX[target], WC3PocFrontPostY[target], 5.0)
                call WC3Poc_Say(p, "已封存私家米糧一批，帶本部隊到指定前線。")
                set front = null
                return true
            endif
            set front = null
            return false
        endif
        call WC3Poc_NativeCompanyClear(i)
        set WC3PocNativeCompanyQuoteKind[i] = 4
        set WC3PocNativeCompanyQuoteActor[i] = u
        set WC3PocNativeCompanyQuotePort[i] = source
        set WC3PocNativeCompanyQuoteTarget[i] = target
        set WC3PocNativeCompanyQuoteEpoch[i] = epoch
        set WC3PocNativeCompanyQuoteFaction[i] = f
        set WC3PocNativeCompanyQuoteFront[i] = front
        set WC3PocNativeCompanyQuoteRations[i] = WC3PocCompanyRations[key]
        call WC3Poc_Say(p, "將私家米糧一批交予本部隊，送至 " + WC3PocPortName[target] + " 前線，再按同一指令確認。")
        set front = null
        return true
    endif
    call WC3Poc_NativeCompanyClear(i)
    set front = null
    return WC3Poc_FrontRationIssue(p, i, key, target)
endfunction

function WC3Poc_NativeCompanyMaintain takes player p, integer i returns nothing
    local unit u = WC3PocNativeCompanyQuoteActor[i]
    local integer port = WC3PocNativeCompanyQuotePort[i]
    local integer slot = 0
    local integer key = 0
    local integer kind = WC3PocNativeCompanyQuoteKind[i]
    if u != null then
        set slot = WC3Poc_WorldCompanySlot(p, i, u)
        set key = i * 8 + slot
        if slot == 0 or WC3PocUiPage[i] != null or WC3Poc_FindPort(p, u) != port or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocCompanyRations[key] != WC3PocNativeCompanyQuoteRations[i] then
            call WC3Poc_NativeCompanyClear(i)
        elseif kind == 1 and (WC3PocMarketOffer[port * 16 + 1] < 1 or WC3Poc_BuyPrice(i, port, port * 16 + 1) != WC3PocNativeCompanyQuotePrice[i]) then
            call WC3Poc_NativeCompanyClear(i)
        elseif kind == 4 and (WC3PocNativeCompanyQuoteFaction[i] != WC3PocAllegiance[i] or not WC3Poc_NativeCompanyPickupReady(p, i, key, port, WC3PocNativeCompanyQuoteTarget[i], WC3PocNativeCompanyQuoteEpoch[i], WC3PocNativeCompanyQuoteFront[i])) then
            call WC3Poc_NativeCompanyClear(i)
        elseif (kind == 2 or kind == 3) and (not WC3Poc_NativeCompanyFitReady(p, i, key, port) or WC3Poc_CompanyOutfitPrice(p, WC3PocCompanyRole[key]) != WC3PocNativeCompanyQuotePrice[i]) then
            call WC3Poc_NativeCompanyClear(i)
        endif
    endif
    set u = null
endfunction

function WC3Poc_NativeCompanyAction takes player p, integer i, unit u, integer raw returns boolean
    local integer slot = WC3Poc_WorldCompanySlot(p, i, u)
    local integer key = i * 8 + slot
    local integer port = 0
    local integer price = 0
    local integer prior = 0
    local integer kit = 1
    local integer f = WC3PocAllegiance[i]
    if not WC3PocWorldLive or i < 0 or i >= 12 or i != GetPlayerId(p) or slot == 0 or WC3PocUiPage[i] != null or WC3PocNativeCompanyRegistry == null or LoadUnitHandle(WC3PocNativeCompanyRegistry, GetHandleId(u), 0) != u or GetUnitAbilityLevel(u, 'ZOCB') == 0 or not WC3Poc_NativeCompanyCompatible(u) or IsUnitIllusion(u) or IsUnitHidden(u) or IsUnitLoaded(u) then
        return false
    endif
    set prior = WC3PocCompanyRations[key]
    if raw == 'ZOC1' then
        set port = WC3Poc_FindPort(p, u)
        if port <= 0 or not WC3Poc_PoliticalTradeOpen(p, port) or prior > 5 or WC3PocMarketOffer[port * 16 + 1] < 1 then
            call WC3Poc_NativeCompanyClear(i)
            call WC3Poc_Say(p, "本部隊須在開放且有米糧的港口，口糧不多於5份。")
            return false
        endif
        set price = WC3Poc_BuyPrice(i, port, port * 16 + 1)
        if WC3PocNativeCompanyQuoteKind[i] == 1 and WC3PocNativeCompanyQuoteActor[i] == u and WC3PocNativeCompanyQuotePort[i] == port and WC3PocNativeCompanyQuotePrice[i] == price and WC3PocNativeCompanyQuoteRations[i] == prior then
            call WC3Poc_NativeCompanyClear(i)
            call WC3Poc_CompanySupply(p, key)
            return WC3PocCompanyRations[key] > prior
        endif
        call WC3Poc_NativeCompanyClear(i)
        set WC3PocNativeCompanyQuoteActor[i] = u
        set WC3PocNativeCompanyQuotePort[i] = port
        set WC3PocNativeCompanyQuotePrice[i] = price
        set WC3PocNativeCompanyQuoteRations[i] = prior
        set WC3PocNativeCompanyQuoteKind[i] = 1
        call WC3Poc_Say(p, GetUnitName(u) + "：一批米糧 " + I2S(price) + " 金。再按購買口糧確認。")
        return true
    endif
    if raw == 'ZOCA' or raw == 'ZOCX' then
        if raw == 'ZOCX' then
            set kit = 2
        endif
        set port = WC3Poc_FindPort(p, u)
        if not WC3Poc_NativeCompanyFitReady(p, i, key, port) then
            call WC3Poc_NativeCompanyClear(i)
            call WC3Poc_Say(p, "須有實績且有足夠口糧的本部隊，在本方管事港口並完成指定研習；只能裝備一次。")
            return false
        endif
        set price = WC3Poc_CompanyOutfitPrice(p, WC3PocCompanyRole[key])
        if WC3PocNativeCompanyQuoteKind[i] == kit + 1 and WC3PocNativeCompanyQuoteActor[i] == u and WC3PocNativeCompanyQuotePort[i] == port and WC3PocNativeCompanyQuotePrice[i] == price and WC3PocNativeCompanyQuoteRations[i] == prior then
            call WC3Poc_NativeCompanyClear(i)
            return WC3Poc_CompanyFit(p, key, kit)
        endif
        call WC3Poc_NativeCompanyClear(i)
        set WC3PocNativeCompanyQuoteKind[i] = kit + 1
        set WC3PocNativeCompanyQuoteActor[i] = u
        set WC3PocNativeCompanyQuotePort[i] = port
        set WC3PocNativeCompanyQuotePrice[i] = price
        set WC3PocNativeCompanyQuoteRations[i] = prior
        call WC3Poc_Say(p, GetUnitName(u) + "：裝備費用 " + I2S(price) + " 金及12木。永久二擇一，再按同一裝備確認。")
        return true
    endif
    if raw == 'ZOC9' then
        return WC3Poc_NativeCompanyLogistics(p, i, key, u)
    endif
    call WC3Poc_NativeCompanyClear(i)
    if raw == 'ZOC7' then
        set port = WC3PocFactionCampaignGoal[f]
        if WC3PocCompanyVariant[key] == 7 then
            set port = WC3Poc_FindPort(p, u)
        endif
        return WC3Poc_CompanySpecial(p, i, key, port)
    elseif raw == 'ZOC8' then
        return WC3Poc_CompanyFrontSupport(p, key)
    elseif raw == 'ZOC2' then
        call WC3Poc_CompanyCargoSupply(p, i, key)
    elseif raw == 'ZOC3' then
        call WC3Poc_CompanyStoreSupply(p, key)
    elseif raw == 'ZOC4' then
        call WC3Poc_CompanyWarOrder(p, key, true)
    elseif raw == 'ZOC5' then
        call WC3Poc_CompanyWarOrder(p, key, false)
    elseif raw == 'ZOC6' then
        return WC3Poc_HarborWatchOrder(p, i, key)
    else
        return false
    endif
    return WC3PocCompanyRations[key] != prior
endfunction

function WC3Poc_NativeCompanyCast takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer raw = GetSpellAbilityId()
    if raw == 'ZOC1' or raw == 'ZOC2' or raw == 'ZOC3' or raw == 'ZOC4' or raw == 'ZOC5' or raw == 'ZOC6' or raw == 'ZOC7' or raw == 'ZOC8' or raw == 'ZOC9' or raw == 'ZOCA' or raw == 'ZOCX' then
        call WC3Poc_NativeCompanyAction(p, GetPlayerId(p), GetTriggerUnit(), raw)
    endif
    set p = null
endfunction
