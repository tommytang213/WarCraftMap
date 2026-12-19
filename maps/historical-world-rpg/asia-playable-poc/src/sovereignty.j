// Original campaign authority, not the expansion's customs controller.
function WC3Poc_OriginalSovereign takes integer port returns player
    local unit seat = null
    local player result = null
    if port == 5 then
        set seat = gg_unit_h00T_0043
    endif
    if seat != null and GetUnitTypeId(seat) == 'h00T' and GetWidgetLife(seat) > 0.405 then
        set result = GetOwningPlayer(seat)
    endif
    set seat = null
    return result
endfunction

function WC3Poc_SovereigntyRead takes player p, integer port returns nothing
    local player owner = null
    local integer customs = 0
    if port < 1 or port > WC3PocPortCount then
        call WC3Poc_Say(p, "No expansion port is in reach.")
        return
    endif
    set owner = WC3Poc_OriginalSovereign(port)
    set customs = WC3PocPoliticalOwner[port]
    if owner == null then
        call WC3Poc_Say(p, WC3PocPortName[port] + " | Original residence ownership not verified.")
    else
        call WC3Poc_Say(p, WC3PocPortName[port] + " | Original residence owner: " + GetPlayerName(owner))
    endif
    if customs > 0 then
        call WC3Poc_Say(p, "Expansion trade authority: " + WC3PocFactionName[customs])
    else
        call WC3Poc_Say(p, "No expansion trade authority recorded.")
    endif
    set owner = null
endfunction

function WC3Poc_OriginalSeatChanged takes nothing returns nothing
    local integer port = 5
    local unit seat = GetTriggerUnit()
    local player owner = null
    if seat != gg_unit_h00T_0043 or seat == null then
        set seat = null
        return
    endif
    set owner = WC3Poc_OriginalSovereign(port)
    if owner != null and WC3PocTainanOriginalOwner != null and owner != WC3PocTainanOriginalOwner then
        // Reuse the same reconstruction system. No tax transfer, second
        // capture payout or alteration of the base unit or its event.
        set WC3PocPortRepairUntil[port] = IMaxBJ(WC3PocPortRepairUntil[port], WC3PocCouncilRounds + 4)
    endif
    if owner != null then
        set WC3PocTainanOriginalOwner = owner
    endif
    set seat = null
    set owner = null
endfunction

function WC3Poc_SovereigntyInit takes nothing returns nothing
    local trigger watch = null
    set WC3PocTainanOriginalOwner = WC3Poc_OriginalSovereign(5)
    if WC3PocTainanOriginalOwner != null and gg_unit_h00T_0043 != null then
        set watch = CreateTrigger()
        call TriggerRegisterUnitEvent(watch, gg_unit_h00T_0043, EVENT_UNIT_CHANGE_OWNER)
        call TriggerAddAction(watch, function WC3Poc_OriginalSeatChanged)
    endif
    set watch = null
endfunction
