function WC3Poc_OfficeEffective takes integer port returns integer
    local integer captain = WC3PocOfficeCaptain[port]
    local integer crew = WC3PocOfficeCompanion[port]
    local integer key = (captain - 1) * 8 + crew
    if captain <= 0 or crew <= 0 or WC3PocSteward[port] != captain then
        return 0
    endif
    if WC3PocOfficeAtPort[key] != port or not WC3Poc_CrewAlive(WC3PocCrewUnit[key], Player(captain - 1)) or not WC3Poc_PoliticalTradeOpen(Player(captain - 1), port) then
        return 0
    endif
    return crew
endfunction

function WC3Poc_OfficeAppoint takes player p, integer port, integer crew returns boolean
    local integer i = GetPlayerId(p)
    local integer key = i * 8 + crew
    local unit u = null
    if port <= 0 or crew <= 0 or crew > WC3PocCrewCount or WC3PocSteward[port] != i + 1 or WC3PocOfficeAtPort[key] != 0 or WC3PocGovernance[crew] < 2 or WC3PocCrewTrust[key] < 3 or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    set u = WC3PocCrewUnit[key]
    if not WC3Poc_CrewAlive(u, p) or WC3Poc_FindPortMatching(p, u, port) != port or not WC3Poc_StoryCost(p, 20, 0) then
        set u = null
        return false
    endif
    call WC3Poc_OfficeVacate(port)
    set WC3PocOfficeCaptain[port] = i + 1
    set WC3PocOfficeCompanion[port] = crew
    set WC3PocOfficeAtPort[key] = port
    set WC3PocOfficeTurnover[port] = WC3PocOfficeTurnover[port] + 1
    set WC3PocOfficeSince[port] = WC3PocCouncilRounds
    set u = null
    return true
endfunction

function WC3Poc_OfficeRelease takes player p, integer port returns nothing
    local integer i = GetPlayerId(p)
    if port > 0 and WC3PocOfficeCaptain[port] == i + 1 and WC3PocSteward[port] == i + 1 then
        call WC3Poc_OfficeVacate(port)
        call WC3Poc_Say(p, "The resident resumes office. You retain the charter.")
    endif
endfunction

// The resident keeps routine administration while the appointee sails.
function WC3Poc_OfficeOnDuty takes integer port returns integer
    local integer crew = WC3Poc_OfficeEffective(port)
    local integer i = WC3PocOfficeCaptain[port] - 1
    if crew <= 0 or WC3Poc_FindPortMatching(Player(i), WC3PocCrewUnit[i * 8 + crew], port) != port then
        return 0
    endif
    return crew
endfunction

function WC3Poc_OfficeStock takes integer port, integer output, integer cap, integer stock returns integer
    local integer role = WC3PocOfficeSpecialty[WC3Poc_OfficeOnDuty(port)]
    if stock + output < cap and role == 2 then
        return output + 1
    endif
    return output
endfunction

function WC3Poc_OfficeRevenue takes integer port, integer stock, integer cap, integer credits returns integer
    if stock < cap and WC3PocOfficeSpecialty[WC3Poc_OfficeOnDuty(port)] == 1 then
        return credits + 1
    endif
    return credits
endfunction

function WC3Poc_OfficeReserve takes integer port, integer credits returns integer
    local integer rice = port * 16 + 1
    if credits >= 2 and WC3PocOfficeSpecialty[WC3Poc_OfficeOnDuty(port)] == 3 and WC3PocMarketOffer[rice] < WC3PocOfferCap[rice] then
        set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] + 1
        return credits - 2
    endif
    return credits
endfunction

function WC3Poc_OfficeBoard takes player p, integer port returns nothing
    local integer crew = WC3Poc_OfficeEffective(port)
    local integer cap = WC3PocOfficeCaptain[port]
    local unit actor = null
    call WC3Poc_Say(p, "Resident: " + WC3PocDeputyName[port] + " | " + WC3PocOfficeTitle[port] + " | " + WC3PocPortName[port])
    if crew == 0 then
        call WC3Poc_Say(p, "The resident handles routine administration; no companion bonus is active.")
    else
        set actor = WC3PocCrewUnit[(cap - 1) * 8 + crew]
        call WC3Poc_Say(p, "Appointed: " + GetHeroProperName(actor) + " | governance " + I2S(WC3PocGovernance[crew]) + " | trust " + I2S(WC3PocCrewTrust[(cap - 1) * 8 + crew]))
        if WC3Poc_FindPortMatching(Player(cap - 1), actor, port) == port then
            call WC3Poc_Say(p, "The companion is at this harbor.")
        else
            call WC3Poc_Say(p, "The companion is travelling. The resident acts as deputy without the companion bonus until they return.")
        endif
        if WC3PocOfficeSpecialty[crew] == 1 then
            call WC3Poc_Say(p, "Tradecraft: +1 gold on a production round with room in the market.")
        elseif WC3PocOfficeSpecialty[crew] == 2 then
            call WC3Poc_Say(p, "Engineering: +1 local good when working stores can take it.")
        else
            call WC3Poc_Say(p, "Supply: buy 1 Rice lot for the local market from 2 gold of each working round, only when stores have room.")
        endif
    endif
    call WC3Poc_Say(p, "Stewards can appoint a trusted local companion: -civic appoint <1-4>. Use -civic release to restore the resident.")
    set actor = null
endfunction

function WC3Poc_OfficeInit takes nothing returns nothing
    // @OFFICE_CATALOG@
endfunction
