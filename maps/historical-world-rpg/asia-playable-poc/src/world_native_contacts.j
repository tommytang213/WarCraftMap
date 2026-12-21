// Fixture adapter for a Warcraft III shop command. Do not register this in
// the shipped map until Reforged proves the command is visible, does not need
// an empty inventory slot, and fires a sale with the exact chosen customer.
function WC3Poc_NativeTalkCommand takes unit contact, unit visitor, item sold returns boolean
    local player p = null
    local integer site = 0
    local integer i = 0
    if sold == null or GetItemTypeId(sold) != 'ZQTK' then
        return false
    endif
    // The fixture object is an input token, not cargo or a reward.
    call RemoveItem(sold)
    if not WC3PocWorldLive or contact == null or visitor == null then
        return false
    endif
    set site = WC3Poc_WorldSiteAt(contact)
    if site <= 0 or WC3PocWorldRole[site] != WC3PocWorldQuest or not IsUnitType(visitor, UNIT_TYPE_HERO) then
        return false
    endif
    set p = GetOwningPlayer(visitor)
    set i = GetPlayerId(p)
    if i < 0 or i >= 12 or GetPlayerController(p) != MAP_CONTROL_USER or GetPlayerSlotState(p) != PLAYER_SLOT_STATE_PLAYING then
        set p = null
        return false
    endif
    // WorldOpen revalidates this exact hero and contact. It must never search
    // for a replacement or settle a quest as a side effect of opening Talk.
    if WC3Poc_WorldOpen(p, site, visitor) then
        set p = null
        return true
    endif
    set p = null
    return false
endfunction

function WC3Poc_NativeTalkSale takes nothing returns nothing
    call WC3Poc_NativeTalkCommand(GetSellingUnit(), GetBuyingUnit(), GetSoldItem())
endfunction

// Exclusively called for the designated contact by the private fixture builder.
function WC3Poc_NativeTalkSetup takes unit contact returns nothing
    local trigger sold = null
    if not UnitAddAbility(contact, 'Aneu') then
        return
    endif
    if not UnitAddAbility(contact, 'Apit') then
        call UnitRemoveAbility(contact, 'Aneu')
        return
    endif
    set sold = CreateTrigger()
    call TriggerRegisterUnitEvent(sold, contact, EVENT_UNIT_SELL_ITEM)
    call TriggerAddAction(sold, function WC3Poc_NativeTalkSale)
    call PauseUnit(contact, false)
    call AddItemToStock(contact, 'ZQTK', 1, 1)
    set sold = null
endfunction
