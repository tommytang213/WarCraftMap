// Nationality is real original sovereign player ID, not coastal commission.
// 0 means initial default untouched; -1 independent; 7/10/11 actual nations.
function WC3Poc_HomeSponsor takes integer i returns integer
    if i < 0 or i > 5 then
        return -1
    elseif i <= 1 then
        return 7
    elseif i <= 3 then
        return 10
    endif
    return 11
endfunction

function WC3Poc_NationSponsor takes integer i returns integer
    if i < 0 or i >= 6 then
        return -1
    endif
    if WC3PocNationCurrent[i] == 0 then
        return WC3Poc_HomeSponsor(i)
    endif
    return WC3PocNationCurrent[i]
endfunction

function WC3Poc_NationValid takes integer n returns boolean
    return n == 7 or n == 10 or n == 11
endfunction

function WC3Poc_NationName takes integer n returns string
    if n == 7 then
        return "明帝國"
    elseif n == 10 then
        return "葡萄牙東印度公司"
    elseif n == 11 then
        return "安南國"
    endif
    return "獨立"
endfunction

function WC3Poc_NationMemberSlot takes integer nation, integer n returns boolean
    return (nation == 7 and (n == 7 or n == 8)) or (nation == 10 and (n == 9 or n == 10)) or (nation == 11 and n == 11)
endfunction

function WC3Poc_NationTaxBase takes integer n returns integer
    if n == 7 then
        return 40
    elseif n == 10 then
        return 30
    elseif n == 11 then
        return 20
    endif
    return 0
endfunction

function WC3Poc_NationRate takes integer i, integer n returns integer
    if not WC3Poc_NationValid(n) then
        return 0
    endif
    if WC3PocNationTaxRecorded[i * 16 + n] then
        return WC3PocNationTax[i * 16 + n]
    endif
    return WC3Poc_NationTaxBase(n)
endfunction

function WC3Poc_NationClearTax takes player p returns nothing
    // P9 was an accidental Portuguese tutorial tax target. Clear it as well.
    call SetPlayerTaxRateBJ(0, PLAYER_STATE_RESOURCE_GOLD, p, Player(7))
    call SetPlayerTaxRateBJ(0, PLAYER_STATE_RESOURCE_LUMBER, p, Player(7))
    call SetPlayerTaxRateBJ(0, PLAYER_STATE_RESOURCE_GOLD, p, Player(9))
    call SetPlayerTaxRateBJ(0, PLAYER_STATE_RESOURCE_LUMBER, p, Player(9))
    call SetPlayerTaxRateBJ(0, PLAYER_STATE_RESOURCE_GOLD, p, Player(10))
    call SetPlayerTaxRateBJ(0, PLAYER_STATE_RESOURCE_LUMBER, p, Player(10))
    call SetPlayerTaxRateBJ(0, PLAYER_STATE_RESOURCE_GOLD, p, Player(11))
    call SetPlayerTaxRateBJ(0, PLAYER_STATE_RESOURCE_LUMBER, p, Player(11))
endfunction

function WC3Poc_NationAllianceIntact takes player p, integer n, boolean managed returns boolean
    local integer x = 7
    if not WC3Poc_NationValid(n) or not IsPlayerAlly(p, Player(PLAYER_NEUTRAL_PASSIVE)) then
        return false
    endif
    loop
        exitwhen x > 11
        if WC3Poc_NationMemberSlot(n, x) and (not IsPlayerAlly(p, Player(x)) or ((managed or x == n) and not IsPlayerAlly(Player(x), p))) then
            return false
        endif
        set x = x + 1
    endloop
    return true
endfunction

function WC3Poc_NationLegacyEligible takes integer i, integer n returns boolean
    if i < 0 or i >= 6 or WC3Poc_NationSponsor(i) != n or WC3Poc_HomeSponsor(i) != n then
        return false
    endif
    // Original starting affiliation keeps its inherited outbound conditions.
    // Returned-home citizens must meet full reciprocal bloc loyalty now,
    // not merely after the one-second inbound alliance monitor.
    if WC3PocNationCurrent[i] == 0 then
        return true
    endif
    return not WC3PocNationBusy[i] and WC3Poc_NationAllianceIntact(Player(i), n, true)
endfunction

function WC3Poc_NationTaxReduce takes player p, integer n, integer rate returns nothing
    local integer i = GetPlayerId(p)
    if not WC3Poc_NationLegacyEligible(i, n) or rate < 0 or rate > WC3Poc_NationTaxBase(n) then
        return
    endif
    set WC3PocNationTaxRecorded[i * 16 + n] = true
    set WC3PocNationTax[i * 16 + n] = rate
    call WC3Poc_NationClearTax(p)
    call SetPlayerTaxRateBJ(rate, PLAYER_STATE_RESOURCE_GOLD, p, Player(n))
endfunction

function WC3Poc_NationScore takes integer i, integer n returns integer
    local integer s = WC3PocNationService[i * 16 + n]
    if n == WC3Poc_NationSponsor(i) and WC3PocNationCurrent[i] == n and n != WC3Poc_HomeSponsor(i) then
        set s = s + IMinBJ(1500000 - s, IMaxBJ(0, GetPlayerScore(Player(i), PLAYER_SCORE_TOTAL) - WC3PocNationServiceStart[i]))
    endif
    return s
endfunction

function WC3Poc_NationRank takes integer i, integer n returns integer
    local integer score = 0
    if i < 0 or i >= 6 or not WC3Poc_NationValid(n) then
        return 0
    endif
    if n == WC3Poc_HomeSponsor(i) then
        return WC3PocOriginalRank[i]
    endif
    set score = WC3Poc_NationScore(i, n)
    if score >= 1500000 then
        return 5
    elseif score >= 1100000 then
        return 4
    elseif score >= 640000 then
        return 3
    elseif score >= 320000 then
        return 2
    elseif score >= 160000 then
        return 1
    endif
    return 0
endfunction

function WC3Poc_NationRememberExit takes integer i returns nothing
    local integer n = WC3Poc_NationSponsor(i)
    if i >= 0 and i < 6 and WC3Poc_NationValid(n) and n != WC3Poc_HomeSponsor(i) then
        set WC3PocNationService[i * 16 + n] = WC3Poc_NationScore(i, n)
    endif
    if i >= 0 and i < 6 then
        set WC3PocNationScoreWatermark[i] = IMaxBJ(WC3PocNationScoreWatermark[i], GetPlayerScore(Player(i), PLAYER_SCORE_TOTAL))
    endif
endfunction

function WC3Poc_NationConflict takes player p, integer n returns boolean
    local integer x = 7
    local integer i = GetPlayerId(p)
    if not WC3Poc_NationValid(n) or i < 0 or i >= 6 then
        return true
    endif
    loop
        exitwhen x > 11
        if WC3Poc_NationMemberSlot(n, x) and (WC3PocOriginalDeclaredWar[i * 16 + x] or WC3PocOriginalDeclaredWar[x * 16 + i]) then
            return true
        endif
        set x = x + 1
    endloop
    return false
endfunction

function WC3Poc_NationRelations takes player p, integer n, integer relation returns nothing
    local integer x = 7
    loop
        exitwhen x > 11
        if WC3Poc_NationMemberSlot(n, x) then
            call SetPlayerAllianceStateBJ(p, Player(x), relation)
            call SetPlayerAllianceStateBJ(Player(x), p, relation)
        endif
        set x = x + 1
    endloop
endfunction

// Only invoked by a separately proven local petition. No rewards, new units,
// hero class changes or resetting once-only flags when transferring.
function WC3Poc_NationChange takes player p, integer n returns boolean
    local integer i = GetPlayerId(p)
    local integer old = WC3Poc_NationSponsor(i)
    if i < 0 or i >= 6 or GetPlayerController(p) != MAP_CONTROL_USER or GetPlayerSlotState(p) != PLAYER_SLOT_STATE_PLAYING or WC3PocNationImperial[i] or WC3PocNationBusy[i] or n == old or (n != -1 and not WC3Poc_NationValid(n)) then
        return false
    endif
    if n != -1 and (old != -1 or WC3Poc_NationConflict(p, n)) then
        return false
    endif
    if n == -1 and not WC3Poc_NationValid(old) then
        return false
    endif
    set WC3PocNationBusy[i] = true
    call WC3Poc_NationRememberExit(i)
    set WC3PocNationCurrent[i] = n
    call WC3Poc_NationClearTax(p)
    if old > 0 then
        call WC3Poc_NationRelations(p, old, bj_ALLIANCE_NEUTRAL)
    endif
    if n > 0 then
        set WC3PocNationServiceStart[i] = IMaxBJ(WC3PocNationScoreWatermark[i], GetPlayerScore(p, PLAYER_SCORE_TOTAL))
        call WC3Poc_NationRelations(p, n, bj_ALLIANCE_ALLIED_VISION)
        call SetPlayerTaxRateBJ(WC3Poc_NationRate(i, n), PLAYER_STATE_RESOURCE_GOLD, p, Player(n))
    endif
    set WC3PocNationBusy[i] = false
    call DisplayTimedTextToPlayer(p, 0, 0, 12., "國籍：" + WC3Poc_NationName(n) + "；實際金稅率 " + I2S(WC3Poc_NationRate(i, n)) + "%。原版獎勵不重發。")
    return true
endfunction

// Managed alliance changes replace only the legacy post-transfer watcher.
// Initial native watcher retains the original betrayal path until first change.
function WC3Poc_NationDisableLegacyRank takes integer i returns nothing
    if i == 0 then
        call DisableTrigger(gg_trg_WANJIA1_NANJUE)
        call DisableTrigger(gg_trg_WANJIA1_ZIJUE)
        call DisableTrigger(gg_trg_WANJIA1_BOJUE)
        call DisableTrigger(gg_trg_WANJIA1_HOUJUE)
        call DisableTrigger(gg_trg_WANJIA1_GONGJUE)
    elseif i == 1 then
        call DisableTrigger(gg_trg_WANJIA2_NANJUE)
        call DisableTrigger(gg_trg_WANJIA2_ZIJUE)
        call DisableTrigger(gg_trg_WANJIA2_BOJUE)
        call DisableTrigger(gg_trg_WANJIA2_HOUJUE)
        call DisableTrigger(gg_trg_WANJIA2_GONGJUE)
    elseif i == 2 then
        call DisableTrigger(gg_trg_WANJIA3_NANJUE)
        call DisableTrigger(gg_trg_WANJIA3_ZIJUE)
        call DisableTrigger(gg_trg_WANJIA3_BOJUE)
        call DisableTrigger(gg_trg_WANJIA3_HOUJUE)
        call DisableTrigger(gg_trg_WANJIA3_GONGJUE)
    elseif i == 3 then
        call DisableTrigger(gg_trg_WANJIA4_NANJUE)
        call DisableTrigger(gg_trg_WANJIA4_ZIJUE)
        call DisableTrigger(gg_trg_WANJIA4_BOJUE)
        call DisableTrigger(gg_trg_WANJIA4_HOUJUE)
        call DisableTrigger(gg_trg_WANJIA4_GONGJUE)
    elseif i == 4 then
        call DisableTrigger(gg_trg_WANJIA5_NANJUE)
        call DisableTrigger(gg_trg_WANJIA5_ZIJUE)
        call DisableTrigger(gg_trg_WANJIA5_BOJUE)
        call DisableTrigger(gg_trg_WANJIA5_HOUJUE)
        call DisableTrigger(gg_trg_WANJIA5_GONGJUE)
    elseif i == 5 then
        call DisableTrigger(gg_trg_WANJIA6_NANJUE)
        call DisableTrigger(gg_trg_WANJIA6_ZIJUE)
        call DisableTrigger(gg_trg_WANJIA6_BOJUE)
        call DisableTrigger(gg_trg_WANJIA6_HOUJUE)
        call DisableTrigger(gg_trg_WANJIA6_GONGJUE)
    endif
endfunction


function WC3Poc_NationManagedAlliance takes integer i returns nothing
    local player p = Player(i)
    local integer n = WC3Poc_NationSponsor(i)
    if WC3PocNationBusy[i] or not WC3Poc_NationValid(n) then
        set p = null
        return
    endif
    if WC3Poc_NationAllianceIntact(p, n, true) then
        set p = null
        return
    endif
    set WC3PocNationBusy[i] = true
    call WC3Poc_NationRememberExit(i)
    if n == WC3Poc_HomeSponsor(i) then
        call WC3Poc_NationDisableLegacyRank(i)
    endif
    set WC3PocNationCurrent[i] = -1
    call WC3Poc_NationClearTax(p)
    call WC3Poc_NationRelations(p, n, bj_ALLIANCE_UNALLIED)
    set WC3PocNationBusy[i] = false
    call DisplayTimedTextToPlayer(p, 0, 0, 15., "背離" + WC3Poc_NationName(n) + "的效忠關係，已恢復獨立並停收該國金稅。")
    set p = null
endfunction

function WC3Poc_NationLegacyBetrayal takes integer i returns nothing
    call WC3Poc_NationRememberExit(i)
    set WC3PocNationBusy[i] = true
    set WC3PocNationCurrent[i] = -1
endfunction

function WC3Poc_NationSealStart takes player p returns nothing
    local integer i = GetPlayerId(p)
    if i >= 0 and i < 6 then
        call WC3Poc_NationRememberExit(i)
        set WC3PocNationBusy[i] = true
        set WC3PocNationCurrent[i] = -1
        set WC3PocNationImperial[i] = true
        call WC3Poc_NationClearTax(p)
    endif
endfunction

function WC3Poc_NationSealEnd takes player p returns nothing
    local integer i = GetPlayerId(p)
    if i >= 0 and i < 6 then
        set WC3PocNationBusy[i] = false
    endif
endfunction

// Native alliance-change events monitor outgoing player alliances. This
// bounded readback catches an inbound former sovereign change as well.
// Never touches initial untouched or independent citizens.
function WC3Poc_NationMonitor takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= 6
        if WC3Poc_NationValid(WC3PocNationCurrent[i]) and not WC3PocNationBusy[i] then
            call WC3Poc_NationManagedAlliance(i)
        endif
        set i = i + 1
    endloop
endfunction
