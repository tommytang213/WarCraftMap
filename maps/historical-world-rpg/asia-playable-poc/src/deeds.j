function WC3Poc_DeedTitle takes integer deed returns string
    if deed == 1 then
        return "Defeated the sea dragon"
    elseif deed == 2 then
        return "Held six palaces with your alliance"
    endif
    return "Reached 5,000 gold in the original treasury"
endfunction

function WC3Poc_DeedRecord takes player p, integer deed returns boolean
    local integer i = GetPlayerId(p)
    local integer key = i * 4 + deed
    if deed < 1 or deed > 3 or GetPlayerController(p) != MAP_CONTROL_USER or GetPlayerSlotState(p) != PLAYER_SLOT_STATE_PLAYING or WC3PocDeedDone[key] then
        return false
    endif
    set WC3PocDeedDone[key] = true
    set WC3PocDeedRound[key] = WC3PocCouncilRounds
    call WC3Poc_Say(p, "Milestone reached: " + WC3Poc_DeedTitle(deed) + ". Your voyage continues.")
    return true
endfunction

function WC3Poc_DragonDeed takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= 16
        call WC3Poc_DeedRecord(Player(i), 1)
        set i = i + 1
    endloop
endfunction

function WC3Poc_PalaceDeed takes nothing returns nothing
    local player ruler = GetOwningPlayer(GetTriggerUnit())
    local integer i = 0
    local player other = null
    if ruler != null and GetPlayerId(ruler) < 16 and YDWECountLivingPlayerUnitsOfTypeIdNull('h006', ruler) >= 6 then
        loop
            exitwhen i >= 16
            set other = Player(i)
            if other == ruler or IsPlayerAlly(other, ruler) then
                call WC3Poc_DeedRecord(other, 2)
            endif
            set i = i + 1
        endloop
    endif
    set ruler = null
    set other = null
endfunction

function WC3Poc_TreasuryDeed takes nothing returns nothing
    local player p = GetTriggerPlayer()
    // The original interface labels this resource gold. The engine stores it in RESOURCE_LUMBER.
    if GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER) >= 5000 then
        call WC3Poc_DeedRecord(p, 3)
    endif
    set p = null
endfunction

function WC3Poc_DeedRead takes player p returns nothing
    local integer base = GetPlayerId(p) * 4
    local integer n = 1
    loop
        exitwhen n > 3
        if WC3PocDeedDone[base + n] then
            call WC3Poc_Say(p, WC3Poc_DeedTitle(n) + " | achieved in council round " + I2S(WC3PocDeedRound[base + n]) + ".")
        else
            call WC3Poc_Say(p, WC3Poc_DeedTitle(n) + " | not yet achieved.")
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_DeedChat takes nothing returns nothing
    call WC3Poc_DeedRead(GetTriggerPlayer())
endfunction

// The same catalog drives the port board and the sponsor status readout.
function WC3Poc_RankCommissionRead takes player p, integer i, integer sponsor, integer kind, string label returns nothing
    local integer n = 1
    local integer result = 0
    loop
        exitwhen n > WC3PocStoryCount
        if WC3PocStoryGateKind[n] == kind and WC3PocStoryGateValue[n] == sponsor then
            set result = WC3PocStoryResult[i * 256 + n]
            if result == -1 then
                call WC3Poc_Say(p, label + " | abandoned. See -port journal.")
            elseif result != 0 then
                call WC3Poc_Say(p, label + " | completed. See -port journal.")
            elseif WC3PocCurrentStory[i] == n and WC3PocCurrentBranch[i] != 0 then
                call WC3Poc_Say(p, label + " | underway. See -port.")
            elseif WC3Poc_StoryIsOffered(n, i) then
                call WC3Poc_Say(p, label + " | available at " + WC3PocPortName[WC3PocStoryPort[n]] + ".")
            endif
            return
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_CountryCommendationPort takes integer i, integer sponsor returns integer
    local integer n = 1
    local integer done = 0
    if not WC3Poc_SponsorAudience(i, sponsor) then
        return 0
    endif
    loop
        exitwhen n > WC3PocStoryCount
        if WC3PocStoryGateKind[n] == 14 and WC3PocStoryGateValue[n] == sponsor then
            set done = WC3PocStoryResult[i * 256 + n]
            if done == 2 * n or done == 2 * n + 1 then
                return WC3PocStoryDestination[done]
            endif
            return 0
        endif
        set n = n + 1
    endloop
    return 0
endfunction

function WC3Poc_CountryCommendation takes player p, integer choice returns boolean
    local integer i = GetPlayerId(p)
    local integer sponsor = WC3Poc_OriginalSponsor(i)
    local integer port = WC3Poc_CountryCommendationPort(i, sponsor)
    local integer key = WC3PocShipSelected[i]
    local integer rice = port * 16 + 1
    local unit ship = WC3PocShip[key]
    if choice == 3 and sponsor == 11 and port > 0 then
        set port = 8
    endif
    if WC3PocCountryCommendation[i] then
        call WC3Poc_Say(p, "Your country commendation is already recorded.")
    elseif port == 0 or WC3Poc_LocalPort(p) != port or not WC3Poc_PoliticalTradeOpen(p, port) then
        if choice == 3 then
            call WC3Poc_Say(p, "Complete the Manila rank 5 commission, then visit the open Manila yard while still allied with your sponsor.")
        else
            call WC3Poc_Say(p, "Complete your rank 5 commission, then return to its delivery harbor while allied with your original country.")
        endif
    elseif choice == 1 then
        // Keep original patronage and the expansion commission separate:
        // only the Pearl and Canal Guilds campaign can receive this gift.
        if sponsor != 7 or WC3PocAllegiance[i] != 1 or WC3PocFactionSeat[1] != 1 or not WC3Poc_CompanySupplySeat(1, 1) or not WC3Poc_PoliticalTradeOpen(p, 1) or WC3PocPoliticalPressure[1] >= 5 then
            call WC3Poc_Say(p, "The campaign commendation needs your Guangzhou sponsor and an active Pearl and Canal Guilds offensive with Guangzhou open.")
        elseif WC3PocFactionSupplyReserve[1] > 1 then
            call WC3Poc_Say(p, "The active campaign reserve needs room for both rice lots. Your commendation is still available.")
        else
            set WC3PocFactionSupplyReserve[1] = WC3PocFactionSupplyReserve[1] + 2
            set WC3PocCountryCommendation[i] = true
            call WC3Poc_Say(p, "Country commendation: 2 rice lots went to the active campaign reserve. Nothing was added to your hold or the market.")
            set ship = null
            return true
        endif
    elseif choice == 3 then
        if sponsor != 11 or not WC3PocBranchStudyDone[32 * i + 5] then
            call WC3Poc_Say(p, "The Manila yard commendation needs Manila sponsorship and the Cargo Survey Office.")
        elseif key <= i * 8 or key > i * 8 + 6 or WC3PocShipClass[key] != 3 or WC3PocShipVariant[key] != 4 or ship == null or GetOwningPlayer(ship) != p or GetUnitTypeId(ship) == 0 or GetWidgetLife(ship) <= 0.405 or IsUnitHidden(ship) or IsUnitLoaded(ship) or WC3Poc_FindPortMatching(p, ship, port) != port or WC3Poc_ShipAssigned(i, key, ship) or (WC3PocDispatchActive[i] != 0 and WC3PocDispatchCarrier[i] == ship) then
            call WC3Poc_Say(p, "Bring your selected Manila Provision Junk to the berth without an active duty or bonded order.")
        elseif WC3PocShipMerchantFit[key] != 0 then
            call WC3Poc_Say(p, "This ship already has that fitting. Your commendation is still available.")
        elseif WC3Poc_StoryCost(p, 97, 17) then
            call WC3Poc_InstallDeepHold(key)
            set WC3PocCountryCommendation[i] = true
            call WC3Poc_Say(p, "Manila yard commendation: deep hold installed, 3 more lots at 24 less speed. No bond guarantee was issued.")
            set ship = null
            return true
        else
            call WC3Poc_Say(p, "The Manila yard commendation costs 97 gold and 17 lumber. Nothing was charged.")
        endif
    elseif choice == 2 and sponsor != 10 then
        call WC3Poc_Say(p, "This defensive commendation is reserved for the Ryukyu sponsor.")
    elseif sponsor == 7 then
        if WC3PocMarketOffer[rice] + 2 > WC3PocOfferCap[rice] then
            call WC3Poc_Say(p, "The country will release 2 rice lots when the public market has room.")
        else
            set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] + 2
            set WC3PocCountryCommendation[i] = true
            call WC3Poc_Say(p, "Country commendation: 2 rice lots supplied to the public market, not your hold.")
            set ship = null
            return true
        endif
    elseif sponsor == 10 then
        if key <= i * 8 or key > i * 8 + 6 or WC3PocShipClass[key] != 2 or ship == null or GetOwningPlayer(ship) != p or GetUnitTypeId(ship) == 0 or GetWidgetLife(ship) <= 0.405 or IsUnitHidden(ship) or IsUnitLoaded(ship) or WC3Poc_FindPortMatching(p, ship, port) != port or WC3Poc_ShipAssigned(i, key, ship) then
            call WC3Poc_Say(p, "Select a living, unassigned Escort-class ship at the berth before claiming its refit.")
        elseif (choice == 2 and WC3PocShipBraced[key]) or (choice == 0 and WC3PocShipRigged[key]) then
            call WC3Poc_Say(p, "This ship already has that fitting. Your commendation is still available.")
        else
            if choice == 2 then
                call WC3Poc_InstallBracing(key)
                call WC3Poc_Say(p, "Country commendation: your selected Escort receives hull bracing at no charge. Repairs are separate.")
            else
                call WC3Poc_InstallRig(key)
                call WC3Poc_Say(p, "Country commendation: standard rig fitted to your selected Escort at no charge.")
            endif
            set WC3PocCountryCommendation[i] = true
            set ship = null
            return true
        endif
    elseif sponsor == 11 and not WC3PocCountryBondReady[i] then
        set WC3PocCountryBondReady[i] = true
        set WC3PocCountryCommendation[i] = true
        call WC3Poc_Say(p, "Country commendation: a one-time guarantee returns your full bond when an embargo forces an eligible order back.")
        set ship = null
        return true
    endif
    set ship = null
    return false
endfunction

function WC3Poc_CountryCommendationChat takes nothing returns nothing
    local string cmd = GetEventPlayerChatString()
    if cmd == "-country commendation campaign" then
        call WC3Poc_CountryCommendation(GetTriggerPlayer(), 1)
    elseif cmd == "-country commendation brace" then
        call WC3Poc_CountryCommendation(GetTriggerPlayer(), 2)
    elseif cmd == "-country commendation yard" then
        call WC3Poc_CountryCommendation(GetTriggerPlayer(), 3)
    elseif cmd == "-country commendation" then
        call WC3Poc_CountryCommendation(GetTriggerPlayer(), 0)
    endif
endfunction

function WC3Poc_CountryRankRead takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer writ = WC3Poc_SponsorWritKind(p)
    local integer freight = WC3Poc_SponsorDispatchKind(p)
    local integer works = WC3Poc_SponsorWorksKind(p)
    local integer sponsor = WC3Poc_OriginalSponsor(i)
    local integer port = WC3Poc_CountryCommendationPort(i, sponsor)
    if WC3PocOriginalRank[i] > 0 then
        call WC3Poc_Say(p, "Original country promotion: tier " + I2S(WC3PocOriginalRank[i]) + "/5. The original country issues this rank.")
    else
        call WC3Poc_Say(p, "No standard original country promotion recorded. Starting titles are separate.")
    endif
    if WC3PocSponsorWritSpent[i] then
        call WC3Poc_Say(p, "Country refit writ already redeemed.")
    elseif writ == 1 then
        call WC3Poc_Say(p, "Country writ ready: 15 gold off your next eligible hull bracing.")
    elseif writ == 2 then
        call WC3Poc_Say(p, "Country writ ready: 15 gold off your next eligible rigging.")
    elseif writ == 3 then
        call WC3Poc_Say(p, "Country writ ready: 15 gold off your next eligible broadside drill.")
    else
        call WC3Poc_Say(p, "Country refit writ requires original rank 2 and a current alliance with your original sponsor.")
    endif
    if freight > 0 then
        call WC3Poc_Say(p, "Country freight privilege: " + WC3PocGoodName[freight] + " bookings receive 3 extra council rounds. The bond and payout stay the same.")
    else
        call WC3Poc_Say(p, "Country freight privilege requires rank 3 and a current alliance with your original sponsor.")
    endif
    if WC3PocSponsorWorksSpent[i] then
        call WC3Poc_Say(p, "Country works warrant already redeemed.")
    elseif works > 0 then
        call WC3Poc_Say(p, "Country works warrant: 20 gold off one eligible works upgrade for " + WC3PocGoodName[works] + ".")
    else
        call WC3Poc_Say(p, "Country works warrant requires rank 4 and a current alliance with your original sponsor.")
    endif
    if port > 0 and not WC3PocCountryCommendation[i] then
        call WC3Poc_Say(p, "Your country commendation is ready at " + WC3PocPortName[port] + ". Use -country commendation.")
        if sponsor == 7 then
            call WC3Poc_Say(p, "Choose local public rice or, during a qualifying offensive, use -country commendation campaign. You may claim only one.")
        elseif sponsor == 10 then
            call WC3Poc_Say(p, "Choose faster rigging, or use -country commendation brace for +150 max health and +1.5 armor. Only one refit is free.")
        elseif sponsor == 11 then
            call WC3Poc_Say(p, "Choose the full-bond guarantee, or use -country commendation yard at Manila for a discounted Provision Junk deep hold. You may claim only one.")
        endif
    elseif WC3PocCountryBondReady[i] then
        if WC3Poc_SponsorAudience(i, 11) then
            call WC3Poc_Say(p, "Your one-time full-bond guarantee is available.")
        else
            call WC3Poc_Say(p, "Your unused full-bond guarantee returns when you restore your original alliance.")
        endif
    endif
    if sponsor >= 0 then
        call WC3Poc_RankCommissionRead(p, i, sponsor, 17, "Rank 1 commission")
        call WC3Poc_RankCommissionRead(p, i, sponsor, 14, "Rank 5 commission")
    endif
endfunction

function WC3Poc_RankRead takes nothing returns nothing
    call WC3Poc_CountryRankRead(GetTriggerPlayer())
endfunction

function WC3Poc_DeedsInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local trigger rank = CreateTrigger()
    local trigger commendation = CreateTrigger()
    local integer i = 0
    // Retain the base events and their conditions, changing only the three goal actions.
    call TriggerClearActions(gg_trg_SHENGLITIAOJIAN1)
    call TriggerAddAction(gg_trg_SHENGLITIAOJIAN1, function WC3Poc_DragonDeed)
    call TriggerClearActions(gg_trg_SHENGLITOAOJIAN2)
    call TriggerAddAction(gg_trg_SHENGLITOAOJIAN2, function WC3Poc_PalaceDeed)
    call TriggerClearActions(gg_trg_SHENGLITOAOJIAN3)
    call TriggerAddAction(gg_trg_SHENGLITOAOJIAN3, function WC3Poc_TreasuryDeed)
    // The original finale timer is only armed by the replaced cinematic actions.
    call DisableTrigger(gg_trg_SHENGLITIAOJIAN9)
    loop
        exitwhen i >= 16
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-milestones", true)
            call TriggerRegisterPlayerChatEvent(rank, Player(i), "-country rank", true)
            call TriggerRegisterPlayerChatEvent(commendation, Player(i), "-country commendation", true)
            call TriggerRegisterPlayerChatEvent(commendation, Player(i), "-country commendation campaign", true)
            call TriggerRegisterPlayerChatEvent(commendation, Player(i), "-country commendation brace", true)
            call TriggerRegisterPlayerChatEvent(commendation, Player(i), "-country commendation yard", true)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_DeedChat)
    call TriggerAddAction(rank, function WC3Poc_RankRead)
    call TriggerAddAction(commendation, function WC3Poc_CountryCommendationChat)
    set commendation = null
    set rank = null
    set chat = null
endfunction
