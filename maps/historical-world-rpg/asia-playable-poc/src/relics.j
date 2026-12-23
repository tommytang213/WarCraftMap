function WC3Poc_RelicAvailable takes integer i, integer n returns boolean
    local integer condition = WC3PocRelicGate[n]
    local integer key = WC3PocRelicGateKey[n]
    if condition == 1 then
        return WC3PocExploreFound[i * 16 + key]
    elseif condition == 2 then
        return WC3PocWatchPaid[i * 32 + key]
    elseif condition == 3 then
        return WC3PocCrewPersonal[i * 8 + key] == 2
    elseif condition == 4 then
        return WC3PocFreePort[i] == key
    elseif condition == 5 then
        return WC3PocStoryResult[WC3Poc_StoryResultIndex(i, key)] > 0
    elseif condition == 6 then
        return WC3PocStoryResult[WC3Poc_StoryResultIndex(i, key)] == key * 2
    elseif condition == 7 then
        return WC3PocPatrolCleared[i * 32 + key]
    elseif condition == 8 then
        return WC3PocMerchantScore[i] >= key
    elseif condition == 9 then
        return WC3Poc_CommonwealthGoverns(i, key)
    elseif condition == 10 then
        return WC3Poc_AllyOf(WC3PocAllegiance[i]) > 0 and WC3PocFactionSeat[WC3PocAllegiance[i]] == key
    elseif condition == 11 then
        return WC3PocStoryResult[WC3Poc_StoryResultIndex(i, key)] == key * 2 + 1
    endif
    return false
endfunction

function WC3Poc_RelicStatLabel takes integer n returns string
    if WC3PocRelicStat[n] == 1 then
        return "STR"
    elseif WC3PocRelicStat[n] == 2 then
        return "AGI"
    endif
    return "INT"
endfunction

function WC3Poc_RelicEffect takes unit u, integer attribute, integer delta returns nothing
    if attribute == 1 then
        call SetHeroStr(u, GetHeroStr(u, false) + delta, true)
    elseif attribute == 2 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + delta, true)
    else
        call SetHeroInt(u, GetHeroInt(u, false) + delta, true)
    endif
endfunction

// Masterwork is deterministic from the accessory's original discipline.
function WC3Poc_RelicMasterStat takes integer n returns integer
    if WC3PocRelicStat[n] == 3 then
        return 1
    endif
    return WC3PocRelicStat[n] + 1
endfunction

function WC3Poc_RelicMasterLabel takes integer n returns string
    if WC3PocRelicStat[n] == 1 then
        return "Balanced fittings (+1 AGI)"
    elseif WC3PocRelicStat[n] == 2 then
        return "Pilot inscriptions (+1 INT)"
    endif
    return "Reinforced casing (+1 STR)"
endfunction

// Only this accessory slot; not the hero's native bag, auras or abilities.
function WC3Poc_RelicSlotStat takes integer i, integer n, integer attribute returns integer
    local integer stage = WC3PocRelicRefined[i * 32 + n]
    if n <= 0 then
        return 0
    elseif WC3PocRelicStat[n] == attribute then
        if stage > 0 then
            return WC3PocRelicValue[n] + 1
        endif
        return WC3PocRelicValue[n]
    elseif stage == 2 and WC3Poc_RelicMasterStat(n) == attribute then
        return 1
    endif
    return 0
endfunction

function WC3Poc_RelicLine takes integer i, integer n returns string
    local string label = "+" + I2S(WC3Poc_RelicSlotStat(i, n, WC3PocRelicStat[n])) + " " + WC3Poc_RelicStatLabel(n)
    if WC3PocRelicRefined[i * 32 + n] == 2 then
        return label + " | " + WC3Poc_RelicMasterLabel(n)
    endif
    return label
endfunction

function WC3Poc_RelicApply takes unit u, integer i, integer n, integer direction returns nothing
    call WC3Poc_RelicEffect(u, WC3PocRelicStat[n], direction * WC3Poc_RelicSlotStat(i, n, WC3PocRelicStat[n]))
    if WC3PocRelicRefined[i * 32 + n] == 2 then
        call WC3Poc_RelicEffect(u, WC3Poc_RelicMasterStat(n), direction)
    endif
endfunction

// Workshop transactions use the active, exact wharf visitor in world mode.
// The legacy map retains its original port witness lookup.
function WC3Poc_RelicWorkshopReady takes player p, integer i, integer port returns boolean
    local integer site = WC3PocWorldBoundSite[i]
    if i < 0 or i >= 12 or i != GetPlayerId(p) or port <= 0 then
        return false
    elseif not WC3PocWorldLive then
        return WC3Poc_FindPortMatching(p, null, port) == port
    endif
    return site > 0 and WC3PocWorldPort[site] == port and WC3PocWorldRole[site] == WC3PocWorldWharf and WC3PocWorldBoundVessel[i] == null and WC3PocWorldBoundCompany[i] == null and WC3PocWorldBoundActor[i] != null and WC3Poc_LocalPort(p) == port and WC3PocPortVisitor[i] == WC3PocWorldBoundActor[i]
endfunction

function WC3Poc_RelicClaim takes player p, integer i, integer n returns nothing
    local integer port = WC3PocRelicPort[n]
    if WC3PocRelicOwned[i * 32 + n] then
        call WC3Poc_Say(p, "That accessory is already in your collection.")
    elseif not WC3Poc_RelicAvailable(i, n) or not WC3Poc_RelicWorkshopReady(p, i, port) or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, WC3PocRelicSource[n] + " Claim at " + WC3PocPortName[port] + " when trade is open.")
    else
        set WC3PocRelicOwned[i * 32 + n] = true
        call WC3Poc_Say(p, "Recovered " + WC3PocRelicName[n] + ". Choose a wearer from your accessory collection.")
    endif
endfunction

function WC3Poc_RelicEquip takes player p, integer i, integer n, integer c returns nothing
    local integer slot = i * 32 + n
    local integer old = WC3PocRelicWearer[slot]
    local integer key = i * 8 + c
    local integer previous = WC3PocRelicAtCrew[key]
    local unit u = WC3PocCrewUnit[key]
    local unit prior = WC3PocCrewUnit[i * 8 + old]
    local integer port = 0
    if WC3Poc_CrewAlive(u, p) then
        set port = WC3Poc_FindPort(p, u)
    endif
    if not WC3PocRelicOwned[slot] then
        call WC3Poc_Say(p, "Claim that accessory before equipping it.")
    elseif old == c then
        call WC3Poc_Say(p, "That companion already wears the accessory.")
    elseif port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) or GetHeroLevel(u) < WC3PocRelicLevel[n] then
        call WC3Poc_Say(p, "Bring the new wearer to an open port. Required hero level: " + I2S(WC3PocRelicLevel[n]) + ".")
    elseif old != 0 and (not WC3Poc_CrewAlive(prior, p) or WC3Poc_FindPortMatching(p, prior, port) != port) then
        call WC3Poc_Say(p, "Both living companions must meet at the same open port for a transfer.")
    else
        if old != 0 then
            call WC3Poc_RelicApply(prior, i, n, -1)
            set WC3PocRelicAtCrew[i * 8 + old] = 0
        endif
        if previous != 0 then
            call WC3Poc_RelicApply(u, i, previous, -1)
            set WC3PocRelicWearer[i * 32 + previous] = 0
        endif
        set WC3PocRelicAtCrew[key] = n
        set WC3PocRelicWearer[slot] = c
        call WC3Poc_RelicApply(u, i, n, 1)
        call WC3Poc_Say(p, WC3PocCrewName[c] + " now wears " + WC3PocRelicName[n] + ". Replaced pieces remain in your collection.")
    endif
    set u = null
    set prior = null
endfunction

function WC3Poc_RelicUnequip takes player p, integer i, integer n returns nothing
    local integer slot = i * 32 + n
    local integer c = WC3PocRelicWearer[slot]
    local integer key = i * 8 + c
    local unit u = WC3PocCrewUnit[key]
    local integer port = 0
    if c != 0 and WC3Poc_CrewAlive(u, p) then
        set port = WC3Poc_FindPort(p, u)
    endif
    if c == 0 or not WC3PocRelicOwned[slot] or WC3PocRelicAtCrew[key] != n or port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Bring the living wearer to an open harbor to store the accessory.")
    else
        call WC3Poc_RelicApply(u, i, n, -1)
        set WC3PocRelicAtCrew[key] = 0
        set WC3PocRelicWearer[slot] = 0
        call WC3Poc_Say(p, "Accessory stored. It remains in your collection.")
    endif
    set u = null
endfunction

function WC3Poc_RelicRefine takes player p, integer i, integer n returns nothing
    local integer slot = i * 32 + n
    local integer port = WC3PocRelicPort[n]
    local integer c = WC3PocRelicWearer[slot]
    local integer key = i * 8 + c
    local unit u = WC3PocCrewUnit[key]
    local integer stage = WC3PocRelicRefined[slot]
    if not WC3PocRelicOwned[slot] or stage < 0 or stage >= 2 then
        call WC3Poc_Say(p, "Only an owned accessory with workshop work remaining can be upgraded.")
    elseif WC3PocResearchStage[i] < 2 or WC3PocCivicLevel[port] < 2 or not WC3Poc_RelicWorkshopReady(p, i, port) or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Refinement requires research tier 2 and an open tier 2 workshop at the original claim port.")
    elseif c != 0 and (not WC3Poc_CrewAlive(u, p) or WC3PocRelicAtCrew[key] != n or WC3Poc_FindPortMatching(p, u, port) != port) then
        call WC3Poc_Say(p, "Bring the living wearer to the original workshop, or store the accessory first.")
    elseif stage == 1 then
        if WC3PocResearchStage[i] < 3 or WC3PocCivicLevel[port] < 3 then
            call WC3Poc_Say(p, "Masterwork requires research tier 3 and a tier 3 workshop at the original claim port.")
        elseif WC3Poc_StoryCost(p, 120, 18) then
            set WC3PocRelicRefined[slot] = 2
            if c != 0 then
                call WC3Poc_RelicEffect(u, WC3Poc_RelicMasterStat(n), 1)
            endif
            call WC3Poc_Say(p, WC3PocRelicName[n] + " | " + WC3Poc_RelicMasterLabel(n))
        else
            call WC3Poc_Say(p, "Masterwork costs 120 gold and 18 lumber.")
        endif
    elseif WC3Poc_StoryCost(p, 65, 10) then
        set WC3PocRelicRefined[slot] = 1
        if c != 0 then
            call WC3Poc_RelicEffect(u, WC3PocRelicStat[n], 1)
        endif
        call WC3Poc_Say(p, WC3PocRelicName[n] + " gained +1 to its existing attribute. Its hero level requirement has not changed.")
    else
        call WC3Poc_Say(p, "Refinement costs 65 gold and 10 lumber.")
    endif
    set u = null
endfunction

function WC3Poc_ReadNativeBag takes player p, unit u, string name returns nothing
    local item stored = null
    local integer slot = 0
    local integer size = UnitInventorySize(u)
    local integer used = 0
    loop
        exitwhen slot >= size
        set stored = UnitItemInSlot(u, slot)
        if stored != null then
            set used = used + 1
            call WC3Poc_Say(p, "Bag slot " + I2S(slot + 1) + ": " + GetItemName(stored))
        endif
        set slot = slot + 1
    endloop
    call WC3Poc_Say(p, name + " | Native bag used: " + I2S(used) + "/" + I2S(size) + ".")
    set stored = null
endfunction

// Read native bags on the existing single-selection witness. Never read
// another player's items or imply original units have expansion gear slots.
function WC3Poc_RelicSelectedBag takes player p returns nothing
    local integer i = GetPlayerId(p)
    local unit u = WC3PocCivicWoodActor[i]
    if WC3PocCivicSelectionCount[i] != 1 or not WC3Poc_CrewAlive(u, p) or IsUnitHidden(u) or IsUnitIllusion(u) or IsUnitLoaded(u) then
        call WC3Poc_Say(p, "Select a single living unit you own again to inspect its native bag.")
    else
        if UnitInventorySize(u) == 0 then
            call WC3Poc_Say(p, "The selected unit has no native inventory.")
        else
            call WC3Poc_ReadNativeBag(p, u, GetUnitName(u))
        endif
        if u == WC3PocCarrier[i] and WC3PocCargoUsed[i] > 0 then
            call WC3Poc_Say(p, "Separate trade hold: " + I2S(WC3PocCargoUsed[i]) + "/" + I2S(WC3Poc_HoldCapacity(i, u)) + ". See -market manifest for lots and freight bonds.")
        endif
    endif
    set u = null
endfunction

function WC3Poc_RelicSlots takes player p, integer c returns nothing
    local integer i = GetPlayerId(p)
    local integer key = i * 8 + c
    local unit u = null
    local integer relic = 0
    local integer coat = 0
    local integer kit = 0
    if c < 1 or c > WC3PocCrewCount then
        return
    endif
    set u = WC3PocCrewUnit[key]
    if not WC3Poc_CrewAlive(u, p) then
        call WC3Poc_Say(p, "Inventory is available for your own living companion.")
        set u = null
        return
    endif
    set relic = WC3PocRelicAtCrew[key]
    set coat = WC3PocCrewCoat[key]
    set kit = WC3PocCrewKit[key]
    call WC3Poc_ReadNativeBag(p, u, WC3PocCrewName[c])
    call WC3Poc_Say(p, "Separate companion coat / kit: " + I2S(coat) + "/" + I2S(kit) + " | Set-only bonuses: STR +" + I2S(WC3Poc_GearStat(coat, kit, 1)) + ", AGI +" + I2S(WC3Poc_GearStat(coat, kit, 2)) + ".")
    if relic > 0 and WC3PocRelicWearer[i * 32 + relic] == c then
        call WC3Poc_Say(p, "Separate accessory slot: " + WC3PocRelicName[relic] + " | " + WC3Poc_RelicLine(i, relic))
    else
        call WC3Poc_Say(p, "Separate accessory slot: empty.")
    endif
    set u = null
endfunction
function WC3Poc_RelicCompare takes player p, integer i, integer n, integer c returns nothing
    local unit u = WC3PocCrewUnit[i * 8 + c]
    local integer worn = WC3PocRelicAtCrew[i * 8 + c]
    local integer current = WC3PocRelicWearer[i * 32 + n]
    if not WC3Poc_CrewAlive(u, p) or not WC3PocRelicOwned[i * 32 + n] then
        call WC3Poc_Say(p, "Compare an owned accessory against the gear of your living companion.")
    else
        call WC3Poc_Say(p, WC3PocRelicName[n] + " | required level " + I2S(WC3PocRelicLevel[n]) + ", companion level " + I2S(GetHeroLevel(u)) + ".")
        call WC3Poc_Say(p, "Preview accessory slot only, change to STR / AGI / INT: " + I2S(WC3Poc_RelicSlotStat(i, n, 1) - WC3Poc_RelicSlotStat(i, worn, 1)) + " / " + I2S(WC3Poc_RelicSlotStat(i, n, 2) - WC3Poc_RelicSlotStat(i, worn, 2)) + " / " + I2S(WC3Poc_RelicSlotStat(i, n, 3) - WC3Poc_RelicSlotStat(i, worn, 3)) + ".")
        if worn == n then
            call WC3Poc_Say(p, "That companion already wears the accessory.")
        elseif current > 0 then
            call WC3Poc_Say(p, "Its current wearer: " + WC3PocCrewName[current] + ". Actual transfer requires both living companions at the same open port.")
        else
            call WC3Poc_Say(p, "This preview does not equip anything. Equipping requires an open port and the listed level.")
        endif
    endif
    set u = null
endfunction

function WC3Poc_RelicPage takes player p, integer i, integer page returns nothing
    local integer maxPage = (WC3PocRelicCount + 5) / 6
    local integer n = (page - 1) * 6 + 1
    local integer c = 0
    local string state = ""
    if page < 1 or page > maxPage then
        call WC3Poc_Say(p, "Choose an accessory page from 1 to " + I2S(maxPage) + ".")
        return
    endif
    call WC3Poc_Say(p, "Accessories, page " + I2S(page) + "/" + I2S(maxPage) + ".")
    loop
        exitwhen n > page * 6 or n > WC3PocRelicCount
        set c = WC3PocRelicWearer[i * 32 + n]
        set state = WC3PocRelicSource[n]
        if c != 0 then
            set state = "Worn by companion " + I2S(c) + "."
        elseif WC3PocRelicOwned[i * 32 + n] then
            set state = "Owned, not equipped."
        elseif WC3Poc_RelicAvailable(i, n) then
            set state = "Collect at " + WC3PocPortName[WC3PocRelicPort[n]] + "."
        endif
        call WC3Poc_Say(p, I2S(n) + ". " + WC3PocRelicName[n] + " (" + WC3PocRelicGrade[n] + ") | hero level " + I2S(WC3PocRelicLevel[n]) + " | " + WC3Poc_RelicLine(i, n) + ". " + state)
        set n = n + 1
    endloop
    if page < maxPage then
        call WC3Poc_Say(p, "Next page: -relic list " + I2S(page + 1) + ".")
    endif
    if page > 1 then
        call WC3Poc_Say(p, "Previous page: -relic list " + I2S(page - 1) + ".")
    endif
endfunction

function WC3Poc_RelicChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer n = 1
    local integer c = 1
    local integer page = 0
    local string cmd = GetEventPlayerChatString()
    if cmd == "-relic bag" then
        call WC3Poc_RelicSelectedBag(p)
        set p = null
        return
    endif
    loop
        exitwhen c > WC3PocCrewCount
        if cmd == "-relic slots " + I2S(c) then
            call WC3Poc_RelicSlots(p, c)
            set p = null
            return
        endif
        set c = c + 1
    endloop
    if SubString(cmd, 0, 12) == "-relic list " then
        set page = S2I(SubString(cmd, 12, StringLength(cmd)))
        if cmd == "-relic list " + I2S(page) then
            call WC3Poc_RelicPage(p, i, page)
        endif
        set p = null
        return
    endif
    if cmd == "-relic" then
        call WC3Poc_Say(p, "Use -relic bag after selecting one unit to inspect its original inventory.")
        call WC3Poc_Say(p, "Use -relic slots C to see the actual bag and separate gear of companion C.")
        call WC3Poc_Say(p, "Use -relic compare N C to preview exact accessory changes before equipping.")
        call WC3Poc_Say(p, "Accessories: -relic claim N, -relic equip N C (companion C), -relic store N, or -relic refine N. Each companion wears 1 accessory.")
        call WC3Poc_RelicPage(p, i, 1)
        set p = null
        return
    endif
    loop
        exitwhen n > WC3PocRelicCount
        if cmd == "-relic claim " + I2S(n) then
            call WC3Poc_RelicClaim(p, i, n)
        elseif cmd == "-relic store " + I2S(n) then
            call WC3Poc_RelicUnequip(p, i, n)
        elseif cmd == "-relic refine " + I2S(n) then
            call WC3Poc_RelicRefine(p, i, n)
        else
            set c = 1
            loop
                exitwhen c > WC3PocCrewCount
                if cmd == "-relic compare " + I2S(n) + " " + I2S(c) then
                    call WC3Poc_RelicCompare(p, i, n, c)
                    exitwhen true
                elseif cmd == "-relic equip " + I2S(n) + " " + I2S(c) then
                    call WC3Poc_RelicEquip(p, i, n, c)
                    exitwhen true
                endif
                set c = c + 1
            endloop
        endif
        set n = n + 1
    endloop
    set p = null
endfunction

function WC3Poc_RelicInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    // @RELIC_CATALOG@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-relic", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_RelicChat)
    set chat = null
endfunction
