// The inherited ZQ02 retains its exact native command-card position, now
// opens a native spellbook. No extra root command or ordinary dialog.
function WC3Poc_NativeShipCommissioned takes player p, integer i, unit ship returns integer
    local integer n = 1
    local integer raw = GetUnitTypeId(ship)
    if i < 0 or i >= 12 or i != GetPlayerId(p) or ship == null or GetOwningPlayer(ship) != p or (raw != 'hbot' and raw != 'hbsh' and raw != 'ZHS1' and raw != 'ZHS2' and raw != 'ZHS3' and raw != 'ZHS4' and raw != 'ZHS5' and raw != 'ZHS6') then
        return 0
    endif
    loop
        exitwhen n > 6
        if WC3PocShip[i * 8 + n] == ship then
            return n
        endif
        set n = n + 1
    endloop
    return 0
endfunction

function WC3Poc_NativeShipOrderBaseReady takes unit ship returns boolean
    return GetUnitAbilityLevel(ship, 'A03Z') == 0 and GetUnitAbilityLevel(ship, 'A07O') == 0 and GetUnitAbilityLevel(ship, 'Absk') == 0 and GetUnitAbilityLevel(ship, 'Aroa') == 0 and GetUnitAbilityLevel(ship, 'Awrs') == 0 and GetUnitAbilityLevel(ship, 'AHtc') == 0 and GetUnitAbilityLevel(ship, 'AOwk') == 0 and GetUnitAbilityLevel(ship, 'Acht') == 0 and GetUnitAbilityLevel(ship, 'AHds') == 0 and GetUnitAbilityLevel(ship, 'A07E') == 0 and GetUnitAbilityLevel(ship, 'AEfk') == 0 and GetUnitAbilityLevel(ship, 'A07A') == 0 and GetUnitAbilityLevel(ship, 'AEsf') == 0 and GetUnitAbilityLevel(ship, 'A03V') == 0 and GetUnitAbilityLevel(ship, 'AOww') == 0
endfunction

// Only the six exact original armed hulls can receive the standalone
// marker: their base command grids occupy (0..3,2), not (3,1). Never
// attach the entire spellbook or claim a preexisting ability.
function WC3Poc_NativeShipEscortMarkerEligible takes player p, integer i, unit ship returns boolean
    if i < 0 or i >= 12 or not WC3PocWorldLive or WC3PocNativeShipOrderRegistry == null or not WC3Poc_WorldHullReadReady(p, i, ship) or WC3PocUiPage[i] != null or IsUnitHidden(ship) or IsUnitLoaded(ship) or IsUnitIllusion(ship) or GetUnitAbilityLevel(ship, 'ZQ02') > 0 or not WC3Poc_OriginalWarship(ship) then
        return false
    endif
    return WC3Poc_ImportOriginalEscortActive(i, ship) and WC3Poc_ImportLive(WC3PocImportShip[WC3PocEscortAssignment[i]]) and WC3Poc_NativeShipOrderBaseReady(ship) and OrderId("divineshield") != 0
endfunction

function WC3Poc_NativeShipEscortMarkerClear takes integer i returns nothing
    local unit ship = WC3PocNativeShipEscortMarker[i]
    if ship != null and WC3PocNativeShipOrderRegistry != null and LoadUnitHandle(WC3PocNativeShipOrderRegistry, GetHandleId(ship), 1) == ship then
        call UnitRemoveAbility(ship, 'ZOS8')
        call RemoveSavedHandle(WC3PocNativeShipOrderRegistry, GetHandleId(ship), 1)
    endif
    set WC3PocNativeShipEscortMarker[i] = null
    set ship = null
endfunction

function WC3Poc_NativeShipEscortMarkerSync takes player p, integer i, unit ship returns boolean
    local integer shipHandleId = GetHandleId(ship)
    if WC3PocNativeShipEscortMarker[i] != ship or not WC3Poc_NativeShipEscortMarkerEligible(p, i, ship) then
        call WC3Poc_NativeShipEscortMarkerClear(i)
    endif
    if not WC3Poc_NativeShipEscortMarkerEligible(p, i, ship) then
        return false
    endif
    if GetUnitAbilityLevel(ship, 'ZOS8') > 0 then
        return WC3PocNativeShipEscortMarker[i] == ship and LoadUnitHandle(WC3PocNativeShipOrderRegistry, shipHandleId, 1) == ship
    endif
    if UnitAddAbility(ship, 'ZOS8') then
        if SaveUnitHandle(WC3PocNativeShipOrderRegistry, shipHandleId, 1, ship) then
            set WC3PocNativeShipEscortMarker[i] = ship
            return true
        endif
        call UnitRemoveAbility(ship, 'ZOS8')
    endif
    return false
endfunction

function WC3Poc_NativeShipEscortMarkerCast takes player p, integer i, unit ship returns boolean
    local unit convoy = null
    if not WC3Poc_NativeShipEscortMarkerEligible(p, i, ship) or WC3PocNativeShipEscortMarker[i] != ship or LoadUnitHandle(WC3PocNativeShipOrderRegistry, GetHandleId(ship), 1) != ship or GetUnitAbilityLevel(ship, 'ZOS8') == 0 then
        return false
    endif
    set convoy = WC3PocImportShip[WC3PocEscortAssignment[i]]
    call PingMinimapForPlayer(p, GetUnitX(convoy), GetUnitY(convoy), 5.0)
    call WC3Poc_Say(p, "已標示本船護航的商船隊。")
    set convoy = null
    return true
endfunction

function WC3Poc_NativeShipOrderAttach takes player p, integer i, unit ship returns boolean
    local integer shipHandleId = GetHandleId(ship)
    if not WC3PocWorldLive or WC3PocNativeShipOrderRegistry == null or not WC3Poc_WorldHullReadReady(p, i, ship) then
        return false
    endif
    if WC3Poc_NativeShipEscortMarkerEligible(p, i, ship) then
        return WC3Poc_NativeShipEscortMarkerSync(p, i, ship)
    endif
    if WC3Poc_NativeShipCommissioned(p, i, ship) == 0 or not WC3Poc_NativeShipOrderBaseReady(ship) then
        if LoadUnitHandle(WC3PocNativeShipOrderRegistry, shipHandleId, 0) == ship then
            call UnitRemoveAbility(ship, 'ZQ02')
            call RemoveSavedHandle(WC3PocNativeShipOrderRegistry, shipHandleId, 0)
        endif
        return false
    endif
    if GetUnitAbilityLevel(ship, 'ZQ02') > 0 then
        return LoadUnitHandle(WC3PocNativeShipOrderRegistry, shipHandleId, 0) == ship
    endif
    if OrderId("berserk") == 0 or OrderId("roar") == 0 or OrderId("stomp") == 0 or OrderId("howlofterror") == 0 or OrderId("thunderclap") == 0 or OrderId("windwalk") == 0 or OrderId("taunt") == 0 or OrderId("divineshield") == 0 or OrderId("fanofknives") == 0 or OrderId("starfall") == 0 or OrderId("whirlwind") == 0 then
        return false
    endif
    if UnitAddAbility(ship, 'ZQ02') then
        if SaveUnitHandle(WC3PocNativeShipOrderRegistry, shipHandleId, 0, ship) then
            return true
        endif
        call UnitRemoveAbility(ship, 'ZQ02')
    endif
    return false
endfunction

function WC3Poc_NativeShipOrderReady takes player p, integer i, unit ship returns boolean
    if not WC3PocWorldLive or i < 0 or i >= 12 or i != GetPlayerId(p) or not WC3Poc_WorldHullReadReady(p, i, ship) or GetUnitAbilityLevel(ship, 'ZQ02') == 0 or WC3PocUiPage[i] != null or IsUnitHidden(ship) or IsUnitLoaded(ship) or IsUnitIllusion(ship) or not WC3Poc_NativeShipOrderBaseReady(ship) then
        return false
    endif
    if i < 6 and WC3PocStarterHull[i] == ship and (GetUnitTypeId(ship) == 'o005' or GetUnitTypeId(ship) == 'h003') then
        return true
    endif
    if WC3PocNativeHullRegistry != null and LoadUnitHandle(WC3PocNativeHullRegistry, GetHandleId(ship), 0) == ship and WC3Poc_NativeHullCompatible(ship) then
        return true
    endif
    return WC3PocNativeShipOrderRegistry != null and LoadUnitHandle(WC3PocNativeShipOrderRegistry, GetHandleId(ship), 0) == ship and WC3Poc_NativeShipCommissioned(p, i, ship) > 0
endfunction

function WC3Poc_NativeShipSurveyClear takes integer i returns nothing
    set WC3PocNativeShipSurveyActor[i] = null
    set WC3PocNativeShipSurveySerial[i] = 0
    set WC3PocNativeShipSurveyCourse[i] = 0
endfunction

function WC3Poc_NativeShipSurveyReady takes player p, integer i, unit ship returns boolean
    return WC3Poc_NativeShipOrderReady(p, i, ship) and WC3PocSurveyCourse[i] > 0 and WC3PocSurveyHull[i] == ship and WC3Poc_SurveyHullValid(p, i, WC3PocSurveyKey[i], ship)
endfunction

function WC3Poc_NativeShipSurveySelect takes integer i, unit target returns nothing
    if WC3PocNativeShipEscortMarker[i] != null and WC3PocNativeShipEscortMarker[i] != target then
        call WC3Poc_NativeShipEscortMarkerClear(i)
    endif
    if WC3PocNativeShipSurveyActor[i] != null and WC3PocNativeShipSurveyActor[i] != target then
        call WC3Poc_NativeShipSurveyClear(i)
    endif
endfunction

function WC3Poc_NativeShipSurveyMaintain takes player p, integer i returns nothing
    call WC3Poc_NativeShipEscortMarkerSync(p, i, WC3PocCivicWoodActor[i])
    if WC3PocNativeShipSurveyActor[i] != null and (not WC3Poc_NativeShipSurveyReady(p, i, WC3PocNativeShipSurveyActor[i]) or WC3PocNativeShipSurveySerial[i] != WC3PocSurveySerial[i] or WC3PocNativeShipSurveyCourse[i] != WC3PocSurveyCourse[i]) then
        call WC3Poc_NativeShipSurveyClear(i)
    endif
endfunction

function WC3Poc_NativeShipSurveyAction takes player p, integer i, unit ship, boolean abandon returns boolean
    local integer next = 0
    if not WC3Poc_NativeShipSurveyReady(p, i, ship) then
        call WC3Poc_NativeShipSurveyClear(i)
        call WC3Poc_Say(p, "沒有此船的活躍勘察。請在琉球海圖勘察署選擇航程。")
        return false
    endif
    if abandon then
        if WC3PocNativeShipSurveyActor[i] == ship and WC3PocNativeShipSurveySerial[i] == WC3PocSurveySerial[i] and WC3PocNativeShipSurveyCourse[i] == WC3PocSurveyCourse[i] then
            call WC3Poc_NativeShipSurveyClear(i)
            call WC3Poc_SurveyCancel(i)
            call WC3Poc_Say(p, "已放棄本次勘察，費用不退。")
            return true
        endif
        set WC3PocNativeShipSurveyActor[i] = ship
        set WC3PocNativeShipSurveySerial[i] = WC3PocSurveySerial[i]
        set WC3PocNativeShipSurveyCourse[i] = WC3PocSurveyCourse[i]
        call WC3Poc_Say(p, "放棄此船當前勘察，費用不退。再按放棄勘察確認。")
        return true
    endif
    call WC3Poc_NativeShipSurveyClear(i)
    set next = WC3Poc_SurveyNext(i)
    if next <= 0 or not WC3Poc_PoliticalTradeOpen(p, next) then
        call WC3Poc_Say(p, "下一勘察港口尚未開放。")
        return false
    endif
    if WC3Poc_ExactVesselPort(p, ship) == next then
        return WC3Poc_SurveyCheck(p, i)
    endif
    call WC3Poc_RoutePing(p, next, "海圖勘察", ship)
    return true
endfunction

function WC3Poc_NativeShipOrderAction takes player p, integer i, unit ship, integer raw returns boolean
    local integer n = 0
    local integer port = 0
    local integer site = 0
    local integer key = 0
    if raw == 'ZOS8' and WC3Poc_NativeShipEscortMarkerCast(p, i, ship) then
        return true
    endif
    if not WC3Poc_NativeShipOrderReady(p, i, ship) then
        return false
    endif
    if raw != 'ZOSA' then
        call WC3Poc_NativeShipSurveyClear(i)
    endif
    if raw == 'ZOS9' or raw == 'ZOSA' then
        call WC3Poc_NativeRepairClear(i)
        return WC3Poc_NativeShipSurveyAction(p, i, ship, raw == 'ZOSA')
    endif
    if raw != 'ZOS5' then
        call WC3Poc_NativeRepairClear(i)
    endif
    if raw == 'ZOS1' then
        return WC3Poc_WorldHullReport(p, i, ship)
    endif
    if raw == 'ZOS8' then
        set n = WC3PocEscortAssignment[i]
        if n > 0 and WC3PocImportEscortHull[n] == ship and WC3Poc_ImportEscortValid(n) and WC3Poc_ImportLive(WC3PocImportShip[n]) then
            call PingMinimapForPlayer(p, GetUnitX(WC3PocImportShip[n]), GetUnitY(WC3PocImportShip[n]), 5.0)
            call WC3Poc_Say(p, "已標示本船護航的商船隊。")
            return true
        endif
    endif
    if raw == 'ZOS5' then
        set port = WC3Poc_FindPort(p, ship)
        set site = WC3Poc_WorldServiceYardSite(p, port, ship)
        if site > 0 then
            return WC3Poc_NativeRepairAction(p, i, site, ship)
        endif
        call WC3Poc_NativeRepairClear(i)
        call WC3Poc_Say(p, "請先到可使用的實際船廠泊位。")
        return false
    endif
    set n = WC3Poc_WorldHelmSlot(p, i, ship)
    if n == 0 then
        call WC3Poc_Say(p, "先將本船停泊於合資格港口，或選擇船冊內的本船。")
        return false
    endif
    if raw == 'ZOS4' then
        call WC3Poc_ShipCargoOrder(p, i, 3)
        return WC3PocPreferredCarrier[i] == null
    endif
    if n == 7 then
        if raw == 'ZOS6' or raw == 'ZOS8' or raw == 'ZOSB' or not WC3Poc_OriginalShipDock(p, ship, WC3Poc_ExactVesselPort(p, ship)) then
            call WC3Poc_Say(p, "此項服務需要合資格已登記船隻及可用泊位。")
            return false
        endif
    elseif not WC3Poc_ShipSelect(p, i, n) then
        return false
    endif
    set key = i * 8 + n
    if raw == 'ZOS2' then
        call WC3Poc_ShipCargoOrder(p, i, 1)
        return WC3PocPreferredCarrier[i] == ship
    elseif raw == 'ZOS3' then
        if WC3PocCarrier[i] == ship then
            return false
        endif
        call WC3Poc_ShipCargoOrder(p, i, 2)
        return WC3PocCarrier[i] == ship
    elseif raw == 'ZOS6' then
        if WC3PocPatrolPort[i] != 0 then
            return false
        endif
        call WC3Poc_ShipPatrol(p)
        return WC3PocPatrolPort[i] > 0 and WC3PocPatrolShip[i] == key
    elseif raw == 'ZOS7' then
        if WC3PocPatrolPort[i] != 0 then
            return false
        endif
        call WC3Poc_ShipScreen(p)
        return WC3PocPatrolPort[i] > 0 and WC3PocPatrolShip[i] == key
    elseif raw == 'ZOSB' then
        if WC3PocPatrolPort[i] != 0 then
            return false
        endif
        call WC3Poc_ShipRaid(p)
        return WC3PocPatrolPort[i] > 0 and WC3PocPatrolShip[i] == key and WC3PocPatrolRaid[i]
    elseif raw == 'ZOS8' then
        return WC3Poc_ShipSpecial(p, i, key, WC3Poc_FindPort(p, ship))
    endif
    return false
endfunction

function WC3Poc_NativeShipOrderCast takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer raw = GetSpellAbilityId()
    if raw == 'ZOS1' or raw == 'ZOS2' or raw == 'ZOS3' or raw == 'ZOS4' or raw == 'ZOS5' or raw == 'ZOS6' or raw == 'ZOS7' or raw == 'ZOS8' or raw == 'ZOS9' or raw == 'ZOSA' or raw == 'ZOSB' then
        call WC3Poc_NativeShipOrderAction(p, GetPlayerId(p), GetTriggerUnit(), raw)
    endif
    set p = null
endfunction
