// Political authority changes fall back to the resident without changing charter ownership.
function WC3Poc_OfficeVacate takes integer port returns nothing
    local integer captain = WC3PocOfficeCaptain[port]
    local integer crew = WC3PocOfficeCompanion[port]
    set WC3PocGrainCaptain[port] = 0
    set WC3PocExchangeSteward[port] = 0
    set WC3PocExchangeUntil[port] = 0
    if captain > 0 and crew > 0 then
        set WC3PocOfficeAtPort[(captain - 1) * 8 + crew] = 0
        set WC3PocOfficeCaptain[port] = 0
        set WC3PocOfficeCompanion[port] = 0
        set WC3PocOfficeTurnover[port] = WC3PocOfficeTurnover[port] + 1
        set WC3PocOfficeSince[port] = WC3PocCouncilRounds
    endif
endfunction

// Original campaign authority, not the expansion's customs controller.
function WC3Poc_OriginalResidence takes integer port returns unit
    if port == 1 then
        return gg_unit_h00T_0359
    elseif port == 5 then
        return gg_unit_h00T_0043
    elseif port == 8 then
        return gg_unit_h00T_0616
    endif
    return null
endfunction

function WC3Poc_OriginalSovereign takes integer port returns player
    local unit seat = WC3Poc_OriginalResidence(port)
    local player result = null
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
    local integer port = 0
    local unit seat = GetTriggerUnit()
    local player owner = null
    if seat == null then
        return
    endif
    set port = 1
    loop
        exitwhen port > WC3PocPortCount or seat == WC3Poc_OriginalResidence(port)
        set port = port + 1
    endloop
    if port > WC3PocPortCount then
        set seat = null
        return
    endif
    set owner = WC3Poc_OriginalSovereign(port)
    if owner != null and WC3PocOriginalOwner[port] != null and owner != WC3PocOriginalOwner[port] then
        set WC3PocOriginalSeatEpoch[port] = WC3PocOriginalSeatEpoch[port] + 1
        // A real sovereign transfer ends this appointment. Existing charter
        // ownership, balances, and trade authority stay on their own ledgers.
        call WC3Poc_OfficeVacate(port)
        // Reuse the same reconstruction system without duplicating awards.
        set WC3PocPortRepairEpisode[port] = WC3PocPortRepairEpisode[port] + 1
        set WC3PocPortRepairUntil[port] = IMaxBJ(WC3PocPortRepairUntil[port], WC3PocCouncilRounds + 4)
    endif
    if owner != null then
        set WC3PocOriginalOwner[port] = owner
    endif
    set seat = null
    set owner = null
endfunction

function WC3Poc_SovereigntyInit takes nothing returns nothing
    local trigger watch = CreateTrigger()
    local integer port = 1
    local unit seat = null
    loop
        exitwhen port > WC3PocPortCount
        set seat = WC3Poc_OriginalResidence(port)
        if seat != null then
            set WC3PocOriginalOwner[port] = WC3Poc_OriginalSovereign(port)
            call TriggerRegisterUnitEvent(watch, seat, EVENT_UNIT_CHANGE_OWNER)
        endif
        set port = port + 1
    endloop
    call TriggerAddAction(watch, function WC3Poc_OriginalSeatChanged)
    set seat = null
    set watch = null
endfunction
