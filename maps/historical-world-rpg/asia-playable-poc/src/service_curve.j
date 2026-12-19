// Service records keep counting. Only their combat-stat conversion tapers.
function WC3Poc_EffectiveService takes integer record returns real
    local real extra = 0.0
    if record <= 0 then
        return 0.0
    elseif record <= 12 then
        return I2R(record)
    endif
    set extra = I2R(record - 12)
    return 12.0 + 12.0 * (extra / (extra + 36.0))
endfunction
