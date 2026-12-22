// All survey berth corridors are checked against the packed water pathing.
function WC3Poc_SurveyStop takes integer course returns integer
    if course == 1 then
        return 5
    elseif course == 2 then
        return 8
    elseif course == 3 then
        return 11
    endif
    return 0
endfunction

function WC3Poc_SurveyNext takes integer i returns integer
    if WC3PocSurveyCourse[i] == 0 then
        return 0
    elseif WC3PocSurveyOutbound[i] then
        if WC3PocSurveyCourse[i] == 3 and not WC3PocSurveySecond[i] then
            return 2
        endif
        return 6
    endif
    return WC3Poc_SurveyStop(WC3PocSurveyCourse[i])
endfunction

function WC3Poc_SurveyHullValid takes player p, integer i, integer key, unit u returns boolean
    return key > i * 8 and key <= i * 8 + 6 and u != null and WC3PocShip[key] == u and WC3PocShipClass[key] == 2 and WC3PocShipVariant[key] == 5 and GetUnitTypeId(u) != 0 and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and not IsUnitLoaded(u) and not IsUnitHidden(u) and not WC3Poc_ShipAssigned(i, key, u)
endfunction

function WC3Poc_SurveyCancel takes integer i returns nothing
    set WC3PocSurveyCourse[i] = 0
    set WC3PocSurveyKey[i] = 0
    set WC3PocSurveyHull[i] = null
    set WC3PocSurveyOutbound[i] = false
    set WC3PocSurveySecond[i] = false
endfunction

function WC3Poc_SurveyGold takes player p, integer course returns integer
    local integer charge = 30
    if course == 2 then
        set charge = 50
    elseif course == 3 then
        set charge = 75
    endif
    if WC3Poc_CoastalHonor(p, 3, 6) then
        set charge = charge - 10
    endif
    return charge
endfunction

function WC3Poc_SurveyStart takes player p, integer i, integer course returns boolean
    local integer stop = WC3Poc_SurveyStop(course)
    local integer key = WC3PocShipSelected[i]
    local unit u = WC3PocShip[key]
    local integer study = 2
    local integer gold = WC3Poc_SurveyGold(p, course)
    local integer wood = 4
    if course == 2 then
        set study = 7
        set wood = 6
    elseif course == 3 then
        set study = 10
        set wood = 10
    endif
    if stop == 0 or WC3PocSurveyCourse[i] != 0 or WC3PocSurveyDone[i * 4 + course] then
        call WC3Poc_Say(p, "Choose a survey you have not completed, with no survey already active.")
    elseif not WC3PocBranchStudyDone[i * 32 + study] then
        call WC3Poc_Say(p, "Fund this institution first: " + WC3PocBranchStudyName[study] + " | " + WC3PocPortName[WC3PocBranchStudyPort[study]])
    elseif not WC3PocExploreCharted[i * 32 + 6] then
        call WC3Poc_Say(p, "Chart this harbor first: " + WC3PocPortName[6])
    elseif not WC3PocExploreCharted[i * 32 + stop] then
        call WC3Poc_Say(p, "Chart this harbor first: " + WC3PocPortName[stop])
    elseif course == 3 and (not WC3PocSurveyDone[i * 4 + 1] or not WC3PocSurveyDone[i * 4 + 2]) then
        call WC3Poc_Say(p, "Complete the Tayouan and Manila surveys before the three-berth circuit.")
    elseif course == 3 and not WC3PocExploreCharted[i * 32 + 2] then
        call WC3Poc_Say(p, "Chart this harbor first: " + WC3PocPortName[2])
    elseif course == 3 and not WC3Poc_PoliticalTradeOpen(p, 2) then
        call WC3Poc_Say(p, "Quanzhou must be open before you outfit the three-berth circuit.")
    elseif not WC3Poc_SurveyHullValid(p, i, key, u) or WC3Poc_ExactVesselPort(p, u) != 6 or not WC3Poc_PoliticalTradeOpen(p, 6) or not WC3Poc_PoliticalTradeOpen(p, stop) then
        call WC3Poc_Say(p, "Select your living, unassigned Ryukyu Signal Cutter at the Ryukyu berth. Both harbors must be open.")
    elseif not WC3Poc_StoryCost(p, gold, wood) then
        call WC3Poc_Say(p, "Cannot pay the listed survey outfit cost.")
    else
        set WC3PocSurveySerial[i] = WC3PocSurveySerial[i] + 1
        set WC3PocSurveyCourse[i] = course
        set WC3PocSurveyKey[i] = key
        set WC3PocSurveyHull[i] = u
        set WC3PocSurveyOutbound[i] = false
        set WC3PocSurveySecond[i] = false
        call WC3Poc_Say(p, "Survey outfitted. Sail that same cutter to the next berth and record arrival from the ship's coastal surveys.")
        set u = null
        return true
    endif
    set u = null
    return false
endfunction

function WC3Poc_SurveyCheck takes player p, integer i returns boolean
    local integer course = WC3PocSurveyCourse[i]
    local integer next = WC3Poc_SurveyNext(i)
    local integer key = WC3PocSurveyKey[i]
    local unit u = WC3PocSurveyHull[i]
    if next == 0 then
        call WC3Poc_Say(p, "No survey is underway. Select your Ryukyu Signal Cutter and open its coastal surveys to choose a circuit.")
    elseif not WC3Poc_SurveyHullValid(p, i, key, u) or WC3Poc_ExactVesselPort(p, u) != next or not WC3Poc_PoliticalTradeOpen(p, next) then
        call WC3Poc_Say(p, "The same unassigned cutter must reach this open berth: " + WC3PocPortName[next] + ".")
    elseif not WC3PocSurveyOutbound[i] then
        set WC3PocSurveyOutbound[i] = true
        if course == 3 then
            call WC3Poc_Say(p, "Nagasaki survey recorded. Continue with the same cutter to Quanzhou.")
        else
            call WC3Poc_Say(p, "Outer survey recorded. Sail this cutter back to Ryukyu and check again.")
        endif
        set u = null
        return true
    elseif course == 3 and not WC3PocSurveySecond[i] then
        set WC3PocSurveySecond[i] = true
        call WC3Poc_Say(p, "Quanzhou survey recorded. Return to Ryukyu in the same cutter to register the circuit.")
        set u = null
        return true
    else
        set WC3PocSurveyDone[i * 4 + course] = true
        call WC3Poc_SurveyCancel(i)
        // Use the same bounded exact-hull navigation service as escort work.
        call WC3Poc_ConvoyService(p, key, u)
        if course == 3 then
            call WC3Poc_ConvoyService(p, key, u)
            call WC3Poc_Say(p, "Three-berth survey registered. This cutter earned 2 navigation services; no trust or gold was awarded.")
        else
            call WC3Poc_Say(p, "Survey registered. This cutter earned 1 navigation service; no freight, trust or gold was awarded.")
        endif
        set u = null
        return true
    endif
    set u = null
    return false
endfunction

function WC3Poc_SurveyBoard takes player p, integer i returns nothing
    local integer next = WC3Poc_SurveyNext(i)
    if next > 0 then
        call WC3Poc_Say(p, "Survey next berth: " + WC3PocPortName[next] + ". Use the signal cutter's survey controls to mark the berth and record arrival.")
        call WC3Poc_Say(p, "Choose Abandon the survey to end the order. Outfit costs are not refunded.")
    else
        call WC3Poc_Say(p, "Ryukyu surveys require a commissioned Signal Cutter and both harbors already charted.")
        if not WC3PocSurveyDone[i * 4 + 1] then
            call WC3Poc_Say(p, "-chart survey 1: Tayouan and return; Coastal Signal Schools. Gold: " + I2S(WC3Poc_SurveyGold(p, 1)) + " / 4 lumber.")
        endif
        if not WC3PocSurveyDone[i * 4 + 2] then
            call WC3Poc_Say(p, "-chart survey 2: Manila and return; Ryukyu Relay Office. Gold: " + I2S(WC3Poc_SurveyGold(p, 2)) + " / 6 lumber.")
        endif
        if not WC3PocSurveyDone[i * 4 + 3] then
            call WC3Poc_Say(p, "Advanced circuit: Ryukyu, Nagasaki, Quanzhou and back. Requires the Nagasaki Sail Survey Desk and both earlier circuits.")
        else
            call WC3Poc_Say(p, "All 3 survey circuits have been registered.")
        endif
    endif
endfunction
