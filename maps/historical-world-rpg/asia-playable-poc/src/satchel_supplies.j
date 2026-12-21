// Only authored, explicitly registered player-use stacks may be rerouted.
// Original native items and bulk cargo never enter this transaction.
function WC3Poc_SupplyRegistered takes player p, item it returns boolean
    local integer id = 0
    local integer raw = 0
    if WC3PocSatchelItems == null or it == null then
        return false
    endif
    set raw = GetItemTypeId(it)
    if WC3Poc_SupplyStackLimit(raw) <= 0 then
        return false
    endif
    set id = GetHandleId(it)
    return LoadInteger(WC3PocSatchelItems, id, 0) == raw and LoadInteger(WC3PocSatchelItems, id, 3) == GetPlayerId(p) + 1 and not LoadBoolean(WC3PocSatchelItems, id, 2)
endfunction

function WC3Poc_SupplyTopUp takes player p, item source, item target, integer raw, integer maxSize, integer left returns integer
    local integer held = 0
    local integer moved = 0
    if left <= 0 or target == null or source == target or GetItemTypeId(target) != raw or not WC3Poc_SupplyRegistered(p, target) then
        return left
    endif
    set held = GetItemCharges(target)
    if held <= 0 or held >= maxSize then
        return left
    endif
    set moved = IMinBJ(left, maxSize - held)
    call SetItemCharges(target, held + moved)
    return left - moved
endfunction

function WC3Poc_SupplyRoute takes player p, unit hero, item source returns boolean
    local integer i = GetPlayerId(p)
    local integer index = 0
    local integer raw = 0
    local integer maxSize = 0
    local integer left = 0
    local integer before = 0
    local integer id = 0
    local integer n = 0
    local integer cell = 0
    local integer free = 0
    local integer quick = 0
    local boolean held = false
    local boolean accepted = false
    local real dx = 0.
    local real dy = 0.
    if i < 0 or i >= 12 or WC3PocSupplyBusy[i] or hero == null or GetOwningPlayer(hero) != p or not IsUnitType(hero, UNIT_TYPE_HERO) or not WC3Poc_PortVisitorValid(hero) or not WC3Poc_SupplyRegistered(p, source) then
        return false
    endif
    set held = UnitHasItem(hero, source)
    set id = GetHandleId(source)
    set raw = GetItemTypeId(source)
    set maxSize = WC3Poc_SupplyStackLimit(raw)
    set left = GetItemCharges(source)
    set before = left
    if left <= 0 or left > maxSize or LoadInteger(WC3PocSatchelItems, id, 1) != 0 then
        return false
    endif
    if not held then
        if IsItemOwned(source) or not IsItemVisible(source) then
            return false
        endif
        set dx = GetUnitX(hero) - GetItemX(source)
        set dy = GetUnitY(hero) - GetItemY(source)
        if dx * dx + dy * dy > 14400.0 then
            return false
        endif
    endif
    set index = WC3Poc_SatchelIndexForHero(p, hero, false)
    set quick = UnitInventorySize(hero)
    set WC3PocSupplyBusy[i] = true
    loop
        exitwhen n >= quick or left <= 0
        set left = WC3Poc_SupplyTopUp(p, source, UnitItemInSlot(hero, n), raw, maxSize, left)
        set n = n + 1
    endloop
    set n = 0
    loop
        exitwhen index == 0 or n >= 180 or left <= 0
        if WC3Poc_BagSlotUnlocked(index, n) then
            set cell = WC3Poc_PaidCell(index, n)
            set left = WC3Poc_SupplyTopUp(p, source, WC3Poc_SatchelAtCell(p, cell), raw, maxSize, left)
            if free == 0 and WC3Poc_PaidRead(cell) == null and not WC3Poc_PaidBusy(cell) then
                set free = cell
            endif
        endif
        set n = n + 1
    endloop
    if left <= 0 then
        // The source is consumed only after every unit has an exact destination.
        call RemoveItem(source)
        call FlushChildHashtable(WC3PocSatchelItems, id)
        set accepted = true
    else
        if left != before then
            call SetItemCharges(source, left)
            set accepted = true
        endif
        if held then
            set accepted = true
        else
            set n = 0
            loop
                exitwhen n >= quick or UnitHasItem(hero, source) or IsItemOwned(source)
                if UnitItemInSlot(hero, n) == null then
                    call UnitAddItem(hero, source)
                    exitwhen true
                endif
                set n = n + 1
            endloop
            if UnitHasItem(hero, source) then
                set accepted = true
            elseif free > 0 and GetItemTypeId(source) == raw and not IsItemOwned(source) and IsItemVisible(source) then
                call SetItemVisible(source, false)
                if not IsItemVisible(source) and not IsItemOwned(source) and GetItemTypeId(source) == raw then
                    call WC3Poc_PaidWrite(free, source)
                    call SaveInteger(WC3PocSatchelItems, id, 1, free)
                    set accepted = true
                endif
            endif
            // Unaccepted units stay on the same visible world item.
        endif
    endif
    set WC3PocSupplyBusy[i] = false
    return accepted
endfunction

function WC3Poc_SupplyPickup takes nothing returns nothing
    local unit hero = GetTriggerUnit()
    local player p = GetOwningPlayer(hero)
    call WC3Poc_SupplyRoute(p, hero, GetManipulatedItem())
    set p = null
    set hero = null
endfunction

function WC3Poc_SupplyTargetOrder takes nothing returns nothing
    local unit hero = GetTriggerUnit()
    local player p = GetOwningPlayer(hero)
    local item it = GetOrderTargetItem()
    if it != null and (GetIssuedOrderId() == OrderId("smart") or GetIssuedOrderId() == OrderId("itemget")) then
        call WC3Poc_SupplyRoute(p, hero, it)
    endif
    set it = null
    set p = null
    set hero = null
endfunction

function WC3Poc_SupplyInit takes nothing returns nothing
    local trigger pickup = CreateTrigger()
    local trigger target = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        call TriggerRegisterPlayerUnitEvent(pickup, Player(i), EVENT_PLAYER_UNIT_PICKUP_ITEM, null)
        call TriggerRegisterPlayerUnitEvent(target, Player(i), EVENT_PLAYER_UNIT_ISSUED_TARGET_ORDER, null)
        set i = i + 1
    endloop
    call TriggerAddAction(pickup, function WC3Poc_SupplyPickup)
    call TriggerAddAction(target, function WC3Poc_SupplyTargetOrder)
    set pickup = null
    set target = null
endfunction

function WC3Poc_SupplyRoom takes player p, unit hero, integer raw returns boolean
    local integer n = 0
    local integer cap = WC3Poc_SupplyStackLimit(raw)
    local integer index = WC3Poc_SatchelIndexForHero(p, hero, false)
    local integer cell = 0
    local item it = null
    if cap <= 0 or hero == null or GetOwningPlayer(hero) != p then
        return false
    endif
    loop
        exitwhen n >= UnitInventorySize(hero)
        set it = UnitItemInSlot(hero, n)
        if it == null or (GetItemTypeId(it) == raw and WC3Poc_SupplyRegistered(p, it) and GetItemCharges(it) > 0 and GetItemCharges(it) < cap) then
            set it = null
            return true
        endif
        set n = n + 1
    endloop
    set n = 0
    loop
        exitwhen index == 0 or n >= 180
        if WC3Poc_BagSlotUnlocked(index, n) then
            set cell = WC3Poc_PaidCell(index, n)
            set it = WC3Poc_SatchelAtCell(p, cell)
            if not WC3Poc_PaidBusy(cell) and ((it == null and WC3Poc_PaidRead(cell) == null) or (it != null and GetItemTypeId(it) == raw and WC3Poc_SupplyRegistered(p, it) and GetItemCharges(it) > 0 and GetItemCharges(it) < cap)) then
                set it = null
                return true
            endif
        endif
        set n = n + 1
    endloop
    set it = null
    return false
endfunction

function WC3Poc_SupplyVendorRaw takes integer option returns integer
    if option == 8 then
        return 'ZP01'
    elseif option == 9 then
        return 'ZP02'
    endif
    return 0
endfunction

function WC3Poc_SupplyBuy takes player p, integer i, integer site, unit hero, integer option, integer quote returns boolean
    local integer raw = WC3Poc_SupplyVendorRaw(option)
    local integer price = WC3Poc_SupplyGold(raw)
    local integer id = 0
    local item it = null
    local boolean ok = false
    if price <= 0 or quote != price or not WC3Poc_BagDealAllowed(p, i, site, hero) or WC3PocSupplyTradeBusy[i] or not WC3Poc_SupplyRoom(p, hero, raw) or GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) < price then
        return false
    endif
    set WC3PocSupplyTradeBusy[i] = true
    set it = CreateItem(raw, GetUnitX(hero), GetUnitY(hero))
    if it != null and GetItemTypeId(it) == raw and not IsItemOwned(it) then
        set id = GetHandleId(it)
        if WC3Poc_StoryCost(p, price, 0) then
            call SetItemCharges(it, 1)
            call SaveInteger(WC3PocSatchelItems, id, 0, raw)
            call SaveInteger(WC3PocSatchelItems, id, 3, i + 1)
            set ok = WC3Poc_SupplyRoute(p, hero, it)
            if not ok and GetItemTypeId(it) == raw and not IsItemOwned(it) and LoadInteger(WC3PocSatchelItems, id, 1) == 0 then
                // One paid unit has no partial-transfer state. If no native slot
                // accepted it, refund and remove this exact, still-unowned item.
                call RemoveItem(it)
                call FlushChildHashtable(WC3PocSatchelItems, id)
                call WC3Poc_StoryCost(p, -price, 0)
            elseif not ok then
                // An engine handler took custody; never give a free duplicate.
                set ok = true
            endif
        else
            call RemoveItem(it)
        endif
    endif
    set WC3PocSupplyTradeBusy[i] = false
    set it = null
    return ok
endfunction

function WC3Poc_SupplyUse takes player p, integer i, unit hero, integer location, item it returns boolean
    local integer cell = 0
    local integer raw = 0
    local integer id = 0
    local integer amount = 0
    local real hp = 0.
    local real mp = 0.
    local real health = 0.
    local real mana = 0.
    if i < 0 or i >= 12 or i != GetPlayerId(p) or WC3PocSupplyBusy[i] or hero == null or WC3Poc_InvSelectedHero(p) != hero or GetOwningPlayer(hero) != p or not WC3Poc_PortVisitorValid(hero) or not WC3Poc_SupplyRegistered(p, it) then
        return false
    endif
    if location < 0 then
        if not UnitHasItem(hero, it) or WC3Poc_InvBagItem(p, hero, -location - 1) != it then
            return false
        endif
    else
        set cell = WC3Poc_PaidCell(WC3Poc_SatchelIndex(p, hero, false), location)
        if cell == 0 or WC3Poc_SatchelAtCell(p, cell) != it then
            return false
        endif
    endif
    set id = GetHandleId(it)
    set raw = GetItemTypeId(it)
    set amount = GetItemCharges(it)
    if amount <= 0 or amount > WC3Poc_SupplyStackLimit(raw) then
        return false
    endif
    set hp = GetWidgetLife(hero)
    set mp = GetUnitState(hero, UNIT_STATE_MANA)
    set health = RMinBJ(I2R(BlzGetUnitMaxHP(hero)), hp + I2R(WC3Poc_SupplyHealth(raw)))
    set mana = RMinBJ(I2R(BlzGetUnitMaxMana(hero)), mp + I2R(WC3Poc_SupplyMana(raw)))
    if health <= hp and mana <= mp then
        return false
    endif
    set WC3PocSupplyBusy[i] = true
    call SaveBoolean(WC3PocSatchelItems, id, 2, true)
    if amount == 1 then
        if cell > 0 then
            call WC3Poc_PaidWrite(cell, null)
        endif
        call RemoveItem(it)
        call FlushChildHashtable(WC3PocSatchelItems, id)
    else
        call SetItemCharges(it, amount - 1)
        call SaveBoolean(WC3PocSatchelItems, id, 2, false)
    endif
    if health > hp then
        call SetWidgetLife(hero, health)
    endif
    if mana > mp then
        call SetUnitState(hero, UNIT_STATE_MANA, mana)
    endif
    set WC3PocSupplyBusy[i] = false
    return true
endfunction
