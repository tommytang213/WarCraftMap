function WC3Poc_BranchStudyPrice takes integer n, integer year returns integer
    local integer early = IMaxBJ(0, WC3PocBranchStudyYear[n] - year)
    return WC3PocBranchStudyGold[n] + early * WC3PocBranchStudyEarlyPremium[n]
endfunction

function WC3Poc_BranchStudyReady takes integer i, integer variant returns boolean
    local integer n = WC3PocBranchStudyForCompany[variant]
    return n > 0 and WC3PocBranchStudyDone[i * 32 + n]
endfunction

// Shared, read-only eligibility. Funding separately checks the actual debit.
function WC3Poc_BranchStudyBlock takes player p, integer i, integer n, integer year returns integer
    local integer port = 0
    local integer prior = 0
    if n < 1 or n > WC3PocBranchStudyCount then
        return 7
    endif
    set port = WC3PocBranchStudyPort[n]
    set prior = WC3PocBranchStudyRequires[n]
    if WC3PocBranchStudyDone[i * 32 + n] then
        return 1
    elseif year < 1591 or year < WC3PocBranchStudyYear[n] - 10 then
        return 2
    elseif WC3PocResearchStage[i] < WC3PocBranchStudyStudy[n] then
        return 3
    elseif prior > 0 and not WC3PocBranchStudyDone[i * 32 + prior] then
        return 4
    elseif WC3PocPortRespect[i * 32 + port] < WC3PocBranchStudyTrust[n] then
        return 5
    elseif not WC3Poc_PoliticalTradeOpen(p, port) then
        return 6
    endif
    return 0
endfunction

// Local public bursaries are distinct from personal faith relief.
function WC3Poc_SchoolFundSite takes integer i, integer port returns boolean
    return port > 0 and WC3PocFaithCivicGrant[i] and WC3Poc_CommonwealthGoverns(i, port) and WC3Poc_PoliticalTradeOpen(Player(i), port) and WC3PocCivicSchool[port] > 0 and WC3PocOfficeCaptain[port] == i + 1 and WC3Poc_OfficeOnDuty(port) > 0 and WC3PocPoliticalPressure[port] < 5 and WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds and WC3PocFaithShare[port * 4 + 1] > 0 and WC3PocFaithShare[port * 4 + 2] > 0
endfunction

function WC3Poc_SchoolFundAvailable takes integer port returns boolean
    local integer donor = WC3PocSchoolFundDonor[port]
    return donor > 0 and WC3PocSchoolFundUntil[port] > WC3PocCouncilRounds and WC3PocSchoolFundOffice[port] == WC3PocOfficeTurnover[port] and WC3Poc_SchoolFundSite(donor - 1, port)
endfunction

function WC3Poc_SchoolFundOffer takes integer i, integer port returns boolean
    local integer n = 1
    if not WC3Poc_SchoolFundSite(i, port) or WC3PocCommonwealthTreasury[i] < 9 or WC3Poc_SchoolFundAvailable(port) then
        return false
    endif
    // A sovereign has already completed the original civic tiers. Show
    // funding only if the sovereign has an eligible specialist path here.
    loop
        exitwhen n > WC3PocBranchStudyCount
        if WC3PocBranchStudyPort[n] == port and WC3Poc_BranchStudyBlock(Player(i), i, n, udg_Date[0]) == 0 then
            return true
        endif
        set n = n + 1
    endloop
    return false
endfunction

function WC3Poc_SchoolFundOpen takes player p, integer i, integer port returns boolean
    if GetPlayerId(p) != i or not WC3Poc_SchoolFundOffer(i, port) then
        return false
    endif
    set WC3PocCommonwealthTreasury[i] = WC3PocCommonwealthTreasury[i] - 9
    set WC3PocSchoolFundDonor[port] = i + 1
    set WC3PocSchoolFundUntil[port] = WC3PocCouncilRounds + 12
    set WC3PocSchoolFundOffice[port] = WC3PocOfficeTurnover[port]
    call WC3Poc_Say(p, "Open School Fund paid from public treasury. One local tuition scholarship is available for 12 rounds.")
    return true
endfunction

function WC3Poc_SchoolFundCredit takes player p, integer port returns integer
    if WC3Poc_SchoolFundAvailable(port) and WC3Poc_PoliticalTradeOpen(p, port) then
        return 9
    endif
    return 0
endfunction

function WC3Poc_BranchStudyLocalPrice takes player p, integer n, integer year returns integer
    return IMaxBJ(1, WC3Poc_BranchStudyPrice(n, year) - WC3Poc_SchoolFundCredit(p, WC3PocBranchStudyPort[n]))
endfunction

function WC3Poc_BranchStudyStatus takes player p, integer i, integer n, integer year returns string
    local integer block = WC3Poc_BranchStudyBlock(p, i, n, year)
    if block == 1 then
        return " [funded]"
    elseif block == 2 then
        return " [opens in " + I2S(IMaxBJ(1591, WC3PocBranchStudyYear[n] - 10)) + "]"
    elseif block == 3 then
        return " [needs civic tier " + I2S(WC3PocBranchStudyStudy[n]) + "]"
    elseif block == 4 then
        return " [needs " + WC3PocBranchStudyName[WC3PocBranchStudyRequires[n]] + "]"
    elseif block == 5 then
        return " [local trust short]"
    elseif block == 6 then
        return " [school closed to you]"
    elseif block == 0 then
        return " [eligible at school; tuition required]"
    endif
    return ""
endfunction

function WC3Poc_BranchStudyEffects takes player p, integer n returns nothing
    local integer company = WC3PocBranchStudyCompany[n]
    local integer freight = WC3PocBranchStudyTrade[n]
    if company > 0 then
        call WC3Poc_Say(p, "Enables hiring eligibility: " + WC3PocCompanyOfferName[company] + ". Ask the muster officer at its recruiting port about sponsor and rank requirements.")
    elseif freight > 0 then
        call WC3Poc_Say(p, "Enables this licensed freight: " + WC3PocDispatchTitle[freight] + ". Speak to the wharf clerk at the departure harbor to book.")
    endif
    if n == 2 then
        call WC3Poc_Say(p, "Also required for the Ryukyu Signal Cutter at the Ryukyu shipyard and the fast-sail fitting at merchant shipyards.")
    elseif n == 5 then
        call WC3Poc_Say(p, "Also required to deepen a merchant hold at the Manila shipyard.")
    elseif n == 6 then
        call WC3Poc_Say(p, "Also enables ration issues from surplus campaign reserves at an active inland front.")
    elseif n == 7 then
        call WC3Poc_Say(p, "Also required to commission the Hangzhou Guardship at the Hangzhou shipyard.")
    elseif n == 10 then
        call WC3Poc_Say(p, "Also licenses the advanced three-berth survey, after both earlier circuits.")
    endif
endfunction

function WC3Poc_StudyBranch takes player p, integer port, integer n returns nothing
    local integer i = GetPlayerId(p)
    local integer block = 0
    local integer year = udg_Date[0]
    local integer gold = 0
    if n < 1 or n > WC3PocBranchStudyCount then
        return
    endif
    set block = WC3Poc_BranchStudyBlock(p, i, n, year)
    if block == 1 then
        call WC3Poc_Say(p, "You already funded this specialist institution.")
    elseif port != WC3PocBranchStudyPort[n] or block == 6 or not WC3Poc_SchoolVisitReady(p, i, port) then
        call WC3Poc_Say(p, "Use the listed school in an open harbor.")
    elseif block != 0 then
        call WC3Poc_Say(p, "Fund the listed prerequisites and earn local trust. Specialist research is available up to 10 years early.")
    else
        set gold = WC3Poc_BranchStudyLocalPrice(p, n, year)
        if WC3Poc_StoryCost(p, gold, WC3PocBranchStudyLumber[n]) then
            if gold < WC3Poc_BranchStudyPrice(n, year) then
                set WC3PocSchoolFundDonor[port] = 0
                call WC3Poc_Say(p, "The local school scholarship covered part of your tuition.")
            endif
            set WC3PocBranchStudyDone[i * 32 + n] = true
            if WC3PocBranchStudyTrade[n] > 0 then
                call WC3Poc_Say(p, "Specialist institution funded: " + WC3PocBranchStudyName[n] + ". Ask at the wharf about licensed freight.")
            else
                call WC3Poc_Say(p, "Specialist institution funded: " + WC3PocBranchStudyName[n] + ". Visit the local muster ground to review the new company.")
            endif
        else
            call WC3Poc_Say(p, "Institution tuition: " + I2S(gold) + " gold / " + I2S(WC3PocBranchStudyLumber[n]) + " lumber.")
        endif
    endif
endfunction

function WC3Poc_BranchStudyBoard takes player p returns nothing
    local integer n = 1
    local integer i = GetPlayerId(p)
    local integer year = IMaxBJ(1591, udg_Date[0])
    local string status = ""
    call WC3Poc_Say(p, "Specialist research: use -civic research N at its listed school. Early tuition increases before the preferred year.")
    call WC3Poc_Say(p, "Use -civic inspect N to preview what an institution unlocks without paying.")
    loop
        exitwhen n > WC3PocBranchStudyCount
        set status = WC3Poc_BranchStudyStatus(p, i, n, udg_Date[0])
        call WC3Poc_Say(p, I2S(n) + ". " + WC3PocBranchStudyName[n] + status + " | " + WC3PocPortName[WC3PocBranchStudyPort[n]] + " | preferred year / school tier / trust: " + I2S(WC3PocBranchStudyYear[n]) + "/" + I2S(WC3PocBranchStudyStudy[n]) + "/" + I2S(WC3PocBranchStudyTrust[n]))
        if WC3PocBranchStudyRequires[n] > 0 then
            call WC3Poc_Say(p, "Prerequisite institution: " + WC3PocBranchStudyName[WC3PocBranchStudyRequires[n]])
        endif
        call WC3Poc_Say(p, "Current gold / lumber tuition: " + I2S(WC3Poc_BranchStudyLocalPrice(p, n, year)) + "/" + I2S(WC3PocBranchStudyLumber[n]))
        set n = n + 1
    endloop
endfunction

function WC3Poc_BranchStudyInspect takes player p, integer n returns nothing
    local integer i = GetPlayerId(p)
    if n < 1 or n > WC3PocBranchStudyCount then
        call WC3Poc_Say(p, "Choose an institution to inspect at its local school.")
        return
    endif
    call WC3Poc_Say(p, WC3PocBranchStudyName[n] + " | " + WC3PocPortName[WC3PocBranchStudyPort[n]] + WC3Poc_BranchStudyStatus(p, i, n, udg_Date[0]))
    call WC3Poc_BranchStudyEffects(p, n)
endfunction

function WC3Poc_InstitutionsInit takes nothing returns nothing
    // @BRANCH_RESEARCH@
endfunction
