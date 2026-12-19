function WC3Poc_CompanyName takes integer role returns string
    if role == 1 then
        return "Harbor Guard"
    endif
    return "Coastal Bowman"
endfunction

function WC3Poc_CompanyHire takes player p, integer role returns nothing
    local integer i = GetPlayerId(p)
    local integer port = WC3Poc_LocalPort(p)
    local integer n = 1
    local integer key = 0
    local integer gold = 45
    local integer lumber = 9
    local integer raw = 'hfoo'
    local unit u = null
    if port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) or WC3PocPortRespect[i * 32 + port] < 2 then
        call WC3Poc_Say(p, "Recruit from a friendly or neutral harbor with 2 local trust.")
        return
    endif
    loop
        exitwhen n > WC3PocCrewCount
        exitwhen WC3PocCrewPort[n] == port
        set n = n + 1
    endloop
    if n > WC3PocCrewCount then
        call WC3Poc_Say(p, "Muster companies at Guangzhou, Quanzhou, Ryukyu or Manila.")
        return
    endif
    set key = i * 8 + 1
    loop
        exitwhen key > i * 8 + 4
        exitwhen not WC3Poc_CrewAlive(WC3PocCompanyUnit[key], p)
        set key = key + 1
    endloop
    if key > i * 8 + 4 then
        call WC3Poc_Say(p, "You already command 4 companies.")
        return
    endif
    if role == 2 then
        set raw = 'earc'
        set gold = 60
        set lumber = 12
    endif
    if not WC3Poc_StoryCost(p, gold, lumber) then
        call WC3Poc_Say(p, "Muster needs " + I2S(gold) + " gold and " + I2S(lumber) + " lumber.")
        return
    endif
    set u = WC3PocCompanyUnit[key]
    if u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
        call SetUnitMoveSpeed(u, WC3PocCompanySpeed[key])
        set WC3PocCompanyRations[key] = 0
        call WC3Poc_DoctrineLandApply(i, key)
    endif
    set u = CreateUnit(p, raw, WC3PocCrewLandX[n], WC3PocCrewLandY[n], 270.0)
    if u == null then
        call WC3Poc_StoryCost(p, -gold, -lumber)
        call WC3Poc_Say(p, "Company did not muster. Payment refunded.")
    else
        set WC3PocCompanyUnit[key] = u
        set WC3PocCompanyRole[key] = role
        set WC3PocCompanySpeed[key] = GetUnitMoveSpeed(u)
        set WC3PocCompanyLaunchArmor[key] = BlzGetUnitArmor(u)
        set WC3PocCompanyLaunchDamage[key] = BlzGetUnitBaseDamage(u, 0)
        set WC3PocCompanyRations[key] = 5
        call WC3Poc_DoctrineLandApply(i, key)
        call BlzSetUnitName(u, WC3Poc_CompanyName(role) + " " + I2S(key - i * 8))
        call WC3Poc_Say(p, "Mustered " + GetUnitName(u) + " with 5 rations. The company consumes 1 ration each minute.")
    endif
    set u = null
endfunction

function WC3Poc_CompanySupply takes player p, integer key returns nothing
    local unit u = WC3PocCompanyUnit[key]
    local integer i = GetPlayerId(p)
    local integer port = 0
    local integer stock = 0
    if WC3Poc_CrewAlive(u, p) then
        set port = WC3Poc_FindPort(p, u)
    endif
    set stock = port * 16 + 1
    if port == 0 or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Bring that living company to an open harbor.")
    elseif WC3PocCompanyRations[key] > 5 then
        call WC3Poc_Say(p, "The company can buy another 5 rations when it has 5 or fewer left.")
    elseif WC3PocMarketOffer[stock] < 1 then
        call WC3Poc_Say(p, "The harbor is out of rice.")
    elseif not WC3Poc_StoryCost(p, WC3Poc_BuyPrice(i, port, stock), 0) then
        call WC3Poc_Say(p, "Not enough gold for 1 lot of rice.")
    else
        set WC3PocMarketOffer[stock] = WC3PocMarketOffer[stock] - 1
        if WC3PocCompanyRations[key] == 0 then
            call SetUnitMoveSpeed(u, WC3PocCompanySpeed[key])
        endif
        set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] + 5
        call WC3Poc_DoctrineLandApply(i, key)
        call WC3Poc_Say(p, "Rations bought: " + I2S(WC3PocCompanyRations[key]) + " rations remain.")
    endif
    set u = null
endfunction

function WC3Poc_CompanyMinute takes nothing returns nothing
    local integer i = 0
    local integer n = 0
    local integer key = 0
    local unit u = null
    loop
        exitwhen i >= 12
        set n = 1
        loop
            exitwhen n > 4
            set key = i * 8 + n
            set u = WC3PocCompanyUnit[key]
            if u != null then
                if not WC3Poc_CrewAlive(u, Player(i)) then
                    if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
                        call SetUnitMoveSpeed(u, WC3PocCompanySpeed[key])
                        set WC3PocCompanyRations[key] = 0
                        call WC3Poc_DoctrineLandApply(i, key)
                    endif
                    set WC3PocCompanyUnit[key] = null
                    set WC3PocCompanyRations[key] = 0
                elseif WC3PocCompanyRations[key] > 0 then
                    set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - 1
                    if WC3PocCompanyRations[key] == 0 then
                        call SetUnitMoveSpeed(u, WC3PocCompanySpeed[key] * 0.80)
                        call WC3Poc_DoctrineLandApply(i, key)
                        call WC3Poc_Say(Player(i), GetUnitName(u) + " is out of rice and moving 20% slower.")
                    endif
                endif
            endif
            set n = n + 1
        endloop
        set i = i + 1
    endloop
    set u = null
endfunction

function WC3Poc_CompanyWarOrder takes player p, integer key, boolean assault returns nothing
    local integer i = GetPlayerId(p)
    local integer faction = WC3PocAllegiance[i]
    local integer rival = WC3PocCoastalWar[faction]
    local integer port = 0
    local integer round = WC3PocCouncilRounds + 1
    local unit u = WC3PocCompanyUnit[key]
    if faction != 0 and rival != 0 and WC3PocCoastalWar[rival] == faction and WC3Poc_CrewAlive(u, p) then
        set port = WC3Poc_FindPort(p, u)
    endif
    if port == 0 or WC3PocCompanyRations[key] < 3 then
        call WC3Poc_Say(p, "War orders require a local commissioned company with at least 3 rations and an active coastal war.")
    elseif assault then
        if WC3PocFactionCampaignGoal[faction] != port or WC3PocPoliticalOwner[port] != rival then
            call WC3Poc_Say(p, "Your faction has no offensive objective at this port.")
        elseif WC3PocPoliticalSortieRound[port] == round or WC3PocFrontSupportRound[faction] == round or WC3PocPoliticalPressure[port] >= 8 then
            call WC3Poc_Say(p, "No additional assault is available before council review.")
        else
            set WC3PocPoliticalSortieRound[port] = round
            set WC3PocPoliticalPressure[port] = IMinBJ(8, WC3PocPoliticalPressure[port] + 2)
            set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - 2
            call WC3Poc_Say(p, "Company secured the harbor road for 2 rations. Only the next council review can change trade control.")
        endif
    elseif WC3PocFactionCampaignGoal[rival] != port or WC3PocPoliticalOwner[port] != faction then
        call WC3Poc_Say(p, "Relief is only available at a friendly harbor under a rival campaign.")
    elseif WC3PocPoliticalReliefRound[port] == round or WC3PocPoliticalPressure[port] <= 0 then
        call WC3Poc_Say(p, "No further relief is needed or available before council review.")
    else
        set WC3PocPoliticalReliefRound[port] = round
        set WC3PocPoliticalPressure[port] = IMaxBJ(0, WC3PocPoliticalPressure[port] - 3)
        set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - 2
        call WC3Poc_Say(p, "Company delivered relief for 2 rations. Rival pressure fell, but the campaign continues.")
    endif
    set u = null
endfunction

function WC3Poc_CompanyFrontSupport takes player p, integer key returns boolean
    local integer i = GetPlayerId(p)
    local integer f = WC3PocAllegiance[i]
    local integer rival = WC3PocCoastalWar[f]
    local integer port = WC3PocFactionCampaignGoal[f]
    local integer round = WC3PocCouncilRounds + 1
    local unit u = WC3PocCompanyUnit[key]
    if key / 8 != i or f == 0 or rival == 0 or port == 0 or WC3PocCoastalWar[rival] != f or WC3PocPoliticalOwner[port] != rival or WC3PocFrontStage[f] != 2 or WC3PocFrontSupportRound[f] == round or WC3PocPoliticalSortieRound[port] == round or WC3PocCompanyRations[key] < 4 or not WC3Poc_OperatingCompany(key, u, f, port) then
        set u = null
        return false
    endif
    set WC3PocFrontSupportKey[f] = key
    set WC3PocFrontSupportUnit[f] = u
    set WC3PocFrontSupportRound[f] = round
    set WC3PocCompanyRations[key] = WC3PocCompanyRations[key] - 2
    set u = null
    return true
endfunction

function WC3Poc_CompanyConvoy takes player p, integer i returns nothing
    local integer faction = WC3PocAllegiance[i]
    local integer seat = WC3PocFactionSeat[faction]
    local integer dispatch = WC3PocDispatchActive[i]
    local integer reserved = 0
    local integer cargo = i * 16 + 1
    local unit carrier = WC3PocCarrier[i]
    if dispatch != 0 and WC3PocDispatchGood[dispatch] == 1 then
        set reserved = WC3PocDispatchLots[dispatch]
    endif
    if faction == 0 or seat == 0 or WC3PocPoliticalOwner[seat] != faction or WC3PocCoastalWar[faction] == 0 or WC3Poc_WarObjective(faction) != WC3PocFactionCampaignGoal[faction] or WC3PocFactionCampaignGoal[faction] == 0 then
        call WC3Poc_Say(p, "Your commission has no active offensive campaign to supply.")
    elseif WC3PocFactionSupplyReserve[faction] >= 3 then
        call WC3Poc_Say(p, "The campaign reserve is full.")
    elseif WC3PocCargo[cargo] <= reserved or WC3PocCargoUsed[i] <= 0 or carrier == null or WC3Poc_FindPortMatching(p, carrier, seat) != seat then
        call WC3Poc_Say(p, "Bring your exact cargo carrier and 1 unreserved rice lot to " + WC3PocPortName[seat] + ".")
    else
        call WC3Poc_LotUseRange(p, i, 1, reserved, 1, 0, 0)
        set WC3PocCargo[cargo] = WC3PocCargo[cargo] - 1
        set WC3PocCargoUsed[i] = WC3PocCargoUsed[i] - 1
        if WC3PocCargoUsed[i] == 0 then
            set WC3PocCarrier[i] = null
        endif
        set WC3PocFactionSupplyReserve[faction] = WC3PocFactionSupplyReserve[faction] + 1
        call WC3Poc_Say(p, "Donated 1 lot of rice to the campaign reserve. No trade or freight rewards apply.")
    endif
    set carrier = null
endfunction

function WC3Poc_CompanyChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer n = 1
    local integer key = 0
    local string cmd = GetEventPlayerChatString()
    if cmd == "-company" then
        call WC3Poc_Say(p, "Land companies: -company guard (45 gold/9 lumber), -company bow (60 gold/12 lumber), -company supply N (1 local rice lot). Wartime: -company assault N / relief N (2 rations).")
        loop
            exitwhen n > 4
            set key = i * 8 + n
            if WC3Poc_CrewAlive(WC3PocCompanyUnit[key], p) then
                call WC3Poc_Say(p, I2S(n) + ". " + WC3Poc_CompanyName(WC3PocCompanyRole[key]) + " | " + I2S(WC3PocCompanyRations[key]) + " rations.")
            endif
            set n = n + 1
        endloop
        call WC3Poc_Say(p, "Contested inland post: -company reinforce N (4 rations required; spends 2). -route front marks the target.")
    elseif cmd == "-company guard" then
        call WC3Poc_CompanyHire(p, 1)
    elseif cmd == "-company bow" then
        call WC3Poc_CompanyHire(p, 2)
    elseif cmd == "-company convoy" then
        call WC3Poc_CompanyConvoy(p, i)
    else
        loop
            exitwhen n > 4
            if cmd == "-company supply " + I2S(n) then
                call WC3Poc_CompanySupply(p, i * 8 + n)
                exitwhen true
            elseif cmd == "-company assault " + I2S(n) then
                call WC3Poc_CompanyWarOrder(p, i * 8 + n, true)
                exitwhen true
            elseif cmd == "-company reinforce " + I2S(n) then
                if WC3Poc_CompanyFrontSupport(p, i * 8 + n) then
                    call WC3Poc_Say(p, "Reinforcements pledged for 2 rations. Keep that company at the contested inland post until the next council review.")
                else
                    call WC3Poc_Say(p, "Reinforcements require your active offensive front, the exact company at the post and 4 rations. Only one order per review.")
                endif
                exitwhen true
            elseif cmd == "-company relief " + I2S(n) then
                call WC3Poc_CompanyWarOrder(p, i * 8 + n, false)
                exitwhen true
            endif
            set n = n + 1
        endloop
    endif
    set p = null
endfunction

function WC3Poc_CompanyInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-company", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_CompanyChat)
    call TimerStart(CreateTimer(), 60.0, true, function WC3Poc_CompanyMinute)
    set chat = null
endfunction
