function WC3Poc_GarrisonStrength takes integer port, integer faction returns integer
    local integer i = 0
    local integer n = 0
    local integer key = 0
    local integer sum = 0
    local real dx = 0.0
    local real dy = 0.0
    local unit u = null
    loop
        exitwhen i >= 12 or sum >= 2
        if WC3PocAllegiance[i] == faction and faction != 0 then
            set n = 1
            loop
                exitwhen n > 4 or sum >= 2
                set key = i * 8 + n
                set u = WC3PocCompanyUnit[key]
                if WC3PocCompanyRations[key] > 0 and u != null and GetOwningPlayer(u) == Player(i) and GetWidgetLife(u) > 0.405 and not IsUnitLoaded(u) and not IsUnitHidden(u) then
                    set dx = GetUnitX(u) - WC3PocPortX[port]
                    set dy = GetUnitY(u) - WC3PocPortY[port]
                    if dx * dx + dy * dy <= 160000.0 then
                        set sum = sum + 1
                    endif
                endif
                set n = n + 1
            endloop
        endif
        set i = i + 1
    endloop
    set u = null
    return sum
endfunction
