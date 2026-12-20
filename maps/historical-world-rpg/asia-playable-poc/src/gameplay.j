function WC3Poc_Say takes player p, string s returns nothing
    call DisplayTimedTextToPlayer(p, 0, 0, 14, "|cff69d2e7Harbor Ledger|r: " + s)
endfunction

function WC3Poc_Completed takes integer i, integer n returns boolean
    local integer bit = 1
    loop
        exitwhen n <= 1
        set bit = bit * 2
        set n = n - 1
    endloop
    return ModuloInteger(WC3PocDone[i] / bit, 2) == 1
endfunction

function WC3Poc_Hero takes player p returns unit
    local group g = CreateGroup()
    local unit u = null
    local unit best = null
    call GroupEnumUnitsOfPlayer(g, p, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) > 0.405 then
            if best == null or GetHandleId(u) < GetHandleId(best) then
                set best = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return best
endfunction

function WC3Poc_Reset takes integer i returns nothing
    set WC3PocLedgerVersion[i] = WC3PocLedgerVersion[i] + 1
    set WC3PocActive[i] = 0
    set WC3PocVessel[i] = null
    set WC3PocDistance[i] = 0.0
    set WC3PocTurned[i] = false
    set WC3PocReady[i] = false
    set WC3PocKills[i] = 0
endfunction

function WC3Poc_Help takes player p, integer i returns nothing
    local integer n = 1
    local string badge = ""
    call WC3Poc_Say(p, "-hc1 through -hc5 take a contract. -hc status shows progress. -hc claim pays out. -hc cancel abandons it.")
    loop
        exitwhen n > 5
        set badge = ""
        if WC3Poc_Completed(i, n) then
            set badge = " [paid]"
        endif
        call WC3Poc_Say(p, I2S(n) + ". " + WC3PocTitle[n] + badge + " - " + WC3PocBrief[n])
        set n = n + 1
    endloop
    call WC3Poc_Say(p, "Optional: -hc charter funds a warehouse permit for 35 gold + 15 lumber. Earn +8 lumber on each of your next 3 claims.")
endfunction

function WC3Poc_Take takes player p, integer i, integer n returns nothing
    local unit u = null
    if WC3PocActive[i] != 0 then
        call WC3Poc_Say(p, "Finish or cancel your active contract first.")
        return
    endif
    if WC3Poc_Completed(i, n) then
        call WC3Poc_Say(p, "That contract has already paid out.")
        return
    endif
    if n == 1 or n == 4 then
        set u = WC3Poc_Hero(p)
        if u == null then
            call WC3Poc_Say(p, "This route requires a living hero you control.")
            return
        endif
        set WC3PocVessel[i] = u
        set WC3PocOriginX[i] = GetUnitX(u)
        set WC3PocOriginY[i] = GetUnitY(u)
        set WC3PocLastX[i] = WC3PocOriginX[i]
        set WC3PocLastY[i] = WC3PocOriginY[i]
    endif
    set WC3PocLumberBefore[i] = GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER)
    set WC3PocLedgerVersion[i] = WC3PocLedgerVersion[i] + 1
    set WC3PocActive[i] = n
    call WC3Poc_Say(p, "Accepted: " + WC3PocTitle[n] + ". " + WC3PocBrief[n] + " Pay: " + I2S(WC3PocGoldPay[n]) + " gold and " + I2S(WC3PocLumberPay[n]) + " lumber.")
    if u != null then
        call WC3Poc_Say(p, "Tracked captain: " + GetUnitName(u) + ". Travel in small segments; instant jumps do not count. Losing this captain voids the route.")
    endif
    set u = null
endfunction

function WC3Poc_State takes player p, integer i, boolean announce returns boolean
    local integer n = WC3PocActive[i]
    local integer have = 0
    local boolean ready = false
    local string detail = ""
    if n == 1 then
        set ready = WC3PocDistance[i] >= I2R(WC3PocTarget[1])
        set detail = I2S(R2I(WC3PocDistance[i])) + "/" + I2S(WC3PocTarget[1]) + " route distance."
    elseif n == 2 then
        set ready = WC3PocKills[i] >= WC3PocTarget[2]
        set detail = I2S(WC3PocKills[i]) + "/" + I2S(WC3PocTarget[2]) + " hostile units."
    elseif n == 3 then
        set have = GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER)
        set ready = have >= WC3PocTarget[3]
        set detail = I2S(have) + " lumber on hand. Claim consumes " + I2S(WC3PocTarget[3]) + " lumber for the repair."
    elseif n == 4 then
        set ready = WC3PocReady[i]
        if WC3PocTurned[i] then
            set detail = "Outward marker reached. Return within 300 of where you accepted it."
        else
            set detail = "Move at least " + I2S(WC3PocTarget[4]) + " from where you accepted it."
        endif
    elseif n == 5 then
        set have = GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER) - WC3PocLumberBefore[i]
        set ready = have >= WC3PocTarget[5]
        set detail = I2S(have) + "/" + I2S(WC3PocTarget[5]) + " net lumber gained since accepting; keep it on hand until claiming."
    endif
    if announce then
        if n == 0 then
            call WC3Poc_Say(p, "No active contract. Open Starter contracts to see the board.")
        elseif ready then
            call WC3Poc_Say(p, WC3PocTitle[n] + " is ready. Claim it from Starter contracts.")
        else
            call WC3Poc_Say(p, WC3PocTitle[n] + ": " + detail)
        endif
    endif
    return ready
endfunction

function WC3Poc_Claim takes player p, integer i returns nothing
    local integer n = WC3PocActive[i]
    local integer bit = 1
    local integer k = n
    local integer gold = 0
    local integer lumber = 0
    if n == 0 or WC3Poc_Completed(i, n) or not WC3Poc_State(p, i, false) then
        call WC3Poc_State(p, i, true)
        return
    endif
    if n == 1 or n == 4 then
        if WC3PocVessel[i] == null or GetUnitTypeId(WC3PocVessel[i]) == 0 or GetWidgetLife(WC3PocVessel[i]) <= 0.405 or GetOwningPlayer(WC3PocVessel[i]) != p then
            call WC3Poc_Reset(i)
            call WC3Poc_Say(p, "Captain lost; route void. You may accept it again.")
            return
        endif
    endif
    loop
        exitwhen k <= 1
        set bit = bit * 2
        set k = k - 1
    endloop
    set WC3PocDone[i] = WC3PocDone[i] + bit
    call WC3Poc_Reset(i)
    set gold = WC3PocGoldPay[n]
    set lumber = WC3PocLumberPay[n]
    if WC3PocBonus[i] > 0 then
        set WC3PocBonus[i] = WC3PocBonus[i] - 1
        set lumber = lumber + 8
    endif
    if n == 3 then
        call SetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER) - WC3PocTarget[3])
    endif
    call SetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) + gold)
    if lumber > 0 then
        call SetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER) + lumber)
    endif
    call WC3Poc_Say(p, "Paid: " + WC3PocTitle[n] + ", +" + I2S(gold) + " gold and +" + I2S(lumber) + " lumber.")
endfunction

function WC3Poc_Remaining takes integer i returns integer
    local integer n = 1
    local integer remaining = 0
    loop
        exitwhen n > 5
        if not WC3Poc_Completed(i, n) then
            set remaining = remaining + 1
        endif
        set n = n + 1
    endloop
    return remaining
endfunction

function WC3Poc_Charter takes player p, integer i returns nothing
    local integer gold = GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD)
    local integer lumber = GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER)
    if WC3PocLicense[i] != 0 then
        call WC3Poc_Say(p, "Permit already purchased. Bonus claims remaining: " + I2S(WC3PocBonus[i]) + ".")
    elseif WC3Poc_Remaining(i) < 3 then
        call WC3Poc_Say(p, "The harbor office no longer sells permits this late in the board.")
    elseif gold < 35 or lumber < 15 then
        call WC3Poc_Say(p, "A warehouse permit costs 35 gold and 15 lumber. Nothing charged.")
    else
        set WC3PocLicense[i] = 1
        set WC3PocBonus[i] = 3
        call SetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD, gold - 35)
        call SetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER, lumber - 15)
        call WC3Poc_Say(p, "Warehouse permit purchased. Your next 3 eligible payouts each gain +8 lumber.")
    endif
endfunction

function WC3Poc_LedgerCancel takes player p, integer i returns nothing
    if WC3PocActive[i] != 0 then
        call WC3Poc_Reset(i)
        call WC3Poc_Say(p, "Contract abandoned. No resources charged.")
    else
        call WC3Poc_Say(p, "No active contract to abandon.")
    endif
endfunction

function WC3Poc_Chat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string cmd = GetEventPlayerChatString()
    local integer n = 1
    if cmd == "-hc" or cmd == "-hc help" then
        call WC3Poc_Help(p, i)
    elseif cmd == "-hc status" then
        call WC3Poc_State(p, i, true)
    elseif cmd == "-hc claim" then
        call WC3Poc_Claim(p, i)
    elseif cmd == "-hc charter" then
        call WC3Poc_Charter(p, i)
    elseif cmd == "-hc cancel" then
        call WC3Poc_LedgerCancel(p, i)
    else
        loop
            exitwhen n > 5
            if cmd == "-hc" + I2S(n) then
                call WC3Poc_Take(p, i, n)
                return
            endif
            set n = n + 1
        endloop
    endif
endfunction

function WC3Poc_Kill takes nothing returns nothing
    local unit killer = GetKillingUnit()
    local unit victim = GetTriggerUnit()
    local player owner = null
    local integer i = -1
    if killer != null and victim != null then
        set owner = GetOwningPlayer(killer)
        set i = GetPlayerId(owner)
        if i >= 0 and i < 12 and WC3PocActive[i] == 2 and WC3PocKills[i] < WC3PocTarget[2] and IsUnitEnemy(victim, owner) and not IsUnitType(victim, UNIT_TYPE_STRUCTURE) and not IsUnitIllusion(victim) then
            set WC3PocKills[i] = WC3PocKills[i] + 1
            if WC3PocKills[i] == WC3PocTarget[2] then
                call WC3Poc_Say(owner, "The watch is clear. Open Starter contracts to receive payment.")
            endif
        endif
    endif
    set killer = null
    set victim = null
endfunction

function WC3Poc_Tick takes nothing returns nothing
    local integer i = 0
    local integer n = 0
    local unit u = null
    local real x = 0.0
    local real y = 0.0
    local real dx = 0.0
    local real dy = 0.0
    local real step = 0.0
    local real radius = 0.0
    loop
        exitwhen i >= 12
        set n = WC3PocActive[i]
        if n == 1 or n == 4 then
            set u = WC3PocVessel[i]
            if u == null or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or GetOwningPlayer(u) != Player(i) then
                call WC3Poc_Reset(i)
                call WC3Poc_Say(Player(i), "Captain lost; route void. You may accept it again.")
            else
                set x = GetUnitX(u)
                set y = GetUnitY(u)
                set dx = x - WC3PocLastX[i]
                set dy = y - WC3PocLastY[i]
                set step = SquareRoot(dx * dx + dy * dy)
                if step > 650.0 and n == 4 and not WC3PocReady[i] then
                    // A discontinuity invalidates both legs. An earlier walk cannot validate a later jump.
                    set WC3PocTurned[i] = false
                    set WC3PocDistance[i] = 0.0
                elseif step <= 650.0 and not WC3PocReady[i] then
                    set WC3PocDistance[i] = WC3PocDistance[i] + step
                    if n == 1 and WC3PocDistance[i] >= I2R(WC3PocTarget[1]) then
                        set WC3PocReady[i] = true
                    elseif n == 4 then
                        set dx = x - WC3PocOriginX[i]
                        set dy = y - WC3PocOriginY[i]
                        set radius = SquareRoot(dx * dx + dy * dy)
                        if not WC3PocTurned[i] and radius >= I2R(WC3PocTarget[4]) and WC3PocDistance[i] >= I2R(WC3PocTarget[4]) then
                            set WC3PocTurned[i] = true
                            set WC3PocDistance[i] = 0.0
                            call WC3Poc_Say(Player(i), "Beacon sighted. Bring your captain back to the starting point.")
                        elseif WC3PocTurned[i] and radius <= 300.0 and WC3PocDistance[i] >= I2R(WC3PocTarget[4] - 300) then
                            set WC3PocReady[i] = true
                        endif
                    endif
                    if WC3PocReady[i] then
                        call WC3Poc_Say(Player(i), "Route complete. Open Starter contracts to receive payment.")
                    endif
                endif
                set WC3PocLastX[i] = x
                set WC3PocLastY[i] = y
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function WC3Poc_Intro takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call WC3Poc_Say(Player(i), "Use the captain's logbook to mark an approach. When you arrive, select a local contact to hear their story.")
        endif
        set i = i + 1
    endloop
    call DestroyTimer(GetExpiredTimer())
endfunction

function WC3Poc_Init takes nothing returns nothing
    local trigger chat = null
    local trigger deaths = null
    local trigger guide = null
    local integer i = 0
    if WC3PocStarted then
        return
    endif
    set WC3PocStarted = true
    call WC3Poc_PortsInit()
    call WC3Poc_MarketInit()
    call WC3Poc_WarehouseInit()
    call WC3Poc_NavalInit()
    call WC3Poc_PrizeInit()
    call WC3Poc_CrewInit()
    call WC3Poc_CrewPersonalInit()
    call WC3Poc_OfficeInit()
    call WC3Poc_InstitutionsInit()
    call WC3Poc_CivicInit()
    call WC3Poc_ExploreInit()
    call WC3Poc_ProgressInit()
    call WC3Poc_PoliticsInit()
    call WC3Poc_SovereigntyInit()
    call WC3Poc_ImportInit()
    call WC3Poc_HistoryInit()
    call WC3Poc_DispatchInit()
    call WC3Poc_FaithInit()
    call WC3Poc_CompanyInit()
    call WC3Poc_WatchInit()
    call WC3Poc_DoctrineInit()
    call WC3Poc_GazetteInit()
    call WC3Poc_RoutesInit()
    call WC3Poc_PanelInit()
    call WC3Poc_WorldServicesInit()
    call WC3Poc_RecoveryInit()
    call WC3Poc_RelicInit()
    call WC3Poc_DeedsInit()
    set chat = CreateTrigger()
    set guide = CreateTrigger()
    set deaths = CreateTrigger()
    // @HARBOR_CONTRACT_CATALOG@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-hc", false)
            call TriggerRegisterPlayerChatEvent(guide, Player(i), "-harbor", true)
            call TriggerRegisterPlayerChatEvent(guide, Player(i), "-harbor next", true)
            call TriggerRegisterPlayerChatEvent(guide, Player(i), "-logbook", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_Chat)
    call TriggerAddAction(guide, function WC3Poc_HarborGuide)
    set guide = null
    call TriggerRegisterAnyUnitEventBJ(deaths, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(deaths, function WC3Poc_Kill)
    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_Tick)
    call TimerStart(CreateTimer(), 6.0, false, function WC3Poc_Intro)
    set chat = null
    set deaths = null
endfunction
