// Only the Quanzhou guild operates a formal exchange. It clears deals against
// the same market, never a second stock, wallet, reputation or freight account.
function WC3Poc_ExchangeActive takes integer port returns boolean
    local integer steward = WC3PocExchangeSteward[port]
    return port == 2 and steward > 0 and steward <= 12 and WC3PocSteward[port] == steward and WC3PocExchangeUntil[port] > WC3PocCouncilRounds and WC3PocPoliticalPressure[port] < 5 and WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds and WC3Poc_OfficeOnDuty(port) > 0 and WC3Poc_PoliticalTradeOpen(Player(steward - 1), port)
endfunction

function WC3Poc_ExchangeCommission takes player p, integer port returns boolean
    local integer i = GetPlayerId(p)
    if port != 2 or WC3Poc_LocalPort(p) != port or WC3PocSteward[port] != i + 1 or WC3PocResearchStage[i] < 1 or WC3PocCivicLevel[port] < 2 or not WC3Poc_WarehouseAccess(p, i, port) or WC3Poc_OfficeOnDuty(port) <= 0 or WC3PocPoliticalPressure[port] >= 5 or WC3PocPortRepairUntil[port] > WC3PocCouncilRounds then
        call WC3Poc_Say(p, "The exchange needs the Quanzhou steward, Warehouse Accounts, tier 2 works, an on-duty deputy and open warehouse access.")
    elseif WC3PocExchangeUntil[port] > WC3PocCouncilRounds then
        call WC3Poc_Say(p, "The Quanzhou exchange term is already paid. Nothing charged.")
    elseif WC3PocCivicCredits[port] < 24 then
        call WC3Poc_Say(p, "Commissioning needs 24 gold from the local works balance. Nothing charged.")
    else
        set WC3PocCivicCredits[port] = WC3PocCivicCredits[port] - 24
        set WC3PocExchangeSteward[port] = i + 1
        set WC3PocExchangeUntil[port] = WC3PocCouncilRounds + 10
        call WC3Poc_Say(p, "Quanzhou exchange opens for 10 rounds. It settles directly with private warehouses for a 1 gold fee per lot.")
        return true
    endif
    return false
endfunction

function WC3Poc_ExchangeDeal takes player p, integer port, integer good, boolean buy returns boolean
    local integer i = GetPlayerId(p)
    local integer k = port * 16 + good
    local integer row = WC3Poc_WarehouseRow(i, port)
    local integer count = WC3PocWarehouseCount[row]
    local integer box = row * 8
    local integer slot = 0
    local integer principal = 0
    if good < 1 or good > WC3PocMarketGoods or WC3Poc_LocalPort(p) != port or not WC3Poc_ExchangeActive(port) or not WC3Poc_WarehouseAccess(p, i, port) then
        call WC3Poc_Say(p, "Use a staffed open Quanzhou exchange and your own accessible warehouse.")
        return false
    endif
    if buy then
        if count >= 8 or WC3PocMarketOffer[k] <= 0 then
            call WC3Poc_Say(p, "No purchase: the warehouse is full or this good is sold out.")
            return false
        endif
        set principal = WC3Poc_BuyPrice(i, port, k)
        if not WC3Poc_StoryCost(p, principal + 1, 0) then
            call WC3Poc_Say(p, "Not enough gold. Nothing changed.")
            return false
        endif
        set WC3PocWarehouseGood[box + count] = good
        set WC3PocWarehouseBasis[box + count] = principal + 1
        set WC3PocWarehouseOrigin[box + count] = port
        set WC3PocWarehouseCount[row] = count + 1
        set WC3PocMarketOffer[k] = WC3PocMarketOffer[k] - 1
        call WC3Poc_CommonwealthTradeRevenue(i, port, principal)
        call WC3Poc_Say(p, "Warehouse purchase total including fee: " + I2S(principal + 1) + " gold.")
    else
        loop
            exitwhen slot >= count or WC3PocWarehouseGood[box + slot] == good
            set slot = slot + 1
        endloop
        if slot == count or WC3PocMarketDemand[k] <= 0 then
            call WC3Poc_Say(p, "No sale: no matching stored lot or no current demand.")
            return false
        endif
        set principal = WC3Poc_Bid(i, port, k)
        if principal <= 1 then
            call WC3Poc_Say(p, "No sale: the offer does not cover the exchange fee.")
            return false
        endif
        if not WC3Poc_StoryCost(p, 1 - principal, 0) then
            return false
        endif
        call WC3Poc_WarehouseRemove(row, slot)
        set WC3PocMarketDemand[k] = WC3PocMarketDemand[k] - 1
        call WC3Poc_Say(p, "Warehouse sale net of fee: " + I2S(principal - 1) + " gold. No route standing was awarded.")
    endif
    return true
endfunction

function WC3Poc_ExchangeChat takes player p, string cmd returns boolean
    local integer g = 0
    local integer port = 0
    if SubString(cmd, 0, 20) != "-warehouse exchange " then
        return false
    endif
    set port = WC3Poc_LocalPort(p)
    if cmd == "-warehouse exchange open" then
        call WC3Poc_ExchangeCommission(p, port)
    elseif cmd == "-warehouse exchange status" then
        if WC3Poc_ExchangeActive(port) then
            call WC3Poc_Say(p, "Quanzhou exchange open. -warehouse exchange buy N / sell N. Fee: 1 gold per lot.")
        else
            call WC3Poc_Say(p, "The exchange is not operating here. The Quanzhou steward can use -warehouse exchange open.")
        endif
    elseif StringLength(cmd) == 25 and SubString(cmd, 20, 24) == "buy " then
        set g = S2I(SubString(cmd, 24, 25))
        call WC3Poc_ExchangeDeal(p, port, g, true)
    elseif StringLength(cmd) == 26 and SubString(cmd, 20, 25) == "sell " then
        set g = S2I(SubString(cmd, 25, 26))
        call WC3Poc_ExchangeDeal(p, port, g, false)
    else
        call WC3Poc_Say(p, "Use -warehouse exchange status.")
    endif
    return true
endfunction

function WC3Poc_WarehouseChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string cmd = GetEventPlayerChatString()
    local integer port = 0
    local integer row = 0
    local integer g = 1
    local integer n = 0
    local integer count = 0
    local integer moved = 0
    local integer qty = 1
    local integer start = 0
    local boolean storing = false
    if WC3Poc_ExchangeChat(p, cmd) then
        set p = null
        return
    endif
    set port = WC3Poc_MarketPort(p)
    set row = WC3Poc_WarehouseRow(i, port)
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
