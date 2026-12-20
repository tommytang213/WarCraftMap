// Experimental typed equipment authority. Passive objects never get stock
// Warcraft abilities; exact slot ownership is the only source of effects.
function WC3Poc_SatchelGearSlot takes item it returns integer
    if it == null then
        return -1
    endif
    if GetItemTypeId(it) == 'ZE01' then
        return 0
    elseif GetItemTypeId(it) == 'ZE02' then
        return 1
    elseif GetItemTypeId(it) == 'ZE03' then
        return 2
    elseif GetItemTypeId(it) == 'ZE04' then
        return 3
    elseif GetItemTypeId(it) == 'ZE05' then
        return 4
    elseif GetItemTypeId(it) == 'ZE06' then
        return 5
    elseif GetItemTypeId(it) == 'ZE07' then
        return 0
    elseif GetItemTypeId(it) == 'ZE08' then
        return 1
    elseif GetItemTypeId(it) == 'ZE09' then
        return 2
    elseif GetItemTypeId(it) == 'ZE0A' then
        return 3
    elseif GetItemTypeId(it) == 'ZE0B' then
        return 4
    elseif GetItemTypeId(it) == 'ZE0C' then
        return 5
    endif
    return -1
endfunction

function WC3Poc_SatchelGearItem takes player p, unit hero, integer slot returns item
    local integer index = WC3Poc_SatchelIndex(p, hero, false)
    local item it = null
    if index == 0 or slot < 0 or slot >= 6 then
        return null
    endif
    set it = WC3Poc_SatchelAtCell(p, index * 32 + 24 + slot)
    if WC3Poc_SatchelGearSlot(it) != slot then
        set it = null
        return null
    endif
    set it = null
    return WC3PocSatchelCell[index * 32 + 24 + slot]
endfunction

// Both quotes are exact handles. A swap never calls native item moves, so
// no inherited pickup/drop action can run during the custody transaction.
function WC3Poc_SatchelChangeGear takes player p, unit hero, integer port, integer bag, integer slot, item expectedBag, item expectedGear returns boolean
    local integer index = WC3Poc_SatchelIndex(p, hero, false)
    local integer bagCell = index * 32 + bag
    local integer gearCell = index * 32 + 24 + slot
    if index == 0 or bag < 0 or bag >= 24 or slot < 0 or slot >= 6 or (expectedBag == null and expectedGear == null) or expectedBag == expectedGear or port <= 0 or WC3Poc_FindPort(p, hero) != port or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    if WC3PocSatchelCellBusy[bagCell] or WC3PocSatchelCellBusy[gearCell] or WC3PocSatchelCell[bagCell] != expectedBag or WC3PocSatchelCell[gearCell] != expectedGear then
        return false
    endif
    if expectedBag != null and (WC3Poc_SatchelAtCell(p, bagCell) != expectedBag or WC3Poc_SatchelGearSlot(expectedBag) != slot) then
        return false
    endif
    if expectedGear != null and WC3Poc_SatchelGearItem(p, hero, slot) != expectedGear then
        return false
    endif
    // All calls below are synchronized hashtable writes only.
    set WC3PocSatchelCell[bagCell] = expectedGear
    set WC3PocSatchelCell[gearCell] = expectedBag
    if expectedBag != null then
        call SaveInteger(WC3PocSatchelItems, GetHandleId(expectedBag), 1, gearCell)
    endif
    if expectedGear != null then
        call SaveInteger(WC3PocSatchelItems, GetHandleId(expectedGear), 1, bagCell)
    endif
    return true
endfunction
