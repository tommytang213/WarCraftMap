function WC3Poc_PrizeClear takes integer i returns nothing
    set WC3PocPrizePreviewAction[i] = 0
    set WC3PocPrizePreviewRegistry[i] = 0
    set WC3PocPrizePreviewBroker[i] = 0
    set WC3PocPrizePreviewTarget[i] = null
    set WC3PocPrizePreviewShip[i] = null
    set WC3PocPrizePreviewCarrier[i] = null
endfunction

function WC3Poc_PrizeAuthority takes integer i, integer port returns integer
    if WC3PocPatrolPublicWatch[i] then
        return 0
    elseif WC3PocPatrolRaid[i] then
        if WC3Poc_RaidEligible(i, port) then
            return 3
        endif
        return 0
    endif
    return WC3Poc_ActivePatrolAuthority(Player(i), i, port)
endfunction

function WC3Poc_PrizeHullEligible takes unit target returns boolean
    return target != null and GetOwningPlayer(target) == Player(PLAYER_NEUTRAL_AGGRESSIVE) and GetUnitTypeId(target) == 'hbsh' and not IsUnitLoaded(target) and not IsUnitHidden(target)
endfunction

function WC3Poc_PrizeReady takes player p, integer i, integer action returns boolean
    local integer key = WC3PocPatrolShip[i]
    local integer port = WC3PocPatrolPort[i]
    local unit ship = WC3PocShip[key]
    local unit target = WC3PocPatrolRaider[i]
    local boolean ok = false
    local real dx = 0.0
    local real dy = 0.0
    if ship != null and target != null then
        set dx = GetUnitX(ship) - GetUnitX(target)
        set dy = GetUnitY(ship) - GetUnitY(target)
    endif
    if WC3PocPatrolCampaign[i] == 0 and dx * dx + dy * dy <= 65536.0 and port != 0 and target != null and ship != null and GetOwningPlayer(ship) == p and GetWidgetLife(ship) > 0.405 and GetWidgetLife(target) > 0.405 and GetWidgetLife(target) <= I2R(BlzGetUnitMaxHP(target)) * 0.35 and WC3PocPrizeObservedTarget[i] == target and WC3PocPrizeLastHit[i] == ship and WC3Poc_FindPortMatching(p, ship, port) == port and WC3Poc_PrizeAuthority(i, port) > 0 then
        if action == 3 then
            set ok = WC3Poc_FindFreeShip(p) != 0 and WC3Poc_PrizeHullEligible(target)
        elseif action == 4 then
            set ok = WC3PocCaptiveBroker[i] == 0 and WC3Poc_PrizeHullEligible(target) and WC3Poc_CaptiveBrokerFor(p, port) != 0
        elseif action == 2 then
            set ok = true
        elseif action == 1 then
            set ok = WC3PocCargoUsed[i] < WC3Poc_HoldCapacity(i, ship) and (WC3PocCargoUsed[i] == 0 or WC3PocCarrier[i] == ship)
            if WC3PocPatrolRaid[i] and WC3PocMarketOffer[port * 16 + 4] <= 0 then
                set ok = false
            endif
        endif
    endif
    set ship = null
    set target = null
    return ok
endfunction

function WC3Poc_PrizeHit takes nothing returns nothing
    local unit target = BlzGetEventDamageTarget()
    local integer i = 0
    if GetEventDamage() > 0.0 then
        loop
            exitwhen i >= 12
            if WC3PocPatrolRaider[i] != null and WC3PocPatrolRaider[i] == target then
                set WC3PocPrizeObservedTarget[i] = target
                set WC3PocPrizeLastHit[i] = GetEventDamageSource()
                exitwhen true
            endif
            set i = i + 1
        endloop
    endif
    set target = null
endfunction

function WC3Poc_PrizePreview takes player p, integer i, integer action returns nothing
    local integer port = WC3PocPatrolPort[i]
    call WC3Poc_PrizeClear(i)
    if not WC3Poc_PrizeReady(p, i, action) then
        call WC3Poc_Say(p, "Boarding needs your assigned Escort within boarding reach at the harbor, the raider alive at 35% health or less with the last hit from that Escort, and valid authority. Seizure also needs space in that same hold.")
        return
    endif
    set WC3PocPrizePreviewAction[i] = action
    set WC3PocPrizePreviewTarget[i] = WC3PocPatrolRaider[i]
    set WC3PocPrizePreviewShip[i] = WC3PocShip[WC3PocPatrolShip[i]]
    set WC3PocPrizePreviewCarrier[i] = WC3PocCarrier[i]
    set WC3PocPrizePreviewPort[i] = port
    set WC3PocPrizePreviewUsed[i] = WC3PocCargoUsed[i]
    set WC3PocPrizePreviewTargetHP[i] = GetWidgetLife(WC3PocPatrolRaider[i])
    set WC3PocPrizePreviewTargetMaxHP[i] = BlzGetUnitMaxHP(WC3PocPatrolRaider[i])
    set WC3PocPrizePreviewOwner[i] = WC3PocPoliticalOwner[port]
    set WC3PocPrizePreviewFaction[i] = WC3PocAllegiance[i]
    set WC3PocPrizePreviewCommission[i] = WC3Poc_PrizeAuthority(i, port)
    if action == 3 then
        set WC3PocPrizePreviewRegistry[i] = WC3Poc_FindFreeShip(p)
        call WC3Poc_Say(p, "Preview: take the disabled hull as a damaged Escort. Register it for 95 gold and 12 lumber. No cargo, bounty or doctrine credit. Type -prize confirm.")
        if WC3PocPatrolRaid[i] then
            call WC3Poc_Say(p, "This is unlicensed hull seizure: +5 infamy, up to 5 trust lost and an 8-round trade ban here.")
        endif
    elseif action == 4 then
        set WC3PocPrizePreviewBroker[i] = WC3Poc_CaptiveBrokerFor(p, port)
        call WC3Poc_Say(p, "Preview: take the captain aboard the same Escort for exchange at " + WC3PocPortName[WC3PocPrizePreviewBroker[i]] + ". No cargo, ship or bounty. Type -prize confirm.")
        if WC3PocPatrolRaid[i] then
            call WC3Poc_Say(p, "Unlicensed detention: +4 infamy, up to 4 local trust lost, and an 8-round trade ban here.")
        endif
    elseif WC3PocPatrolRaid[i] then
        if action == 1 then
            call WC3Poc_Say(p, "Illegal seizure: take 1 Sailcloth from local stock. +3 infamy, lose up to 3 local trust and trade banned here for 8 rounds. No bounty or doctrine credit. Type -prize confirm.")
        else
            call WC3Poc_Say(p, "Withdraw and release the courier. No cargo, payment or trust. Type -prize confirm.")
        endif
    elseif action == 1 then
        call WC3Poc_Say(p, "Preview: seize 1 lot of Sailcloth into the assigned Escort, end the sortie, earn 1 victory and no sink bounty. Type -prize confirm.")
    else
        call WC3Poc_Say(p, "Preview: release the disabled raider, end the sortie and earn 2 local trust. No prize cargo or sink bounty. Type -prize confirm.")
    endif
    if WC3PocPrizePreviewCommission[i] == 2 then
        set WC3PocPrizePreviewLetter[i] = WC3PocLetterSerial[i]
        call WC3Poc_Say(p, "Either resolution spends your letter of marque. If it expires, reconfirm a new valid preview; nothing converts to piracy automatically.")
    endif
endfunction

function WC3Poc_PrizeKeepHull takes player p, integer i, integer port, integer commission, integer slot, unit target returns nothing
    local real hp = GetWidgetLife(target)
    if not WC3Poc_StoryCost(p, 95, 12) then
        call WC3Poc_Say(p, "Registering the hull costs 95 gold and 12 lumber. The sortie has not changed.")
        return
    endif
    call SetUnitOwner(target, p, true)
    if GetOwningPlayer(target) != p then
        call WC3Poc_StoryCost(p, -95, -12)
        call WC3Poc_Say(p, "The hull could not be transferred. Registration costs were refunded.")
        return
    endif
    call IssueImmediateOrder(target, "stop")
    call SetWidgetLife(target, hp)
    // Detach the exact retained handle so the sortie cleanup cannot remove it.
    set WC3PocPatrolRaider[i] = null
    call WC3Poc_RegisterShip(p, slot, target, 2)
    if commission == 3 then
        call WC3Poc_PiracyRecord(p, i, port, 5)
        set WC3PocPiratePrizeCases[i] = WC3PocPiratePrizeCases[i] + 1
    else
        set WC3PocPatrolCleared[i * 32 + port] = true
        if commission == 2 then
            set WC3PocPrivateer[i] = 2
        endif
    endif
    call WC3Poc_EndPatrol(i)
    call WC3Poc_Say(p, "Prize hull registered and the sortie closed. The captured Escort retains its damage; use -ship to inspect it.")
endfunction

function WC3Poc_PrizeDetain takes player p, integer i, integer port, integer commission, integer broker, unit escort returns nothing
    set WC3PocCaptiveEscort[i] = escort
    set WC3PocCaptiveSource[i] = port
    set WC3PocCaptivePayer[i] = WC3PocPoliticalOwner[port]
    set WC3PocCaptiveBroker[i] = broker
    set WC3PocCaptiveAuthority[i] = commission
    set WC3PocCaptiveUntil[i] = WC3PocCouncilRounds + 8
    if commission == 3 then
        call WC3Poc_PiracyRecord(p, i, port, 4)
        set WC3PocPiratePrizeCases[i] = WC3PocPiratePrizeCases[i] + 1
    else
        set WC3PocPatrolCleared[i * 32 + port] = true
        if commission == 2 then
            set WC3PocPrivateer[i] = 2
        endif
    endif
    call WC3Poc_EndPatrol(i)
    call WC3Poc_CaptiveStatus(p, i)
endfunction

function WC3Poc_PrizeConfirm takes player p, integer i returns nothing
    local integer action = WC3PocPrizePreviewAction[i]
    local integer port = WC3PocPatrolPort[i]
    local integer key = WC3PocPatrolShip[i]
    local integer commission = WC3PocPrizePreviewCommission[i]
    local integer slot = WC3PocPrizePreviewRegistry[i]
    local integer broker = WC3PocPrizePreviewBroker[i]
    local unit target = WC3PocPrizePreviewTarget[i]
    local boolean valid = action != 0 and target != null and target == WC3PocPatrolRaider[i] and WC3PocPrizePreviewPort[i] == port and WC3PocPrizePreviewShip[i] == WC3PocShip[key]
    if valid then
        set valid = WC3PocPoliticalOwner[port] == WC3PocPrizePreviewOwner[i] and WC3PocAllegiance[i] == WC3PocPrizePreviewFaction[i] and WC3Poc_PrizeAuthority(i, port) == commission and WC3Poc_PrizeReady(p, i, action)
    endif
    if valid then
        set valid = GetWidgetLife(target) == WC3PocPrizePreviewTargetHP[i] and BlzGetUnitMaxHP(target) == WC3PocPrizePreviewTargetMaxHP[i]
    endif
    if valid and commission == 2 then
        set valid = WC3PocPrizePreviewLetter[i] == WC3PocLetterSerial[i]
    endif
    if valid and action == 1 then
        set valid = WC3PocCarrier[i] == WC3PocPrizePreviewCarrier[i] and WC3PocCargoUsed[i] == WC3PocPrizePreviewUsed[i]
    endif
    if valid and action == 3 then
        set valid = slot != 0 and slot == WC3Poc_FindFreeShip(p)
    elseif valid and action == 4 then
        set valid = broker != 0 and broker == WC3Poc_CaptiveBrokerFor(p, port)
    endif
    call WC3Poc_PrizeClear(i)
    if not valid then
        call WC3Poc_Say(p, "The preview is stale or conditions changed. No irreversible resolution. Preview again.")
        set target = null
        return
    endif
    if action == 3 then
        call WC3Poc_PrizeKeepHull(p, i, port, commission, slot, target)
        set target = null
        return
    elseif action == 4 then
        call WC3Poc_PrizeDetain(p, i, port, commission, broker, WC3PocShip[key])
        set target = null
        return
    endif
    if commission == 3 then
        if action == 1 then
            call WC3Poc_LotAdd(i, 4, 0, 0)
            call WC3Poc_LotMarkIllicit(i, 4)
            set WC3PocCarrier[i] = WC3PocShip[key]
            set WC3PocCargo[i * 16 + 4] = WC3PocCargo[i * 16 + 4] + 1
            set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] + 1
            set WC3PocMarketOffer[port * 16 + 4] = WC3PocMarketOffer[port * 16 + 4] - 1
            call WC3Poc_PiracyRecord(p, i, port, 3)
            set WC3PocPiratePrizeCases[i] = WC3PocPiratePrizeCases[i] + 1
        else
            call WC3Poc_Say(p, "Released the courier without taking cargo. No rewards.")
        endif
        call WC3Poc_EndPatrol(i)
        set target = null
        return
    endif
    set WC3PocPatrolCleared[i * 32 + port] = true
    if commission == 2 then
        set WC3PocPrivateer[i] = 2
    endif
    if action == 1 then
        call WC3Poc_LotAdd(i, 4, 0, 0)
        set WC3PocCarrier[i] = WC3PocShip[key]
        set WC3PocCargo[i * 16 + 4] = WC3PocCargo[i * 16 + 4] + 1
        set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] + 1
        call WC3Poc_DoctrineSeaAward(p, key)
        call WC3Poc_Say(p, "War prize recorded: 1 Sailcloth in the Escort's hold. Sortie closed.")
    else
        set WC3PocPortRespect[i * 32 + port] = WC3PocPortRespect[i * 32 + port] + 2
        call WC3Poc_Say(p, "Released the disabled raider. You gained 2 local trust. Sortie closed.")
    endif
    call WC3Poc_EndPatrol(i)
    set target = null
endfunction

function WC3Poc_HavenReport takes player p, integer i, integer port returns nothing
    local integer target = 3
    local integer demand = 0
    local integer price = 0
    if not WC3Poc_HavenMemberAt(p, i, port) then
        call WC3Poc_Say(p, "Ask for a haven report at your own active berth.")
        return
    endif
    loop
        exitwhen target > 7
        if WC3Poc_PoliticalTradeOpen(p, target) then
            set demand = WC3PocMarketDemand[target * 16 + 4]
            set price = 0
            if demand > 0 then
                set price = WC3Poc_FencePrice(p, i, target)
            endif
            call WC3Poc_Say(p, WC3PocPortName[target] + " | fence demand: " + I2S(demand) + " | indicative gold per lot: " + I2S(price) + " | hardwood: " + I2S(WC3PocMarketOffer[target * 16 + 6]) + " | shipping risk rounds: " + I2S(IMaxBJ(0, WC3PocPiracyRiskUntil[target] - WC3PocCouncilRounds)))
        else
            call WC3Poc_Say(p, WC3PocPortName[target] + " | inaccessible. No market figures available.")
        endif
        set target = target + 4
    endloop
    call WC3Poc_Say(p, "This report reserves nothing. Prices and stock can change before you arrive.")
endfunction

function WC3Poc_PrizeChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string cmd = GetEventPlayerChatString()
    if cmd == "-prize" then
        call WC3Poc_Say(p, "Recorded pirate prizes: " + I2S(WC3PocPiratePrizeCases[i]) + " | realized prize gold: " + I2S(WC3PocPiratePrizeProceeds[i]))
        call WC3Poc_Say(p, "Pirate infamy: " + I2S(WC3PocPirateInfamy[i]) + ". -ship raid launches an explicitly unlicensed sortie at eligible ports.")
        call WC3Poc_Say(p, "During a patrol: -prize take (cargo), -prize hull (keep the ship), -prize detain (captain), or -prize release. Preview first, then use -prize confirm.")
        call WC3Poc_CaptiveStatus(p, i)
        call WC3Poc_HavenStatus(p, i)
    elseif cmd == "-prize haven" then
        call WC3Poc_HavenJoin(p, i, WC3Poc_LocalPort(p))
    elseif cmd == "-prize patch" then
        call WC3Poc_HavenRepair(p, i, WC3PocHavenPort[i])
    elseif cmd == "-prize report" then
        call WC3Poc_HavenReport(p, i, WC3Poc_LocalPort(p))
    elseif cmd == "-prize rig" then
        call WC3Poc_HavenRig(p, i)
    elseif cmd == "-prize leavehaven" then
        call WC3Poc_HavenLeave(p, i)
    elseif cmd == "-prize detain" then
        call WC3Poc_PrizePreview(p, i, 4)
    elseif cmd == "-prize ransom" then
        call WC3Poc_CaptiveResolve(p, i, 1)
    elseif cmd == "-prize demand" then
        call WC3Poc_CaptiveResolve(p, i, 2)
    elseif cmd == "-prize parole" then
        call WC3Poc_CaptiveResolve(p, i, 0)
    elseif cmd == "-prize take" then
        call WC3Poc_PrizePreview(p, i, 1)
    elseif cmd == "-prize hull" then
        call WC3Poc_PrizePreview(p, i, 3)
    elseif cmd == "-prize release" then
        call WC3Poc_PrizePreview(p, i, 2)
    elseif cmd == "-prize confirm" then
        call WC3Poc_PrizeConfirm(p, i)
    elseif cmd == "-prize cancel" then
        call WC3Poc_PrizeClear(i)
        call WC3Poc_Say(p, "Prize preview discarded. The patrol is unchanged.")
    endif
    set p = null
endfunction

function WC3Poc_PrizeInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local trigger damage = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-prize", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_PrizeChat)
    call TriggerRegisterAnyUnitEventBJ(damage, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(damage, function WC3Poc_PrizeHit)
    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_CaptiveTick)
    set chat = null
    set damage = null
endfunction
