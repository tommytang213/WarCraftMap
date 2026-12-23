// Reuse of the native starter hull command for verified acquired classes. These six acquired
// original classes have exactly the starter's button/order abilities or a
// strict subset. Unknown default slots and engine rendering remain untested.
function WC3Poc_NativeHullCompatible takes unit ship returns boolean
    local integer raw = 0
    if ship == null then
        return false
    endif
    set raw = GetUnitTypeId(ship)
    if raw != 'o001' and raw != 'o002' and raw != 'o003' and raw != 'o004' and raw != 'o008' and raw != 'h01T' then
        return false
    endif
    // Reject a changed native command set rather than displacing a refit.
    if GetUnitAbilityLevel(ship, 'A029') == 0 or GetUnitAbilityLevel(ship, 'S000') == 0 or GetUnitAbilityLevel(ship, 'Slo3') == 0 or GetUnitAbilityLevel(ship, 'Sdro') == 0 then
        return false
    endif
    if (raw == 'o001' or raw == 'o002') and GetUnitAbilityLevel(ship, 'A008') == 0 then
        return false
    endif
    return GetUnitAbilityLevel(ship, 'A04O') == 0 and GetUnitAbilityLevel(ship, 'A09V') == 0 and GetUnitAbilityLevel(ship, 'A09U') == 0 and GetUnitAbilityLevel(ship, 'A09W') == 0 and GetUnitAbilityLevel(ship, 'A09X') == 0 and GetUnitAbilityLevel(ship, 'A06R') == 0 and GetUnitAbilityLevel(ship, 'A09T') == 0 and GetUnitAbilityLevel(ship, 'A07C') == 0
endfunction

function WC3Poc_NativeHullAttach takes player p, integer i, unit ship returns boolean
    local integer key = 0
    local boolean registered = false
    if not WC3PocWorldLive or WC3PocNativeHullRegistry == null or not WC3Poc_WorldHullReadReady(p, i, ship) then
        return false
    endif
    set key = GetHandleId(ship)
    set registered = LoadUnitHandle(WC3PocNativeHullRegistry, key, 0) == ship
    if not WC3Poc_NativeHullCompatible(ship) then
        if registered then
            if GetUnitAbilityLevel(ship, 'ZQ02') > 0 then
                call UnitRemoveAbility(ship, 'ZQ02')
            endif
            call RemoveSavedHandle(WC3PocNativeHullRegistry, key, 0)
        endif
        return false
    endif
    if GetUnitAbilityLevel(ship, 'ZQ02') > 0 then
        // Never adopt a preexisting or original starter command as acquired-hull work.
        return registered
    endif
    if UnitAddAbility(ship, 'ZQ02') then
        if SaveUnitHandle(WC3PocNativeHullRegistry, key, 0, ship) then
            return true
        endif
        call UnitRemoveAbility(ship, 'ZQ02')
    endif
    return false
endfunction

function WC3Poc_NativeHullAction takes player p, integer i, unit ship returns boolean
    if not WC3PocWorldLive or WC3PocNativeHullRegistry == null or not WC3Poc_WorldHullReadReady(p, i, ship) or LoadUnitHandle(WC3PocNativeHullRegistry, GetHandleId(ship), 0) != ship or GetUnitAbilityLevel(ship, 'ZQ02') == 0 or not WC3Poc_NativeHullCompatible(ship) then
        return false
    endif
    if WC3Poc_WorldHelmSlot(p, i, ship) == 7 and WC3Poc_WorldHelmOpen(p, i, ship) then
        return true
    endif
    return WC3Poc_WorldHullReport(p, i, ship)
endfunction
