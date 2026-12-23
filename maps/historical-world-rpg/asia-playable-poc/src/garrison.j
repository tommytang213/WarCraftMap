function WC3Poc_NearbyGarrison takes real x, real y, real radiusSquared, integer faction returns integer
    local integer i = 0
    local integer n = 0
    local integer key = 0
    local integer sum = 0
    local real dx = 0.0
    local real dy = 0.0
    local unit u = null
    loop
        exitwhen i >= 12 or sum >= 2
        if WC3PocAllegiance[i] == faction and faction != 0 then
            set n = 1
            loop
                exitwhen n > 4 or sum >= 2
                set key = i * 8 + n
                set u = WC3PocCompanyUnit[key]
                if WC3PocCompanyRations[key] > 0 and u != null and GetOwningPlayer(u) == Player(i) and GetWidgetLife(u) > 0.405 and not IsUnitLoaded(u) and not IsUnitHidden(u) then
                    set dx = GetUnitX(u) - x
                    set dy = GetUnitY(u) - y
                    if dx * dx + dy * dy <= radiusSquared then
                        set sum = sum + 1
                    endif
                endif
                set n = n + 1
            endloop
        endif
        set i = i + 1
    endloop
    set u = null
    return sum
endfunction

function WC3Poc_GarrisonStrength takes integer port, integer faction returns integer
    return WC3Poc_NearbyGarrison(WC3PocPortX[port], WC3PocPortY[port], 160000.0, faction)
endfunction

function WC3Poc_FrontGarrison takes integer port, integer faction returns integer
    return WC3Poc_NearbyGarrison(WC3PocFrontPostX[port], WC3PocFrontPostY[port], 57600.0, faction)
endfunction

// Only original foot soldiers and ranged infantry that consume native
// supply and armor research; never a hero, summon, animal or siege engine.
function WC3Poc_OriginalPostSoldier takes integer raw returns boolean
    return raw == 'h007' or raw == 'h00A' or raw == 'h00W' or raw == 'h005' or raw == 'e000' or raw == 'e008' or raw == 'e005' or raw == 'h05G'
endfunction

// Find two actual, unsummoned original infantry of the same active commission.
// Return the owner of the second unit for the local confirmation, not a reward.
function WC3Poc_OriginalPostParticipant takes integer port, integer faction returns player
    local group scan = CreateGroup()
    local unit u = null
    local player owner = null
    local integer i = 0
    local integer n = 0
    call GroupEnumUnitsInRange(scan, WC3PocFrontPostX[port], WC3PocFrontPostY[port], 240.0, null)
    loop
        set u = FirstOfGroup(scan)
        exitwhen u == null or n >= 2
        call GroupRemoveUnit(scan, u)
        if WC3Poc_OriginalPostSoldier(GetUnitTypeId(u)) and WC3Poc_PortVisitorValid(u) and not IsUnitType(u, UNIT_TYPE_SUMMONED) then
            set owner = GetOwningPlayer(u)
            set i = GetPlayerId(owner)
            if i >= 0 and i < 12 and GetPlayerController(owner) == MAP_CONTROL_USER and GetPlayerSlotState(owner) == PLAYER_SLOT_STATE_PLAYING and WC3PocAllegiance[i] == faction then
                set n = n + 1
            endif
        endif
    endloop
    call DestroyGroup(scan)
    set scan = null
    set u = null
    if n >= 2 then
        return owner
    endif
    set owner = null
    return null
endfunction

// The inland defender can provision posted original infantry for this council
// round. It does not change their stock stats, award a bounty or hire troops.
function WC3Poc_ProvisionOriginalPost takes integer port, integer defender, integer existing returns integer
    local player owner = null
    local integer rice = port * 16 + 1
    if existing >= 2 or port <= 0 or port > WC3PocPortCount or defender <= 0 or WC3PocPoliticalOwner[port] != defender or WC3PocLocalReserve[port] < 1 or WC3PocMarketOffer[rice] < 2 or WC3PocOriginalPostProvisioned[port] == WC3PocCouncilRounds + 1 then
        return existing
    endif
    set owner = WC3Poc_OriginalPostParticipant(port, defender)
    if owner != null then
        set WC3PocOriginalPostProvisioned[port] = WC3PocCouncilRounds + 1
        set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] - 1
        call WC3Poc_Say(owner, WC3PocPortName[port] + ": " + "The inland post issued 1 local rice lot to the posted infantry for this defense.")
        set owner = null
        return existing + 1
    endif
    set owner = null
    return existing
endfunction

// An already supplied attacking column may draw one additional donated
// reserve lot for original infantry, in place of commissioned company support.
// No civilian stock, private goods, company service or native XP is awarded.
function WC3Poc_ProvisionOriginalAssault takes integer port, integer attacker, integer defender returns real
    local player owner = null
    if port <= 0 or port > WC3PocPortCount or attacker <= 0 or defender <= 0 or WC3PocPoliticalOwner[port] != defender or WC3PocCoastalWar[attacker] != defender or WC3PocCoastalWar[defender] != attacker or WC3PocFactionCampaignGoal[attacker] != port or WC3PocFactionSupplyReserve[attacker] <= 0 or WC3PocPoliticalSortieRound[port] == WC3PocCouncilRounds or WC3PocOriginalAssaultProvisioned[attacker] == WC3PocCouncilRounds + 1 then
        return 0.0
    endif
    set owner = WC3Poc_OriginalPostParticipant(port, attacker)
    if owner == null then
        return 0.0
    endif
    set WC3PocOriginalAssaultProvisioned[attacker] = WC3PocCouncilRounds + 1
    set WC3PocFactionSupplyReserve[attacker] = WC3PocFactionSupplyReserve[attacker] - 1
    call WC3Poc_Say(owner, WC3PocPortName[port] + ": " + "Original infantry drew 1 additional campaign reserve rice lot to reinforce the assault.")
    set owner = null
    return 1.0
endfunction

function WC3Poc_ReserveCap takes integer port returns integer
    local integer base = IMinBJ(3, 1 + WC3PocPoliticalDefense[port] / 2)
    if WC3PocGranaryReady[port] > 0 and WC3PocGranaryReady[port] <= WC3PocCouncilRounds then
        return base + 1
    endif
    return base
endfunction

// The neutral garrison marker is already on the post. Reinforcements are a
// state change, not spare player units, items, or a respawn of the base city.
function WC3Poc_ReserveWave takes integer attacker, integer defender, integer port returns boolean
    local integer rice = port * 16 + 1
    if WC3PocPoliticalOwner[port] != defender or WC3PocLocalReserve[port] <= 0 or WC3PocMarketOffer[rice] < 2 or WC3PocFrontReserveWaves[attacker] >= 1 or WC3PocCouncilRounds < WC3PocReserveLastWave[port] + 2 then
        return false
    endif
    set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] - 2
    set WC3PocLocalReserve[port] = WC3PocLocalReserve[port] - 1
    set WC3PocFrontReserveWaves[attacker] = WC3PocFrontReserveWaves[attacker] + 1
    set WC3PocReserveLastWave[port] = WC3PocCouncilRounds
    set WC3PocReserveLosses[port] = WC3PocReserveLosses[port] + 1
    return true
endfunction

function WC3Poc_ReserveRecruit takes integer port returns boolean
    local integer f = WC3PocPoliticalOwner[port]
    local integer rice = port * 16 + 1
    // Do not spend scarce civilian rice on new reserves before reconstruction.
    if f <= 0 or WC3PocCoastalWar[f] != 0 or WC3PocPortRepairUntil[port] > WC3PocCouncilRounds or WC3PocPoliticalPressure[port] >= 5 or WC3PocCouncilRounds < WC3PocReserveLastWave[port] + 4 or WC3PocLocalReserve[port] >= WC3Poc_ReserveCap(port) or WC3PocMarketOffer[rice] < 3 or WC3PocFactionWarChest[f] < 6 then
        return false
    endif
    set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] - 2
    set WC3PocFactionWarChest[f] = WC3PocFactionWarChest[f] - 1
    set WC3PocLocalReserve[port] = WC3PocLocalReserve[port] + 1
    set WC3PocReserveLastWave[port] = WC3PocCouncilRounds
    return true
endfunction

function WC3Poc_ReserveMinute takes nothing returns nothing
    local integer port = 1
    loop
        exitwhen port > WC3PocPortCount
        call WC3Poc_ReserveRecruit(port)
        set port = port + 1
    endloop
endfunction

function WC3Poc_OperatingCompany takes integer key, unit u, integer faction, integer port returns boolean
    local integer i = key / 8
    local real dx = 0.0
    local real dy = 0.0
    if key <= 0 or u == null or u != WC3PocCompanyUnit[key] or GetUnitTypeId(u) == 0 or IsUnitHidden(u) or IsUnitLoaded(u) or GetWidgetLife(u) <= 0.405 or GetOwningPlayer(u) != Player(i) or WC3PocAllegiance[i] != faction or WC3PocCompanyRations[key] <= 0 then
        return false
    endif
    set dx = GetUnitX(u) - WC3PocFrontPostX[port]
    set dy = GetUnitY(u) - WC3PocFrontPostY[port]
    return dx * dx + dy * dy <= 57600.0
endfunction

function WC3Poc_FrontSupportBonus takes integer attacker, integer port returns real
    local integer key = WC3PocFrontSupportKey[attacker]
    // Supplies paid at enlistment. No benefit from a replacement occupying the same registry slot.
    if WC3PocFrontSupportRound[attacker] != WC3PocCouncilRounds or not WC3Poc_OperatingCompany(key, WC3PocFrontSupportUnit[attacker], attacker, port) then
        return 0.0
    endif
    if WC3PocCompanyVariant[key] > 0 then
        return 0.25 * I2R(WC3PocCompanyOfferSupport[WC3PocCompanyVariant[key]])
    elseif WC3PocCompanyRole[key] == 3 then
        return 2.0
    elseif WC3PocCompanyRole[key] == 2 then
        return 1.5
    endif
    return 1.25
endfunction

// Service belongs to the participating unit, not the captain, and only
// counts when its bonus reduces resistance that would otherwise remain.
function WC3Poc_ApplyFrontSupport takes integer faction, integer port, real resistance, real damage returns real
    local real bonus = WC3Poc_FrontSupportBonus(faction, port)
    local integer key = WC3PocFrontSupportKey[faction]
    if bonus > 0.0 and resistance > damage and not WC3PocCompanyFieldWork[key] then
        set WC3PocCompanyFieldWork[key] = true
        call WC3Poc_Say(Player(key / 8), "Your company's inland support earned veteran outfit eligibility.")
    endif
    return bonus
endfunction
