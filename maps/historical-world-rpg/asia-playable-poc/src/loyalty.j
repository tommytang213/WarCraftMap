function WC3Poc_CrewBondLabel takes integer key returns string
    if WC3PocCrewOath[key] then
        return "Oathbound"
    elseif WC3PocCrewTrust[key] >= 3 then
        return "Trusted"
    endif
    return "New companion"
endfunction

function WC3Poc_CrewBondApply takes unit u, integer key returns nothing
    local integer bonus = 0
    local integer delta
    if WC3PocCrewOath[key] then
        set bonus = 3
    elseif WC3PocCrewTrust[key] >= 3 then
        set bonus = 1
    endif
    set delta = bonus - WC3PocCrewAffinityBonus[key]
    if delta != 0 then
        set WC3PocCrewAffinityBonus[key] = bonus
        call SetHeroStr(u, GetHeroStr(u, false) + delta, true)
        call SetHeroAgi(u, GetHeroAgi(u, false) + delta, true)
        call SetHeroInt(u, GetHeroInt(u, false) + delta, true)
    endif
endfunction

function WC3Poc_CrewBondCredit takes player p, unit u, integer amount returns nothing
    local integer i = GetPlayerId(p)
    local integer n = 1
    local integer key = 0
    loop
        exitwhen n > WC3PocCrewCount
        set key = i * 8 + n
        if WC3PocCrewUnit[key] == u and u != null and GetOwningPlayer(u) == p and IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) > 0.405 then
            set WC3PocCrewTrust[key] = IMinBJ(8, WC3PocCrewTrust[key] + amount)
            call WC3Poc_CrewBondApply(u, key)
            call WC3Poc_Say(p, GetHeroProperName(u) + ": " + WC3Poc_CrewBondLabel(key) + " (" + I2S(WC3PocCrewTrust[key]) + "/8 trust).")
            return
        endif
        set n = n + 1
    endloop
endfunction
