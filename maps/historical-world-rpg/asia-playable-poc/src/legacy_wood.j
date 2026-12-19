// Called only after the verified original turn-in pays its own reward.
function WC3Poc_ObserveLegacyWood takes player p returns nothing
    local integer i = GetPlayerId(p)
    if i == 2 or i == 3 then
        set WC3PocLegacyWoodDelivered[i] = true
    endif
endfunction
