// No inherited stats, abilities, or movement caps are overwritten.
// Bonuses are evaluated from current exact custody on each relevant event.
function WC3Poc_GearLiveHero takes player p, unit hero returns boolean
    return hero != null and GetPlayerId(p) < 12 and GetUnitTypeId(hero) != 0 and GetOwningPlayer(hero) == p and IsUnitType(hero, UNIT_TYPE_HERO) and WC3Poc_PortVisitorValid(hero) and not WC3Poc_UsesBerth(hero)
endfunction

function WC3Poc_GearWornRaw takes player p, integer index, integer slot returns integer
    local item it = null
    local integer raw = 0
    if index <= 0 or slot < 0 or slot >= 6 then
        return 0
    endif
    set it = WC3Poc_SatchelAtCell(p, index * 32 + 24 + slot)
    if WC3Poc_SatchelGearSlot(it) == slot then
        set raw = GetItemTypeId(it)
    endif
    set it = null
    return raw
endfunction

function WC3Poc_GearApplyDamage takes unit source, unit target, real damage, boolean normalAttack returns real
    local player att = null
    local player defenderOwner = null
    local integer attacker = 0
    local integer defender = 0
    local integer raw = 0
    local real reduction = 0.0
    local real bonus = 0.0
    local boolean ranged = false
    if not normalAttack or damage <= 0.0 or source == null or target == null or source == target then
        return damage
    endif
    set att = GetOwningPlayer(source)
    set defenderOwner = GetOwningPlayer(target)
    if not IsUnitEnemy(target, att) or not WC3Poc_PortVisitorValid(source) or IsUnitIllusion(target) or WC3Poc_UsesBerth(source) or WC3Poc_UsesBerth(target) then
        set att = null
        set defenderOwner = null
        return damage
    endif
    set ranged = IsUnitType(source, UNIT_TYPE_RANGED_ATTACKER)
    if WC3Poc_GearLiveHero(att, source) and not IsUnitType(target, UNIT_TYPE_STRUCTURE) then
        set attacker = WC3Poc_SatchelIndexForHero(att, source, false)
        set raw = WC3Poc_GearWornRaw(att, attacker, 1)
        if (ranged and raw == 'ZE08') or (not ranged and raw == 'ZE02') then
            set bonus = 2.0
        endif
        if not ranged then
            set raw = WC3Poc_GearWornRaw(att, attacker, 4)
            if raw == 'ZE05' then
                set bonus = bonus + RMinBJ(6.0, damage * 0.08)
            elseif raw == 'ZE0B' then
                if GetWidgetLife(target) < 0.4 * I2R(BlzGetUnitMaxHP(target)) then
                    set bonus = bonus + 6.0
                else
                    set bonus = bonus + 1.0
                endif
            endif
        endif
    endif
    if WC3Poc_GearLiveHero(defenderOwner, target) then
        set defender = WC3Poc_SatchelIndexForHero(defenderOwner, target, false)
        set raw = WC3Poc_GearWornRaw(defenderOwner, defender, 0)
        if (ranged and raw == 'ZE01') or (not ranged and raw == 'ZE07' and GetWidgetLife(target) < 0.4 * I2R(BlzGetUnitMaxHP(target))) then
            set reduction = 0.10
        endif
        set raw = WC3Poc_GearWornRaw(defenderOwner, defender, 3)
        if not ranged and raw == 'ZE04' then
            set reduction = reduction + 0.12
        elseif ranged and raw == 'ZE0A' then
            set reduction = reduction + 0.10
        endif
        set raw = WC3Poc_GearWornRaw(defenderOwner, defender, 2)
        if (raw == 'ZE03' and GetUnitCurrentOrder(target) == OrderId("move")) or (raw == 'ZE09' and ranged and GetUnitCurrentOrder(target) == 0) then
            set reduction = reduction + 0.06
        endif
    endif
    set att = null
    set defenderOwner = null
    return (damage + bonus) * (1.0 - RMinBJ(0.22, reduction))
endfunction

function WC3Poc_GearDamage takes nothing returns nothing
    local real before = GetEventDamage()
    local real after = WC3Poc_GearApplyDamage(GetEventDamageSource(), BlzGetEventDamageTarget(), before, BlzGetEventIsAttack() and BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL)
    if after != before then
        call BlzSetEventDamage(after)
    endif
endfunction

function WC3Poc_GearRestOne takes player p, integer index, unit hero returns boolean
    local real health = 0.0
    local real limit = 0.0
    local integer port = 0
    local integer raw = 0
    if index <= 0 or hero != WC3PocSatchelHero[index] or not WC3Poc_GearLiveHero(p, hero) or GetUnitCurrentOrder(hero) != 0 or LoadInteger(WC3PocRecentCombat, GetHandleId(hero), 0) > WC3PocRecoveryClock then
        return false
    endif
    set raw = WC3Poc_GearWornRaw(p, index, 5)
    if raw == 0 then
        return false
    endif
    set port = WC3Poc_FindPort(p, hero)
    if port <= 0 or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    if raw == 'ZE0C' then
        set health = GetUnitState(hero, UNIT_STATE_MANA)
        set limit = GetUnitState(hero, UNIT_STATE_MAX_MANA)
        if health >= limit then
            return false
        endif
        call SetUnitState(hero, UNIT_STATE_MANA, RMinBJ(limit, health + 3.0))
        return true
    endif
    set health = GetWidgetLife(hero)
    set limit = I2R(BlzGetUnitMaxHP(hero))
    if health >= limit then
        return false
    endif
    call SetWidgetLife(hero, RMinBJ(limit, health + 2.0))
    return true
endfunction

function WC3Poc_GearRestTick takes nothing returns nothing
    local integer i = 0
    local integer index = 0
    local player p = null
    loop
        exitwhen i >= 12
        set p = Player(i)
        if GetPlayerController(p) == MAP_CONTROL_USER and GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING then
            set index = i * 16 + 1
            loop
                exitwhen index > i * 16 + 12
                if WC3PocSatchelHero[index] != null then
                    call WC3Poc_GearRestOne(p, index, WC3PocSatchelHero[index])
                endif
                set index = index + 1
            endloop
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

function WC3Poc_GearEffectsInit takes nothing returns nothing
    local trigger damage = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(damage, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(damage, function WC3Poc_GearDamage)
    call TimerStart(CreateTimer(), 4.0, true, function WC3Poc_GearRestTick)
    set damage = null
endfunction
