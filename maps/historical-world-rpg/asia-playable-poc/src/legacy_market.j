// Credit the exact native sale after the base game has settled it. Never
// transfer, replace or recreate the item, market payment, or trade cargo.
function WC3Poc_ObserveLegacySale takes player p, unit stall, integer good, item sold, integer premium returns nothing
    local integer i = GetPlayerId(p)
    local integer market = 0
    local integer key = 0
    if i < 0 or i >= 6 or premium <= 0 or stall == null or sold == null or good < 0 or good > 26 then
        return
    endif
    if GetUnitTypeId(stall) != 'h03U' or GetItemTypeId(sold) != udg_WuPingLeiXing[good] then
        return
    endif
    set market = GetUnitUserData(stall)
    if market < 0 or market > 29 or udg_MaiMaiChang[market] != stall then
        return
    endif
    set key = i * 32 + market
    if WC3PocLegacyMarketCredit[key] or WC3PocLegacyMarketCount[i] >= 3 or WC3PocMerchantScore[i] >= 200 then
        return
    endif
    set WC3PocLegacyMarketCredit[key] = true
    set WC3PocLegacyMarketCount[i] = WC3PocLegacyMarketCount[i] + 1
    set WC3PocMerchantScore[i] = WC3PocMerchantScore[i] + 1
    call DisplayTextToPlayer(p, 0, 0, "本港認可這筆正貨交易。商譽 +1，同一港口只計一次，最多計 3 個港口。")
endfunction
