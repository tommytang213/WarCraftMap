// New stock bodies have no original tradition upgrades attached. Extend the
// original attack rule to them through its live player tech, never to slot 7.
function WC3Poc_TraditionAttack takes player p, integer lane returns integer
    local integer raw = 0
    local integer level = 0
    if lane < 0 or lane > 3 then
        return 0
    endif
    set raw = udg_KeJiLeiXing[lane]
    if raw == 0 then
        return 0
    endif
    set level = IMaxBJ(0, IMinBJ(200, GetPlayerTechCount(p, raw, true)))
    if lane == 0 then
        return 5 * level
    endif
    return level
endfunction

function WC3Poc_CompanyTradition takes integer role returns integer
    if role == 1 then
        return 1
    elseif role == 2 then
        return 3
    elseif role == 3 then
        return 2
    endif
    return -1
endfunction
