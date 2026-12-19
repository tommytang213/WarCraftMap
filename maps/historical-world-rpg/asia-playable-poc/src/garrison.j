// Political authority changes fall back to the resident without changing charter ownership.
function WC3Poc_OfficeVacate takes integer port returns nothing
    local integer captain = WC3PocOfficeCaptain[port]
    local integer crew = WC3PocOfficeCompanion[port]
    if captain > 0 and crew > 0 then
        set WC3PocOfficeAtPort[(captain - 1) * 8 + crew] = 0
        set WC3PocOfficeCaptain[port] = 0
        set WC3PocOfficeCompanion[port] = 0
        set WC3PocOfficeTurnover[port] = WC3PocOfficeTurnover[port] + 1
        set WC3PocOfficeSince[port] = WC3PocCouncilRounds
    endif
endfunction

function WC3Poc_NearbyGarrison takes real x, real y, real radiusSquared, integer faction returns integer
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
                    set dx = GetUnitX(u) - x
                    set dy = GetUnitY(u) - y
                    if dx * dx + dy * dy <= radiusSquared then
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

function WC3Poc_GarrisonStrength takes integer port, integer faction returns integer
    return WC3Poc_NearbyGarrison(WC3PocPortX[port], WC3PocPortY[port], 160000.0, faction)
endfunction

function WC3Poc_FrontGarrison takes integer port, integer faction returns integer
    return WC3Poc_NearbyGarrison(WC3PocFrontPostX[port], WC3PocFrontPostY[port], 57600.0, faction)
endfunction
