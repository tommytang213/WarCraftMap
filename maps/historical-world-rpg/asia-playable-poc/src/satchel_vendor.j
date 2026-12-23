function WC3Poc_BagVendorAdd takes integer i, integer n, string label returns nothing
    set WC3PocBagButton[i * 12 + n] = WC3Poc_UiDialogButton(WC3PocBagMenu[i], label, 0)
endfunction

function WC3Poc_BagVendorClear takes integer i returns nothing
    local integer n = 0
    call WC3Poc_UiDialogClear(WC3PocBagMenu[i])
    loop
        exitwhen n >= 10
        set WC3PocBagButton[i * 12 + n] = null
        set n = n + 1
    endloop
    set WC3PocBagQuoteSite[i] = 0
    set WC3PocBagQuoteHero[i] = null
    set WC3PocBagQuoteBag[i] = 0
    set WC3PocBagQuoteTier[i] = 0
    set WC3PocBagQuotePrice[i] = 0
endfunction

// The vendor list and payment quote belong to a live local visit.
function WC3Poc_BagVendorMaintain takes player p, integer i returns nothing
    if i < 0 or i >= 12 or WC3PocBagMenu[i] == null or WC3PocBagQuoteSite[i] == 0 then
        return
    endif
    if WC3PocUiPage[i] != WC3PocBagMenu[i] or not WC3Poc_BagDealAllowed(p, i, WC3PocBagQuoteSite[i], WC3PocBagQuoteHero[i]) then
        call WC3Poc_UiDisplay(p, WC3PocBagMenu[i], false)
        call WC3Poc_BagVendorClear(i)
    endif
endfunction

function WC3Poc_BagVendorShow takes player p, integer i, integer site, unit hero, integer chosen returns nothing
    local integer n = 1
    local integer index = WC3Poc_SatchelIndexForHero(p, hero, false)
    local integer prior = 0
    local integer price = 0
    local integer raw = 0
    local string label = ""
    call WC3Poc_BagVendorClear(i)
    if not WC3PocInvInputReady or WC3PocInvViewRoot == null then
        call WC3Poc_Say(p, "The travel inventory is not available. The outfitter has not charged you.")
        return
    endif
    if not WC3Poc_BagDealAllowed(p, i, site, hero) then
        call WC3Poc_Say(p, "Bring the same captain to the open wharf outfitter.")
        return
    endif
    set WC3PocBagQuoteSite[i] = site
    set WC3PocBagQuoteHero[i] = hero
    call WC3Poc_UiDialogTitle(WC3PocBagMenu[i], GetUnitName(hero) + " | " + WC3PocPortName[WC3PocWorldPort[site]] + " | " + "Wharf outfitter")
    if chosen >= 8 then
        set raw = WC3Poc_SupplyVendorRaw(chosen)
        set price = WC3Poc_SupplyGold(raw)
    elseif chosen > 0 then
        set prior = WC3Poc_BagTier(index, chosen)
        set price = WC3Poc_BagPrice(chosen, prior)
    endif
    if price > 0 then
        set WC3PocBagQuoteBag[i] = chosen
        set WC3PocBagQuoteTier[i] = prior
        set WC3PocBagQuotePrice[i] = price
        if raw != 0 then
            call WC3Poc_BagVendorAdd(i, 7, "Buy one portion: " + GetObjectName(raw) + " | " + I2S(price) + " gold")
        else
            set label = "Buy travel bag "
            if prior > 0 then
                set label = "Upgrade travel bag "
            endif
            call WC3Poc_BagVendorAdd(i, 7, label + I2S(chosen) + " | " + I2S(WC3Poc_BagCapacity(WC3Poc_BagNextTier(chosen, prior))) + " bag slots | " + I2S(price) + " gold")
        endif
        call WC3Poc_BagVendorAdd(i, 0, "Leave without paying")
    else
        loop
            exitwhen n > 6
            set prior = WC3Poc_BagTier(index, n)
            set price = WC3Poc_BagPrice(n, prior)
            if price > 0 then
                set label = "Choose new bag "
                if prior > 0 then
                    set label = "Improve bag "
                endif
                if prior == 0 then
                    call WC3Poc_BagVendorAdd(i, n, label + I2S(n) + " | " + I2S(WC3Poc_BagCapacity(WC3Poc_BagNextTier(n, 0))) + " bag slots | " + I2S(price) + " gold")
                else
                    call WC3Poc_BagVendorAdd(i, n, label + I2S(n) + " | " + I2S(WC3Poc_BagCapacity(prior)) + " current slots")
                endif
            endif
            set n = n + 1
        endloop
        if WC3Poc_SupplyVendorRaw(8) != 0 then
            call WC3Poc_BagVendorAdd(i, 8, GetObjectName(WC3Poc_SupplyVendorRaw(8)))
            call WC3Poc_BagVendorAdd(i, 9, GetObjectName(WC3Poc_SupplyVendorRaw(9)))
        endif
        call WC3Poc_BagVendorAdd(i, 0, "Back to the map")
    endif
    call WC3Poc_UiDisplay(p, WC3PocBagMenu[i], true)
endfunction

function WC3Poc_BagVendorClick takes player p, integer i, button pressed returns nothing
    local integer n = 0
    local unit hero = null
    local integer site = 0
    local integer chosen = 0
    local integer prior = 0
    local integer price = 0
    if pressed == null or i < 0 or i >= 12 or GetPlayerId(p) != i or WC3PocBagMenu[i] == null or WC3PocUiPage[i] != WC3PocBagMenu[i] then
        return
    endif
    loop
        exitwhen n >= 10
        if pressed == WC3PocBagButton[i * 12 + n] then
            set site = WC3PocBagQuoteSite[i]
            set hero = WC3PocBagQuoteHero[i]
            set chosen = WC3PocBagQuoteBag[i]
            set prior = WC3PocBagQuoteTier[i]
            set price = WC3PocBagQuotePrice[i]
            call WC3Poc_UiDisplay(p, WC3PocBagMenu[i], false)
            call WC3Poc_BagVendorClear(i)
            if n == 7 and chosen >= 8 then
                if WC3Poc_SupplyBuy(p, i, site, hero, chosen, price) then
                    call WC3Poc_Say(p, "Your supply is packed.")
                else
                    call WC3Poc_Say(p, "No purchase. Check your gold and unused bag space.")
                endif
                call WC3Poc_BagVendorShow(p, i, site, hero, 0)
            elseif n == 7 and chosen > 0 then
                if WC3Poc_BagCommit(p, i, site, hero, chosen, prior, price) then
                    call WC3Poc_Say(p, "Your travel bag is ready. Select this captain and click Equipment and Bags.")
                else
                    call WC3Poc_Say(p, "The outfitter could not complete the order. No gold was charged.")
                endif
                call WC3Poc_BagVendorShow(p, i, site, hero, 0)
            elseif ((n > 0 and n < 7) or n == 8 or n == 9) and chosen == 0 then
                call WC3Poc_BagVendorShow(p, i, site, hero, n)
            endif
            set hero = null
            return
        endif
        set n = n + 1
    endloop
endfunction
