// Named local claims use completed gameplay, not mutable trust or click count.
function WC3Poc_SatchelRewardKind takes integer i, integer port returns integer
    if i < 0 or i >= 12 then
        return 0
    endif
    if port == 1 and WC3PocStoryResult[i * 256 + 1] > 0 then
        // A Bell Below the Tide, both completed routes
        return 1
    elseif port == 2 and WC3PocDispatchFulfilled[i * 64 + 22] then
        // Sealed Sailcloth for Quanzhou, delivered and paid
        return 2
    elseif port == 6 and WC3PocSurveyDone[i * 4 + 1] and not WC3PocSatchelRewardClaimed[i * 16 + 3] then
        // first full Ryukyu survey circuit
        return 3
    elseif port == 7 and WC3PocStoryResult[i * 256 + 45] > 0 then
        // Tide Marks on the New Ferry Steps
        return 4
    elseif port == 8 and WC3PocWatchPaid[i * 32 + 8] then
        // Manila Storehouse Lane patrol bounty
        return 5
    elseif port == 4 and WC3PocBranchStudyDone[i * 32 + 4] then
        // Hangzhou Silk Inspection Guild
        return 6
    elseif port == 3 and WC3PocStoryResult[i * 256 + 30] > 0 then
        // The Tide Takes the Road, Wenzhou footbridge
        return 7
    elseif port == 9 and WC3PocDispatchFulfilled[i * 64 + 4] then
        // Haojing Table Order, delivered and paid
        return 8
    elseif port == 6 and WC3PocSurveyDone[i * 4 + 2] then
        // Second complete Ryukyu circuit, not the outbound mark
        return 9
    elseif port == 5 and WC3PocDispatchFulfilled[i * 64 + 6] then
        // Three New Awning Rolls, delivered in Tainan
        return 10
    elseif port == 10 and WC3PocStoryResult[i * 256 + 37] > 0 then
        // The Sounding Pole, Pasalun's channel record
        return 11
    elseif port == 11 and WC3PocBranchStudyDone[i * 32 + 10] then
        // Nagasaki Sail Survey Desk
        return 12
    endif
    return 0
endfunction

function WC3Poc_SatchelRewardRaw takes integer kind returns integer
    if kind == 1 then
        return 'ZE01'
    elseif kind == 2 then
        return 'ZE02'
    elseif kind == 3 then
        return 'ZE03'
    elseif kind == 4 then
        return 'ZE04'
    elseif kind == 5 then
        return 'ZE05'
    elseif kind == 6 then
        return 'ZE06'
    elseif kind == 7 then
        return 'ZE07'
    elseif kind == 8 then
        return 'ZE08'
    elseif kind == 9 then
        return 'ZE09'
    elseif kind == 10 then
        return 'ZE0A'
    elseif kind == 11 then
        return 'ZE0B'
    elseif kind == 12 then
        return 'ZE0C'
    endif
    return 0
endfunction

function WC3Poc_SatchelRewardReady takes player p, integer i, unit hero, integer port returns integer
    local integer kind = 0
    if i < 0 or i >= 12 or i != GetPlayerId(p) or hero == null or not IsUnitType(hero, UNIT_TYPE_HERO) or hero != WC3PocQuestNpcActor[i] or WC3PocSatchelItems == null or not WC3PocWorldLive or not WC3PocQuestNpcReady or port <= 0 or WC3Poc_QuestNpcSessionPort(p, i) != port or not WC3Poc_PoliticalTradeOpen(p, port) then
        return 0
    endif
    // The selected unit is the neutral clerk in the native world click path;
    // use the exact owned hero chosen when the visit opened, not that selection.
    if WC3PocCivicSelectionCount[i] != 1 or WC3PocCivicWoodActor[i] != WC3PocQuestNpcUnit[port] or WC3PocWorldTarget[i] != WC3PocQuestNpcUnit[port] then
        return 0
    endif
    set kind = WC3Poc_SatchelRewardKind(i, port)
    if kind <= 0 or WC3PocSatchelRewardBusy[i] or WC3PocSatchelRewardClaimed[i * 16 + kind] then
        return 0
    endif
    return kind
endfunction

function WC3Poc_SatchelFirstFree takes integer index returns integer
    local integer n = 0
    local integer cell = 0
    if index <= 0 then
        return 0
    endif
    loop
        exitwhen n >= 24
        set cell = index * 32 + n
        if WC3PocSatchelCell[cell] == null and not WC3PocSatchelCellBusy[cell] then
            return cell
        endif
        set n = n + 1
    endloop
    return 0
endfunction

// Once granted, the exact item goes directly into the selected hero's bag.
// Nothing is picked up or dropped; the original payout remains untouched.
function WC3Poc_SatchelRewardClaim takes player p, integer i, unit hero, integer port, integer expected returns boolean
    local integer kind = WC3Poc_SatchelRewardReady(p, i, hero, port)
    local integer index = 0
    local integer cell = 0
    local integer raw = 0
    local integer id = 0
    local item it = null
    local boolean granted = false
    if kind <= 0 or kind != expected then
        return false
    endif
    set index = WC3Poc_SatchelIndexForHero(p, hero, true)
    set cell = WC3Poc_SatchelFirstFree(index)
    set raw = WC3Poc_SatchelRewardRaw(kind)
    if cell == 0 or raw == 0 then
        return false
    endif
    set WC3PocSatchelRewardBusy[i] = true
    set WC3PocSatchelCellBusy[cell] = true
    set it = CreateItem(raw, GetUnitX(hero), GetUnitY(hero))
    if it != null then
        if GetItemTypeId(it) == raw and not IsItemOwned(it) then
            set id = GetHandleId(it)
            if LoadInteger(WC3PocSatchelItems, id, 0) == 0 then
                call SetItemVisible(it, false)
                if not IsItemVisible(it) and not IsItemOwned(it) and GetItemTypeId(it) == raw then
                    call SaveInteger(WC3PocSatchelItems, id, 0, raw)
                    call SaveInteger(WC3PocSatchelItems, id, 1, cell)
                    call SaveInteger(WC3PocSatchelItems, id, 3, i + 1)
                    set WC3PocSatchelCell[cell] = it
                    set granted = true
                endif
            endif
        endif
        if granted or IsItemOwned(it) or GetItemTypeId(it) == 0 then
            // Do not issue a duplicate even if the engine intercepted the piece.
            set WC3PocSatchelRewardClaimed[i * 16 + kind] = true
        else
            call RemoveItem(it)
        endif
    endif
    set WC3PocSatchelCellBusy[cell] = false
    set WC3PocSatchelRewardBusy[i] = false
    if granted then
        call WC3Poc_Say(p, "The harbor contact sets aside a piece for you: " + GetItemName(it) + ". It is in your satchel.")
    endif
    set it = null
    return granted
endfunction
