// Sponsor slots are checked against every original promotion condition by build.py.
function WC3Poc_OriginalSponsor takes integer i returns integer
    if i < 0 or i > 5 then
        return -1
    elseif i <= 1 then
        return 7
    elseif i <= 3 then
        return 10
    endif
    return 11
endfunction

function WC3Poc_SponsorAudience takes integer i, integer sponsor returns boolean
    local player p = null
    local player patron = null
    local boolean eligible = false
    if sponsor < 0 or WC3Poc_OriginalSponsor(i) != sponsor or WC3PocOriginalRank[i] < 5 then
        return false
    endif
    set p = Player(i)
    set patron = Player(sponsor)
    set eligible = IsPlayerAlly(p, patron) and IsPlayerAlly(patron, p)
    set p = null
    set patron = null
    return eligible
endfunction

function WC3Poc_SponsorPetition takes integer i, integer sponsor returns boolean
    local player p = null
    local player patron = null
    local boolean eligible = false
    if sponsor < 0 or WC3Poc_OriginalSponsor(i) != sponsor or WC3PocOriginalRank[i] < 1 then
        return false
    endif
    set p = Player(i)
    set patron = Player(sponsor)
    set eligible = IsPlayerAlly(p, patron) and IsPlayerAlly(patron, p)
    set p = null
    set patron = null
    return eligible
endfunction
