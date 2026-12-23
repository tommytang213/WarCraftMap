// Asia bag ownership is independent of physical item and typed gear custody.
// Each bag owns a disjoint 30-cell range. Capacity upgrades never move items.
function WC3Poc_BagTier takes integer heroIndex, integer bag returns integer
    if heroIndex <= 0 or heroIndex > 336 or bag < 1 or bag > 6 then
        return 0
    endif
    return WC3PocBagTier[heroIndex * 8 + bag]
endfunction

function WC3Poc_BagCapacity takes integer tier returns integer
    if tier < 1 or tier > 5 then
        return 0
    endif
    return tier * 6
endfunction

function WC3Poc_BagSlotUnlocked takes integer heroIndex, integer slot returns boolean
    if slot < 0 or slot >= 180 then
        return false
    endif
    return ModuloInteger(slot, 30) < WC3Poc_BagCapacity(WC3Poc_BagTier(heroIndex, slot / 30 + 1))
endfunction

function WC3Poc_BagNextTier takes integer bag, integer prior returns integer
    if bag < 1 or bag > 6 or prior < 0 or prior >= 5 then
        return 0
    elseif prior == 0 then
        return 1 + (bag - 1) / 2
    endif
    return prior + 1
endfunction

function WC3Poc_BagPrice takes integer bag, integer prior returns integer
    if bag < 1 or bag > 6 then
        return 0
    elseif prior == 0 then
        return 18 + (bag - 1) * 9 + ((bag - 1) / 2) * 20
    elseif prior >= 1 and prior < 5 then
        return 31 + (bag - 1) * 15 + (prior - 1) * 17
    endif
    return 0
endfunction

function WC3Poc_BagDealAllowed takes player p, integer i, integer site, unit hero returns boolean
    local integer port = WC3PocWorldPort[site]
    local unit merchant = WC3PocWorldSite[site]
    local boolean allowed = false
    // A live exact registered outfitter is the authority; no duplicate port allowlist.
    // LocalPort also rechecks the selected visitor, actual merchant and range at payment.
    if WC3PocInvInputReady and WC3PocInvViewRoot != null and i >= 0 and i < 12 and i == GetPlayerId(p) and WC3PocWorldLive and WC3PocWorldObject != null and site > 0 and site <= WC3PocWorldCount and port > 0 and port <= WC3PocPortCount and merchant != null and LoadInteger(WC3PocWorldObject, GetHandleId(merchant), 0) == site and GetOwningPlayer(merchant) == Player(PLAYER_NEUTRAL_PASSIVE) and WC3PocWorldRole[site] == WC3PocWorldOutfitter and site == WC3PocWorldBoundSite[i] and hero != null and WC3PocWorldBoundActor[i] == hero and WC3PocWorldBoundCompany[i] == null and WC3PocWorldBoundVessel[i] == null and WC3PocCivicSelectionCount[i] == 1 and (WC3PocCivicWoodActor[i] == merchant or WC3PocCivicWoodActor[i] == hero) and GetOwningPlayer(hero) == p and IsUnitType(hero, UNIT_TYPE_HERO) and WC3Poc_PortVisitorValid(hero) and WC3Poc_LocalPort(p) == port then
        set allowed = WC3Poc_PoliticalTradeOpen(p, port)
    endif
    set merchant = null
    return allowed
endfunction

function WC3Poc_BagCommit takes player p, integer i, integer site, unit hero, integer bag, integer before, integer quotedPrice returns boolean
    local integer index = 0
    local integer key = 0
    local integer price = WC3Poc_BagPrice(bag, before)
    if price <= 0 or quotedPrice != price or not WC3Poc_BagDealAllowed(p, i, site, hero) then
        return false
    endif
    set index = WC3Poc_SatchelIndexForHero(p, hero, false)
    if WC3Poc_BagTier(index, bag) != before then
        return false
    endif
    if index == 0 then
        // Check funds before taking a new bounded hero record.
        if GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) < price then
            return false
        endif
        set index = WC3Poc_SatchelIndexForHero(p, hero, true)
    endif
    if index == 0 then
        return false
    endif
    set key = index * 8 + bag
    if WC3PocBagBusy[key] or WC3PocBagTier[key] != before or GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) < price then
        return false
    endif
    set WC3PocBagBusy[key] = true
    if not WC3Poc_StoryCost(p, price, 0) then
        set WC3PocBagBusy[key] = false
        return false
    endif
    set WC3PocBagTier[key] = WC3Poc_BagNextTier(bag, before)
    set WC3PocBagBusy[key] = false
    return true
endfunction
