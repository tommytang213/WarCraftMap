function WC3Poc_OriginalHireAt takes integer raw, unit seller returns boolean
    // @NATIVE_HIRE_MATCH@
    return false
endfunction

function WC3Poc_OriginalHireAttach takes player p, unit seller, unit buyer, unit hero returns boolean
    local integer i = GetPlayerId(p)
    if i < 0 or i >= 6 or seller == null or buyer == null or hero == null or GetOwningPlayer(buyer) != p or GetOwningPlayer(hero) != p or GetWidgetLife(hero) <= 0.405 or not IsUnitType(hero, UNIT_TYPE_HERO) or IsUnitIllusion(hero) or GetUnitAbilityLevel(hero, 'ZQ01') != 0 then
        return false
    endif
    if not WC3Poc_OriginalHireAt(GetUnitTypeId(hero), seller) then
        return false
    endif
    // Do not clone the native hero, allocate a bag or change a learned skill.
    return UnitAddAbility(hero, 'ZQ01')
endfunction

function WC3Poc_OriginalHireSale takes nothing returns nothing
    local unit hero = GetSoldUnit()
    if hero != null then
        call WC3Poc_OriginalHireAttach(GetOwningPlayer(hero), GetSellingUnit(), GetBuyingUnit(), hero)
    endif
    set hero = null
endfunction

function WC3Poc_OriginalShopGearInit takes nothing returns nothing
    local trigger sale = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(sale, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(sale, function WC3Poc_OriginalHireSale)
    set sale = null
endfunction
