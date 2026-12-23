// Maintenance and local recovery must agree about the exact assigned hull.
function WC3Poc_ShipAssigned takes integer i, integer key, unit hull returns boolean
    local integer convoy = 0
    if i < 0 or i >= 12 or hull == null or key <= i * 8 or key > i * 8 + 7 or WC3PocShip[key] != hull then
        return false
    endif
    set convoy = WC3PocEscortAssignment[i]
    if key == i * 8 + 7 then
        return (WC3PocPatrolPort[i] != 0 and WC3PocPatrolShip[i] == key) or (convoy > 0 and WC3PocImportEscortKey[convoy] == key and WC3PocImportEscortHull[convoy] == hull)
    endif
    return (WC3PocPatrolPort[i] != 0 and WC3PocPatrolShip[i] == key) or (convoy > 0 and WC3PocImportEscortHull[convoy] == hull)
endfunction
