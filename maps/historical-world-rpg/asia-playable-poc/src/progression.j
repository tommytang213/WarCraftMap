function WC3Poc_ProgressFoundation takes unit u returns integer
    local integer level = GetHeroLevel(u)
    if level >= 10 then
        return 9
    endif
    if level > 1 then
        return level-1
    endif
    return 0
endfunction

function WC3Poc_ProgressEarned takes unit u returns integer
    local integer level = GetHeroLevel(u)
    if level >= 90 then
        return 12
    elseif level >= 60 then
        return 11
    elseif level >= 25 then
        return 10
    endif
    return WC3Poc_ProgressFoundation(u)
endfunction

function WC3Poc_ProgressSpend takes player p, unit u, integer key, integer stat returns nothing
    local integer spent = WC3PocProgressStr[key]+WC3PocProgressAgi[key]+WC3PocProgressInt[key]
    local integer current = 0
    local integer discipline = WC3PocProgressMastery[key]
    if not WC3Poc_CrewAlive(u, p) or not IsUnitType(u, UNIT_TYPE_HERO) then
        call WC3Poc_Say(p, "Only your living named recruit can allocate earned points.")
        return
    elseif spent >= WC3Poc_ProgressEarned(u) then
        call WC3Poc_Say(p, "No unspent points. Earn one at each native level 2-10, then one at 25, 60 and 90.")
        return
    endif
    if stat == 1 then
        set current = WC3PocProgressStr[key]
    elseif stat == 2 then
        set current = WC3PocProgressAgi[key]
    elseif stat == 3 then
        set current = WC3PocProgressInt[key]
    else
        return
    endif
    if current >= 4 and (current != 4 or discipline != 0 or GetHeroLevel(u) < 90) then
        call WC3Poc_Say(p, "Allocations cap at 4 per stat, or 5 in one mastery chosen from native level 90.")
        return
    elseif spent == 11 and discipline == 0 and current < 4 then
        call WC3Poc_Say(p, "Spend the final point on a stat already at 4. This commits that recruit's mastery.")
        return
    endif
    if stat == 1 then
        call SetHeroStr(u, GetHeroStr(u, false)+1, true)
        set WC3PocProgressStr[key] = current + 1
    elseif stat == 2 then
        call SetHeroAgi(u, GetHeroAgi(u, false)+1, true)
        set WC3PocProgressAgi[key] = current + 1
    else
        call SetHeroInt(u, GetHeroInt(u, false)+1, true)
        set WC3PocProgressInt[key] = current + 1
    endif
    if current == 4 then
        set WC3PocProgressMastery[key] = stat
        call WC3Poc_Say(p, "Mastery recorded. This recruit can only specialize in one stat.")
    endif
endfunction

function WC3Poc_ProgressReviveGold takes player p, unit u returns integer
    return WC3Poc_FaithRelief(GetPlayerId(p), 2, 45 + 5*WC3Poc_ProgressFoundation(u))
endfunction

function WC3Poc_ProgressRevive takes player p, unit u, integer n returns nothing
    local integer port = WC3PocCrewPort[n]
    local integer gold = 45
    if u == null or GetOwningPlayer(u) != p or not IsUnitType(u, UNIT_TYPE_HERO) then
        call WC3Poc_Say(p, "No eligible recruit of yours in that slot.")
    elseif not IsUnitType(u, UNIT_TYPE_DEAD) or GetWidgetLife(u) > 0.405 then
        call WC3Poc_Say(p, "This recruit is not fallen.")
    elseif WC3Poc_CrewRecruitVisitor(p, GetPlayerId(p), port) == null then
        call WC3Poc_Say(p, "Send another living unit to " + WC3PocPortName[port] + " to recover this recruit.")
    else
        set gold = WC3Poc_ProgressReviveGold(p, u)
        if not WC3Poc_StoryCost(p, gold, 8) then
            call WC3Poc_Say(p, "Recovery costs " + I2S(gold) + " gold / 8 lumber.")
        elseif ReviveHero(u, WC3PocCrewLandX[n], WC3PocCrewLandY[n], false) then
            call WC3Poc_Say(p, WC3PocCrewName[n] + " returned to their home port.")
        else
            if WC3Poc_StoryCost(p, -gold, -8) then
                call WC3Poc_Say(p, "The game refused the revival. Payment refunded.")
            endif
        endif
    endif
endfunction

function WC3Poc_ProgressCommand takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string s = GetEventPlayerChatString()
    local integer n = 1
    local integer key
    local unit u = null
    if s == "-hero" then
        call WC3Poc_Say(p, "-hero status | -hero str N | -hero agi N | -hero int N | -hero revive N | -hero unstuck N. Points at native levels 2-10, 25, 60 and 90. At 90, only one stat can exceed 4.")
    else
        loop
            exitwhen n > WC3PocCrewCount
            set key = i*8+n
            set u = WC3PocCrewUnit[key]
            if s == "-hero status" and u != null and GetOwningPlayer(u) == p then
                call WC3Poc_Say(p, I2S(n) + ". " + WC3PocCrewName[n] + ": " + I2S(WC3Poc_ProgressEarned(u)-WC3PocProgressStr[key]-WC3PocProgressAgi[key]-WC3PocProgressInt[key]) + " unspent; allocated STR/AGI/INT " + I2S(WC3PocProgressStr[key]) + "/" + I2S(WC3PocProgressAgi[key]) + "/" + I2S(WC3PocProgressInt[key]))
            elseif s == "-hero str " + I2S(n) then
                call WC3Poc_ProgressSpend(p, u, key, 1)
            elseif s == "-hero agi " + I2S(n) then
                call WC3Poc_ProgressSpend(p, u, key, 2)
            elseif s == "-hero int " + I2S(n) then
                call WC3Poc_ProgressSpend(p, u, key, 3)
            elseif s == "-hero revive " + I2S(n) then
                call WC3Poc_ProgressRevive(p, u, n)
            endif
            set n = n+1
        endloop
    endif
    set u = null
    set p = null
endfunction

function WC3Poc_ProgressInit takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        call TriggerRegisterPlayerChatEvent(t, Player(i), "-hero", false)
        set i = i+1
    endloop
    call TriggerAddAction(t, function WC3Poc_ProgressCommand)
    set t = null
endfunction

// Career advancement is independent of native XP, attributes and ability levels.
function WC3Poc_CareerName takes integer path returns string
    if path == 1 then
        return "Navigator"
    elseif path == 2 then
        return "Quartermaster"
    endif
    return "Envoy"
endfunction

function WC3Poc_CareerLive takes player p, integer i, integer n, unit u returns boolean
    local integer key = i * 8 + n
    return i >= 0 and i < 12 and p == Player(i) and n > 0 and n <= WC3PocCrewCount and u != null and u == WC3PocCrewUnit[key] and WC3PocCrewOath[key] and GetUnitTypeId(u) != 0 and WC3Poc_CrewAlive(u, p) and IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitLoaded(u) and not IsUnitHidden(u) and not IsUnitIllusion(u) and GetHeroLevel(u) >= 90 and (WC3PocCareerPath[key] == 0 or WC3PocCareerHero[key] == u)
endfunction

function WC3Poc_CareerEnroll takes player p, integer i, integer n, unit u, integer path returns boolean
    local integer key = i * 8 + n
    local integer home = WC3PocCrewPort[n]
    if path < 1 or path > 3 or WC3PocCareerPath[key] != 0 or not WC3Poc_CareerLive(p, i, n, u) or WC3Poc_FindPortMatching(p, u, home) != home or not WC3Poc_PoliticalTradeOpen(p, home) then
        return false
    endif
    set WC3PocCareerHero[key] = u
    set WC3PocCareerPath[key] = path
    call WC3Poc_Say(p, "Career recorded. This companion's specialization is permanent.")
    return true
endfunction

function WC3Poc_CareerDutyPort takes integer path, integer stage returns integer
    if stage < 0 or stage >= 3 then
        return 0
    endif
    if path == 1 then
        if stage == 0 then
            return 6
        elseif stage == 1 then
            return 5
        endif
        return 11
    elseif path == 2 then
        if stage == 0 then
            return 1
        elseif stage == 1 then
            return 2
        endif
        return 8
    elseif path == 3 then
        if stage == 0 then
            return 2
        elseif stage == 1 then
            return 6
        endif
        return 7
    endif
    return 0
endfunction

function WC3Poc_CareerDutyAvailable takes player p, integer i, integer n, unit u, integer port, integer stage returns boolean
    local integer key = i * 8 + n
    local integer path = WC3PocCareerPath[key]
    local integer rice = port * 16 + 1
    local integer f = WC3PocPoliticalOwner[port]
    if port <= 0 or stage != WC3PocCareerStage[key] or port != WC3Poc_CareerDutyPort(path, stage) or not WC3Poc_CareerLive(p, i, n, u) or WC3Poc_FindPortMatching(p, u, port) != port or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    if path == 1 then
        return WC3PocExploreCharted[i * 32 + port]
    elseif path == 2 then
        return WC3Poc_WarehouseAccess(p, i, port) and WC3Poc_WarehouseKindCount(WC3Poc_WarehouseRow(i, port), 1) > 0 and WC3PocMarketOffer[rice] < WC3PocOfferCap[rice]
    elseif path == 3 then
        return f > 0 and WC3PocFactionSeat[f] == port and WC3PocCoastalWar[f] == 0 and WC3PocPortRespect[i * 32 + port] >= 5 and GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) >= 8
    endif
    return false
endfunction

function WC3Poc_CareerDuty takes player p, integer i, integer n, unit u, integer port, integer stage returns boolean
    local integer key = i * 8 + n
    local integer path = WC3PocCareerPath[key]
    local integer rice = port * 16 + 1
    if not WC3Poc_CareerDutyAvailable(p, i, n, u, port, stage) then
        return false
    endif
    if path == 2 then
        call WC3Poc_WarehouseSpend(WC3Poc_WarehouseRow(i, port), 1, 1)
        set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] + 1
    elseif path == 3 then
        if not WC3Poc_StoryCost(p, 8, 0) then
            return false
        endif
        set WC3PocPortRespect[i * 32 + port] = WC3PocPortRespect[i * 32 + port] + 1
    endif
    set WC3PocCareerStage[key] = stage + 1
    if stage == 2 then
        call WC3Poc_Say(p, "Career completed. The specialist service is now available from this companion's growth page.")
    else
        call WC3Poc_Say(p, "Career service recorded. The next harbor is now available.")
    endif
    return true
endfunction

// The player can quote any actual local understocked formation, not just the
// first entry in the company registry. Shared cooldown and stock are unchanged.
function WC3Poc_CareerDepotTarget takes player p, integer i, integer n, unit u, integer port, integer receipt returns boolean
    local integer key = i * 8 + n
    local unit company = null
    local boolean available = false
    if port <= 0 or receipt <= i * 8 or receipt > i * 8 + 4 or WC3PocCareerPath[key] != 2 or WC3PocCareerStage[key] != 3 or not WC3Poc_CareerLive(p, i, n, u) or WC3Poc_FindPortMatching(p, u, port) != port or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    set company = WC3PocCompanyUnit[receipt]
    set available = WC3PocCareerSupplyAfter[i] <= WC3PocCouncilRounds and WC3Poc_WarehouseAccess(p, i, port) and WC3Poc_WarehouseKindCount(WC3Poc_WarehouseRow(i, port), 1) > 0 and WC3PocCompanyRations[receipt] >= 1 and WC3PocCompanyRations[receipt] <= 6 and WC3Poc_CrewAlive(company, p) and WC3Poc_FindPortMatching(p, company, port) == port
    set company = null
    return available
endfunction

// Actual completed cutter surveys qualify a Navigator for additional
// established regional cargo lanes. No extra survey prize is generated.
function WC3Poc_CareerCharterGood takes integer i, integer port returns integer
    if port == 2 or port == 5 then
        return 4
    elseif port == 8 and WC3PocSurveyDone[i * 4 + 2] then
        return 2
    elseif port == 11 and WC3PocSurveyDone[i * 4 + 3] then
        return 6
    endif
    return 0
endfunction

function WC3Poc_CareerCharterOrigin takes integer i, integer port returns integer
    local integer good = WC3Poc_CareerCharterGood(i, port)
    if good == 4 then
        return 6
    elseif good == 2 then
        return 2
    elseif good == 6 then
        return 8
    endif
    return 0
endfunction

// Receipt is a warehouse row position plus one, a company key, or a faction.
function WC3Poc_CareerReceipt takes player p, integer i, integer n, unit u, integer port returns integer
    local integer key = i * 8 + n
    local integer path = WC3PocCareerPath[key]
    local integer row = WC3Poc_WarehouseRow(i, port)
    local integer slot = 0
    local integer box = row * 8
    local integer f = WC3PocPoliticalOwner[port]
    local integer good = WC3Poc_CareerCharterGood(i, port)
    local integer origin = WC3Poc_CareerCharterOrigin(i, port)
    if port <= 0 or WC3PocCareerStage[key] != 3 or not WC3Poc_CareerLive(p, i, n, u) or WC3Poc_FindPortMatching(p, u, port) != port or not WC3Poc_PoliticalTradeOpen(p, port) then
        return 0
    endif
    if path == 1 and good > 0 and not WC3PocCareerCharterPaid[i * 32 + port] and WC3PocMarketDemand[port * 16 + good] > 0 and WC3Poc_WarehouseAccess(p, i, port) then
        loop
            exitwhen slot >= WC3PocWarehouseCount[row]
            if WC3PocWarehouseGood[box + slot] == good and WC3PocWarehouseOrigin[box + slot] == origin and WC3PocWarehouseBasis[box + slot] > 0 then
                return slot + 1
            endif
            set slot = slot + 1
        endloop
    elseif path == 2 then
        set slot = i * 8 + 1
        loop
            exitwhen slot > i * 8 + 4
            if WC3Poc_CareerDepotTarget(p, i, n, u, port, slot) then
                return slot
            endif
            set slot = slot + 1
        endloop
    elseif path == 3 and f > 0 and WC3PocFactionSeat[f] == port and not WC3PocCareerRecognitionExtended[i * 16 + f] and WC3Poc_RecognitionLeft(i, f) > 0 then
        return f
    endif
    return 0
endfunction

function WC3Poc_CareerTerms takes integer i, integer path, integer port, integer receipt returns integer
    if path == 1 then
        return WC3PocWarehouseBasis[WC3Poc_WarehouseRow(i, port) * 8 + receipt - 1]
    elseif path == 2 then
        return WC3PocCompanyRations[receipt]
    endif
    return WC3PocRecognitionUntil[i * 16 + receipt]
endfunction

function WC3Poc_CareerReward takes player p, integer i, integer n, unit u, integer port, integer receipt, integer terms, unit company returns boolean
    local integer path = WC3PocCareerPath[i * 8 + n]
    local integer row = WC3Poc_WarehouseRow(i, port)
    local integer good = WC3Poc_CareerCharterGood(i, port)
    if receipt <= 0 then
        return false
    elseif path == 2 then
        if not WC3Poc_CareerDepotTarget(p, i, n, u, port, receipt) then
            return false
        endif
    elseif receipt != WC3Poc_CareerReceipt(p, i, n, u, port) then
        return false
    endif
    if terms != WC3Poc_CareerTerms(i, path, port, receipt) then
        return false
    endif
    if path == 1 then
        if not WC3Poc_StoryCost(p, -38, 0) then
            return false
        endif
        set WC3PocCareerCharterPaid[i * 32 + port] = true
        set WC3PocMarketDemand[port * 16 + good] = WC3PocMarketDemand[port * 16 + good] - 1
        call WC3Poc_WarehouseRemove(row, receipt - 1)
        if good == 2 then
            call WC3Poc_Say(p, "Manila pilot charter settled: 38 gold for one lawful Quanzhou porcelain lot.")
        elseif good == 6 then
            call WC3Poc_Say(p, "Nagasaki pilot charter settled: 38 gold for one lawful Manila hardwood lot.")
        else
            call WC3Poc_Say(p, "Pilot charter settled: 38 gold, one lawful Ryukyu sailcloth lot delivered.")
        endif
    elseif path == 2 then
        if company == null or WC3PocCompanyUnit[receipt] != company or not WC3Poc_StoryCost(p, 18, 0) then
            return false
        endif
        set WC3PocCareerSupplyAfter[i] = WC3PocCouncilRounds + 2
        call WC3Poc_WarehouseSpend(row, 1, 1)
        set WC3PocCompanyRations[receipt] = terms + 4
        call WC3Poc_DoctrineLandApply(i, receipt)
        call WC3Poc_Say(p, "Depot order supplied 4 rations to the quoted company.")
    elseif path == 3 then
        if not WC3Poc_StoryCost(p, 24, 4) then
            return false
        endif
        set WC3PocCareerRecognitionExtended[i * 16 + receipt] = true
        set WC3PocRecognitionUntil[i * 16 + receipt] = terms + 4
        call WC3Poc_Say(p, "Recognition extended by 4 council rounds for that faction.")
    else
        return false
    endif
    return true
endfunction
