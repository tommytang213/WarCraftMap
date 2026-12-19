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
