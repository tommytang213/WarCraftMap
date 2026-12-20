function WC3Poc_HavenSite takes integer port returns boolean
    return port == 3 or port == 7
endfunction

function WC3Poc_HavenMemberAt takes player p, integer i, integer port returns boolean
    return WC3Poc_HavenSite(port) and WC3PocHavenPort[i] == port and WC3PocAllegiance[i] == 0 and WC3PocPirateInfamy[i] >= 6 and WC3Poc_PoliticalTradeOpen(p, port)
endfunction

function WC3Poc_HavenJoin takes player p, integer i, integer port returns nothing
    if not WC3Poc_HavenSite(port) or WC3PocAllegiance[i] != 0 or WC3PocPirateInfamy[i] < 6 or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Join only at the Wenzhou or Hue haven as an unaffiliated captain with 6 infamy and harbor access.")
    elseif WC3PocHavenPort[i] == port then
        call WC3Poc_Say(p, "Your crew already has a berth here.")
    elseif WC3PocHavenPort[i] != 0 then
        call WC3Poc_Say(p, "Leave your current haven before signing at another; your repair cooldown still applies.")
    elseif WC3Poc_StoryCost(p, 50, 0) then
        set WC3PocHavenPort[i] = port
        call WC3Poc_Say(p, "Haven berth secured. You can patch an Escort and get a slightly better fence price here.")
    else
        call WC3Poc_Say(p, "A haven berth costs 50 gold.")
    endif
endfunction

function WC3Poc_HavenLeave takes player p, integer i returns nothing
    if WC3PocHavenPort[i] != 0 then
        set WC3PocHavenPort[i] = 0
        call WC3Poc_Say(p, "Your haven berth was surrendered. No fee refund or change to infamy.")
    endif
endfunction

function WC3Poc_HavenRepair takes player p, integer i, integer port returns nothing
    local integer key = WC3PocShipSelected[i]
    local unit escort = WC3PocShip[key]
    local integer timber = port * 16 + 6
    local real current = 0.0
    local real maxhp = 0.0
    if not WC3Poc_HavenMemberAt(p, i, port) then
        call WC3Poc_Say(p, "A patch requires an active berth in this haven.")
    elseif WC3Poc_ShipAssigned(i, key, escort) then
        call WC3Poc_Say(p, "Finish the active sortie before repairing a ship at a haven.")
    elseif WC3PocCouncilRounds < WC3PocHavenRepairAfter[i] then
        call WC3Poc_Say(p, "The haven's repair berth is still on cooldown.")
    elseif key <= i * 8 or key > i * 8 + 6 or WC3PocShipClass[key] != 2 or escort == null or GetUnitTypeId(escort) == 0 or GetOwningPlayer(escort) != p or GetWidgetLife(escort) <= 0.405 or WC3Poc_FindPortMatching(p, escort, port) != port then
        call WC3Poc_Say(p, "Bring your selected, living Escort to the haven berth.")
    else
        set maxhp = I2R(BlzGetUnitMaxHP(escort))
        set current = GetWidgetLife(escort)
        if current >= maxhp then
            call WC3Poc_Say(p, "The selected Escort has no damage to patch.")
        elseif WC3PocMarketOffer[timber] <= 0 then
            call WC3Poc_Say(p, "No hardwood is available for repairs here.")
        elseif WC3Poc_StoryCost(p, 19, 0) then
            set WC3PocMarketOffer[timber] = WC3PocMarketOffer[timber] - 1
            set WC3PocHavenRepairAfter[i] = WC3PocCouncilRounds + 3
            call SetWidgetLife(escort, RMinBJ(maxhp, current + maxhp * 0.40))
            call WC3Poc_Say(p, "The haven patched your Escort by up to 40% of maximum hull, using 1 real hardwood lot.")
        else
            call WC3Poc_Say(p, "Haven repair costs 19 gold and consumes 1 local hardwood lot.")
        endif
    endif
    set escort = null
endfunction

function WC3Poc_HavenStatus takes player p, integer i returns nothing
    if WC3PocHavenPort[i] != 0 then
        call WC3Poc_Say(p, "Your haven berth: " + WC3PocPortName[WC3PocHavenPort[i]] + ". A commission or loss of harbor access suspends the perks.")
    else
        call WC3Poc_Say(p, "No haven berth. Wenzhou and Hue offer a berth to unaffiliated captains with 6 infamy.")
    endif
    call WC3Poc_Say(p, "Use -prize haven (50 gold), -prize patch (19 gold, hardwood, 3-round cooldown), -prize rig (85 gold and 2 hardwood), -prize report, or -prize leavehaven.")
endfunction
