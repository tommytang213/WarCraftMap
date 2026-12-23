// Existing story IDs keep their original per-player indices. The upper
// block adds room for additional stories without relocating old outcomes.
function WC3Poc_StoryResultIndex takes integer i, integer story returns integer
    if story >= 256 then
        return 3072 + i * 256 + story - 256
    endif
    return i * 256 + story
endfunction

function WC3Poc_UsesBerth takes unit u returns boolean
    local integer raw = GetUnitTypeId(u)
    // @FLOATING_UNITS@
    return false
endfunction

function WC3Poc_PortVisitorValid takes unit u returns boolean
    return u != null and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) and not IsUnitLoaded(u) and not IsUnitIllusion(u) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_FLYING)
endfunction

function WC3Poc_PortDistance takes unit u, integer port, boolean naval returns real
    local real dx = 0.0
    local real dy = 0.0
    if naval then
        set dx = GetUnitX(u) - WC3PocPortBerthX[port]
        set dy = GetUnitY(u) - WC3PocPortBerthY[port]
    else
        set dx = GetUnitX(u) - WC3PocPortX[port]
        set dy = GetUnitY(u) - WC3PocPortY[port]
    endif
    return dx * dx + dy * dy
endfunction

function WC3Poc_FindPortMatching takes player p, unit bound, integer target returns integer
    local group g = null
    local unit u = null
    local integer i = GetPlayerId(p)
    local integer port = 0
    local integer n = 0
    local real d = 0.0
    local boolean naval = false
    local real best = 400.0 * 400.0
    set WC3PocPortVisitor[i] = null
    if target < 0 or target > WC3PocPortCount then
        return 0
    endif
    // Bound lookups never enumerate player units. Use the intended port
    // directly or scan the fixed approaches in index order for closest.
    if bound != null then
        if GetOwningPlayer(bound) != p or not WC3Poc_PortVisitorValid(bound) then
            return 0
        endif
        set naval = WC3Poc_UsesBerth(bound)
        if target != 0 then
            if WC3Poc_PortDistance(bound, target, naval) <= best then
                set WC3PocPortVisitor[i] = bound
                return target
            endif
            return 0
        endif
        set n = 1
        loop
            exitwhen n > WC3PocPortCount
            set d = WC3Poc_PortDistance(bound, n, naval)
            if d < best or (d == best and port == 0) then
                set port = n
                set best = d
            endif
            set n = n + 1
        endloop
        if port != 0 then
            set WC3PocPortVisitor[i] = bound
        endif
        return port
    endif
    set g = CreateGroup()
    call GroupEnumUnitsOfPlayer(g, p, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if WC3Poc_PortVisitorValid(u) then
            set naval = WC3Poc_UsesBerth(u)
            set n = 1
            loop
                exitwhen n > WC3PocPortCount
                set d = WC3Poc_PortDistance(u, n, naval)
                if (target == 0 or n == target) and (d < best or (d == best and (port == 0 or n < port or (n == port and GetHandleId(u) < GetHandleId(WC3PocPortVisitor[i]))))) then
                    set port = n
                    set WC3PocPortVisitor[i] = u
                    set best = d
                endif
                set n = n + 1
            endloop
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return port
endfunction

function WC3Poc_FindPort takes player p, unit bound returns integer
    return WC3Poc_FindPortMatching(p, bound, 0)
endfunction

function WC3Poc_ExactVesselPort takes player p, unit vessel returns integer
    local integer n = 1
    local integer found = 0
    local real distance = 0.
    local real best = 32400.
    // Pure berth lookup: the button refresh must not change the active
    // commercial visitor or cargo authority.
    if vessel == null or GetOwningPlayer(vessel) != p or not WC3Poc_PortVisitorValid(vessel) or not WC3Poc_UsesBerth(vessel) then
        return 0
    endif
    loop
        exitwhen n > WC3PocPortCount
        set distance = WC3Poc_PortDistance(vessel, n, true)
        if distance < best or (distance == best and found == 0) then
            set found = n
            set best = distance
        endif
        set n = n + 1
    endloop
    return found
endfunction

// Native shop ownership is authoritative; never open an enemy's yard just
// because the expansion's trade ledger calls the port open.
function WC3Poc_OriginalYardAccess takes player p, integer port, unit yard returns boolean
    return port > 0 and yard != null and yard == WC3PocOriginalYard[port] and GetUnitTypeId(yard) == 'h00Y' and GetWidgetLife(yard) > 0.405 and (GetOwningPlayer(yard) == Player(PLAYER_NEUTRAL_PASSIVE) or IsUnitAlly(yard, p))
endfunction

function WC3Poc_LocalPort takes player p returns integer
    local integer i = GetPlayerId(p)
    local integer site = WC3PocWorldBoundSite[i]
    local integer port = WC3PocWorldPort[site]
    local unit actor = WC3PocWorldBoundActor[i]
    local unit contact = WC3PocWorldSite[site]
    local real dx = 0.0
    local real dy = 0.0
    if WC3PocWorldBoundCompany[i] != null then
        set actor = null
        set contact = null
        if WC3PocCivicSelectionCount[i] != 1 or WC3PocCivicWoodActor[i] != WC3PocWorldBoundCompany[i] then
            return 0
        endif
        return WC3Poc_FindPortMatching(p, WC3PocWorldBoundCompany[i], 0)
    endif
    if WC3PocWorldBoundVessel[i] != null then
        set actor = null
        set contact = null
        if WC3PocCivicSelectionCount[i] != 1 or WC3PocCivicWoodActor[i] != WC3PocWorldBoundVessel[i] then
            return 0
        endif
        return WC3Poc_ExactVesselPort(p, WC3PocWorldBoundVessel[i])
    endif
    if site <= 0 then
        set actor = null
        set contact = null
        return WC3Poc_FindPort(p, null)
    endif
    // Work at the stated site with the exact actor. Do not fall through
    // to a distant companion or switch ports while a job quote is open.
    if port <= 0 or contact == null or WC3PocCivicSelectionCount[i] != 1 or (WC3PocCivicWoodActor[i] != actor and WC3PocCivicWoodActor[i] != contact) or GetWidgetLife(contact) <= 0.405 or GetUnitTypeId(contact) == 0 or IsUnitHidden(contact) then
        set actor = null
        set contact = null
        return 0
    endif
    if contact == WC3PocOriginalYard[port] then
        if not WC3Poc_OriginalYardAccess(p, port, contact) then
            set actor = null
            set contact = null
            return 0
        endif
    elseif GetOwningPlayer(contact) != Player(PLAYER_NEUTRAL_PASSIVE) then
        set actor = null
        set contact = null
        return 0
    endif
    if actor != null and WC3Poc_FindPortMatching(p, actor, port) == port then
        if WC3Poc_UsesBerth(actor) and WC3PocWorldRole[site] < WC3PocWorldCouncil and WC3Poc_PortDistance(actor, port, true) <= 32400.0 then
            set actor = null
            set contact = null
            return port
        elseif not WC3Poc_UsesBerth(actor) then
            set dx = GetUnitX(actor) - GetUnitX(contact)
            set dy = GetUnitY(actor) - GetUnitY(contact)
            if dx * dx + dy * dy <= 25600.0 then
                set actor = null
                set contact = null
                return port
            endif
        endif
    endif
    set actor = null
    set contact = null
    return 0
endfunction

function WC3Poc_StoryCost takes player p, integer gold, integer lumber returns boolean
    local integer onGold = GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD)
    local integer onLumber = GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER)
    if onGold < gold or onLumber < lumber then
        return false
    endif
    if gold != 0 then
        call SetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD, onGold - gold)
    endif
    if lumber != 0 then
        call SetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER, onLumber - lumber)
    endif
    return true
endfunction

function WC3Poc_StoryGateOpen takes integer n returns boolean
    local integer kind = WC3PocStoryGateKind[n]
    local integer port = WC3PocStoryPort[n]
    local integer owner = WC3PocPoliticalOwner[port]
    local integer value = WC3PocStoryGateValue[n]
    local integer f = 1
    local integer key = 0
    local integer captain = 0
    local unit u = null
    if kind == 1 then
        return WC3PocCivicLevel[port] >= WC3PocStoryGateValue[n]
    elseif kind == 2 then
        return owner > 0 and WC3PocCoastalWar[owner] != 0
    elseif kind == 3 then
        return owner == 0 and WC3PocFreeFormerFaction[port] > 0
    elseif kind == 4 then
        return WC3PocHistoryOutcome[value] != 0
    elseif kind == 5 then
        return WC3PocLocalReserve[port] >= value
    elseif kind == 6 then
        set captain = WC3PocOfficeCaptain[port]
        if captain <= 0 or WC3PocSteward[port] != captain then
            return false
        endif
        set u = WC3PocCrewUnit[(captain - 1) * 8 + WC3PocOfficeCompanion[port]]
        if u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and GetOwningPlayer(u) == Player(captain - 1) then
            set u = null
            return true
        endif
        set u = null
    elseif kind == 7 then
        return WC3PocFaithHost[port] == value and WC3PocCivicLevel[port] > 0
    elseif kind == 11 then
        return WC3PocPortRepairUntil[port] > WC3PocCouncilRounds
    elseif kind == 16 then
        return WC3PocGranaryReady[port] > 0 and WC3PocGranaryReady[port] <= WC3PocCouncilRounds and WC3PocLocalReserve[port] >= value
    elseif kind == 10 then
        set captain = WC3PocSteward[port] - 1
        return port > 0 and captain >= 0 and captain < 12 and owner == 0 and WC3PocFreeFormerFaction[port] > 0 and WC3PocFreePort[captain] == port and WC3PocCommonwealth[captain] and WC3PocAllegiance[captain] == 0 and WC3PocFaithCivicGrant[captain] and WC3PocPoliticalPressure[port] < 5
    elseif kind == 9 then
        return WC3PocPiracyRiskUntil[port] - WC3PocCouncilRounds >= value
    elseif kind == 8 and owner > 0 then
        loop
            exitwhen f > WC3PocFactionCount
            if f != owner then
                set key = WC3Poc_AccordKey(f, owner, value)
                if WC3PocAccordEnd[key] > WC3PocCouncilRounds then
                    return true
                endif
            endif
            set f = f + 1
        endloop
    endif
    return kind == 0
endfunction

// Offers are authored, not generated; state determines which civic need
// is urgent. A quiet board may offer ordinary work as a fallback.
function WC3Poc_ConvoyRiskCutoff takes integer port returns integer
    if WC3PocCivilianSignalWatch[port] then
        return 7
    endif
    return 6
endfunction

function WC3Poc_TownPriority takes integer port, integer kind returns integer
    if kind == 2 and WC3PocPortRepairUntil[port] > WC3PocCouncilRounds then
        return 4
    elseif kind == 3 and WC3PocPiracyRiskUntil[port] > WC3PocCouncilRounds then
        return 3
    elseif kind == 4 and WC3PocMarketOffer[port * 16 + 1] <= 2 then
        return 2
    elseif kind == 1 then
        return 1
    endif
    return 0
endfunction

function WC3Poc_TownPetitionChoice takes integer port, integer i returns integer
    local integer first = WC3PocTownPetitionFirst
    local integer count = WC3PocTownPetitionLast - first + 1
    local integer offset = 0
    local integer seen = 0
    local integer n = 0
    local integer best = 0
    local integer priority = 0
    local integer need = 0
    if first <= 0 or count <= 0 or port <= 0 or port > WC3PocPortCount or i < 0 or i >= 12 or not WC3Poc_PoliticalTradeOpen(Player(i), port) then
        return 0
    endif
    set offset = ModuloInteger(WC3PocStorySeed + port * 11 + i * 7 + WC3PocCouncilRounds / 4, count)
    loop
        exitwhen seen >= count
        set n = first + ModuloInteger(offset + seen, count)
        if WC3PocStoryPort[n] == port and WC3PocStoryGateKind[n] == 18 and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] == 0 then
            set need = WC3Poc_TownPriority(port, WC3PocStoryGateValue[n])
            if need > priority then
                set best = n
                set priority = need
            endif
        endif
        set seen = seen + 1
    endloop
    return best
endfunction

function WC3Poc_StoryPlayerGateOpen takes integer n, integer i returns boolean
    local integer branch = WC3PocStoryGateValue[n]
    local unit companion = null
    local boolean qualified = false
    if i < 0 or i >= 12 then
        return false
    endif
    if WC3PocStoryGateKind[n] == 15 then
        if branch < 1 or branch > WC3PocCrewCount then
            return false
        endif
        set companion = WC3PocCrewUnit[i * 8 + branch]
        set qualified = companion != null and GetOwningPlayer(companion) == Player(i) and GetWidgetLife(companion) > 0.405 and WC3PocCrewOath[i * 8 + branch]
        set companion = null
        return qualified
    elseif WC3PocStoryGateKind[n] == 19 then
        return branch >= 1 and branch <= 3 and WC3PocDeedDone[i * 4 + branch]
    elseif WC3PocStoryGateKind[n] == 20 then
        return branch >= 27 and branch <= 28 and WC3PocDispatchOpening[branch] and WC3PocDispatchFulfilled[i * 64 + branch]
    elseif WC3PocStoryGateKind[n] == 13 then
        return WC3PocLegacyWoodDelivered[i]
    elseif WC3PocStoryGateKind[n] == 14 then
        return WC3Poc_SponsorAudience(i, branch) and WC3Poc_PoliticalTradeOpen(Player(i), WC3PocStoryPort[n])
    elseif WC3PocStoryGateKind[n] == 18 then
        return n == WC3Poc_TownPetitionChoice(WC3PocStoryPort[n], i)
    elseif WC3PocStoryGateKind[n] == 17 then
        return WC3Poc_SponsorPetition(i, branch) and WC3Poc_PoliticalTradeOpen(Player(i), WC3PocStoryPort[n])
    elseif WC3PocStoryGateKind[n] == 12 then
        return branch >= 2 and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, branch / 2)] == branch
    endif
    return WC3Poc_StoryGateOpen(n)
endfunction

function WC3Poc_StoryIsOffered takes integer n, integer i returns boolean
    return WC3Poc_StoryPlayerGateOpen(n, i) and (WC3PocStoryRotation[n] == 0 or WC3PocStoryRotation[n] == 1 + ModuloInteger(WC3PocCouncilRounds / 3 + WC3PocStorySeed + WC3PocStoryPort[n] / 3, 3))
endfunction

function WC3Poc_StoryImpactText takes integer b returns string
    local integer kind = WC3PocStoryImpactType[b]
    local integer good = WC3PocStoryImpactGood[b]
    if b == 430 or b == 431 then
        return " Personal reward: warehouse access at the destination."
    elseif b == 432 or b == 433 then
        return " Personal reward: 2 extra council rounds for freight booked at the destination."
    elseif kind == 1 then
        return " First settlement: +1 permanent " + WC3PocGoodName[good] + " supply."
    elseif kind == 2 then
        return " First settlement: +1 permanent " + WC3PocGoodName[good] + " demand."
    elseif kind == 3 then
        return " First settlement: +1 harbor defense (max 6)."
    elseif kind == 4 then
        return " First settlement: shorten current reconstruction by up to 2 rounds."
    elseif kind == 5 then
        return " First settlement: improve harbor defense by 1 (max 6) and shorten active shipping risk by up to 2 rounds."
    elseif kind == 6 then
        return " First settlement: civilian convoys can depart at 6 rounds of shipping risk here, but not at 7."
    endif
    return ""
endfunction

function WC3Poc_StoryApplyImpact takes player p, integer n, integer b returns nothing
    local integer kind = WC3PocStoryImpactType[b]
    local integer port = WC3PocStoryDestination[b]
    local integer k = port * 16 + WC3PocStoryImpactGood[b]
    if kind == 0 or WC3PocStoryImpactSettled[n] then
        return
    endif
    if kind == 4 and (WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds or WC3PocPortRepairUntil[port] != WC3PocStoryRepairDeadline[GetPlayerId(p)] or WC3PocPortRepairEpisode[port] != WC3PocStoryRepairEpisode[GetPlayerId(p)]) then
        call WC3Poc_Say(p, "The original repair schedule changed. Your agreement is settled without shortening a different closure.")
        return
    endif
    set WC3PocStoryImpactSettled[n] = true
    set WC3PocStoryWorldBranch[n] = b
    set WC3PocStoryWorldPlayer[n] = GetPlayerId(p) + 1
    if kind == 1 then
        set WC3PocOfferCap[k] = WC3PocOfferCap[k] + 1
        set WC3PocMarketOffer[k] = IMinBJ(WC3PocOfferCap[k], WC3PocMarketOffer[k] + 1)
    elseif kind == 2 then
        set WC3PocDemandCap[k] = WC3PocDemandCap[k] + 1
        set WC3PocMarketDemand[k] = IMinBJ(WC3PocDemandCap[k], WC3PocMarketDemand[k] + 1)
    elseif kind == 6 then
        set WC3PocCivilianSignalWatch[port] = true
    elseif kind == 4 then
        if WC3PocPortRepairUntil[port] > WC3PocCouncilRounds then
            set WC3PocPortRepairUntil[port] = IMaxBJ(WC3PocCouncilRounds, WC3PocPortRepairUntil[port] - 2)
        endif
    elseif kind == 3 or kind == 5 then
        set WC3PocPoliticalDefense[port] = IMinBJ(6, WC3PocPoliticalDefense[port] + 1)
        if kind == 5 and WC3PocPiracyRiskUntil[port] > WC3PocCouncilRounds then
            set WC3PocPiracyRiskUntil[port] = IMaxBJ(WC3PocCouncilRounds, WC3PocPiracyRiskUntil[port] - 2)
        endif
    endif
    call WC3Poc_Say(p, "The first resolution changed the harbor." + WC3Poc_StoryImpactText(b))
endfunction

// Keep the personal result distinct from the globally settled consequence.
function WC3Poc_StoryReceiptText takes integer i, integer n, integer b returns string
    if WC3PocStoryImpactType[b] == 0 or (WC3PocStoryWorldBranch[n] == b and WC3PocStoryWorldPlayer[n] == i + 1) then
        return WC3PocStoryOutcome[b]
    endif
    return WC3PocStoryLabel[b] + ": Your commission was settled; no new shared harbor change resulted from your agreement."
endfunction

// The shared dispatcher registers these exact handles after placing all NPCs.
function WC3Poc_QuestNpcNear takes player p, unit npc, unit actor, integer port returns boolean
    local real dx = 0.0
    local real dy = 0.0
    if port < 1 or port > WC3PocPortCount or npc == null or actor == null or npc == actor then
        return false
    endif
    if npc != WC3PocQuestNpcUnit[port] or GetUnitTypeId(npc) == 0 or GetWidgetLife(npc) <= 0.405 or IsUnitHidden(npc) or GetOwningPlayer(npc) != Player(PLAYER_NEUTRAL_PASSIVE) then
        return false
    endif
    if GetOwningPlayer(actor) != p or not WC3Poc_PortVisitorValid(actor) then
        return false
    endif
    // A ship checks in with the same named clerk by speaking station at the
    // actual berth. It does not attempt to path to a land NPC.
    if WC3Poc_UsesBerth(actor) then
        return WC3Poc_PortDistance(actor, port, true) <= 180.0 * 180.0
    endif
    set dx = GetUnitX(actor) - GetUnitX(npc)
    set dy = GetUnitY(actor) - GetUnitY(npc)
    return dx * dx + dy * dy <= 320.0 * 320.0 and WC3Poc_PortDistance(actor, port, false) <= 400.0 * 400.0
endfunction

function WC3Poc_QuestNpcSessionPort takes player p, integer i returns integer
    local integer port = WC3PocQuestNpcPort[i]
    local integer site = WC3PocWorldBoundSite[i]
    if WC3PocWorldLive and (site <= 0 or WC3PocWorldRole[site] != WC3PocWorldQuest or WC3PocWorldSite[site] != WC3PocQuestNpcUnit[port] or WC3PocWorldBoundActor[i] != WC3PocQuestNpcActor[i] or WC3PocCivicSelectionCount[i] != 1 or (WC3PocCivicWoodActor[i] != WC3PocQuestNpcActor[i] and WC3PocCivicWoodActor[i] != WC3PocQuestNpcUnit[port])) then
        return 0
    endif
    if WC3Poc_QuestNpcNear(p, WC3PocQuestNpcUnit[port], WC3PocQuestNpcActor[i], port) then
        return port
    endif
    return 0
endfunction

// A local continuation must depend on this captain's actual completed
// branch that ended at this very clerk, not someone else's world result.
function WC3Poc_StoryLocalFollowup takes player p, integer i, integer port, integer n, integer parentBranch returns boolean
    local integer required = WC3PocStoryGateValue[n]
    return WC3PocQuestNpcReady and n > 0 and n <= WC3PocStoryCount and port > 0 and WC3PocStoryGateKind[n] == 12 and required >= 2 and (parentBranch == 0 or required == parentBranch) and WC3PocStoryPort[n] == port and WC3PocStoryDestination[required] == port and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] == 0 and WC3Poc_StoryIsOffered(n, i) and WC3Poc_QuestNpcSessionPort(p, i) == port and WC3Poc_PoliticalTradeOpen(p, port)
endfunction

function WC3Poc_StoryCompletionCue takes player p, integer i, integer completed, integer branch returns nothing
    local integer n = 1
    local integer port = 0
    if completed <= 0 or branch < 2 or WC3PocCurrentBranch[i] != 0 or WC3PocStoryResult[WC3Poc_StoryResultIndex(i, completed)] != branch then
        return
    endif
    set port = WC3PocStoryDestination[branch]
    loop
        exitwhen n > WC3PocStoryCount
        if WC3Poc_StoryLocalFollowup(p, i, port, n, branch) then
            call WC3Poc_Say(p, "The clerk has a follow-up: " + WC3PocStoryTitle[n])
            return
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_StoryPreview takes player p, integer i, integer n returns boolean
    if n < 1 or n > WC3PocStoryCount then
        call WC3Poc_Say(p, "Unknown local story. Speak to the harbor contact to see current offers.")
    elseif WC3PocQuestNpcReady and WC3Poc_QuestNpcSessionPort(p, i) != WC3PocStoryPort[n] then
        call WC3Poc_Say(p, "Visit the local quest giver with your traveler.")
    elseif not WC3PocQuestNpcReady and WC3Poc_FindPortMatching(p, null, WC3PocStoryPort[n]) == 0 then
        call WC3Poc_Say(p, "Visit " + WC3PocPortName[WC3PocStoryPort[n]] + " to hear this story.")
    elseif WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] != 0 then
        call WC3Poc_Say(p, "This story is already closed. Read its outcome in your logbook.")
    elseif not WC3Poc_StoryIsOffered(n, i) and WC3PocCurrentStory[i] != n then
        call WC3Poc_Say(p, "That notice is not posted right now. The rotating harbor board refreshes every 3 council rounds.")
    elseif WC3PocCurrentStory[i] != 0 and WC3PocCurrentBranch[i] != 0 then
        call WC3Poc_Say(p, "Finish or abandon your active story before taking another.")
    else
        set WC3PocCurrentStory[i] = n
        return true
    endif
    return false
endfunction

function WC3Poc_StoryStory takes player p, integer i, integer n returns nothing
    local integer a = n * 2
    local integer z = a + 1
    if WC3Poc_StoryPreview(p, i, n) then
        call WC3Poc_Say(p, WC3PocStoryTitle[n] + ": " + WC3PocStoryBrief[n])
        if WC3PocStoryGateKind[n] == 15 then
            call WC3Poc_Say(p, "Required companion: " + WC3PocCrewName[WC3PocStoryGateValue[n]] + ".")
        else
            call WC3Poc_Say(p, "Optional traveler: -port hero N / -port ship N, or -port nearest.")
        endif
        call WC3Poc_Say(p, "-port a: " + WC3PocStoryLabel[a] + " at " + WC3PocPortName[WC3PocStoryDestination[a]] + ". Cost " + I2S(WC3PocStoryCostGold[a]) + " gold / " + I2S(WC3PocStoryCostLumber[a]) + " lumber." + WC3Poc_StoryImpactText(a))
        call WC3Poc_Say(p, "-port b: " + WC3PocStoryLabel[z] + " at " + WC3PocPortName[WC3PocStoryDestination[z]] + ". Cost " + I2S(WC3PocStoryCostGold[z]) + " gold / " + I2S(WC3PocStoryCostLumber[z]) + " lumber." + WC3Poc_StoryImpactText(z))
    endif
endfunction

// Partial world placement can leave a destination unregistered. The
// original non-world compatibility mode has no destination NPC requirement.
function WC3Poc_StoryDestinationReady takes integer port returns boolean
    local unit npc = null
    local integer site = 0
    if not WC3PocQuestNpcReady then
        return true
    endif
    if port < 1 or port > WC3PocPortCount or WC3PocWorldObject == null then
        return false
    endif
    set npc = WC3PocQuestNpcUnit[port]
    if npc == null or GetUnitTypeId(npc) == 0 or GetWidgetLife(npc) <= 0.405 or IsUnitHidden(npc) or GetOwningPlayer(npc) != Player(PLAYER_NEUTRAL_PASSIVE) then
        return false
    endif
    set site = LoadInteger(WC3PocWorldObject, GetHandleId(npc), 0)
    return site > 0 and site <= WC3PocWorldCount and WC3PocWorldSite[site] == npc and WC3PocWorldPort[site] == port and WC3PocWorldRole[site] == WC3PocWorldQuest
endfunction

function WC3Poc_StoryPick takes player p, integer i, integer side returns nothing
    local integer n = WC3PocCurrentStory[i]
    local integer b = n * 2 + side
    local unit preferred = WC3PocStoryPreferredTraveler[i]
    if WC3PocQuestNpcReady then
        set preferred = WC3PocQuestNpcActor[i]
    endif
    if n > 0 and WC3PocStoryGateKind[n] == 15 then
        set preferred = WC3PocCrewUnit[i * 8 + WC3PocStoryGateValue[n]]
    endif
    if n == 0 or WC3PocCurrentBranch[i] != 0 then
        call WC3Poc_Say(p, "Open an uncommitted story at its home port before choosing.")
    elseif WC3PocQuestNpcReady and (WC3Poc_QuestNpcSessionPort(p, i) != WC3PocStoryPort[n] or preferred != WC3PocQuestNpcActor[i]) then
        call WC3Poc_Say(p, "Return to this quest giver with the required traveler. Nothing charged.")
    elseif WC3PocStoryGateKind[n] == 15 and (preferred == null or not WC3Poc_StoryPlayerGateOpen(n, i) or WC3Poc_FindPortMatching(p, preferred, WC3PocStoryPort[n]) == 0) then
        call WC3Poc_Say(p, "Bring the living oathbound companion to accept and travel. No substitute may take this commission.")
    elseif WC3Poc_FindPortMatching(p, preferred, WC3PocStoryPort[n]) == 0 then
        if preferred == null then
            call WC3Poc_Say(p, "Bring an eligible traveler to " + WC3PocPortName[WC3PocStoryPort[n]] + ".")
        else
            call WC3Poc_Say(p, "The named traveler isn't eligible at the origin. Move them there or choose another before committing.")
        endif
    elseif not WC3Poc_StoryPlayerGateOpen(n, i) then
        call WC3Poc_Say(p, "Harbor conditions changed before you committed. Nothing charged.")
    elseif not WC3Poc_StoryDestinationReady(WC3PocStoryDestination[b]) then
        call WC3Poc_Say(p, "The destination contact is unavailable. Nothing charged.")
    elseif not WC3Poc_StoryCost(p, WC3PocStoryCostGold[b], WC3PocStoryCostLumber[b]) then
        call WC3Poc_Say(p, "Your reserves cannot fund that choice. Nothing charged.")
    else
        set WC3PocCurrentBranch[i] = b
        set WC3PocStoryRepairDeadline[i] = 0
        set WC3PocStoryRepairEpisode[i] = 0
        if WC3PocStoryImpactType[b] == 4 then
            set WC3PocStoryRepairDeadline[i] = WC3PocPortRepairUntil[WC3PocStoryDestination[b]]
            set WC3PocStoryRepairEpisode[i] = WC3PocPortRepairEpisode[WC3PocStoryDestination[b]]
        endif
        set WC3PocStoryTraveler[i] = WC3PocPortVisitor[i]
        set WC3PocStoryPreferredTraveler[i] = null
        call WC3Poc_Say(p, "Committed: " + WC3PocStoryLabel[b] + ". Bring " + GetUnitName(WC3PocStoryTraveler[i]) + " to " + WC3PocPortName[WC3PocStoryDestination[b]] + " and speak to the contact there. Abandoning or losing ownership of the traveler forfeits expenses and local trust.")
    endif
    set preferred = null
endfunction

function WC3Poc_StoryTravelerChoose takes player p, integer i, unit traveler returns nothing
    if WC3PocCurrentBranch[i] != 0 then
        call WC3Poc_Say(p, "The current story is already committed to its original traveler.")
    elseif traveler == null or GetOwningPlayer(traveler) != p or GetWidgetLife(traveler) <= 0.405 then
        call WC3Poc_Say(p, "That slot needs a living vessel or companion of your own.")
    else
        set WC3PocStoryPreferredTraveler[i] = traveler
        call WC3Poc_Say(p, "For your next commitment: " + GetUnitName(traveler) + ". Bring this unit to the origin before choosing A or B.")
    endif
endfunction

function WC3Poc_StoryClose takes player p, integer i, boolean finish returns nothing
    local integer n = WC3PocCurrentStory[i]
    local integer b = WC3PocCurrentBranch[i]
    local integer key = i * 32 + WC3PocStoryPort[n]
    local unit traveler = WC3PocStoryTraveler[i]
    if n == 0 or b == 0 then
        call WC3Poc_Say(p, "No committed story.")
    elseif finish and (traveler == null or GetUnitTypeId(traveler) == 0 or GetWidgetLife(traveler) <= 0.405 or GetOwningPlayer(traveler) != p) then
        call WC3Poc_Say(p, "The committed traveler is lost. Speak to a local contact to abandon the story.")
    elseif finish and WC3PocQuestNpcReady and (traveler != WC3PocQuestNpcActor[i] or WC3Poc_QuestNpcSessionPort(p, i) != WC3PocStoryDestination[b]) then
        call WC3Poc_Say(p, "Bring the committed traveler to the destination quest giver.")
    elseif finish and WC3Poc_FindPortMatching(p, traveler, WC3PocStoryDestination[b]) == 0 then
        call WC3Poc_Say(p, "Your committed traveler has not reached " + WC3PocPortName[WC3PocStoryDestination[b]] + ".")
    else
        set WC3PocCurrentStory[i] = 0
        set WC3PocCurrentBranch[i] = 0
        set WC3PocStoryTraveler[i] = null
        if finish then
            set WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] = b
            set WC3PocPortRespect[key] = WC3PocPortRespect[key] + WC3PocStoryRespect[b]
            call WC3Poc_StoryCost(p, -WC3PocStoryRewardGold[b], -WC3PocStoryRewardLumber[b])
            call WC3Poc_StoryApplyImpact(p, n, b)
            call WC3Poc_Say(p, WC3Poc_StoryReceiptText(i, n, b))
            call WC3Poc_CrewBondCredit(p, traveler, 1)
            call WC3Poc_Say(p, "Payout: " + I2S(WC3PocStoryRewardGold[b]) + " gold / " + I2S(WC3PocStoryRewardLumber[b]) + " lumber. Local trust is now " + I2S(WC3PocPortRespect[key]) + ".")
        else
            set WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] = -1
            set WC3PocPortRespect[key] = WC3PocPortRespect[key] - 1
            call WC3Poc_Say(p, "Closed without settlement: " + WC3PocStoryTitle[n] + ". The sponsor keeps the sunk costs on record and local trust falls by 1.")
        endif
        set WC3PocStoryRepairDeadline[i] = 0
        set WC3PocStoryRepairEpisode[i] = 0
    endif
    set traveler = null
endfunction

function WC3Poc_PortBoardPage takes player p, integer i, integer page returns nothing
    local integer port = WC3Poc_LocalPort(p)
    local integer n = 1
    local integer b = WC3PocCurrentBranch[i]
    local integer offers = 0
    local integer pages = 0
    local integer skip = (page - 1) * 5
    if page < 1 or page > 51 then
        return
    endif
    if b != 0 then
        call WC3Poc_Say(p, "Ongoing: " + WC3PocStoryTitle[WC3PocCurrentStory[i]] + " -> " + WC3PocPortName[WC3PocStoryDestination[b]] + ". -port finish / -port abandon.")
    endif
    if port == 0 then
        call WC3Poc_Say(p, "Move a unit close to a harbor landing to see local stories. -port journal records closed stories.")
        return
    endif
    call WC3Poc_Say(p, WC3PocPortName[port] + " | local trust " + I2S(WC3PocPortRespect[i * 32 + port]) + ".")
    loop
        exitwhen n > WC3PocStoryCount
        if WC3PocStoryPort[n] == port and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)] == 0 and WC3Poc_StoryIsOffered(n, i) then
            set offers = offers + 1
            if offers > skip and offers <= skip + 5 then
                call WC3Poc_Say(p, "-port " + I2S(n) + " | " + WC3PocStoryTitle[n])
            endif
        endif
        set n = n + 1
    endloop
    set pages = (offers + 4) / 5
    if offers == 0 then
        call WC3Poc_Say(p, "No local stories are open right now. Check the board again after the next 3-round refresh.")
    elseif page > pages then
        call WC3Poc_Say(p, "No such board page. The last current page is " + I2S(pages) + ".")
    elseif pages > 1 then
        call WC3Poc_Say(p, "Story board page " + I2S(page) + "/" + I2S(pages) + " | available: " + I2S(offers))
        if page < pages then
            call WC3Poc_Say(p, "Next page: -port board " + I2S(page + 1))
        endif
    endif
endfunction

function WC3Poc_PortBoard takes player p, integer i returns nothing
    call WC3Poc_PortBoardPage(p, i, 1)
endfunction

function WC3Poc_PortJournal takes player p, integer i, integer page returns nothing
    local integer n = 1
    local integer b = 0
    local integer closed = 0
    local integer shown = 0
    local integer skip = (page - 1) * 6
    local integer pages = 0
    if page < 1 or page > 43 then
        return
    endif
    loop
        exitwhen n > WC3PocStoryCount
        set b = WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)]
        if b != 0 then
            set closed = closed + 1
            if closed > skip and shown < 6 then
                set shown = shown + 1
                if b == -1 then
                    call WC3Poc_Say(p, "-port log " + I2S(n) + " | " + WC3PocStoryTitle[n] + " [abandoned]")
                else
                    call WC3Poc_Say(p, "-port log " + I2S(n) + " | " + WC3PocStoryTitle[n] + " [settled]")
                endif
            endif
        endif
        set n = n + 1
    endloop
    set pages = IMaxBJ(1, (closed + 5) / 6)
    if closed == 0 then
        call WC3Poc_Say(p, "No closed local stories yet.")
    elseif page > pages then
        call WC3Poc_Say(p, "No such journal page. Last page: " + I2S(pages) + ".")
    else
        call WC3Poc_Say(p, "Journal page " + I2S(page) + "/" + I2S(pages) + " | closed stories: " + I2S(closed))
        if page < pages then
            call WC3Poc_Say(p, "Next page: -port journal " + I2S(page + 1))
        endif
    endif
endfunction

function WC3Poc_PortRecordedStory takes player p, integer i, integer n returns nothing
    local integer b = 0
    if n > 0 and n <= WC3PocStoryCount then
        set b = WC3PocStoryResult[WC3Poc_StoryResultIndex(i, n)]
        if b > 0 then
            call WC3Poc_Say(p, WC3PocStoryTitle[n] + ": " + WC3Poc_StoryReceiptText(i, n, b))
        elseif b == -1 then
            call WC3Poc_Say(p, WC3PocStoryTitle[n] + " was abandoned.")
        else
            call WC3Poc_Say(p, "This story has no recorded result.")
        endif
    endif
endfunction

function WC3Poc_PortChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string cmd = GetEventPlayerChatString()
    local integer n = 0
    local integer b = 0
    if cmd == "-port" or cmd == "-port board" then
        call WC3Poc_PortBoard(p, i)
    elseif SubString(cmd, 0, 12) == "-port board " then
        set n = S2I(SubString(cmd, 12, StringLength(cmd)))
        if n >= 1 and n <= 51 and cmd == "-port board " + I2S(n) then
            call WC3Poc_PortBoardPage(p, i, n)
        endif
    elseif cmd == "-port owner" then
        call WC3Poc_SovereigntyRead(p, WC3Poc_LocalPort(p))
    elseif cmd == "-port a" then
        call WC3Poc_StoryPick(p, i, 0)
    elseif cmd == "-port b" then
        call WC3Poc_StoryPick(p, i, 1)
    elseif cmd == "-port finish" then
        call WC3Poc_StoryClose(p, i, true)
    elseif cmd == "-port abandon" then
        call WC3Poc_StoryClose(p, i, false)
    elseif cmd == "-port nearest" then
        if WC3PocCurrentBranch[i] != 0 then
            call WC3Poc_Say(p, "The committed traveler cannot be changed.")
        else
            set WC3PocStoryPreferredTraveler[i] = null
            call WC3Poc_Say(p, "The next journey will use your nearest eligible unit at the origin.")
        endif
    elseif SubString(cmd, 0, 11) == "-port hero " then
        set n = S2I(SubString(cmd, 11, StringLength(cmd)))
        if n >= 1 and n <= WC3PocCrewCount and cmd == "-port hero " + I2S(n) then
            call WC3Poc_StoryTravelerChoose(p, i, WC3PocCrewUnit[i * 8 + n])
        endif
    elseif SubString(cmd, 0, 11) == "-port ship " then
        set n = S2I(SubString(cmd, 11, StringLength(cmd)))
        if n >= 1 and n <= 6 and cmd == "-port ship " + I2S(n) then
            call WC3Poc_StoryTravelerChoose(p, i, WC3PocShip[i * 8 + n])
        endif
    elseif cmd == "-port journal" then
        call WC3Poc_PortJournal(p, i, 1)
    elseif SubString(cmd, 0, 14) == "-port journal " then
        set n = S2I(SubString(cmd, 14, StringLength(cmd)))
        if n >= 1 and n <= 43 and cmd == "-port journal " + I2S(n) then
            call WC3Poc_PortJournal(p, i, n)
        endif
    elseif SubString(cmd, 0, 10) == "-port log " then
        set n = S2I(SubString(cmd, 10, StringLength(cmd)))
        if n > 0 and n <= WC3PocStoryCount and cmd == "-port log " + I2S(n) then
            call WC3Poc_PortRecordedStory(p, i, n)
        endif
    elseif SubString(cmd, 0, 6) == "-port " then
        set n = S2I(SubString(cmd, 6, StringLength(cmd)))
        if n > 0 and cmd == "-port " + I2S(n) then
            call WC3Poc_StoryStory(p, i, n)
        endif
    endif
    set p = null
endfunction

function WC3Poc_StoryDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer i = 0
    loop
        exitwhen i >= 12
        if u != null and WC3PocStoryTraveler[i] == u and WC3PocCurrentBranch[i] != 0 then
            call WC3Poc_StoryClose(Player(i), i, false)
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

// A paid commission belongs to its captain and exact traveler. Losing
// ownership ends it under the same sunk-cost rule as the traveler's death.
function WC3Poc_StoryOwnerChanged takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local player former = GetChangingUnitPrevOwner()
    local integer i = GetPlayerId(former)
    if u != null and i >= 0 and i < 12 and GetOwningPlayer(u) != former then
        if WC3PocStoryTraveler[i] == u and WC3PocCurrentBranch[i] != 0 then
            call WC3Poc_StoryClose(former, i, false)
        endif
        if WC3PocStoryPreferredTraveler[i] == u then
            set WC3PocStoryPreferredTraveler[i] = null
        endif
    endif
    set u = null
    set former = null
endfunction

function WC3Poc_PortsInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local trigger deaths = CreateTrigger()
    local trigger transfers = CreateTrigger()
    local integer i = 0
    // @PORT_STORY_CATALOG@
    set WC3PocStorySeed = GetRandomInt(0, 2)
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-port", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_PortChat)
    call TriggerRegisterAnyUnitEventBJ(deaths, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(deaths, function WC3Poc_StoryDeath)
    call TriggerRegisterAnyUnitEventBJ(transfers, EVENT_PLAYER_UNIT_CHANGE_OWNER)
    call TriggerAddAction(transfers, function WC3Poc_StoryOwnerChanged)
    set chat = null
    set deaths = null
    set transfers = null
endfunction
