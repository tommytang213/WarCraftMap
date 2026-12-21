// Used by the original death listener, not a second experience award.
function WC3Poc_TraditionLane takes unit killer, integer i returns integer
    local integer n = 1
    local integer key = i * 8
    local integer role = 0
    if i < 0 or i >= 12 or killer == null or GetOwningPlayer(killer) != Player(i) or GetUnitTypeId(killer) == 0 or GetWidgetLife(killer) <= 0.405 or IsUnitIllusion(killer) then
        return -1
    endif
    loop
        exitwhen n > 6
        if killer == WC3PocShip[key + n] and WC3PocShipClass[key + n] > 0 then
            return 0
        endif
        if n <= 4 and killer == WC3PocCompanyUnit[key + n] then
            set role = WC3PocCompanyRole[key + n]
            if role == 1 then
                return 1
            elseif role == 2 then
                return 3
            elseif role == 3 then
                return 2
            endif
        endif
        set n = n + 1
    endloop
    return -1
endfunction
