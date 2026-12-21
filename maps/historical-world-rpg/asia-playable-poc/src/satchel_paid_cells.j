// Paid storage uses a sparse table above the original worn-equipment range.
// Equipment keeps its old logical keys and is never counted as bag capacity.
function WC3Poc_PaidCell takes integer index, integer slot returns integer
    if index <= 0 or index > 192 or slot < 0 or slot >= 180 then
        return 0
    endif
    return 6144 + (index - 1) * 180 + slot
endfunction

function WC3Poc_PaidRead takes integer cell returns item
    if cell >= 6144 then
        return LoadItemHandle(WC3PocPaidCells, cell, 0)
    elseif cell >= 32 then
        return WC3PocSatchelCell[cell]
    endif
    return null
endfunction

function WC3Poc_PaidWrite takes integer cell, item it returns nothing
    if cell >= 6144 then
        if it == null then
            call RemoveSavedHandle(WC3PocPaidCells, cell, 0)
        else
            call SaveItemHandle(WC3PocPaidCells, cell, 0, it)
        endif
    elseif cell >= 32 then
        set WC3PocSatchelCell[cell] = it
    endif
endfunction

function WC3Poc_PaidBusy takes integer cell returns boolean
    if cell >= 6144 then
        return LoadBoolean(WC3PocPaidCells, cell, 1)
    elseif cell >= 32 then
        return WC3PocSatchelCellBusy[cell]
    endif
    return true
endfunction

function WC3Poc_PaidSetBusy takes integer cell, boolean busy returns nothing
    if cell >= 6144 then
        if busy then
            call SaveBoolean(WC3PocPaidCells, cell, 1, true)
        else
            call RemoveSavedBoolean(WC3PocPaidCells, cell, 1)
        endif
    elseif cell >= 32 then
        set WC3PocSatchelCellBusy[cell] = busy
    endif
endfunction
