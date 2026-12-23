// Read the exact vanilla sale table. No order, dialog, item or payout is changed.
function WC3Poc_LegacyMarketReady takes player p, unit actor, unit stall returns boolean
    local integer i = GetPlayerId(p)
    local integer market = 0
    local integer other = 0
    local real x = 0.0
    local real y = 0.0
    local unit competing = null
    if i < 0 or i >= 6 or stall == null or GetUnitTypeId(stall) != 'h03U' or GetWidgetLife(stall) <= 0.405 or IsUnitHidden(stall) or actor == null or GetOwningPlayer(actor) != p or not WC3Poc_PortVisitorValid(actor) then
        return false
    endif
    set market = GetUnitUserData(stall)
    if market < 0 or market > 29 or udg_MaiMaiChang[market] != stall then
        return false
    endif
    set x = GetUnitX(actor)
    set y = GetUnitY(actor)
    if RAbsBJ(x - GetUnitX(stall)) > 224.0 or RAbsBJ(y - GetUnitY(stall)) > 224.0 then
        return false
    endif
    // The inherited native sale picks among markets in a 500-by-500 square.
    // When it could pick another stall, do not quote this stall as authoritative.
    loop
        exitwhen other > 29
        if other != market then
            set competing = udg_MaiMaiChang[other]
            if competing != null and GetUnitTypeId(competing) == 'h03U' and RAbsBJ(x - GetUnitX(competing)) <= 250.0 and RAbsBJ(y - GetUnitY(competing)) <= 250.0 then
                set competing = null
                return false
            endif
        endif
        set other = other + 1
    endloop
    set competing = null
    return true
endfunction

function WC3Poc_InspectLegacyMarket takes player p, unit actor, unit stall returns boolean
    local integer i = GetPlayerId(p)
    local integer market = 0
    local integer slot = 0
    local integer good = 0
    local integer premium = 0
    local boolean quoted = false
    local item cargo = null
    local string label = ""
    if not WC3Poc_LegacyMarketReady(p, actor, stall) then
        return false
    endif
    set market = GetUnitUserData(stall)
    call WC3Poc_Say(p, "Original market: buy and sell physical goods here. Freight contracts are at the wharf. Merchant standing: " + I2S(WC3PocMerchantScore[i]))
    loop
        exitwhen slot >= UnitInventorySize(actor) or slot >= 6
        set cargo = UnitItemInSlot(actor, slot)
        if cargo != null then
            set label = GetItemName(cargo)
            set good = S2I(SubStringBJ(label, 1, 2))
            if good >= 0 and good <= 26 and GetItemTypeId(cargo) == udg_WuPingLeiXing[good] and GetItemType(cargo) != ITEM_TYPE_CHARGED and GetItemType(cargo) != ITEM_TYPE_POWERUP and GetItemType(cargo) != ITEM_TYPE_ARTIFACT and GetItemType(cargo) != ITEM_TYPE_CAMPAIGN and GetItemType(cargo) != ITEM_TYPE_MISCELLANEOUS then
                set premium = GetItemCharges(cargo) * R2I(udg_Price23_20[market * 26 + good]) / 100
                if premium > 0 then
                    call WC3Poc_Say(p, label + ": estimated extra silver at this market " + I2S(premium))
                    set quoted = true
                endif
            endif
        endif
        set slot = slot + 1
    endloop
    if not quoted then
        call WC3Poc_Say(p, "No original goods in this unit can be quoted here. No items or money moved.")
    endif
    set cargo = null
    return true
endfunction
