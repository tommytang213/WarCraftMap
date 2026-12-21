// Fixture adapter for a Warcraft III shop command. Do not register this in
// the shipped map until Reforged proves the command is visible, does not need
// an empty inventory slot, and fires a sale with the exact chosen customer.
function WC3Poc_NativeServiceCommand takes unit contact, unit visitor, item sold returns boolean
    local player p = null
    local integer raw = 0
    local integer site = 0
    local integer i = 0
    local boolean opened = false
    if sold == null then
        return false
    endif
    set raw = GetItemTypeId(sold)
    if raw != 'ZQTK' and raw != 'ZQFR' then
        return false
    endif
    // The fixture objects are input tokens, not cargo or rewards.
    call RemoveItem(sold)
    if not WC3PocWorldLive or contact == null or visitor == null then
        return false
    endif
    set site = WC3Poc_WorldSiteAt(contact)
    if site <= 0 then
        return false
    endif
    if raw == 'ZQTK' and (WC3PocWorldRole[site] != WC3PocWorldQuest or not IsUnitType(visitor, UNIT_TYPE_HERO)) then
        return false
    endif
    if raw == 'ZQFR' and (WC3PocWorldRole[site] != WC3PocWorldWharf or not WC3Poc_UsesBerth(visitor)) then
        return false
    endif
    set p = GetOwningPlayer(visitor)
    set i = GetPlayerId(p)
    if i < 0 or i >= 12 or GetPlayerController(p) != MAP_CONTROL_USER or GetPlayerSlotState(p) != PLAYER_SLOT_STATE_PLAYING then
        set p = null
        return false
    endif
    if raw == 'ZQTK' then
        // WorldOpen revalidates the exact customer and contact.
        set opened = WC3Poc_WorldOpen(p, site, visitor)
    elseif WC3Poc_WorldActorAllowed(p, site, visitor) and (WC3PocCargoUsed[i] <= 0 or WC3PocCarrier[i] == visitor) then
        // Bind the same visitor that pressed this actual wharf's button.
        // Enter Freight directly, never build a second service selector.
        set WC3PocWorldContextSite[i] = site
        set WC3PocWorldContextActor[i] = visitor
        set WC3PocWorldBoundSite[i] = site
        set WC3PocWorldBoundActor[i] = visitor
        set WC3PocWorldBoundVessel[i] = null
        set WC3PocWorldBoundCompany[i] = null
        set WC3PocWorldLastLocation[i] = WC3PocWorldPort[site]
        set WC3PocWorldLastRole[i] = WC3PocWorldRole[site]
        set WC3PocWorldLastContact[i] = WC3PocWorldName[site]
        set opened = WC3Poc_WorldAction(p, i, 3)
    endif
    set p = null
    return opened
endfunction

function WC3Poc_NativeServiceSale takes nothing returns nothing
    call WC3Poc_NativeServiceCommand(GetSellingUnit(), GetBuyingUnit(), GetSoldItem())
endfunction

// Do not stock a token until the site can actually handle its purchase.
function WC3Poc_NativeServiceListener takes unit contact returns boolean
    local trigger sold = CreateTrigger()
    local boolean listening = false
    if sold != null then
        if TriggerRegisterUnitEvent(sold, contact, EVENT_UNIT_SELL_ITEM) != null and TriggerAddAction(sold, function WC3Poc_NativeServiceSale) != null then
            set listening = true
        else
            call DestroyTrigger(sold)
        endif
    endif
    set sold = null
    return listening
endfunction

// Exclusively called for two designated sites by the private fixture.
function WC3Poc_NativeServiceSetup takes unit contact, integer raw returns nothing
    local integer site = WC3Poc_WorldSiteAt(contact)
    if site <= 0 or WC3PocWorldPort[site] != 1 then
        return
    endif
    if (raw != 'ZQTK' or WC3PocWorldRole[site] != WC3PocWorldQuest) and (raw != 'ZQFR' or WC3PocWorldRole[site] != WC3PocWorldWharf) then
        return
    endif
    if not UnitAddAbility(contact, 'Aneu') then
        return
    endif
    if not UnitAddAbility(contact, 'Apit') then
        call UnitRemoveAbility(contact, 'Aneu')
        return
    endif
    if not WC3Poc_NativeServiceListener(contact) then
        call UnitRemoveAbility(contact, 'Apit')
        call UnitRemoveAbility(contact, 'Aneu')
        return
    endif
    call PauseUnit(contact, false)
    call AddItemToStock(contact, raw, 1, 1)
endfunction
