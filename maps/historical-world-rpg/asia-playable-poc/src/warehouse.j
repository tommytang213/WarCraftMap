function WC3Poc_WarehouseRemove takes integer row, integer slot returns nothing
    local integer n = slot
    local integer box = row * 8
    local integer count = WC3PocWarehouseCount[row]
    if n < 0 or n >= count then
        return
    endif
    loop
        exitwhen n >= count - 1
        set WC3PocWarehouseGood[box + n] = WC3PocWarehouseGood[box + n + 1]
        set WC3PocWarehouseBasis[box + n] = WC3PocWarehouseBasis[box + n + 1]
        set WC3PocWarehouseOrigin[box + n] = WC3PocWarehouseOrigin[box + n + 1]
        set n = n + 1
    endloop
    set WC3PocWarehouseGood[box + n] = 0
    set WC3PocWarehouseBasis[box + n] = 0
    set WC3PocWarehouseOrigin[box + n] = 0
    set WC3PocWarehouseCount[row] = count - 1
endfunction

function WC3Poc_WarehouseKindCount takes integer row, integer good returns integer
    local integer slot = 0
    local integer count = 0
    loop
        exitwhen slot >= WC3PocWarehouseCount[row]
        if WC3PocWarehouseGood[row * 8 + slot] == good then
            set count = count + 1
        endif
        set slot = slot + 1
    endloop
    return count
endfunction

// Caller proves enough lots before taking payment. This never sells cargo.
function WC3Poc_WarehouseSpend takes integer row, integer good, integer lots returns nothing
    local integer slot = 0
    if lots < 1 or WC3Poc_WarehouseKindCount(row, good) < lots then
        return
    endif
    loop
        exitwhen lots == 0 or slot >= WC3PocWarehouseCount[row]
        if WC3PocWarehouseGood[row * 8 + slot] == good then
            call WC3Poc_WarehouseRemove(row, slot)
            set lots = lots - 1
        else
            set slot = slot + 1
        endif
    endloop
endfunction

function WC3Poc_WarehouseRow takes integer i, integer port returns integer
    return i * 16 + port
endfunction

function WC3Poc_WarehouseAccess takes player p, integer i, integer port returns boolean
    if port <= 0 or port > WC3PocPortCount or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    return WC3PocMerchantScore[i] >= 6 or (WC3PocResearchStage[i] >= 1 and WC3PocPortRespect[i * 32 + port] >= 4)
endfunction

function WC3Poc_WarehouseDeposit takes player p, integer port, integer good returns boolean
    local integer i = GetPlayerId(p)
    local integer row = WC3Poc_WarehouseRow(i, port)
    local integer cargo = i * 16 + good
    local integer store = row * 8 + WC3PocWarehouseCount[row]
    local integer dispatch = WC3PocDispatchActive[i]
    local integer reserved = 0
    local integer lot = 0
    local unit carrier = WC3PocCarrier[i]
    if not WC3Poc_WarehouseAccess(p, i, port) or good <= 0 or good > WC3PocMarketGoods or WC3PocWarehouseCount[row] >= 8 or carrier == null or WC3Poc_FindPortMatching(p, carrier, port) != port then
        set carrier = null
        return false
    endif
    if dispatch != 0 and WC3PocDispatchGood[dispatch] == good then
        set reserved = WC3PocDispatchLots[dispatch]
    endif
    set lot = WC3Poc_LotBase(i, good) + reserved
    if WC3PocCargo[cargo] <= reserved or WC3PocCargoUsed[i] <= 0 or WC3PocLotIllicit[lot] then
        set carrier = null
        return false
    endif
    set WC3PocWarehouseGood[store] = good
    set WC3PocWarehouseBasis[store] = WC3PocLotBasis[lot]
    set WC3PocWarehouseOrigin[store] = WC3PocLotOrigin[lot]
    call WC3Poc_LotUseRange(p, i, good, reserved, 1, 0, 0)
    set WC3PocWarehouseCount[row] = WC3PocWarehouseCount[row] + 1
    set WC3PocCargo[cargo] = WC3PocCargo[cargo] - 1
    set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] - 1
    if WC3PocCargoUsed[i] == 0 then
        set WC3PocCarrier[i] = null
    endif
    set carrier = null
    return true
endfunction

function WC3Poc_WarehouseWithdraw takes player p, integer port, integer good returns boolean
    local integer i = GetPlayerId(p)
    local integer row = WC3Poc_WarehouseRow(i, port)
    local integer n = 0
    local integer box = row * 8
    local integer count = WC3PocWarehouseCount[row]
    local unit carrier = WC3PocCarrier[i]
    if not WC3Poc_WarehouseAccess(p, i, port) or good <= 0 or good > WC3PocMarketGoods or count == 0 then
        set carrier = null
        return false
    endif
    if WC3PocCargoUsed[i] == 0 then
        set carrier = WC3PocPortVisitor[i]
    endif
    if carrier == null or WC3PocCargoUsed[i] >= WC3Poc_HoldCapacity(i, carrier) or WC3Poc_FindPortMatching(p, carrier, port) != port then
        set carrier = null
        return false
    endif
    loop
        exitwhen n >= count or WC3PocWarehouseGood[box + n] == good
        set n = n + 1
    endloop
    if n == count then
        set carrier = null
        return false
    endif
    call WC3Poc_LotAdd(i, good, WC3PocWarehouseBasis[box + n], WC3PocWarehouseOrigin[box + n])
    set WC3PocCarrier[i] = carrier
    set WC3PocCargo[i * 16 + good] = WC3PocCargo[i * 16 + good] + 1
    set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] + 1
    call WC3Poc_WarehouseRemove(row, n)
    set carrier = null
    return true
endfunction

// Public shelf, not a new combat reserve point and not a sale.
function WC3Poc_WarehouseDonate takes player p, integer port returns boolean
    local integer i = GetPlayerId(p)
    local integer row = WC3Poc_WarehouseRow(i, port)
    local integer rice = port * 16 + 1
    if not WC3Poc_WarehouseAccess(p, i, port) or WC3PocSteward[port] != i + 1 or WC3PocPoliticalPressure[port] >= 5 then
        call WC3Poc_Say(p, "Rice donation requires your own open, unblocked steward's harbor.")
    elseif WC3Poc_WarehouseKindCount(row, 1) < 1 then
        call WC3Poc_Say(p, "Your local warehouse has no rice to donate.")
    elseif WC3PocMarketOffer[rice] >= WC3PocOfferCap[rice] then
        call WC3Poc_Say(p, "The public rice shelf is full. Nothing moved.")
    else
        call WC3Poc_WarehouseSpend(row, 1, 1)
        set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] + 1
        call WC3Poc_Say(p, "Donated 1 private rice lot to the public shelf. No sale, profit or trust was awarded.")
        return true
    endif
    return false
endfunction

// Repeat the exact single-lot transaction. A full, reserved or tainted
// next lot stops the batch; skipped lots never change carrier or provenance.
function WC3Poc_WarehouseBatch takes player p, integer port, integer good, integer requested, boolean storing returns integer
    local integer moved = 0
    if requested < 1 or requested > 8 or good < 1 or good > WC3PocMarketGoods then
        return 0
    endif
    loop
        exitwhen moved == requested
        if storing then
            exitwhen not WC3Poc_WarehouseDeposit(p, port, good)
        else
            exitwhen not WC3Poc_WarehouseWithdraw(p, port, good)
        endif
        set moved = moved + 1
    endloop
    return moved
endfunction

function WC3Poc_WarehouseChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string cmd = GetEventPlayerChatString()
    local integer port = WC3Poc_MarketPort(p)
    local integer row = WC3Poc_WarehouseRow(i, port)
    local integer g = 1
    local integer n = 0
    local integer count = 0
    local integer moved = 0
    local integer qty = 1
    local integer start = 0
    local boolean storing = false
    if cmd == "-warehouse" then
        if not WC3Poc_WarehouseAccess(p, i, port) then
            call WC3Poc_Say(p, "Warehouses require an open local market and merchant standing 6, or Warehouse Accounts and local trust 4.")
        else
            call WC3Poc_Say(p, WC3PocPortName[port] + " private warehouse: " + I2S(WC3PocWarehouseCount[row]) + "/8. -warehouse store N Q / take N Q (leave Q out for 1 lot).")
            if WC3PocSteward[port] == i + 1 then
                call WC3Poc_Say(p, "-warehouse donate moves 1 private rice lot to the public shelf if there is room.")
            endif
            loop
                exitwhen g > WC3PocMarketGoods
                set count = 0
                set n = 0
                loop
                    exitwhen n >= WC3PocWarehouseCount[row]
                    if WC3PocWarehouseGood[row * 8 + n] == g then
                        set count = count + 1
                    endif
                    set n = n + 1
                endloop
                if count > 0 then
                    call WC3Poc_Say(p, I2S(g) + ". " + WC3PocGoodName[g] + " x" + I2S(count))
                endif
                set g = g + 1
            endloop
        endif
    elseif cmd == "-warehouse donate" then
        call WC3Poc_WarehouseDonate(p, port)
    else
        if SubString(cmd, 0, 17) == "-warehouse store " then
            set storing = true
            set start = 17
        elseif SubString(cmd, 0, 16) == "-warehouse take " then
            set start = 16
        endif
        if start > 0 then
            set g = S2I(SubString(cmd, start, start + 1))
            if StringLength(cmd) == start + 3 and SubString(cmd, start + 1, start + 2) == " " then
                set qty = S2I(SubString(cmd, start + 2, start + 3))
            elseif StringLength(cmd) != start + 1 then
                set qty = 0
            endif
            set moved = WC3Poc_WarehouseBatch(p, port, g, qty, storing)
        endif
        if moved > 0 then
            call WC3Poc_Say(p, "Moved " + I2S(moved) + "/" + I2S(qty) + " lots of " + WC3PocGoodName[g] + ". No sale or profit was recorded.")
        else
            call WC3Poc_Say(p, "No lot moved. Check access, room, the exact local carrier and whether the lot is bonded or contraband.")
        endif
    endif
    set p = null
endfunction

function WC3Poc_WarehouseInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-warehouse", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_WarehouseChat)
    set chat = null
endfunction
