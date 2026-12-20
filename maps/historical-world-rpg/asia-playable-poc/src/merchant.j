function WC3Poc_LotBase takes integer i, integer good returns integer
    // Reserve room for a full 25-lot deep-hold junk carrying one good.
    return i * 256 + good * 32
endfunction

function WC3Poc_QuoteKey takes integer i, integer port, integer good returns integer
    return i * 256 + port * 8 + good
endfunction

function WC3Poc_LotAdd takes integer i, integer good, integer basis, integer origin returns nothing
    local integer slot = WC3Poc_LotBase(i, good) + WC3PocCargo[i * 16 + good]
    set WC3PocLotBasis[slot] = basis
    set WC3PocLotOrigin[slot] = origin
    set WC3PocLotIllicit[slot] = false
endfunction

function WC3Poc_LotMarkIllicit takes integer i, integer good returns nothing
    set WC3PocLotIllicit[WC3Poc_LotBase(i, good) + WC3PocCargo[i * 16 + good]] = true
endfunction

function WC3Poc_LawfulCargoAt takes integer i, integer good, integer offset returns boolean
    return offset >= 0 and offset < WC3PocCargo[i * 16 + good] and not WC3PocLotIllicit[WC3Poc_LotBase(i, good) + offset]
endfunction

function WC3Poc_HasIllicitPrefix takes integer i, integer good, integer count returns boolean
    local integer base = WC3Poc_LotBase(i, good)
    local integer n = 0
    loop
        exitwhen n >= count
        if WC3PocLotIllicit[base+n] then
            return true
        endif
        set n = n + 1
    endloop
    return false
endfunction

function WC3Poc_LotUseRange takes player p, integer i, integer good, integer offset, integer count, integer sellerPort, integer price returns nothing
    local integer base = WC3Poc_LotBase(i, good)
    local integer n = offset
    local integer actual = WC3PocCargo[i * 16 + good]
    local integer basis = 0
    local integer origin = 0
    local integer route = 0
    local integer points = 0
    local integer repetitions = 0
    local integer profit = 0
    if offset < 0 or count < 1 or offset + count > actual then
        return
    endif
    set basis = WC3PocLotBasis[base+offset]
    set origin = WC3PocLotOrigin[base+offset]
    set route = origin * 256 + sellerPort * 8 + good
    set profit = price - basis
    if sellerPort != 0 and basis > 0 and origin != 0 and not WC3PocLotIllicit[base+offset] then
        set WC3PocMerchantProfit[i] = WC3PocMerchantProfit[i] + profit
        if profit > 0 and origin != sellerPort then
            set repetitions = LoadInteger(WC3PocMerchantRoutes, i, route)
            set points = IMaxBJ(0, IMinBJ(3, 1 + profit / 4) - repetitions)
            call SaveInteger(WC3PocMerchantRoutes, i, route, IMinBJ(3, repetitions + 1))
            if points > 0 then
                set WC3PocMerchantScore[i] = IMinBJ(200, WC3PocMerchantScore[i] + points)
                call WC3Poc_Say(p, "Legitimate trade: " + I2S(profit) + " gold profit; merchant standing " + I2S(WC3PocMerchantScore[i]) + ".")
            endif
        endif
    endif
    loop
        exitwhen n >= actual
        if n + count < actual then
            set WC3PocLotBasis[base + n] = WC3PocLotBasis[base + n + count]
            set WC3PocLotOrigin[base + n] = WC3PocLotOrigin[base + n + count]
            set WC3PocLotIllicit[base + n] = WC3PocLotIllicit[base + n + count]
        else
            set WC3PocLotBasis[base + n] = 0
            set WC3PocLotOrigin[base + n] = 0
            set WC3PocLotIllicit[base + n] = false
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_LotUse takes player p, integer i, integer good, integer count, integer sellerPort, integer price returns nothing
    call WC3Poc_LotUseRange(p, i, good, 0, count, sellerPort, price)
endfunction
