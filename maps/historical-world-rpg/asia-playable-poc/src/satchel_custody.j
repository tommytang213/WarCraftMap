// Development module. No item types are enabled by default.
// Calls are synchronized only. The inherited quick inventory stays authoritative.
function WC3Poc_SatchelIndexForHero takes player p, unit hero, boolean allocate returns integer
    local integer i = GetPlayerId(p)
    local integer k = i * 16 + 1
    local integer vacant = 0
    if i < 0 or i >= 12 or hero == null then
        return 0
    endif
    loop
        exitwhen k > i * 16 + 12
        if WC3PocSatchelHero[k] == hero then
            return k
        endif
        if WC3PocSatchelHero[k] == null and vacant == 0 then
            set vacant = k
        endif
        set k = k + 1
    endloop
    if allocate and vacant > 0 then
        set WC3PocSatchelHero[vacant] = hero
        return vacant
    endif
    return 0
endfunction

function WC3Poc_SatchelIndex takes player p, unit hero, boolean allocate returns integer
    if hero == null or hero != WC3Poc_InvSelectedHero(p) then
        return 0
    endif
    return WC3Poc_SatchelIndexForHero(p, hero, allocate)
endfunction

// Bag and gear share one exact-handle ledger. Positions 0-23 are bag,
// 24-29 typed equipment, and 30-31 reserved. Native quick slots are separate.
function WC3Poc_SatchelAtCell takes player p, integer cell returns item
    local item it = null
    local integer id = 0
    if cell < 32 or cell >= 6144 or WC3PocSatchelItems == null or WC3PocSatchelCellBusy[cell] then
        return null
    endif
    set it = WC3PocSatchelCell[cell]
    if it == null or GetItemTypeId(it) == 0 or IsItemOwned(it) or IsItemVisible(it) then
        set it = null
        return null
    endif
    set id = GetHandleId(it)
    if LoadInteger(WC3PocSatchelItems, id, 0) != GetItemTypeId(it) or LoadInteger(WC3PocSatchelItems, id, 1) != cell or LoadInteger(WC3PocSatchelItems, id, 3) != GetPlayerId(p) + 1 or LoadBoolean(WC3PocSatchelItems, id, 2) then
        set it = null
        return null
    endif
    set it = null
    return WC3PocSatchelCell[cell]
endfunction

function WC3Poc_SatchelItem takes player p, unit hero, integer slot returns item
    local integer index = WC3Poc_SatchelIndex(p, hero, false)
    if index == 0 or slot < 0 or slot >= 24 then
        return null
    endif
    return WC3Poc_SatchelAtCell(p, index * 32 + slot)
endfunction

function WC3Poc_SatchelCanStore takes player p, unit hero, item it returns boolean
    local integer id = 0
    if it == null or WC3PocSatchelItems == null or hero == null or hero != WC3Poc_InvSelectedHero(p) or not UnitHasItem(hero, it) then
        return false
    endif
    set id = GetHandleId(it)
    // Registration is by handle and exact reviewed raw type, not by item name.
    return GetItemTypeId(it) != 0 and LoadInteger(WC3PocSatchelItems, id, 0) == GetItemTypeId(it) and LoadInteger(WC3PocSatchelItems, id, 3) == GetPlayerId(p) + 1 and LoadInteger(WC3PocSatchelItems, id, 1) == 0 and not LoadBoolean(WC3PocSatchelItems, id, 2)
endfunction

function WC3Poc_SatchelStow takes player p, unit hero, integer quick, integer slot, item expected returns boolean
    local integer index = 0
    local integer cell = 0
    local integer id = 0
    if slot < 0 or slot >= 24 or expected == null or WC3Poc_InvBagItem(p, hero, quick) != expected or not WC3Poc_SatchelCanStore(p, hero, expected) then
        return false
    endif
    set index = WC3Poc_SatchelIndex(p, hero, true)
    set cell = index * 32 + slot
    if index == 0 or WC3PocSatchelCell[cell] != null or WC3PocSatchelCellBusy[cell] then
        return false
    endif
    set id = GetHandleId(expected)
    call SaveBoolean(WC3PocSatchelItems, id, 2, true)
    set WC3PocSatchelCellBusy[cell] = true
    call UnitRemoveItem(hero, expected)
    if UnitHasItem(hero, expected) or IsItemOwned(expected) or GetItemTypeId(expected) == 0 then
        set WC3PocSatchelCellBusy[cell] = false
        call SaveBoolean(WC3PocSatchelItems, id, 2, false)
        return false
    endif
    call SetItemVisible(expected, false)
    set WC3PocSatchelCell[cell] = expected
    call SaveInteger(WC3PocSatchelItems, id, 1, cell)
    set WC3PocSatchelCellBusy[cell] = false
    call SaveBoolean(WC3PocSatchelItems, id, 2, false)
    return true
endfunction

function WC3Poc_SatchelRetrieve takes player p, unit hero, integer slot, item expected returns boolean
    local integer index = 0
    local integer cell = 0
    local integer id = 0
    local integer n = 0
    local integer capacity = WC3Poc_InvBagSize(p, hero)
    local boolean available = false
    local boolean reached = false
    if expected == null or WC3Poc_SatchelItem(p, hero, slot) != expected then
        return false
    endif
    set id = GetHandleId(expected)
    if LoadBoolean(WC3PocSatchelItems, id, 2) then
        return false
    endif
    loop
        exitwhen n >= capacity or available
        set available = WC3Poc_InvBagItem(p, hero, n) == null
        set n = n + 1
    endloop
    if not available then
        return false
    endif
    set index = WC3Poc_SatchelIndex(p, hero, false)
    set cell = index * 32 + slot
    set WC3PocSatchelCellBusy[cell] = true
    call SaveBoolean(WC3PocSatchelItems, id, 2, true)
    call SetItemVisible(expected, true)
    call UnitAddItem(hero, expected)
    set reached = UnitHasItem(hero, expected)
    if reached or IsItemOwned(expected) or GetItemTypeId(expected) == 0 then
        // Never claim to own a physical item held elsewhere or gone.
        set WC3PocSatchelCell[cell] = null
        call SaveInteger(WC3PocSatchelItems, id, 1, 0)
    else
        call SetItemVisible(expected, false)
    endif
    set WC3PocSatchelCellBusy[cell] = false
    call SaveBoolean(WC3PocSatchelItems, id, 2, false)
    return reached
endfunction

function WC3Poc_SatchelHasQuickRoom takes player p, unit hero returns boolean
    local integer n = 0
    local integer size = WC3Poc_InvBagSize(p, hero)
    loop
        exitwhen n >= size
        if WC3Poc_InvBagItem(p, hero, n) == null then
            return true
        endif
        set n = n + 1
    endloop
    return false
endfunction

// Fixture-only issuance. Never insert into a full bag or replace an item.
function WC3Poc_SatchelIssue takes player p, unit hero returns boolean
    local integer i = GetPlayerId(p)
    local integer seq = 0
    local integer raw = 'ZI01'
    local integer id = 0
    local item it = null
    local boolean granted = false
    if i < 0 or i >= 12 or WC3PocSatchelItems == null or hero == null or hero != WC3Poc_InvSelectedHero(p) or WC3PocSatchelIssuing[i] or WC3PocSatchelIssued[i] >= 3 or WC3Poc_FindPort(p, hero) != 1 or not WC3Poc_SatchelHasQuickRoom(p, hero) then
        return false
    endif
    set seq = WC3PocSatchelIssued[i] + 1
    if seq == 2 then
        set raw = 'ZI02'
    elseif seq == 3 then
        set raw = 'ZI03'
    endif
    set WC3PocSatchelIssuing[i] = true
    set it = CreateItem(raw, GetUnitX(hero), GetUnitY(hero))
    if it != null and GetItemTypeId(it) == raw then
        set id = GetHandleId(it)
        call SaveInteger(WC3PocSatchelItems, id, 0, raw)
        call SaveInteger(WC3PocSatchelItems, id, 3, i + 1)
        call SaveBoolean(WC3PocSatchelItems, id, 2, true)
        call UnitAddItem(hero, it)
        set granted = UnitHasItem(hero, it)
        if granted or IsItemOwned(it) then
            // A foreign interception must not mint a second copy.
            set WC3PocSatchelIssued[i] = seq
        elseif GetItemTypeId(it) != 0 then
            call RemoveItem(it)
            call FlushChildHashtable(WC3PocSatchelItems, id)
        else
            // An engine side-effect consumed an item. Do not issue it again.
            set WC3PocSatchelIssued[i] = seq
            call FlushChildHashtable(WC3PocSatchelItems, id)
        endif
        if granted then
            call SaveBoolean(WC3PocSatchelItems, id, 2, false)
        endif
    elseif it != null and not IsItemOwned(it) then
        call RemoveItem(it)
    endif
    set WC3PocSatchelIssuing[i] = false
    set it = null
    return granted
endfunction

function WC3Poc_SatchelInit takes nothing returns nothing
    if WC3PocSatchelItems == null then
        set WC3PocSatchelItems = InitHashtable()
    endif
endfunction

// Ordinary death is not abandonment: a revivable hero's record stays put.
function WC3Poc_SatchelAbandoned takes player p, unit former returns boolean
    return former != null and (GetUnitTypeId(former) == 0 or GetOwningPlayer(former) != p)
endfunction

function WC3Poc_SatchelRecoverySource takes player p, integer i, integer dest returns integer
    local integer n = i * 16 + 1
    local integer slot = 0
    local integer cell = 0
    loop
        exitwhen n > i * 16 + 12
        if n != dest and WC3Poc_SatchelAbandoned(p, WC3PocSatchelHero[n]) then
            set slot = 0
            loop
                exitwhen slot >= 30
                set cell = 32 * n + slot
                if WC3Poc_SatchelAtCell(p, cell) != null then
                    return cell
                endif
                set slot = slot + 1
            endloop
        endif
        set n = n + 1
    endloop
    return 0
endfunction

// Recovery never touches a native quick slot or respawns a missing item.
function WC3Poc_SatchelRecover takes player p, unit hero returns boolean
    local integer i = GetPlayerId(p)
    local integer dest = 0
    local integer source = 0
    local integer slot = 0
    local integer cell = 0
    local item it = null
    if i < 0 or i >= 12 or WC3PocSatchelItems == null or hero == null or hero != WC3Poc_InvSelectedHero(p) or WC3Poc_FindPort(p, hero) != 1 or not WC3Poc_PoliticalTradeOpen(p, 1) then
        return false
    endif
    set dest = WC3Poc_SatchelIndex(p, hero, false)
    set source = WC3Poc_SatchelRecoverySource(p, i, dest)
    if source == 0 then
        return false
    endif
    if dest == 0 then
        set dest = WC3Poc_SatchelIndex(p, hero, true)
    endif
    if dest == 0 then
        return false
    endif
    loop
        exitwhen slot >= 24
        set cell = dest * 32 + slot
        if WC3PocSatchelCell[cell] == null and not WC3PocSatchelCellBusy[cell] then
            set it = WC3PocSatchelCell[source]
            set WC3PocSatchelCell[source] = null
            set WC3PocSatchelCell[cell] = it
            call SaveInteger(WC3PocSatchelItems, GetHandleId(it), 1, cell)
            set it = null
            return true
        endif
        set slot = slot + 1
    endloop
    return false
endfunction
