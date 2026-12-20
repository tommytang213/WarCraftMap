function WC3Poc_BranchStudyPrice takes integer n, integer year returns integer
    local integer early = IMaxBJ(0, WC3PocBranchStudyYear[n] - year)
    return WC3PocBranchStudyGold[n] + early * WC3PocBranchStudyEarlyPremium[n]
endfunction

function WC3Poc_BranchStudyReady takes integer i, integer variant returns boolean
    local integer n = WC3PocBranchStudyForCompany[variant]
    return n > 0 and WC3PocBranchStudyDone[i * 32 + n]
endfunction

function WC3Poc_StudyBranch takes player p, integer port, integer n returns nothing
    local integer i = GetPlayerId(p)
    local integer requires = 0
    local integer year = udg_Date[0]
    local integer gold = 0
    if n < 1 or n > WC3PocBranchStudyCount then
        return
    endif
    set requires = WC3PocBranchStudyRequires[n]
    if WC3PocBranchStudyDone[i * 32 + n] then
        call WC3Poc_Say(p, "You already funded this specialist institution.")
    elseif port != WC3PocBranchStudyPort[n] or not WC3Poc_PoliticalTradeOpen(p, port) then
        call WC3Poc_Say(p, "Use the listed school in an open harbor.")
    elseif year < 1591 or year < WC3PocBranchStudyYear[n] - 10 or WC3PocResearchStage[i] < WC3PocBranchStudyStudy[n] or WC3PocPortRespect[i * 32 + port] < WC3PocBranchStudyTrust[n] or (requires > 0 and not WC3PocBranchStudyDone[i * 32 + requires]) then
        call WC3Poc_Say(p, "Fund the listed prerequisites and earn local trust. Specialist research is available up to 10 years early.")
    else
        set gold = WC3Poc_BranchStudyPrice(n, year)
        if WC3Poc_StoryCost(p, gold, WC3PocBranchStudyLumber[n]) then
            set WC3PocBranchStudyDone[i * 32 + n] = true
            if WC3PocBranchStudyTrade[n] > 0 then
                call WC3Poc_Say(p, "Specialist institution funded: " + WC3PocBranchStudyName[n] + ". See -dispatch for licensed freight.")
            else
                call WC3Poc_Say(p, "Specialist institution funded: " + WC3PocBranchStudyName[n] + ". See -company roster for the unlocked company.")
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
    loop
        exitwhen n > WC3PocBranchStudyCount
        set status = ""
        if WC3PocBranchStudyDone[i * 32 + n] then
            set status = " [funded]"
        endif
        call WC3Poc_Say(p, I2S(n) + ". " + WC3PocBranchStudyName[n] + status + " | " + WC3PocPortName[WC3PocBranchStudyPort[n]] + " | preferred year / school tier / trust: " + I2S(WC3PocBranchStudyYear[n]) + "/" + I2S(WC3PocBranchStudyStudy[n]) + "/" + I2S(WC3PocBranchStudyTrust[n]))
        if WC3PocBranchStudyRequires[n] > 0 then
            call WC3Poc_Say(p, "Prerequisite institution: " + WC3PocBranchStudyName[WC3PocBranchStudyRequires[n]])
        endif
        call WC3Poc_Say(p, "Current gold / lumber tuition: " + I2S(WC3Poc_BranchStudyPrice(n, year)) + "/" + I2S(WC3PocBranchStudyLumber[n]))
        set n = n + 1
    endloop
endfunction

function WC3Poc_InstitutionsInit takes nothing returns nothing
    // @BRANCH_RESEARCH@
endfunction
