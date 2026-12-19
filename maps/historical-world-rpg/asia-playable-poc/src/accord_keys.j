// Accord pairs must remain unique for all 15 catalog faction slots.
function WC3Poc_AccordPair takes integer f, integer other returns integer
    return IMinBJ(f, other) * 16 + IMaxBJ(f, other)
endfunction

function WC3Poc_AccordKey takes integer f, integer other, integer clause returns integer
    return WC3Poc_AccordPair(f, other) * 4 + clause
endfunction
