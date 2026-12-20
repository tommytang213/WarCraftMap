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

function WC3Poc_DeedChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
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
    set p = null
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

function WC3Poc_RankRead takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer writ = WC3Poc_SponsorWritKind(p)
    local integer freight = WC3Poc_SponsorDispatchKind(p)
    local integer works = WC3Poc_SponsorWorksKind(p)
    local integer sponsor = WC3Poc_OriginalSponsor(i)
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
    if sponsor >= 0 then
        call WC3Poc_RankCommissionRead(p, i, sponsor, 17, "Rank 1 commission")
        call WC3Poc_RankCommissionRead(p, i, sponsor, 14, "Rank 5 commission")
    endif
    set p = null
endfunction

function WC3Poc_DeedsInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local trigger rank = CreateTrigger()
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
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_DeedChat)
    call TriggerAddAction(rank, function WC3Poc_RankRead)
    set rank = null
    set chat = null
endfunction
