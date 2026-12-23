// Opt-in fixture adapter. Do not expose unverified shop stock on the normal
// map. Native command-card visibility, full-bag event delivery, and the
// relative ordering of native PowerUp/sale events still require Reforged.
// School buttons are stocked only at their actual local institution.
function WC3Poc_NativeStudyNumber takes integer raw returns integer
    if raw == 'ZQSC' then
        return 0
    elseif raw == 'ZQS1' then
        return 1
    elseif raw == 'ZQS2' then
        return 2
    elseif raw == 'ZQS3' then
        return 3
    elseif raw == 'ZQS4' then
        return 4
    elseif raw == 'ZQS5' then
        return 5
    elseif raw == 'ZQS6' then
        return 6
    elseif raw == 'ZQS7' then
        return 7
    elseif raw == 'ZQS8' then
        return 8
    elseif raw == 'ZQS9' then
        return 9
    elseif raw == 'ZQSA' then
        return 10
    endif
    return -1
endfunction

function WC3Poc_NativeStudyToken takes integer n returns integer
    if n == 1 then
        return 'ZQS1'
    elseif n == 2 then
        return 'ZQS2'
    elseif n == 3 then
        return 'ZQS3'
    elseif n == 4 then
        return 'ZQS4'
    elseif n == 5 then
        return 'ZQS5'
    elseif n == 6 then
        return 'ZQS6'
    elseif n == 7 then
        return 'ZQS7'
    elseif n == 8 then
        return 'ZQS8'
    elseif n == 9 then
        return 'ZQS9'
    elseif n == 10 then
        return 'ZQSA'
    endif
    return 0
endfunction

function WC3Poc_NativeMusterNumber takes integer raw returns integer
    if raw == 'ZQM1' then
        return 1
    elseif raw == 'ZQM2' then
        return 2
    elseif raw == 'ZQM3' then
        return 3
    elseif raw == 'ZQM4' then
        return 4
    elseif raw == 'ZQM5' then
        return 5
    elseif raw == 'ZQM6' then
        return 6
    elseif raw == 'ZQM7' then
        return 7
    elseif raw == 'ZQM8' then
        return 8
    elseif raw == 'ZQM9' then
        return 9
    elseif raw == 'ZQC1' then
        return -1
    elseif raw == 'ZQC2' then
        return -2
    elseif raw == 'ZQC3' then
        return -3
    elseif raw == 'ZQC4' then
        return -4
    endif
    return 0
endfunction

function WC3Poc_NativeMusterToken takes integer n returns integer
    if n == 1 then
        return 'ZQM1'
    elseif n == 2 then
        return 'ZQM2'
    elseif n == 3 then
        return 'ZQM3'
    elseif n == 4 then
        return 'ZQM4'
    elseif n == 5 then
        return 'ZQM5'
    elseif n == 6 then
        return 'ZQM6'
    elseif n == 7 then
        return 'ZQM7'
    elseif n == 8 then
        return 'ZQM8'
    elseif n == 9 then
        return 'ZQM9'
    elseif n == -1 then
        return 'ZQC1'
    elseif n == -2 then
        return 'ZQC2'
    elseif n == -3 then
        return 'ZQC3'
    elseif n == -4 then
        return 'ZQC4'
    endif
    return 0
endfunction

function WC3Poc_NativeMarketNumber takes integer raw returns integer
    if raw == 'ZQG1' then
        return 1
    elseif raw == 'ZQG2' then
        return 2
    elseif raw == 'ZQG3' then
        return 3
    elseif raw == 'ZQG4' then
        return 4
    elseif raw == 'ZQG5' then
        return 5
    elseif raw == 'ZQG6' then
        return 6
    elseif raw == 'ZQT1' then
        return -1
    elseif raw == 'ZQT2' then
        return -2
    elseif raw == 'ZQT3' then
        return -3
    elseif raw == 'ZQT4' then
        return -4
    elseif raw == 'ZQT5' then
        return -5
    elseif raw == 'ZQT6' then
        return -6
    endif
    return 0
endfunction

function WC3Poc_NativeMarketToken takes integer n returns integer
    if n == 1 then
        return 'ZQG1'
    elseif n == 2 then
        return 'ZQG2'
    elseif n == 3 then
        return 'ZQG3'
    elseif n == 4 then
        return 'ZQG4'
    elseif n == 5 then
        return 'ZQG5'
    elseif n == 6 then
        return 'ZQG6'
    elseif n == -1 then
        return 'ZQT1'
    elseif n == -2 then
        return 'ZQT2'
    elseif n == -3 then
        return 'ZQT3'
    elseif n == -4 then
        return 'ZQT4'
    elseif n == -5 then
        return 'ZQT5'
    elseif n == -6 then
        return 'ZQT6'
    endif
    return 0
endfunction

function WC3Poc_NativeBookNumber takes integer raw returns integer
    if raw == 'ZQK1' then
        return 1
    elseif raw == 'ZQK2' then
        return 2
    elseif raw == 'ZQK3' then
        return 3
    elseif raw == 'ZQK4' then
        return 4
    elseif raw == 'ZQK5' then
        return 5
    elseif raw == 'ZQK6' then
        return 6
    elseif raw == 'ZQK7' then
        return 7
    elseif raw == 'ZQK8' then
        return 8
    elseif raw == 'ZQK9' then
        return 9
    elseif raw == 'ZQKA' then
        return 10
    elseif raw == 'ZQKB' then
        return 11
    elseif raw == 'ZQKC' then
        return 12
    elseif raw == 'ZQKD' then
        return 13
    elseif raw == 'ZQKE' then
        return 14
    elseif raw == 'ZQKF' then
        return 15
    elseif raw == 'ZQKG' then
        return 16
    elseif raw == 'ZQKH' then
        return 17
    elseif raw == 'ZQKI' then
        return 18
    elseif raw == 'ZQKJ' then
        return 19
    elseif raw == 'ZQKK' then
        return 20
    elseif raw == 'ZQKL' then
        return 21
    elseif raw == 'ZQKM' then
        return 22
    elseif raw == 'ZQKN' then
        return 23
    elseif raw == 'ZQKO' then
        return 24
    elseif raw == 'ZQKP' then
        return 25
    elseif raw == 'ZQKQ' then
        return 26
    elseif raw == 'ZQKR' then
        return 27
    elseif raw == 'ZQKS' then
        return 28
    endif
    return 0
endfunction

function WC3Poc_NativeBookToken takes integer n returns integer
    if n == 1 then
        return 'ZQK1'
    elseif n == 2 then
        return 'ZQK2'
    elseif n == 3 then
        return 'ZQK3'
    elseif n == 4 then
        return 'ZQK4'
    elseif n == 5 then
        return 'ZQK5'
    elseif n == 6 then
        return 'ZQK6'
    elseif n == 7 then
        return 'ZQK7'
    elseif n == 8 then
        return 'ZQK8'
    elseif n == 9 then
        return 'ZQK9'
    elseif n == 10 then
        return 'ZQKA'
    elseif n == 11 then
        return 'ZQKB'
    elseif n == 12 then
        return 'ZQKC'
    elseif n == 13 then
        return 'ZQKD'
    elseif n == 14 then
        return 'ZQKE'
    elseif n == 15 then
        return 'ZQKF'
    elseif n == 16 then
        return 'ZQKG'
    elseif n == 17 then
        return 'ZQKH'
    elseif n == 18 then
        return 'ZQKI'
    elseif n == 19 then
        return 'ZQKJ'
    elseif n == 20 then
        return 'ZQKK'
    elseif n == 21 then
        return 'ZQKL'
    elseif n == 22 then
        return 'ZQKM'
    elseif n == 23 then
        return 'ZQKN'
    elseif n == 24 then
        return 'ZQKO'
    elseif n == 25 then
        return 'ZQKP'
    elseif n == 26 then
        return 'ZQKQ'
    elseif n == 27 then
        return 'ZQKR'
    elseif n == 28 then
        return 'ZQKS'
    endif
    return 0
endfunction

function WC3Poc_NativeWarehouseNumber takes integer raw returns integer
    if raw == 'ZQW1' then
        return 1
    elseif raw == 'ZQW2' then
        return 2
    elseif raw == 'ZQW3' then
        return 3
    elseif raw == 'ZQW4' then
        return 4
    elseif raw == 'ZQW5' then
        return 5
    elseif raw == 'ZQW6' then
        return 6
    elseif raw == 'ZQX1' then
        return -1
    elseif raw == 'ZQX2' then
        return -2
    elseif raw == 'ZQX3' then
        return -3
    elseif raw == 'ZQX4' then
        return -4
    elseif raw == 'ZQX5' then
        return -5
    elseif raw == 'ZQX6' then
        return -6
    endif
    return 0
endfunction

function WC3Poc_NativeWarehouseToken takes integer n returns integer
    if n == 1 then
        return 'ZQW1'
    elseif n == 2 then
        return 'ZQW2'
    elseif n == 3 then
        return 'ZQW3'
    elseif n == 4 then
        return 'ZQW4'
    elseif n == 5 then
        return 'ZQW5'
    elseif n == 6 then
        return 'ZQW6'
    elseif n == -1 then
        return 'ZQX1'
    elseif n == -2 then
        return 'ZQX2'
    elseif n == -3 then
        return 'ZQX3'
    elseif n == -4 then
        return 'ZQX4'
    elseif n == -5 then
        return 'ZQX5'
    elseif n == -6 then
        return 'ZQX6'
    endif
    return 0
endfunction

function WC3Poc_NativeFittingNumber takes integer raw returns integer
    if raw == 'ZQF1' then
        return 1
    elseif raw == 'ZQF2' then
        return 2
    elseif raw == 'ZQF3' then
        return 3
    elseif raw == 'ZQF5' then
        return 5
    elseif raw == 'ZQF6' then
        return 6
    endif
    return 0
endfunction

function WC3Poc_NativeCommissionNumber takes integer raw returns integer
    if raw == 'ZQN1' then
        return 1
    elseif raw == 'ZQN2' then
        return 2
    elseif raw == 'ZQN3' then
        return 3
    elseif raw == 'ZQN4' then
        return 4
    elseif raw == 'ZQN5' then
        return 5
    elseif raw == 'ZQN6' then
        return 6
    endif
    return 0
endfunction

function WC3Poc_NativeCommissionToken takes integer n returns integer
    if n == 1 then
        return 'ZQN1'
    elseif n == 2 then
        return 'ZQN2'
    elseif n == 3 then
        return 'ZQN3'
    elseif n == 4 then
        return 'ZQN4'
    elseif n == 5 then
        return 'ZQN5'
    elseif n == 6 then
        return 'ZQN6'
    endif
    return 0
endfunction

function WC3Poc_NativeCommissionOffered takes integer port, integer n returns boolean
    if n == 4 then
        return port == 8
    elseif n == 5 then
        return port == 6
    elseif n == 6 then
        return port == 4
    endif
    return n >= 1 and n <= 3 and WC3Poc_Shipyard(port, n)
endfunction

// Quest story board remains narrative UI; ordinary completion, route and
// previewed choices act directly from the actual local Native NPC card.
function WC3Poc_NativeQuestNumber takes integer raw returns integer
    if raw == 'ZQL1' then
        return 1
    elseif raw == 'ZQL2' then
        return 2
    elseif raw == 'ZQL3' then
        return 3
    elseif raw == 'ZQL4' then
        return 4
    elseif raw == 'ZQL5' then
        return 5
    elseif raw == 'ZQL6' then
        return 6
    elseif raw == 'ZQL7' then
        return 7
    elseif raw == 'ZQL8' then
        return 8
    endif
    return 0
endfunction

function WC3Poc_NativeCivicNumber takes integer raw returns integer
    if raw == 'ZQV1' then
        return 1
    elseif raw == 'ZQV2' then
        return 2
    elseif raw == 'ZQV3' then
        return 3
    elseif raw == 'ZQV4' then
        return 4
    elseif raw == 'ZQV5' then
        return 5
    elseif raw == 'ZQV6' then
        return 6
    elseif raw == 'ZVU1' then
        return 7
    elseif raw == 'ZVU2' then
        return 8
    elseif raw == 'ZVU3' then
        return 9
    elseif raw == 'ZVU4' then
        return 10
    elseif raw == 'ZVU5' then
        return 11
    elseif raw == 'ZVU6' then
        return 12
    elseif raw == 'ZVU7' then
        return 13
    elseif raw == 'ZVU8' then
        return 14
    elseif raw == 'ZVU9' then
        return 15
    elseif raw == 'ZVUA' then
        return 16
    elseif raw == 'ZRR1' then
        return 17
    elseif raw == 'ZRR2' then
        return 18
    elseif raw == 'ZRR3' then
        return 19
    elseif raw == 'ZRR4' then
        return 20
    endif
    return 0
endfunction

function WC3Poc_NativeSurveyNumber takes integer raw returns integer
    if raw == 'ZYS1' then
        return 1
    elseif raw == 'ZYS2' then
        return 2
    elseif raw == 'ZYS3' then
        return 3
    endif
    return 0
endfunction

function WC3Poc_NativeEscortNumber takes integer raw returns integer
    if raw == 'ZEV1' then
        return 1
    elseif raw == 'ZEV2' then
        return 2
    elseif raw == 'ZEV3' then
        return 3
    elseif raw == 'ZEV4' then
        return 4
    elseif raw == 'ZEV5' then
        return 5
    elseif raw == 'ZEV6' then
        return 6
    elseif raw == 'ZEV7' then
        return 7
    elseif raw == 'ZEV8' then
        return 8
    endif
    return 0
endfunction

function WC3Poc_NativeEscortStock takes unit contact, integer port returns nothing
    local integer n = 1
    loop
        exitwhen n > WC3PocImportCount
        if WC3PocImportSource[n] == port then
            if n == 1 then
                call AddItemToStock(contact, 'ZEV1', 1, 1)
            elseif n == 2 then
                call AddItemToStock(contact, 'ZEV2', 1, 1)
            elseif n == 3 then
                call AddItemToStock(contact, 'ZEV3', 1, 1)
            elseif n == 4 then
                call AddItemToStock(contact, 'ZEV4', 1, 1)
            elseif n == 5 then
                call AddItemToStock(contact, 'ZEV5', 1, 1)
            elseif n == 6 then
                call AddItemToStock(contact, 'ZEV6', 1, 1)
            elseif n == 7 then
                call AddItemToStock(contact, 'ZEV7', 1, 1)
            elseif n == 8 then
                call AddItemToStock(contact, 'ZEV8', 1, 1)
            endif
        endif
        set n = n + 1
    endloop
endfunction

// This stock action is a direct, free enrolment into the live convoy,
// not a cargo action. Validate exact vessel and route before choosing it.
function WC3Poc_NativeEscortAction takes player p, integer i, integer site, unit hull, integer n returns boolean
    local integer port = WC3PocWorldPort[site]
    local integer slot = 1
    local unit convoy = null
    if i < 0 or i >= 12 or n <= 0 or n > WC3PocImportCount or WC3PocNativeMarketMode[site] != 0 or WC3PocWorldRole[site] != WC3PocWorldWharf or WC3PocImportSource[n] != port or not WC3Poc_WorldActorAllowed(p, site, hull) or not WC3Poc_UsesBerth(hull) or WC3PocPatrolPort[i] != 0 or WC3PocEscortAssignment[i] != 0 then
        return false
    endif
    set convoy = WC3PocImportShip[n]
    if not WC3Poc_ImportLive(convoy) or WC3PocImportThreatTried[n] or WC3PocImportEscortCaptain[n] != 0 or not WC3Poc_PoliticalTradeOpen(p, port) or not WC3Poc_PoliticalTradeOpen(p, WC3PocImportTarget[n]) or not WC3Poc_ImportEscortNear(hull, convoy, 520.0) then
        call WC3Poc_Say(p, "本航線暫無可接護航的商船，請待下一批船隊。")
        set convoy = null
        return false
    endif
    loop
        exitwhen slot > 6 or WC3PocShip[i * 8 + slot] == hull
        set slot = slot + 1
    endloop
    if slot <= 6 then
        if WC3PocShipClass[i * 8 + slot] != 2 or not WC3Poc_ShipSelect(p, i, slot) then
            set convoy = null
            return false
        endif
    elseif not WC3Poc_OriginalWarship(hull) or not WC3Poc_OriginalShipDock(p, hull, port) then
        set convoy = null
        return false
    endif
    if WC3Poc_ImportEscortJoin(p, i, n) then
        call PingMinimapForPlayer(p, GetUnitX(convoy), GetUnitY(convoy), 5.0)
        call WC3Poc_Say(p, "已加入本航線護航。保持本船靠近商船，直至卸貨。")
        set convoy = null
        return true
    endif
    set convoy = null
    return false
endfunction

function WC3Poc_NativeServiceRole takes integer raw returns integer
    if raw == 'ZQTK' or WC3Poc_NativeQuestNumber(raw) > 0 then
        return WC3PocWorldQuest
    elseif WC3Poc_NativeEscortNumber(raw) > 0 or WC3Poc_NativeWarehouseNumber(raw) != 0 or WC3Poc_NativeBookNumber(raw) > 0 or WC3Poc_NativeMarketNumber(raw) != 0 or raw == 'ZQFD' or raw == 'ZQFB' or raw == 'ZQFR' or raw == 'ZQBU' or raw == 'ZQSE' or raw == 'ZQWH' or raw == 'ZQCH' or raw == 'ZQHD' or raw == 'ZQIR' or raw == 'ZQST' then
        return WC3PocWorldWharf
    elseif raw == 'ZQYD' or raw == 'ZQSD' or raw == 'ZQRP' or WC3Poc_NativeFittingNumber(raw) > 0 or WC3Poc_NativeCommissionNumber(raw) > 0 or WC3Poc_NativeSurveyNumber(raw) > 0 then
        return WC3PocWorldYard
    elseif WC3Poc_NativeCivicNumber(raw) > 0 or raw == 'ZQCO' or raw == 'ZQDI' or raw == 'ZQRE' or raw == 'ZQOR' or raw == 'ZQFA' or raw == 'ZQCM' then
        return WC3PocWorldCouncil
    elseif raw == 'ZQRS' or WC3Poc_NativeStudyNumber(raw) >= 0 then
        return WC3PocWorldSchool
    elseif raw == 'ZQCP' or raw == 'ZQMU' or WC3Poc_NativeMusterNumber(raw) != 0 then
        return WC3PocWorldMuster
    elseif raw == 'ZQOF' or raw == 'ZQB1' or raw == 'ZQB2' or raw == 'ZQB3' or raw == 'ZQB4' or raw == 'ZQB5' or raw == 'ZQB6' then
        return WC3PocWorldOutfitter
    endif
    return 0
endfunction

function WC3Poc_NativeServiceAction takes integer raw returns integer
    if raw == 'ZQBU' then
        return 1
    elseif raw == 'ZQSE' then
        return 2
    elseif raw == 'ZQFR' then
        return 3
    elseif raw == 'ZQWH' then
        return 4
    elseif raw == 'ZQCH' then
        return 5
    elseif raw == 'ZQYD' then
        return 6
    elseif raw == 'ZQSD' or raw == 'ZQHD' then
        return 7
    elseif raw == 'ZQCO' then
        return 8
    elseif raw == 'ZQDI' then
        return 9
    elseif raw == 'ZQRE' or raw == 'ZQCP' then
        return 10
    elseif raw == 'ZQOR' or raw == 'ZQMU' then
        return 11
    elseif raw == 'ZQRS' then
        return 12
    elseif raw == 'ZQFA' then
        return 13
    elseif raw == 'ZQCM' or raw == 'ZQIR' then
        return 14
    elseif raw == 'ZQST' then
        return 15
    endif
    return 0
endfunction

// A native outfitter stock icon is a free action, not a purchased item.
// First click displays exact cost/capacity; the same icon confirms the
// exact visitor and tier. Existing BagCommit owns all payment/custody.
function WC3Poc_NativeBagNumber takes integer raw returns integer
    if raw == 'ZQB1' then
        return 1
    elseif raw == 'ZQB2' then
        return 2
    elseif raw == 'ZQB3' then
        return 3
    elseif raw == 'ZQB4' then
        return 4
    elseif raw == 'ZQB5' then
        return 5
    elseif raw == 'ZQB6' then
        return 6
    endif
    return 0
endfunction

function WC3Poc_NativeBagClear takes integer i returns nothing
    set WC3PocNativeBagSite[i] = 0
    set WC3PocNativeBagHero[i] = null
    set WC3PocNativeBagNumber[i] = 0
    set WC3PocNativeBagPrior[i] = 0
    set WC3PocNativeBagPrice[i] = 0
endfunction

function WC3Poc_NativeBagMaintain takes player p, integer i returns nothing
    if WC3PocNativeBagSite[i] > 0 and (WC3PocUiPage[i] != null or not WC3Poc_BagDealAllowed(p, i, WC3PocNativeBagSite[i], WC3PocNativeBagHero[i])) then
        call WC3Poc_NativeBagClear(i)
    endif
endfunction

function WC3Poc_NativeBagAction takes player p, integer i, integer site, unit hero, integer bag returns boolean
    local integer index = 0
    local integer prior = 0
    local integer price = 0
    if i < 0 or i >= 12 or i != GetPlayerId(p) or bag < 1 or bag > 6 then
        return false
    endif
    if not WC3Poc_BagDealAllowed(p, i, site, hero) then
        call WC3Poc_NativeBagClear(i)
        return false
    endif
    set index = WC3Poc_SatchelIndexForHero(p, hero, false)
    set prior = WC3Poc_BagTier(index, bag)
    set price = WC3Poc_BagPrice(bag, prior)
    if price <= 0 then
        call WC3Poc_NativeBagClear(i)
        call WC3Poc_Say(p, "此行囊已擴充至上限。")
        return false
    endif
    if WC3PocNativeBagSite[i] == site and WC3PocNativeBagHero[i] == hero and WC3PocNativeBagNumber[i] == bag and WC3PocNativeBagPrior[i] == prior and WC3PocNativeBagPrice[i] == price then
        call WC3Poc_NativeBagClear(i)
        if WC3Poc_BagCommit(p, i, site, hero, bag, prior, price) then
            call WC3Poc_Say(p, "行囊 " + I2S(bag) + " 已購買或擴充至 " + I2S(WC3Poc_BagCapacity(WC3Poc_BagNextTier(bag, prior))) + " 格。")
            return true
        endif
        call WC3Poc_Say(p, "未能購買，並未收款。")
        return false
    endif
    call WC3Poc_NativeBagClear(i)
    set WC3PocNativeBagSite[i] = site
    set WC3PocNativeBagHero[i] = hero
    set WC3PocNativeBagNumber[i] = bag
    set WC3PocNativeBagPrior[i] = prior
    set WC3PocNativeBagPrice[i] = price
    call WC3Poc_Say(p, "行囊 " + I2S(bag) + "：擴充至 " + I2S(WC3Poc_BagCapacity(WC3Poc_BagNextTier(bag, prior))) + " 格，" + I2S(price) + " 金。再按同一指令確認；離開行裝商或改選物品則取消。")
    return true
endfunction

// Direct native yard repair. Quote exact customer, registered yard, damage
// and both currencies; never allocate a berth or debit on the first click.
function WC3Poc_NativeRepairClear takes integer i returns nothing
    set WC3PocNativeRepairSite[i] = 0
    set WC3PocNativeRepairHull[i] = null
    set WC3PocNativeRepairDamage[i] = 0
    set WC3PocNativeRepairGold[i] = 0
    set WC3PocNativeRepairWood[i] = 0
endfunction

function WC3Poc_NativeRepairKey takes player p, integer i, integer site, unit hull returns integer
    local integer port = WC3PocWorldPort[site]
    local integer n = 1
    if i < 0 or i >= 12 or i != GetPlayerId(p) or site <= 0 or WC3PocWorldRole[site] != WC3PocWorldYard or hull == null or not WC3Poc_UsesBerth(hull) or WC3PocCivicSelectionCount[i] != 1 or (WC3PocCivicWoodActor[i] != hull and WC3PocCivicWoodActor[i] != WC3PocWorldSite[site]) or not WC3Poc_WorldActorAllowed(p, site, hull) or not WC3Poc_PoliticalTradeOpen(p, port) or WC3Poc_FindPort(p, hull) != port then
        return 0
    endif
    loop
        exitwhen n > 6
        if WC3PocShip[i * 8 + n] == hull then
            if WC3Poc_Shipyard(port, WC3PocShipClass[i * 8 + n]) and not WC3Poc_ShipAssigned(i, i * 8 + n, hull) then
                return i * 8 + n
            endif
            return 0
        endif
        set n = n + 1
    endloop
    if WC3Poc_OriginalShipAtBerth(p, hull, port) and WC3Poc_Shipyard(port, 1) and GetUnitCurrentOrder(hull) == 0 and LoadInteger(WC3PocRecentCombat, GetHandleId(hull), 0) <= WC3PocRecoveryClock and (WC3PocDispatchActive[i] == 0 or WC3PocDispatchCarrier[i] != hull) and not WC3Poc_ShipAssigned(i, i * 8 + 7, hull) then
        return i * 8 + 7
    endif
    return 0
endfunction

function WC3Poc_NativeRepairMaintain takes player p, integer i returns nothing
    if WC3PocNativeRepairSite[i] > 0 and (WC3PocUiPage[i] != null or WC3Poc_NativeRepairKey(p, i, WC3PocNativeRepairSite[i], WC3PocNativeRepairHull[i]) == 0) then
        call WC3Poc_NativeRepairClear(i)
    endif
endfunction

function WC3Poc_NativeRepairAction takes player p, integer i, integer site, unit hull returns boolean
    local integer key = WC3Poc_NativeRepairKey(p, i, site, hull)
    local integer port = WC3PocWorldPort[site]
    local integer damage = 0
    local integer gold = 0
    local integer wood = 0
    if i < 0 or i >= 12 or i != GetPlayerId(p) then
        return false
    endif
    if key == 0 then
        call WC3Poc_NativeRepairClear(i)
        call WC3Poc_Say(p, "請讓同一艘合資格的船隻停泊於本船塢。")
        return false
    endif
    set damage = BlzGetUnitMaxHP(hull) - R2I(GetWidgetLife(hull))
    if damage <= 1 then
        call WC3Poc_NativeRepairClear(i)
        call WC3Poc_Say(p, "船身完好，毋須維修。")
        return true
    endif
    set gold = WC3Poc_DockWorkGold(p, port, 4, damage)
    set wood = 2 + damage / 150
    if WC3PocNativeRepairSite[i] == site and WC3PocNativeRepairHull[i] == hull and WC3PocNativeRepairDamage[i] == damage and WC3PocNativeRepairGold[i] == gold and WC3PocNativeRepairWood[i] == wood then
        call WC3Poc_NativeRepairClear(i)
        if key == i * 8 + 7 then
            if not WC3Poc_OriginalShipDock(p, hull, port) then
                return false
            endif
        elseif not WC3Poc_ShipSelect(p, i, key - i * 8) then
            return false
        endif
        // Reuse the exact original repair implementation, including payment,
        // sponsorship, combat/assignment guards and real hull hit points.
        call WC3Poc_Refit(p, 4)
        return BlzGetUnitMaxHP(hull) - R2I(GetWidgetLife(hull)) <= 1
    endif
    call WC3Poc_NativeRepairClear(i)
    set WC3PocNativeRepairSite[i] = site
    set WC3PocNativeRepairHull[i] = hull
    set WC3PocNativeRepairDamage[i] = damage
    set WC3PocNativeRepairGold[i] = gold
    set WC3PocNativeRepairWood[i] = wood
    call WC3Poc_Say(p, GetUnitName(hull) + "：修復 " + I2S(damage) + " 船身生命值，" + I2S(gold) + " 金及 " + I2S(wood) + " 木。再按維修指令確認。")
    return true
endfunction

// Same quote slot as repairs; negative damage identifies a fitting, not a
// repair. The existing refit code remains the sole payment and stat writer.
function WC3Poc_NativeFittingAction takes player p, integer i, integer site, unit hull, integer kind returns boolean
    local integer key = WC3Poc_NativeRepairKey(p, i, site, hull)
    local integer port = WC3PocWorldPort[site]
    local integer gold = 0
    local integer wood = 0
    local string label = ""
    if i < 0 or i >= 12 or i != GetPlayerId(p) then
        return false
    endif
    if key <= 0 or key == i * 8 + 7 then
        call WC3Poc_NativeRepairClear(i)
        call WC3Poc_Say(p, "本船必須為已登記的合資格船隻；原有船隻保留原本改裝。")
        return false
    endif
    if kind == 1 and not WC3PocShipBraced[key] then
        set gold = 95
        set wood = 18
        set label = "加固船身"
    elseif kind == 2 and not WC3PocShipRigged[key] then
        set gold = 65
        set wood = 9
        set label = "改良帆索"
    elseif kind == 3 and not WC3PocShipDrilled[key] and WC3PocShipClass[key] == 2 and WC3PocShipXP[key] >= 1 then
        set gold = 110
        set wood = 12
        set label = "炮組操練"
    elseif (kind == 5 or kind == 6) and WC3PocShipClass[key] == 3 and not IsUnitHidden(hull) and not IsUnitLoaded(hull) and WC3Poc_FindPortMatching(p, hull, port) == port and (WC3PocDispatchActive[i] == 0 or WC3PocDispatchCarrier[i] != hull) and WC3PocShipMerchantFit[key] == 0 then
        if kind == 5 and port == 8 and WC3PocBranchStudyDone[32 * i + 5] then
            set gold = WC3Poc_DockWorkGold(p, port, 5, 0)
            set wood = 17
            set label = "加深貨艙"
        elseif kind == 6 and WC3PocBranchStudyDone[32 * i + 2] and WC3PocShipFreight[key] >= 1 then
            set gold = 92
            set wood = 14
            set label = "快遞帆裝"
        endif
    endif
    if gold == 0 then
        call WC3Poc_NativeRepairClear(i)
        call WC3Poc_Say(p, "本船已安裝此改裝，或尚未符合船級、港口或研習條件。")
        return false
    endif
    if kind <= 3 and WC3Poc_SponsorWritKind(p) == kind then
        set gold = gold - 15
    endif
    if WC3PocNativeRepairSite[i] == site and WC3PocNativeRepairHull[i] == hull and WC3PocNativeRepairDamage[i] == -kind and WC3PocNativeRepairGold[i] == gold and WC3PocNativeRepairWood[i] == wood then
        call WC3Poc_NativeRepairClear(i)
        if not WC3Poc_ShipSelect(p, i, key - i * 8) then
            return false
        endif
        call WC3Poc_Refit(p, kind)
        if kind == 1 then
            return WC3PocShipBraced[key]
        elseif kind == 2 then
            return WC3PocShipRigged[key]
        elseif kind == 3 then
            return WC3PocShipDrilled[key]
        elseif kind == 5 then
            return WC3PocShipMerchantFit[key] == 1
        endif
        return WC3PocShipMerchantFit[key] == 2
    endif
    call WC3Poc_NativeRepairClear(i)
    set WC3PocNativeRepairSite[i] = site
    set WC3PocNativeRepairHull[i] = hull
    set WC3PocNativeRepairDamage[i] = -kind
    set WC3PocNativeRepairGold[i] = gold
    set WC3PocNativeRepairWood[i] = wood
    call WC3Poc_Say(p, GetUnitName(hull) + "：" + label + "，" + I2S(gold) + " 金及 " + I2S(wood) + " 木。再按同一指令確認。")
    return true
endfunction

function WC3Poc_NativeSurveyStart takes player p, integer i, integer site, unit hull, integer course returns boolean
    local integer key = WC3Poc_NativeRepairKey(p, i, site, hull)
    local integer stop = WC3Poc_SurveyStop(course)
    local integer gold = 0
    local integer wood = 4
    local integer study = 2
    local integer quote = -(100 + course + 4 * WC3PocSurveySerial[i])
    if i < 0 or i >= 12 or i != GetPlayerId(p) then
        return false
    endif
    if course == 2 then
        set study = 7
        set wood = 6
    elseif course == 3 then
        set study = 10
        set wood = 10
    endif
    if key <= 0 or key == i * 8 + 7 or WC3PocNativeMarketMode[site] != 7 or WC3PocWorldPort[site] != 6 or stop == 0 or WC3PocSurveyCourse[i] != 0 or WC3PocSurveyDone[i * 4 + course] or not WC3PocBranchStudyDone[i * 32 + study] or not WC3PocExploreCharted[i * 32 + 6] or not WC3PocExploreCharted[i * 32 + stop] or not WC3Poc_SurveyHullValid(p, i, key, hull) or WC3Poc_ExactVesselPort(p, hull) != 6 or not WC3Poc_PoliticalTradeOpen(p, stop) then
        call WC3Poc_NativeRepairClear(i)
        call WC3Poc_Say(p, "須有合資格琉球信號快艇、指定研習及已繪製的開放港口海圖。不可重複接受或同時進行勘察。")
        return false
    endif
    if course == 3 and (not WC3PocSurveyDone[i * 4 + 1] or not WC3PocSurveyDone[i * 4 + 2] or not WC3PocExploreCharted[i * 32 + 2] or not WC3Poc_PoliticalTradeOpen(p, 2)) then
        call WC3Poc_NativeRepairClear(i)
        call WC3Poc_Say(p, "須先完成大員及馬尼拉勘察，泉州須已繪製海圖及開放。")
        return false
    endif
    set gold = WC3Poc_SurveyGold(p, course)
    if WC3PocNativeRepairSite[i] == site and WC3PocNativeRepairHull[i] == hull and WC3PocNativeRepairDamage[i] == quote and WC3PocNativeRepairGold[i] == gold and WC3PocNativeRepairWood[i] == wood then
        call WC3Poc_NativeRepairClear(i)
        if not WC3Poc_ShipSelect(p, i, key - i * 8) then
            return false
        endif
        return WC3Poc_SurveyStart(p, i, course)
    endif
    call WC3Poc_NativeRepairClear(i)
    set WC3PocNativeRepairSite[i] = site
    set WC3PocNativeRepairHull[i] = hull
    set WC3PocNativeRepairDamage[i] = quote
    set WC3PocNativeRepairGold[i] = gold
    set WC3PocNativeRepairWood[i] = wood
    call WC3Poc_Say(p, GetUnitName(hull) + "：勘察 " + WC3PocPortName[stop] + "，" + I2S(gold) + " 金及 " + I2S(wood) + " 木。再按同一指令確認。")
    return true
endfunction

function WC3Poc_NativeCommissionClear takes integer i returns nothing
    set WC3PocNativeCommissionSite[i] = 0
    set WC3PocNativeCommissionActor[i] = null
    set WC3PocNativeCommissionKind[i] = 0
    set WC3PocNativeCommissionKey[i] = 0
endfunction

// Offer eligibility is checked again at confirm and the shared production
// handler retains full source-of-truth cost, launch and registration rules.
function WC3Poc_NativeCommissionReady takes player p, integer i, integer site, unit actor, integer n returns integer
    local integer port = WC3PocWorldPort[site]
    local integer trust = WC3PocPortRespect[i * 32 + port]
    if i < 0 or i >= 12 or i != GetPlayerId(p) or site <= 0 or WC3PocWorldRole[site] != WC3PocWorldYard or WC3PocNativeMarketMode[site] != 3 or actor == null or WC3PocCivicSelectionCount[i] != 1 or (WC3PocCivicWoodActor[i] != actor and WC3PocCivicWoodActor[i] != WC3PocWorldSite[site]) or not WC3Poc_WorldActorAllowed(p, site, actor) or not WC3Poc_PoliticalTradeOpen(p, port) or not WC3Poc_NativeCommissionOffered(port, n) then
        return 0
    endif
    if WC3PocOriginalYard[port] != null and not WC3Poc_OriginalYardAccess(p, port, WC3PocOriginalYard[port]) then
        return 0
    endif
    if IsTerrainPathable(WC3PocPortBerthX[port], WC3PocPortBerthY[port], PATHING_TYPE_FLOATABILITY) then
        return 0
    endif
    if (n == 2 or n == 5 or n == 6) and trust < 3 then
        return 0
    elseif (n == 3 or n == 4) and (trust < 6 or WC3PocResearchStage[i] < 2) then
        return 0
    endif
    if (n == 4 or n == 5) and trust < 7 then
        return 0
    elseif n == 5 and not WC3PocBranchStudyDone[i * 32 + 2] then
        return 0
    elseif n == 6 and (udg_Date[0] < 1665 or WC3PocResearchStage[i] < 3 or not WC3PocBranchStudyDone[i * 32 + 7] or trust < 10 or WC3PocSeaDrills[i] < 2) then
        return 0
    endif
    return WC3Poc_FindFreeShip(p)
endfunction

function WC3Poc_NativeCommissionMaintain takes player p, integer i returns nothing
    if WC3PocNativeCommissionSite[i] > 0 and (WC3PocUiPage[i] != null or WC3Poc_NativeCommissionReady(p, i, WC3PocNativeCommissionSite[i], WC3PocNativeCommissionActor[i], WC3PocNativeCommissionKind[i]) != WC3PocNativeCommissionKey[i]) then
        call WC3Poc_NativeCommissionClear(i)
    endif
endfunction

function WC3Poc_NativeCommissionAction takes player p, integer i, integer site, unit actor, integer n returns boolean
    local integer key = WC3Poc_NativeCommissionReady(p, i, site, actor, n)
    local integer gold = 180
    local integer wood = 24
    local string label = "沿岸貨船"
    local unit prior = null
    if i < 0 or i >= 12 or i != GetPlayerId(p) then
        return false
    endif
    if key == 0 or WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != actor or WC3Poc_LocalPort(p) != WC3PocWorldPort[site] then
        call WC3Poc_NativeCommissionClear(i)
        call WC3Poc_Say(p, "請親臨本港船匠，確認船級、聲望、研習、空餘船位及可用下水點。")
        return false
    endif
    if n == 2 then
        set gold = 360
        set wood = 46
        set label = "港灣護航艦"
    elseif n == 3 then
        set gold = 290
        set wood = 35
        set label = "遠洋商船"
    elseif n == 4 then
        set gold = 400
        set wood = 48
        set label = "馬尼拉補給帆船"
    elseif n == 5 then
        set gold = 410
        set wood = 49
        set label = "琉球信號快艇"
    elseif n == 6 then
        set gold = 540
        set wood = 72
        set label = "杭州重型護航船"
    endif
    if WC3PocNativeCommissionSite[i] == site and WC3PocNativeCommissionActor[i] == actor and WC3PocNativeCommissionKind[i] == n and WC3PocNativeCommissionKey[i] == key then
        call WC3Poc_NativeCommissionClear(i)
        set prior = WC3PocShip[key]
        call WC3Poc_ShipCommission(p, n)
        if WC3PocShip[key] != null and WC3PocShip[key] != prior and GetOwningPlayer(WC3PocShip[key]) == p then
            set prior = null
            return true
        endif
        set prior = null
        return false
    endif
    call WC3Poc_NativeCommissionClear(i)
    set WC3PocNativeCommissionSite[i] = site
    set WC3PocNativeCommissionActor[i] = actor
    set WC3PocNativeCommissionKind[i] = n
    set WC3PocNativeCommissionKey[i] = key
    call WC3Poc_Say(p, label + "：建造費 " + I2S(gold) + " 金及 " + I2S(wood) + " 木，船冊第 " + I2S(key - i * 8) + " 位。再按同一指令確認。")
    return true
endfunction

function WC3Poc_NativeCommissionStock takes unit contact, integer port returns nothing
    local integer n = 1
    loop
        exitwhen n > 6
        if WC3Poc_NativeCommissionOffered(port, n) then
            call AddItemToStock(contact, WC3Poc_NativeCommissionToken(n), 1, 1)
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_NativeStudyClear takes integer i returns nothing
    set WC3PocNativeStudySite[i] = 0
    set WC3PocNativeStudyActor[i] = null
    set WC3PocNativeStudyChoice[i] = -1
    set WC3PocNativeStudyGold[i] = 0
    set WC3PocNativeStudyWood[i] = 0
    set WC3PocNativeStudyStage[i] = 0
endfunction

function WC3Poc_NativeStudyReady takes player p, integer i, integer site, unit actor returns boolean
    return i >= 0 and i < 12 and i == GetPlayerId(p) and site > 0 and WC3PocWorldRole[site] == WC3PocWorldSchool and WC3PocWorldBoundSite[i] == site and WC3PocWorldBoundActor[i] == actor and actor != null and WC3Poc_SchoolVisitReady(p, i, WC3PocWorldPort[site])
endfunction

function WC3Poc_NativeStudyMaintain takes player p, integer i returns nothing
    if WC3PocNativeStudySite[i] > 0 and (WC3PocUiPage[i] != null or not WC3Poc_NativeStudyReady(p, i, WC3PocNativeStudySite[i], WC3PocNativeStudyActor[i])) then
        call WC3Poc_NativeStudyClear(i)
    endif
endfunction

function WC3Poc_NativeStudyAction takes player p, integer i, integer site, unit actor, integer study returns boolean
    local integer port = WC3PocWorldPort[site]
    local integer tier = WC3PocCivicSchool[port]
    local integer year = udg_Date[0]
    local integer stage = 0
    local integer gold = 0
    local integer wood = 0
    local string label = ""
    if i < 0 or i >= 12 or i != GetPlayerId(p) then
        return false
    endif
    if not WC3Poc_NativeStudyReady(p, i, site, actor) or study < 0 or study > WC3PocBranchStudyCount then
        call WC3Poc_NativeStudyClear(i)
        return false
    endif
    set stage = WC3PocResearchStage[i]
    if study == 0 then
        if tier <= 0 then
            call WC3Poc_NativeStudyClear(i)
            call WC3Poc_Say(p, "本港沒有公民研習學舍。")
            return false
        elseif stage >= tier then
            call WC3Poc_NativeStudyClear(i)
            call WC3Poc_Say(p, WC3PocTechTitle[tier] + " 已完成。")
            return false
        elseif stage < WC3PocTechRequires[tier] then
            call WC3Poc_NativeStudyClear(i)
            call WC3Poc_Say(p, "前置研習：" + WC3PocTechTitle[WC3PocTechRequires[tier]])
            return false
        elseif WC3PocPortRespect[i * 32 + port] < WC3PocTechTrust[tier] then
            call WC3Poc_NativeStudyClear(i)
            call WC3Poc_Say(p, "本港聲望不足：" + I2S(WC3PocPortRespect[i * 32 + port]) + "/" + I2S(WC3PocTechTrust[tier]))
            return false
        endif
        set label = WC3PocTechTitle[tier]
        set gold = WC3Poc_CivicStudyLocalPrice(p, tier, port)
        set wood = WC3PocTechLumber[tier]
    else
        if WC3PocBranchStudyPort[study] != port or WC3Poc_BranchStudyBlock(p, i, study, year) != 0 then
            call WC3Poc_NativeStudyClear(i)
            call WC3Poc_BranchStudyInspect(p, study)
            return false
        endif
        set label = WC3PocBranchStudyName[study]
        set gold = WC3Poc_BranchStudyLocalPrice(p, study, year)
        set wood = WC3PocBranchStudyLumber[study]
    endif
    if WC3PocNativeStudySite[i] == site and WC3PocNativeStudyActor[i] == actor and WC3PocNativeStudyChoice[i] == study and WC3PocNativeStudyStage[i] == stage and WC3PocNativeStudyGold[i] == gold and WC3PocNativeStudyWood[i] == wood then
        call WC3Poc_NativeStudyClear(i)
        if study == 0 then
            call WC3Poc_CivicStudy(p, port)
            return WC3PocResearchStage[i] >= tier
        endif
        call WC3Poc_StudyBranch(p, port, study)
        if WC3PocBranchStudyDone[i * 32 + study] then
            call WC3Poc_BranchStudyEffects(p, study)
            call WC3Poc_StudyMarkDestination(p, i, study)
            return true
        endif
        return false
    endif
    call WC3Poc_NativeStudyClear(i)
    set WC3PocNativeStudySite[i] = site
    set WC3PocNativeStudyActor[i] = actor
    set WC3PocNativeStudyChoice[i] = study
    set WC3PocNativeStudyStage[i] = stage
    set WC3PocNativeStudyGold[i] = gold
    set WC3PocNativeStudyWood[i] = wood
    if study > 0 then
        call WC3Poc_BranchStudyInspect(p, study)
    endif
    call WC3Poc_Say(p, label + "：" + I2S(gold) + " 金及 " + I2S(wood) + " 木。再按同一研習指令確認。")
    return true
endfunction

function WC3Poc_NativeSchoolStock takes unit contact, integer port returns nothing
    local integer n = 1
    local integer raw = 0
    if WC3PocCivicSchool[port] > 0 then
        call AddItemToStock(contact, 'ZQSC', 1, 1)
    endif
    loop
        exitwhen n > WC3PocBranchStudyCount
        if WC3PocBranchStudyPort[n] == port then
            set raw = WC3Poc_NativeStudyToken(n)
            if raw != 0 then
                call AddItemToStock(contact, raw, 1, 1)
            endif
        endif
        set n = n + 1
    endloop
    call AddItemToStock(contact, 'ZQRS', 1, 1)
endfunction

function WC3Poc_NativeMusterClear takes integer i returns nothing
    set WC3PocNativeMusterSite[i] = 0
    set WC3PocNativeMusterActor[i] = null
    set WC3PocNativeMusterChoice[i] = 0
    set WC3PocNativeMusterUnit[i] = null
    set WC3PocNativeMusterGold[i] = 0
    set WC3PocNativeMusterWood[i] = 0
endfunction

function WC3Poc_NativeMusterReady takes player p, integer i, integer site, unit actor returns boolean
    return i >= 0 and i < 12 and i == GetPlayerId(p) and site > 0 and WC3PocWorldRole[site] == WC3PocWorldMuster and WC3PocWorldBoundSite[i] == site and WC3PocWorldBoundActor[i] == actor and actor != null and WC3Poc_WorldActorAllowed(p, site, actor) and WC3Poc_PoliticalTradeOpen(p, WC3PocWorldPort[site]) and WC3Poc_CrewRecruitVisitor(p, i, WC3PocWorldPort[site]) == actor
endfunction

function WC3Poc_NativeMusterMaintain takes player p, integer i returns nothing
    if WC3PocNativeMusterSite[i] > 0 and (WC3PocUiPage[i] != null or not WC3Poc_NativeMusterReady(p, i, WC3PocNativeMusterSite[i], WC3PocNativeMusterActor[i])) then
        call WC3Poc_NativeMusterClear(i)
    endif
endfunction

function WC3Poc_NativeMusterAction takes player p, integer i, integer site, unit actor, integer choice returns boolean
    local integer port = WC3PocWorldPort[site]
    local integer n = 0
    local integer key = 0
    local integer gold = 0
    local integer wood = 0
    local string label = ""
    local unit target = null
    if i < 0 or i >= 12 or i != GetPlayerId(p) then
        return false
    endif
    if not WC3Poc_NativeMusterReady(p, i, site, actor) or choice == 0 then
        call WC3Poc_NativeMusterClear(i)
        return false
    endif
    if choice < 0 then
        set n = -choice
        if n > WC3PocCrewCount or WC3PocCrewPort[n] != port then
            call WC3Poc_NativeMusterClear(i)
            return false
        endif
        set key = i * 8 + n
        set target = WC3PocCrewUnit[key]
        set label = WC3PocCrewName[n]
        if target == null then
            if WC3PocPortRespect[i * 32 + port] < WC3PocCrewRespect[n] then
                call WC3Poc_NativeMusterClear(i)
                call WC3Poc_Say(p, label + "：尚需本港聲望 " + I2S(WC3PocCrewRespect[n]) + "。")
                return false
            endif
            set gold = WC3PocCrewGold[n]
            set wood = WC3PocCrewLumber[n]
            set label = "招募 " + label
        elseif GetOwningPlayer(target) == p and IsUnitType(target, UNIT_TYPE_HERO) and IsUnitType(target, UNIT_TYPE_DEAD) and GetWidgetLife(target) <= 0.405 then
            set gold = WC3Poc_ProgressReviveGold(p, target)
            set wood = 8
            set label = "復甦 " + label
        else
            call WC3Poc_NativeMusterClear(i)
            call WC3Poc_Say(p, label + "：已在你的同行名冊中，或不符合復甦條件。")
            set target = null
            return false
        endif
    else
        if choice > WC3PocCompanyOfferLast or WC3PocPortRespect[i * 32 + port] < 2 then
            call WC3Poc_NativeMusterClear(i)
            return false
        endif
        if choice >= 4 then
            if port != WC3PocCompanyOfferPort[choice] or not WC3Poc_BranchStudyReady(i, choice) or WC3PocOriginalRank[i] < WC3PocCompanyOfferRank[choice] or WC3PocResearchStage[i] < WC3PocCompanyOfferStudy[choice] or WC3PocPortRespect[i * 32 + port] < WC3PocCompanyOfferTrust[choice] or not WC3Poc_SponsorPetition(i, WC3PocCompanyOfferSponsor[choice]) then
                call WC3Poc_NativeMusterClear(i)
                call WC3Poc_Say(p, WC3PocCompanyOfferName[choice] + "：需符合本港、專門研習、官階、聲望及贊助國條件。")
                return false
            endif
            set gold = WC3PocCompanyOfferGold[choice]
            set wood = WC3PocCompanyOfferLumber[choice]
            set label = WC3PocCompanyOfferName[choice]
        elseif choice == 1 then
            set gold = 45
            set wood = 9
            set label = "港灣守衛"
        elseif choice == 2 then
            set gold = 60
            set wood = 12
            set label = "沿岸弓兵"
        elseif choice == 3 and (port == 1 or port == 8) and WC3PocResearchStage[i] >= 2 and WC3PocPortRespect[i * 32 + port] >= 5 then
            set gold = 105
            set wood = 18
            set label = "驛路槍騎兵"
        else
            call WC3Poc_NativeMusterClear(i)
            call WC3Poc_Say(p, "槍騎兵須於廣州或馬尼拉募兵，並完成沿岸領航及本港 5 聲望。")
            return false
        endif
        set key = i * 8 + 1
        loop
            exitwhen key > i * 8 + 4 or not WC3Poc_CrewAlive(WC3PocCompanyUnit[key], p)
            set key = key + 1
        endloop
        if key > i * 8 + 4 then
            call WC3Poc_NativeMusterClear(i)
            call WC3Poc_Say(p, "已統領 4 支部隊。")
            return false
        endif
    endif
    if WC3PocNativeMusterSite[i] == site and WC3PocNativeMusterActor[i] == actor and WC3PocNativeMusterChoice[i] == choice and WC3PocNativeMusterUnit[i] == target and WC3PocNativeMusterGold[i] == gold and WC3PocNativeMusterWood[i] == wood then
        call WC3Poc_NativeMusterClear(i)
        if choice > 0 then
            call WC3Poc_CompanyHire(p, choice)
            return WC3Poc_CrewAlive(WC3PocCompanyUnit[key], p)
        elseif target == null then
            call WC3Poc_CrewRecruit(p, n, key)
            return WC3Poc_CrewAlive(WC3PocCrewUnit[key], p)
        endif
        call WC3Poc_ProgressRevive(p, target, n)
        set target = null
        return WC3Poc_CrewAlive(WC3PocCrewUnit[key], p)
    endif
    call WC3Poc_NativeMusterClear(i)
    set WC3PocNativeMusterSite[i] = site
    set WC3PocNativeMusterActor[i] = actor
    set WC3PocNativeMusterChoice[i] = choice
    set WC3PocNativeMusterUnit[i] = target
    set WC3PocNativeMusterGold[i] = gold
    set WC3PocNativeMusterWood[i] = wood
    call WC3Poc_Say(p, label + "：" + I2S(gold) + " 金及 " + I2S(wood) + " 木。再按同一募兵指令確認。")
    set target = null
    return true
endfunction

function WC3Poc_NativeMusterStock takes unit contact, integer port returns nothing
    local integer n = 1
    local integer raw = 0
    call AddItemToStock(contact, 'ZQM1', 1, 1)
    call AddItemToStock(contact, 'ZQM2', 1, 1)
    if port == 1 or port == 8 then
        call AddItemToStock(contact, 'ZQM3', 1, 1)
    endif
    loop
        exitwhen n > WC3PocCrewCount
        if WC3PocCrewPort[n] == port then
            set raw = WC3Poc_NativeMusterToken(-n)
            if raw != 0 then
                call AddItemToStock(contact, raw, 1, 1)
            endif
        endif
        set n = n + 1
    endloop
    set n = 4
    loop
        exitwhen n > WC3PocCompanyOfferLast
        if WC3PocCompanyOfferPort[n] == port then
            set raw = WC3Poc_NativeMusterToken(n)
            if raw != 0 then
                call AddItemToStock(contact, raw, 1, 1)
            endif
        endif
        set n = n + 1
    endloop
endfunction

// Direct local freight delivery/return. The token has no commodity value;
// the actual named bonded hull, not any eligible nearby ship, must visit.
function WC3Poc_NativeFreightAction takes player p, integer i, integer site, unit hull, boolean deliver returns boolean
    local integer n = 0
    local integer port = WC3PocWorldPort[site]
    local boolean opening = false
    if i < 0 or i >= 12 or i != GetPlayerId(p) or site <= 0 or WC3PocWorldRole[site] != WC3PocWorldWharf or hull == null or not WC3Poc_UsesBerth(hull) or WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != hull or WC3PocCivicSelectionCount[i] != 1 or (WC3PocCivicWoodActor[i] != hull and WC3PocCivicWoodActor[i] != WC3PocWorldSite[site]) or not WC3Poc_WorldActorAllowed(p, site, hull) or WC3Poc_LocalPort(p) != port then
        return false
    endif
    set n = WC3PocDispatchActive[i]
    if n <= 0 or n > WC3PocDispatchCount then
        call WC3Poc_Say(p, "現時沒有生效的貨運委託。")
        return false
    endif
    if hull != WC3PocDispatchCarrier[i] or hull != WC3PocCarrier[i] or WC3PocCargo[i * 16 + WC3PocDispatchGood[n]] < WC3PocDispatchLots[n] or WC3Poc_HasIllicitPrefix(i, WC3PocDispatchGood[n], WC3PocDispatchLots[n]) then
        call WC3Poc_Say(p, "請帶原委託指定的船隻及足量合法貨物靠泊。")
        return false
    endif
    if WC3PocCouncilRounds >= WC3PocDispatchDeadline[i] then
        call WC3Poc_Say(p, "此貨運委託已超過交貨期限。")
        return false
    endif
    if deliver then
        if WC3PocDispatchTo[n] != port or not WC3Poc_PoliticalTradeOpen(p, port) then
            call WC3Poc_Say(p, "須於指定且開放的收貨港交貨：" + WC3PocPortName[WC3PocDispatchTo[n]])
            return false
        endif
        set opening = WC3PocDispatchOpening[n] and not WC3PocDispatchFulfilled[i * 64 + n]
        call WC3Poc_DispatchClose(p, i, true)
        if WC3PocDispatchActive[i] == 0 and WC3PocDispatchFulfilled[i * 64 + n] then
            if opening then
                call WC3Poc_FreightFollowupLead(p, port, hull)
            endif
            return true
        endif
    elseif WC3PocDispatchFrom[n] == port and WC3Poc_PoliticalTradeOpen(p, port) and not WC3Poc_PoliticalTradeOpen(p, WC3PocDispatchTo[n]) then
        return WC3Poc_DispatchReturn(p, i)
    else
        call WC3Poc_Say(p, "僅在目的港封閉且未過期時，方可於原出發港申請退還保證金。")
    endif
    return false
endfunction

function WC3Poc_NativeMarketClear takes integer i returns nothing
    set WC3PocNativeMarketSite[i] = 0
    set WC3PocNativeMarketHull[i] = null
    set WC3PocNativeMarketChoice[i] = 0
    set WC3PocNativeMarketPrice[i] = 0
    set WC3PocNativeMarketBasis[i] = 0
    set WC3PocNativeMarketOrigin[i] = 0
    set WC3PocNativeMarketReserved[i] = 0
endfunction

// Market contacts are registered as real wharf services but have a fixed
// mode (1 supplies / -1 purchasing) rather than per-player mutable stock.
function WC3Poc_NativeMarketReady takes player p, integer i, integer site, unit hull, integer choice returns boolean
    local integer port = WC3PocWorldPort[site]
    local unit prior = null
    local boolean ready = false
    if i < 0 or i >= 12 or i != GetPlayerId(p) or site <= 0 or WC3PocWorldRole[site] != WC3PocWorldWharf or choice == 0 or (choice > 0 and WC3PocNativeMarketMode[site] != 1) or (choice < 0 and WC3PocNativeMarketMode[site] != -1) or hull == null or not WC3Poc_UsesBerth(hull) or GetOwningPlayer(hull) != p or WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != hull or (WC3PocCargoUsed[i] > 0 and WC3PocCarrier[i] != hull) or not WC3Poc_WorldActorAllowed(p, site, hull) or not WC3Poc_PoliticalTradeOpen(p, port) then
        return false
    endif
    set prior = WC3PocPortVisitor[i]
    set ready = WC3Poc_LocalPort(p) == port and WC3PocPortVisitor[i] == hull
    set WC3PocPortVisitor[i] = prior
    set prior = null
    return ready
endfunction

function WC3Poc_NativeMarketMaintain takes player p, integer i returns nothing
    if WC3PocNativeMarketSite[i] > 0 and (WC3PocUiPage[i] != null or not WC3Poc_NativeMarketReady(p, i, WC3PocNativeMarketSite[i], WC3PocNativeMarketHull[i], WC3PocNativeMarketChoice[i])) then
        call WC3Poc_NativeMarketClear(i)
    endif
endfunction

function WC3Poc_NativeMarketAction takes player p, integer i, integer site, unit hull, integer choice returns boolean
    local integer port = WC3PocWorldPort[site]
    local integer good = choice
    local integer k = 0
    local integer price = 0
    local integer before = 0
    local integer dispatch = 0
    local integer reserved = 0
    local integer basis = 0
    local integer origin = 0
    local integer lot = 0
    local unit prior = null
    local boolean buy = choice > 0
    if i < 0 or i >= 12 or i != GetPlayerId(p) then
        return false
    endif
    if not buy then
        set good = -choice
    endif
    if good <= 0 or good > WC3PocMarketGoods or not WC3Poc_NativeMarketReady(p, i, site, hull, choice) then
        call WC3Poc_NativeMarketClear(i)
        call WC3Poc_Say(p, "請選擇本港商人及正確載貨船隻。")
        return false
    endif
    set k = port * 16 + good
    set before = WC3PocCargo[i * 16 + good]
    if buy then
        if WC3PocMarketOffer[k] <= 0 or WC3PocCargoUsed[i] >= WC3Poc_HoldCapacity(i, hull) then
            call WC3Poc_NativeMarketClear(i)
            call WC3Poc_Say(p, "暫時缺貨或船艙已滿，未有收款。")
            return false
        endif
        set price = WC3Poc_BuyPrice(i, port, k)
    else
        set dispatch = WC3PocDispatchActive[i]
        if dispatch > 0 and WC3PocDispatchGood[dispatch] == good then
            set reserved = WC3PocDispatchLots[dispatch]
        endif
        set lot = WC3Poc_LotBase(i, good) + reserved
        if before <= reserved or WC3PocMarketDemand[k] <= 0 or WC3PocLotIllicit[lot] then
            call WC3Poc_NativeMarketClear(i)
            call WC3Poc_Say(p, "沒有可售的合法未預留貨物，或本港暫不收購。")
            return false
        endif
        set price = WC3Poc_Bid(i, port, k)
        set basis = WC3PocLotBasis[lot]
        set origin = WC3PocLotOrigin[lot]
    endif
    if WC3PocNativeMarketSite[i] == site and WC3PocNativeMarketHull[i] == hull and WC3PocNativeMarketChoice[i] == choice and WC3PocNativeMarketPrice[i] == price and WC3PocNativeMarketBasis[i] == basis and WC3PocNativeMarketOrigin[i] == origin and WC3PocNativeMarketReserved[i] == reserved then
        call WC3Poc_NativeMarketClear(i)
        // Trade uses the actual visitor for first-lot carrier custody. Pin
        // that visitor for this one synchronized callback, not a global shop
        // owner or whichever selected ship happened to arrive first.
        set prior = WC3PocPortVisitor[i]
        set WC3PocPortVisitor[i] = hull
        call WC3Poc_Trade(p, port, good, buy)
        set WC3PocPortVisitor[i] = prior
        set prior = null
        if buy then
            return WC3PocCargo[i * 16 + good] == before + 1 and WC3PocCarrier[i] == hull
        endif
        return WC3PocCargo[i * 16 + good] == before - 1
    endif
    call WC3Poc_NativeMarketClear(i)
    set WC3PocNativeMarketSite[i] = site
    set WC3PocNativeMarketHull[i] = hull
    set WC3PocNativeMarketChoice[i] = choice
    set WC3PocNativeMarketPrice[i] = price
    set WC3PocNativeMarketBasis[i] = basis
    set WC3PocNativeMarketOrigin[i] = origin
    set WC3PocNativeMarketReserved[i] = reserved
    if buy then
        call WC3Poc_Say(p, GetUnitName(hull) + "：買入 1 批" + WC3PocGoodName[good] + "，" + I2S(price) + " 金。再按確認。")
    else
        call WC3Poc_Say(p, GetUnitName(hull) + "：售出 1 批" + WC3PocGoodName[good] + "，" + I2S(price) + " 金。再按確認。")
    endif
    return true
endfunction

function WC3Poc_NativeMarketStock takes unit contact, integer mode returns nothing
    local integer good = 1
    local integer raw = 0
    if mode != 1 and mode != -1 then
        return
    endif
    loop
        exitwhen good > WC3PocMarketGoods
        set raw = WC3Poc_NativeMarketToken(mode * good)
        if raw != 0 then
            call AddItemToStock(contact, raw, 1, 1)
        endif
        set good = good + 1
    endloop
endfunction

function WC3Poc_NativeBookClear takes integer i returns nothing
    set WC3PocNativeBookSite[i] = 0
    set WC3PocNativeBookHull[i] = null
    set WC3PocNativeBookOrder[i] = 0
    set WC3PocNativeBookWindow[i] = 0
    set WC3PocNativeBookPay[i] = 0
    set WC3PocNativeBookRecurring[i] = false
endfunction

function WC3Poc_NativeBookReady takes player p, integer i, integer site, unit hull, integer order returns boolean
    local integer port = WC3PocWorldPort[site]
    local unit prior = null
    local integer localPort = 0
    if i < 0 or i >= 12 or i != GetPlayerId(p) or site <= 0 or WC3PocWorldRole[site] != WC3PocWorldWharf or WC3PocNativeMarketMode[site] != 0 or hull == null or not WC3Poc_UsesBerth(hull) or WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != hull or WC3PocCarrier[i] != hull or not WC3Poc_WorldActorAllowed(p, site, hull) then
        return false
    endif
    set prior = WC3PocPortVisitor[i]
    set localPort = WC3Poc_LocalPort(p)
    set WC3PocPortVisitor[i] = prior
    set prior = null
    if localPort != port then
        return false
    endif
    if order <= 0 or order > WC3PocDispatchCount or WC3PocDispatchActive[i] != 0 or WC3PocDispatchFrom[order] != port or not WC3Poc_DispatchOffer(order) or not WC3Poc_PoliticalTradeOpen(p, port) or not WC3Poc_PoliticalTradeOpen(p, WC3PocDispatchTo[order]) then
        return false
    endif
    if WC3PocDispatchStudy[order] > 0 and not WC3PocBranchStudyDone[i * 32 + WC3PocDispatchStudy[order]] then
        return false
    endif
    if WC3PocCargo[i * 16 + WC3PocDispatchGood[order]] < WC3PocDispatchLots[order] or WC3Poc_HasIllicitPrefix(i, WC3PocDispatchGood[order], WC3PocDispatchLots[order]) then
        return false
    endif
    if WC3PocDispatchClosed[i * 64 + order] and not WC3Poc_DispatchRenewable(i, order) then
        return false
    endif
    return true
endfunction

function WC3Poc_NativeBookMaintain takes player p, integer i returns nothing
    if WC3PocNativeBookSite[i] > 0 and (WC3PocUiPage[i] != null or not WC3Poc_NativeBookReady(p, i, WC3PocNativeBookSite[i], WC3PocNativeBookHull[i], WC3PocNativeBookOrder[i])) then
        call WC3Poc_NativeBookClear(i)
    endif
endfunction

function WC3Poc_NativeBookAction takes player p, integer i, integer site, unit hull, integer order returns boolean
    local integer window = 0
    local integer pay = 0
    local boolean recurring = false
    local string label = ""
    if i < 0 or i >= 12 or i != GetPlayerId(p) then
        return false
    endif
    if not WC3Poc_NativeBookReady(p, i, site, hull, order) then
        call WC3Poc_NativeBookClear(i)
        if order > 0 and order <= WC3PocDispatchCount then
            call WC3Poc_Say(p, WC3PocDispatchTitle[order] + "：需於指定出發港帶同 " + I2S(WC3PocDispatchLots[order]) + " 批" + WC3PocGoodName[WC3PocDispatchGood[order]] + "，並符合開港、研習及委託條件。")
        endif
        return false
    endif
    set recurring = WC3PocDispatchClosed[i * 64 + order]
    set window = WC3Poc_DispatchTerms(p, i, order)
    set pay = WC3PocDispatchPay[order]
    set label = WC3PocDispatchTitle[order]
    if recurring then
        set pay = pay - 8
        set label = "常設委託：" + label
    endif
    if WC3PocNativeBookSite[i] == site and WC3PocNativeBookHull[i] == hull and WC3PocNativeBookOrder[i] == order and WC3PocNativeBookWindow[i] == window and WC3PocNativeBookPay[i] == pay and WC3PocNativeBookRecurring[i] == recurring then
        call WC3Poc_NativeBookClear(i)
        call WC3Poc_DispatchBook(p, i, order, recurring)
        return WC3PocDispatchActive[i] == order and WC3PocDispatchCarrier[i] == hull
    endif
    call WC3Poc_NativeBookClear(i)
    set WC3PocNativeBookSite[i] = site
    set WC3PocNativeBookHull[i] = hull
    set WC3PocNativeBookOrder[i] = order
    set WC3PocNativeBookWindow[i] = window
    set WC3PocNativeBookPay[i] = pay
    set WC3PocNativeBookRecurring[i] = recurring
    call WC3Poc_Say(p, label + " | " + GetUnitName(hull) + " | 送往 " + WC3PocPortName[WC3PocDispatchTo[order]] + "，" + I2S(WC3PocDispatchLots[order]) + " 批" + WC3PocGoodName[WC3PocDispatchGood[order]] + "。保證金 10，貨酬 " + I2S(pay) + "，期限 " + I2S(window) + " 回合。再按確認。")
    return true
endfunction

function WC3Poc_NativeBookStock takes unit contact, integer port returns nothing
    local integer n = 1
    local integer raw = 0
    loop
        exitwhen n > WC3PocDispatchCount
        if WC3PocDispatchFrom[n] == port then
            set raw = WC3Poc_NativeBookToken(n)
            if raw != 0 then
                call AddItemToStock(contact, raw, 1, 1)
            endif
        endif
        set n = n + 1
    endloop
endfunction

// Direct reversible single-lot storage/retrieval from shared private
// warehouse. No sale, new inventory, payment or separate ownership.
function WC3Poc_NativeWarehouseAction takes player p, integer i, integer site, unit hull, integer choice returns boolean
    local integer port = WC3PocWorldPort[site]
    local integer good = choice
    local integer row = 0
    local integer localPort = 0
    local boolean storing = choice > 0
    local boolean moved = false
    local unit prior = null
    if i < 0 or i >= 12 or i != GetPlayerId(p) or site <= 0 or WC3PocWorldRole[site] != WC3PocWorldWharf or (storing and WC3PocNativeMarketMode[site] != 2) or (not storing and WC3PocNativeMarketMode[site] != -2) or hull == null or not WC3Poc_UsesBerth(hull) or GetOwningPlayer(hull) != p or WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != hull or (WC3PocCargoUsed[i] > 0 and WC3PocCarrier[i] != hull) or not WC3Poc_WorldActorAllowed(p, site, hull) or not WC3Poc_WarehouseAccess(p, i, port) then
        call WC3Poc_Say(p, "請以正確船隻在已開放的本港私家貨倉辦理。")
        return false
    endif
    if not storing then
        set good = -choice
    endif
    if good <= 0 or good > WC3PocMarketGoods then
        return false
    endif
    set prior = WC3PocPortVisitor[i]
    set localPort = WC3Poc_LocalPort(p)
    if localPort != port or WC3PocPortVisitor[i] != hull then
        set WC3PocPortVisitor[i] = prior
        set prior = null
        return false
    endif
    // The currently bound actual vessel owns first-lot retrieval. Restore
    // scratch visitor after the original one-lot handler returns.
    set WC3PocPortVisitor[i] = hull
    if storing and WC3PocCargoUsed[i] > 0 and WC3PocCarrier[i] == hull then
        set moved = WC3Poc_WarehouseDeposit(p, port, good)
    elseif not storing then
        set moved = WC3Poc_WarehouseWithdraw(p, port, good)
    endif
    set WC3PocPortVisitor[i] = prior
    set prior = null
    if moved then
        set row = WC3Poc_WarehouseRow(i, port)
        if storing then
            call WC3Poc_Say(p, GetUnitName(hull) + "：存入 1 批" + WC3PocGoodName[good] + "。私家貨倉 " + I2S(WC3PocWarehouseCount[row]) + "/8。")
        else
            call WC3Poc_Say(p, GetUnitName(hull) + "：取出 1 批" + WC3PocGoodName[good] + "。私家貨倉 " + I2S(WC3PocWarehouseCount[row]) + "/8。")
        endif
    else
        call WC3Poc_Say(p, "貨物未移動：請查看貨倉容量、船艙及未預留的合法貨物。")
    endif
    return moved
endfunction

function WC3Poc_NativeWarehouseStock takes unit contact, integer mode returns nothing
    local integer good = 1
    local integer raw = 0
    if mode != 2 and mode != -2 then
        return
    endif
    loop
        exitwhen good > WC3PocMarketGoods
        if mode == 2 then
            set raw = WC3Poc_NativeWarehouseToken(good)
        else
            set raw = WC3Poc_NativeWarehouseToken(-good)
        endif
        if raw != 0 then
            call AddItemToStock(contact, raw, 1, 1)
        endif
        set good = good + 1
    endloop
endfunction

// Event-bound cancellation closes the gap between maintenance ticks.
function WC3Poc_NativeQuestClear takes integer i returns nothing
    set WC3PocNativeQuestSite[i] = 0
    set WC3PocNativeQuestActor[i] = null
    set WC3PocNativeQuestTraveler[i] = null
    set WC3PocNativeQuestStory[i] = 0
    set WC3PocNativeQuestBranch[i] = 0
    set WC3PocNativeQuestAction[i] = 0
    set WC3PocNativeQuestGold[i] = 0
    set WC3PocNativeQuestWood[i] = 0
endfunction

function WC3Poc_NativeQuestReady takes player p, integer i, integer site, unit actor returns boolean
    local integer port = WC3PocWorldPort[site]
    return i >= 0 and i < 12 and GetPlayerId(p) == i and site > 0 and WC3PocWorldRole[site] == WC3PocWorldQuest and WC3PocQuestNpcReady and actor != null and WC3PocCivicSelectionCount[i] == 1 and (WC3PocCivicWoodActor[i] == actor or WC3PocCivicWoodActor[i] == WC3PocWorldSite[site]) and WC3Poc_WorldActorAllowed(p, site, actor) and WC3Poc_QuestNpcNear(p, WC3PocWorldSite[site], actor, port)
endfunction

function WC3Poc_NativeQuestMaintain takes player p, integer i returns nothing
    if WC3PocNativeQuestSite[i] > 0 and (WC3PocUiPage[i] != null or not WC3Poc_NativeQuestReady(p, i, WC3PocNativeQuestSite[i], WC3PocNativeQuestActor[i]) or WC3PocCurrentStory[i] != WC3PocNativeQuestStory[i] or WC3PocCurrentBranch[i] != WC3PocNativeQuestBranch[i] or WC3PocStoryTraveler[i] != WC3PocNativeQuestTraveler[i]) then
        call WC3Poc_NativeQuestClear(i)
    endif
endfunction

function WC3Poc_NativeQuestAction takes player p, integer i, integer site, unit actor, integer action returns boolean
    local integer port = WC3PocWorldPort[site]
    local integer story = WC3PocCurrentStory[i]
    local integer branch = WC3PocCurrentBranch[i]
    local integer choice = 0
    local integer gold = 0
    local integer wood = 0
    local integer oldPort = WC3PocQuestNpcPort[i]
    local unit oldActor = WC3PocQuestNpcActor[i]
    local unit traveler = WC3PocStoryTraveler[i]
    local boolean ok = false
    local string label = ""
    if i < 0 or i >= 12 or GetPlayerId(p) != i then
        return false
    endif
    if action >= 6 and action <= 8 then
        if not WC3Poc_NativeQuestReady(p, i, site, actor) or WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != actor or not IsUnitType(actor, UNIT_TYPE_HERO) or WC3PocBackground[i] != 0 then
            call WC3Poc_Say(p, "請帶自己的船長來選擇一次開局出身。")
            return false
        endif
        call WC3Poc_ChooseOrigin(p, action - 5)
        return WC3PocBackground[i] == action - 5
    endif
    if not WC3Poc_NativeQuestReady(p, i, site, actor) or WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != actor or story <= 0 or story > WC3PocStoryCount or (branch != 0 and branch != story * 2 and branch != story * 2 + 1) then
        call WC3Poc_NativeQuestClear(i)
        call WC3Poc_Say(p, "請先到實際聯絡人處查看可接辦的故事。")
        return false
    endif
    set WC3PocQuestNpcPort[i] = port
    set WC3PocQuestNpcActor[i] = actor
    if WC3Poc_QuestNpcSessionPort(p, i) == port then
        if action == 1 then
            call WC3Poc_NativeQuestClear(i)
            if branch != 0 and traveler == actor and WC3PocStoryDestination[branch] == port then
                call WC3Poc_StoryClose(p, i, true)
                set ok = WC3PocCurrentBranch[i] == 0 and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, story)] == branch
                if ok then
                    call WC3Poc_StoryCompletionCue(p, i, story, branch)
                endif
            else
                call WC3Poc_Say(p, "請將原本受託的旅人帶到指定目的港聯絡人。")
            endif
        elseif action == 3 then
            call WC3Poc_NativeQuestClear(i)
            if branch != 0 and traveler != null and GetUnitTypeId(traveler) != 0 and GetWidgetLife(traveler) > 0.405 and GetOwningPlayer(traveler) == p then
                call WC3Poc_RouteStory(p, i)
                set ok = true
            endif
        elseif action == 2 and branch != 0 then
            set label = "放棄委託（已付費用不退，信任下降1點）"
            set ok = true
        elseif (action == 4 or action == 5) and branch == 0 and WC3PocStoryPort[story] == port and WC3Poc_StoryPlayerGateOpen(story, i) then
            set choice = 2 * story + action - 4
            if WC3Poc_StoryDestinationReady(WC3PocStoryDestination[choice]) and (WC3PocStoryGateKind[story] != 15 or WC3PocCrewUnit[i * 8 + WC3PocStoryGateValue[story]] == actor) then
                set gold = WC3PocStoryCostGold[choice]
                set wood = WC3PocStoryCostLumber[choice]
                set label = WC3PocStoryLabel[choice] + " → " + WC3PocPortName[WC3PocStoryDestination[choice]] + "：" + I2S(gold) + " 金及 " + I2S(wood) + " 木"
                set ok = true
            endif
        endif
        if ok and (action == 2 or action == 4 or action == 5) then
            if WC3PocNativeQuestSite[i] == site and WC3PocNativeQuestActor[i] == actor and WC3PocNativeQuestTraveler[i] == traveler and WC3PocNativeQuestStory[i] == story and WC3PocNativeQuestBranch[i] == branch and WC3PocNativeQuestAction[i] == action and WC3PocNativeQuestGold[i] == gold and WC3PocNativeQuestWood[i] == wood then
                call WC3Poc_NativeQuestClear(i)
                if action == 2 then
                    call WC3Poc_StoryClose(p, i, false)
                    set ok = WC3PocCurrentBranch[i] == 0 and WC3PocStoryResult[WC3Poc_StoryResultIndex(i, story)] == -1
                else
                    call WC3Poc_StoryPick(p, i, action - 4)
                    set ok = WC3PocCurrentBranch[i] == choice and WC3PocStoryTraveler[i] == actor
                    if ok then
                        call WC3Poc_RouteStory(p, i)
                    endif
                endif
            else
                call WC3Poc_NativeQuestClear(i)
                set WC3PocNativeQuestSite[i] = site
                set WC3PocNativeQuestActor[i] = actor
                set WC3PocNativeQuestTraveler[i] = traveler
                set WC3PocNativeQuestStory[i] = story
                set WC3PocNativeQuestBranch[i] = branch
                set WC3PocNativeQuestAction[i] = action
                set WC3PocNativeQuestGold[i] = gold
                set WC3PocNativeQuestWood[i] = wood
                if action == 2 and traveler != null then
                    call WC3Poc_Say(p, WC3PocStoryTitle[story] + "｜" + label + "。原受託旅人：" + GetUnitName(traveler) + "。再次按同一指令確認。")
                else
                    call WC3Poc_Say(p, WC3PocStoryTitle[story] + "｜" + label + "。旅人：" + GetUnitName(actor) + "。再次按同一指令確認。")
                endif
            endif
        endif
    endif
    if not ok then
        call WC3Poc_Say(p, "此任務操作暫不可用，請核對故事、旅人、港口及所需條件。")
        call WC3Poc_NativeQuestClear(i)
        set WC3PocQuestNpcPort[i] = oldPort
        set WC3PocQuestNpcActor[i] = oldActor
    endif
    set oldActor = null
    set traveler = null
    return ok
endfunction

function WC3Poc_NativeCivicClear takes integer i returns nothing
    set WC3PocNativeCivicSite[i] = 0
    set WC3PocNativeCivicActor[i] = null
    set WC3PocNativeCivicTimber[i] = null
    set WC3PocNativeCivicKind[i] = 0
    set WC3PocNativeCivicGold[i] = 0
    set WC3PocNativeCivicWood[i] = 0
    set WC3PocNativeCivicTier[i] = 0
    set WC3PocNativeCivicEpisode[i] = 0
    set WC3PocNativeCivicEnd[i] = 0
    set WC3PocNativeCivicForm[i] = 0
endfunction

function WC3Poc_NativeCivicReady takes player p, integer i, integer site, unit actor returns boolean
    return i >= 0 and i < 12 and GetPlayerId(p) == i and site > 0 and WC3PocWorldRole[site] == WC3PocWorldCouncil and actor != null and not WC3Poc_UsesBerth(actor) and WC3PocCivicSelectionCount[i] == 1 and (WC3PocCivicWoodActor[i] == actor or WC3PocCivicWoodActor[i] == WC3PocWorldSite[site]) and WC3Poc_WorldActorAllowed(p, site, actor) and WC3Poc_PoliticalTradeOpen(p, WC3PocWorldPort[site])
endfunction

function WC3Poc_NativeCivicMaintain takes player p, integer i returns nothing
    if WC3PocNativeCivicSite[i] > 0 and (WC3PocUiPage[i] != null or not WC3Poc_NativeCivicReady(p, i, WC3PocNativeCivicSite[i], WC3PocNativeCivicActor[i])) then
        call WC3Poc_NativeCivicClear(i)
    endif
endfunction

function WC3Poc_NativeCivicAction takes player p, integer i, integer site, unit actor, integer kind returns boolean
    local integer port = WC3PocWorldPort[site]
    local integer tier = WC3PocCivicLevel[port]
    local integer episode = WC3PocPortRepairEpisode[port]
    local integer repairEnd = WC3PocPortRepairUntil[port]
    local integer form = WC3PocCommonwealthForm[i]
    local integer gold = 0
    local integer wood = 0
    local integer row = 0
    local integer prior = 0
    local boolean ok = false
    local string label = ""
    if i < 0 or i >= 12 or GetPlayerId(p) != i then
        return false
    endif
    if not WC3Poc_NativeCivicReady(p, i, site, actor) or WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != actor or WC3Poc_LocalPort(p) != port then
        call WC3Poc_NativeCivicClear(i)
        return false
    endif
    if kind == 3 then
        call WC3Poc_NativeCivicClear(i)
        set prior = WC3PocCivicCredits[port]
        call WC3Poc_CivicCollect(p, port)
        return prior > 0 and WC3PocCivicCredits[port] == 0
    endif
    if kind == 1 and WC3PocSteward[port] == 0 and WC3PocPortRespect[i * 32 + port] >= 6 then
        set gold = 70
        set wood = 15
        set label = "地方管事特許（非領土主權）"
    elseif kind == 2 and WC3PocSteward[port] == i + 1 and tier < 3 and repairEnd <= WC3PocCouncilRounds and WC3PocPoliticalPressure[port] < 5 and WC3PocResearchStage[i] >= tier + 1 then
        set gold = WC3Poc_SponsorWorksPrice(p, WC3PocCivicGood[port], 60 + 35 * tier)
        set wood = 15 + 8 * tier
        set label = WC3PocCivicWorkName[port] + "升至第 " + I2S(tier + 1) + " 級"
    elseif kind == 4 and WC3Poc_CivicCanRebuild(p, port) then
        set gold = 35
        set wood = 8
        set label = "自資重建"
    elseif kind == 5 and WC3Poc_CivicCanRebuild(p, port) and WC3Poc_CommonwealthGoverns(i, port) and WC3PocMarketOffer[port * 16 + 6] > 0 then
        set gold = WC3PocPolityFormRepairGold[form]
        if gold <= 0 or WC3PocCommonwealthTreasury[i] < gold then
            set gold = 0
        endif
        set label = "公帑重建（國庫支付及市集1批硬木）"
    elseif kind == 6 and WC3PocCivicGood[port] == 1 and tier >= 1 and WC3PocResearchStage[i] >= 1 and WC3PocSteward[port] == i + 1 and WC3PocPoliticalPressure[port] < 5 and repairEnd <= WC3PocCouncilRounds and WC3PocGranaryReady[port] == 0 then
        set row = WC3Poc_WarehouseRow(i, port)
        if WC3Poc_WarehouseKindCount(row, 6) >= 2 then
            set gold = 50
            set label = "建糧倉（另耗私家貨倉2批硬木）"
        endif
    endif
    if gold <= 0 then
        call WC3Poc_NativeCivicClear(i)
        call WC3Poc_Say(p, "此地尚未符合管事、信任、研習、物資或重建條件。")
        return false
    endif
    if WC3PocNativeCivicSite[i] == site and WC3PocNativeCivicActor[i] == actor and WC3PocNativeCivicKind[i] == kind and WC3PocNativeCivicGold[i] == gold and WC3PocNativeCivicWood[i] == wood and WC3PocNativeCivicTier[i] == tier and WC3PocNativeCivicEpisode[i] == episode and WC3PocNativeCivicEnd[i] == repairEnd and WC3PocNativeCivicForm[i] == form then
        call WC3Poc_NativeCivicClear(i)
        if kind == 1 then
            call WC3Poc_CivicClaim(p, port)
            set ok = WC3PocSteward[port] == i + 1
        elseif kind == 2 then
            call WC3Poc_CivicImprove(p, port)
            set ok = WC3PocCivicLevel[port] == tier + 1
        elseif kind == 4 then
            call WC3Poc_CivicRebuild(p, port)
            set ok = WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds
        elseif kind == 5 then
            set ok = WC3Poc_CivicRebuildPublic(p, port)
        elseif kind == 6 then
            call WC3Poc_CivicGranary(p, i, port)
            set ok = WC3PocGranaryReady[port] > WC3PocCouncilRounds
        endif
        if ok then
            call PingMinimapForPlayer(p, GetUnitX(WC3PocWorldSite[site]), GetUnitY(WC3PocWorldSite[site]), 3.0)
        endif
        return ok
    endif
    call WC3Poc_NativeCivicClear(i)
    set WC3PocNativeCivicSite[i] = site
    set WC3PocNativeCivicActor[i] = actor
    set WC3PocNativeCivicKind[i] = kind
    set WC3PocNativeCivicGold[i] = gold
    set WC3PocNativeCivicWood[i] = wood
    set WC3PocNativeCivicTier[i] = tier
    set WC3PocNativeCivicEpisode[i] = episode
    set WC3PocNativeCivicEnd[i] = repairEnd
    set WC3PocNativeCivicForm[i] = form
    call WC3Poc_Say(p, WC3PocPortName[port] + "：" + label + "，" + I2S(gold) + " 金及 " + I2S(wood) + " 木。再按同一指令確認。")
    return true
endfunction

// Community contacts share the existing civic quote lifecycle, but bind exact faith state.
function WC3Poc_NativeFaithAction takes player p, integer i, integer site, unit actor, integer kind returns boolean
    local integer port = WC3PocWorldPort[site]
    local integer current = WC3PocFaith[i]
    local integer support = WC3PocFaithSupport[i]
    local integer changes = WC3PocFaithChanges[i]
    local integer host = WC3PocFaithHost[port]
    local integer f = WC3PocAllegiance[i]
    local integer belief = 0
    local integer cost = -1
    local boolean fund = false
    local boolean ok = false
    local string label = ""
    if not WC3Poc_NativeCivicReady(p, i, site, actor) or WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != actor or WC3Poc_LocalPort(p) != port then
        call WC3Poc_NativeCivicClear(i)
        return false
    endif
    if kind >= 7 and kind <= 10 and WC3PocNativeMarketMode[site] == 4 and host > 0 then
        if kind == 10 and current == host and support < 2 and WC3PocPortRespect[i * 32 + port] >= 5 then
            set cost = 5 + 5 * support
            set label = "支持" + WC3PocFaithName[host]
        elseif kind < 10 and (changes == 0 or WC3PocCouncilRounds >= WC3PocFaithChangedAt[i] + 3) then
            if kind == 7 and current == 0 and WC3PocPortRespect[i * 32 + port] >= 5 then
                set cost = 10
                set label = "加入" + WC3PocFaithName[host]
            elseif kind == 8 and current != 0 and current != host and WC3PocPortRespect[i * 32 + port] >= 5 then
                set cost = 10
                set label = "改信" + WC3PocFaithName[host] + "（本港信任減1）"
            elseif kind == 9 and current != 0 then
                set cost = 0
                set label = "退出原有信仰（歷來支持不退還）"
            endif
        endif
    elseif kind >= 11 and kind <= 14 and WC3PocNativeMarketMode[site] == 5 and f > 0 and port == WC3PocFactionSeat[f] and WC3PocPoliticalOwner[port] == f and WC3PocCoastalWar[f] == 0 and WC3PocPortRespect[i * 32 + port] >= 12 then
        set belief = 1 + (kind - 11) / 2
        set fund = ModuloInteger(kind - 11, 2) == 0
        if WC3PocFaithPatron[f * 4 + belief] != fund then
            set cost = 0
            set label = "撤回" + WC3PocFaithName[belief] + "資助（不退還）"
            if fund then
                set cost = 45
                set label = "資助" + WC3PocFaithName[belief]
            endif
        endif
    elseif kind >= 15 and kind <= 16 and WC3PocNativeMarketMode[site] == 5 and port == WC3PocFreePort[i] and WC3Poc_CommonwealthGoverns(i, port) then
        set fund = kind == 15
        if WC3PocFaithCivicGrant[i] != fund then
            if not fund then
                set cost = 0
                set label = "結束公營信仰資助（不退還）"
            elseif WC3PocCommonwealthTreasury[i] >= 9 and WC3PocPoliticalPressure[port] < 5 then
                set cost = 9
                set label = "公帑支持兩個信仰網絡"
            endif
        endif
    endif
    if cost < 0 then
        call WC3Poc_NativeCivicClear(i)
        call WC3Poc_Say(p, "尚未符合本地信仰、信任、官階或公庫條件。")
        return false
    endif
    if WC3PocNativeCivicSite[i] == site and WC3PocNativeCivicActor[i] == actor and WC3PocNativeCivicKind[i] == kind and WC3PocNativeCivicGold[i] == cost and WC3PocNativeCivicTier[i] == current and WC3PocNativeCivicEpisode[i] == changes and WC3PocNativeCivicEnd[i] == support and WC3PocNativeCivicForm[i] == f and WC3PocNativeCivicWood[i] == host then
        call WC3Poc_NativeCivicClear(i)
        if kind <= 10 then
            call WC3Poc_FaithPersonal(p, i, port, kind - 6)
            set ok = WC3PocFaithChanges[i] != changes or WC3PocFaithSupport[i] != support
        elseif kind <= 14 then
            set ok = WC3Poc_FaithSponsor(p, i, port, belief, fund)
        else
            set ok = WC3Poc_FaithCivic(p, i, port, fund)
        endif
        if ok then
            call PingMinimapForPlayer(p, GetUnitX(WC3PocWorldSite[site]), GetUnitY(WC3PocWorldSite[site]), 3.0)
            call WC3Poc_Say(p, label + "：已完成。")
        endif
        return ok
    endif
    call WC3Poc_NativeCivicClear(i)
    set WC3PocNativeCivicSite[i] = site
    set WC3PocNativeCivicActor[i] = actor
    set WC3PocNativeCivicKind[i] = kind
    set WC3PocNativeCivicGold[i] = cost
    set WC3PocNativeCivicTier[i] = current
    set WC3PocNativeCivicEpisode[i] = changes
    set WC3PocNativeCivicEnd[i] = support
    set WC3PocNativeCivicForm[i] = f
    set WC3PocNativeCivicWood[i] = host
    call WC3Poc_Say(p, WC3PocPortName[port] + "：" + label + "，費用 " + I2S(cost) + " 金。再按同一指令確認。")
    return true
endfunction

function WC3Poc_NativeRecoveryAction takes player p, integer i, integer site, unit actor, integer kind returns boolean
    local integer port = WC3PocWorldPort[site]
    local integer tier = WC3PocCivicLevel[port]
    local integer episode = WC3PocPortRepairEpisode[port]
    local integer untilRound = WC3PocPortRepairUntil[port]
    local integer faction = WC3PocOccupationOwner[port]
    local integer row = 0
    local integer gold = 0
    local integer wood = 0
    local item timber = null
    local boolean ok = false
    local string label = ""
    if not WC3Poc_NativeCivicReady(p, i, site, actor) or WC3PocNativeMarketMode[site] != 8 or WC3PocWorldBoundSite[i] != site or WC3PocWorldBoundActor[i] != actor or WC3Poc_LocalPort(p) != port then
        call WC3Poc_NativeCivicClear(i)
        return false
    endif
    set row = WC3Poc_WarehouseRow(i, port)
    if kind == 17 and WC3Poc_CivicCanRebuild(p, port) and WC3Poc_CivicTimberActor(p, i, port) == actor then
        set timber = WC3Poc_CivicSelectedTimber(p, i, port)
        if timber != null then
            set gold = 35
            set wood = 6
            set label = "使用原有木材一件重建"
        endif
    elseif kind == 18 and WC3Poc_CivicCanRebuild(p, port) and WC3Poc_WarehouseAccess(p, i, port) and WC3Poc_WarehouseKindCount(row, 6) >= 1 then
        set gold = 35
        set wood = 6
        set label = "使用私家貨倉硬木一批重建"
    elseif (kind == 19 or kind == 20) and faction > 0 and WC3PocPoliticalOwner[port] == faction and WC3PocAllegiance[i] == faction and WC3PocSteward[port] == i + 1 and WC3PocPoliticalPressure[port] < 5 and untilRound > WC3PocCouncilRounds and WC3PocOccupationChoice[port] == 0 then
        if kind == 19 and tier > 0 and WC3Poc_WarehouseAccess(p, i, port) and WC3Poc_WarehouseKindCount(row, 1) >= 1 and WC3PocMarketOffer[port * 16 + 1] < WC3PocOfferCap[port * 16 + 1] then
            set gold = 24
            set label = "賑濟政策（私家米糧一批，加快重建）"
        elseif kind == 20 and WC3PocLocalReserve[port] < WC3Poc_ReserveCap(port) and WC3PocMarketOffer[port * 16 + 1] >= 3 then
            set gold = 18
            set label = "預備軍糧政策（公營市集兩批米糧）"
        endif
    endif
    if gold == 0 then
        call WC3Poc_NativeCivicClear(i)
        call WC3Poc_Say(p, "本港未符合重建、管事、物資或征服後政策條件。")
        set timber = null
        return false
    endif
    if WC3PocNativeCivicSite[i] == site and WC3PocNativeCivicActor[i] == actor and WC3PocNativeCivicTimber[i] == timber and WC3PocNativeCivicKind[i] == kind and WC3PocNativeCivicGold[i] == gold and WC3PocNativeCivicWood[i] == wood and WC3PocNativeCivicTier[i] == tier and WC3PocNativeCivicEpisode[i] == episode and WC3PocNativeCivicEnd[i] == untilRound and WC3PocNativeCivicForm[i] == faction then
        call WC3Poc_NativeCivicClear(i)
        if kind == 17 then
            call WC3Poc_CivicRebuildWoodExact(p, port, actor, timber)
            set ok = WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds
        elseif kind == 18 then
            call WC3Poc_CivicRebuildStore(p, port)
            set ok = WC3PocPortRepairUntil[port] <= WC3PocCouncilRounds
        else
            set ok = WC3Poc_OccupationPolicy(p, port, kind - 18)
        endif
        if ok then
            call PingMinimapForPlayer(p, GetUnitX(WC3PocWorldSite[site]), GetUnitY(WC3PocWorldSite[site]), 3.0)
        endif
        set timber = null
        return ok
    endif
    call WC3Poc_NativeCivicClear(i)
    set WC3PocNativeCivicSite[i] = site
    set WC3PocNativeCivicActor[i] = actor
    set WC3PocNativeCivicTimber[i] = timber
    set WC3PocNativeCivicKind[i] = kind
    set WC3PocNativeCivicGold[i] = gold
    set WC3PocNativeCivicWood[i] = wood
    set WC3PocNativeCivicTier[i] = tier
    set WC3PocNativeCivicEpisode[i] = episode
    set WC3PocNativeCivicEnd[i] = untilRound
    set WC3PocNativeCivicForm[i] = faction
    call WC3Poc_Say(p, WC3PocPortName[port] + "：" + label + "，" + I2S(gold) + " 金及 " + I2S(wood) + " 木。再按同一指令確認。")
    set timber = null
    return true
endfunction

function WC3Poc_NativeQuoteSelect takes integer i, unit target returns nothing
    if WC3PocNativeCivicSite[i] > 0 and target != WC3PocNativeCivicActor[i] and target != WC3PocWorldSite[WC3PocNativeCivicSite[i]] then
        call WC3Poc_NativeCivicClear(i)
    endif
    if WC3PocNativeQuestSite[i] > 0 and target != WC3PocNativeQuestActor[i] and target != WC3PocWorldSite[WC3PocNativeQuestSite[i]] then
        call WC3Poc_NativeQuestClear(i)
    endif
    if WC3PocNativeBagSite[i] > 0 and target != WC3PocNativeBagHero[i] and target != WC3PocWorldSite[WC3PocNativeBagSite[i]] then
        call WC3Poc_NativeBagClear(i)
    endif
    if WC3PocNativeRepairSite[i] > 0 and target != WC3PocNativeRepairHull[i] and target != WC3PocWorldSite[WC3PocNativeRepairSite[i]] then
        call WC3Poc_NativeRepairClear(i)
    endif
    if WC3PocNativeStudySite[i] > 0 and target != WC3PocNativeStudyActor[i] and target != WC3PocWorldSite[WC3PocNativeStudySite[i]] then
        call WC3Poc_NativeStudyClear(i)
    endif
    if WC3PocNativeMusterSite[i] > 0 and target != WC3PocNativeMusterActor[i] and target != WC3PocWorldSite[WC3PocNativeMusterSite[i]] then
        call WC3Poc_NativeMusterClear(i)
    endif
    if WC3PocNativeMarketSite[i] > 0 and target != WC3PocNativeMarketHull[i] and target != WC3PocWorldSite[WC3PocNativeMarketSite[i]] then
        call WC3Poc_NativeMarketClear(i)
    endif
    if WC3PocNativeCommissionSite[i] > 0 and target != WC3PocNativeCommissionActor[i] and target != WC3PocWorldSite[WC3PocNativeCommissionSite[i]] then
        call WC3Poc_NativeCommissionClear(i)
    endif
    if WC3PocNativeBookSite[i] > 0 and target != WC3PocNativeBookHull[i] and target != WC3PocWorldSite[WC3PocNativeBookSite[i]] then
        call WC3Poc_NativeBookClear(i)
    endif
endfunction

function WC3Poc_NativeServiceCommand takes unit contact, unit visitor, item sold returns boolean
    local player p = null
    local integer raw = 0
    local integer site = 0
    local integer i = 0
    local integer role = 0
    local integer action = 0
    local integer bag = 0
    local integer study = -1
    local integer muster = 0
    local integer market = 0
    local integer book = 0
    local integer warehouse = 0
    local integer commission = 0
    local integer quest = 0
    local integer civic = 0
    local integer survey = 0
    local boolean opened = false
    local integer oldContextSite = 0
    local unit oldContextActor = null
    local unit oldContextYardHull = null
    local integer oldContextYardSite = 0
    local integer oldBoundSite = 0
    local unit oldBoundActor = null
    local unit oldBoundVessel = null
    local unit oldBoundCompany = null
    local integer oldLastLocation = 0
    local integer oldLastRole = 0
    local string oldLastContact = null
    local unit oldPreferredCarrier = null
    if sold == null then
        return false
    endif
    set raw = GetItemTypeId(sold)
    set role = WC3Poc_NativeServiceRole(raw)
    if role == 0 then
        return false
    endif
    // Recognized private tokens cannot become cargo, even for a rejected visit.
    call RemoveItem(sold)
    if not WC3PocWorldLive or contact == null or visitor == null then
        return false
    endif
    set site = WC3Poc_WorldSiteAt(contact)
    if site <= 0 or not WC3PocNativeServiceEnabled[site] or WC3PocWorldSite[site] != contact or GetUnitTypeId(contact) != 'nvil' or GetOwningPlayer(contact) != Player(PLAYER_NEUTRAL_PASSIVE) or WC3PocWorldRole[site] != role then
        return false
    endif
    set p = GetOwningPlayer(visitor)
    set i = GetPlayerId(p)
    if i < 0 or i >= 12 or GetPlayerController(p) != MAP_CONTROL_USER or GetPlayerSlotState(p) != PLAYER_SLOT_STATE_PLAYING or WC3PocCivicSelectionCount[i] != 1 or (WC3PocCivicWoodActor[i] != contact and WC3PocCivicWoodActor[i] != visitor) or WC3PocUiPage[i] != null or not WC3Poc_WorldActorAllowed(p, site, visitor) then
        set p = null
        return false
    endif
    set action = WC3Poc_NativeServiceAction(raw)
    set bag = WC3Poc_NativeBagNumber(raw)
    set study = WC3Poc_NativeStudyNumber(raw)
    set muster = WC3Poc_NativeMusterNumber(raw)
    set market = WC3Poc_NativeMarketNumber(raw)
    set book = WC3Poc_NativeBookNumber(raw)
    set warehouse = WC3Poc_NativeWarehouseNumber(raw)
    set commission = WC3Poc_NativeCommissionNumber(raw)
    set quest = WC3Poc_NativeQuestNumber(raw)
    set civic = WC3Poc_NativeCivicNumber(raw)
    set survey = WC3Poc_NativeSurveyNumber(raw)
    if civic == 0 then
        call WC3Poc_NativeCivicClear(i)
    endif
    if quest != 2 and quest != 4 and quest != 5 then
        call WC3Poc_NativeQuestClear(i)
    endif
    if commission == 0 then
        call WC3Poc_NativeCommissionClear(i)
    endif
    if book == 0 then
        call WC3Poc_NativeBookClear(i)
    endif
    if market == 0 then
        call WC3Poc_NativeMarketClear(i)
    endif
    if (survey > 0 and WC3PocNativeMarketMode[site] != 7) or (civic > 0 and civic <= 6 and WC3PocNativeMarketMode[site] != 0) or (civic >= 7 and civic <= 10 and WC3PocNativeMarketMode[site] != 4) or (civic >= 11 and civic <= 16 and WC3PocNativeMarketMode[site] != 5) or (civic >= 17 and WC3PocNativeMarketMode[site] != 8) or (civic < 7 and market == 0 and warehouse == 0 and commission == 0 and WC3PocNativeMarketMode[site] != 0 and not (WC3PocNativeMarketMode[site] == 6 and (raw == 'ZQRP' or WC3Poc_NativeFittingNumber(raw) > 0)) and not (WC3PocNativeMarketMode[site] == 7 and survey > 0)) or (commission > 0 and WC3PocNativeMarketMode[site] != 3) or (market > 0 and WC3PocNativeMarketMode[site] != 1) or (market < 0 and WC3PocNativeMarketMode[site] != -1) or (warehouse > 0 and WC3PocNativeMarketMode[site] != 2) or (warehouse < 0 and WC3PocNativeMarketMode[site] != -2) then
        set p = null
        return false
    endif
    if muster == 0 then
        call WC3Poc_NativeMusterClear(i)
    endif
    if study < 0 then
        call WC3Poc_NativeStudyClear(i)
    endif
    if bag == 0 then
        call WC3Poc_NativeBagClear(i)
    endif
    if raw != 'ZQRP' and WC3Poc_NativeFittingNumber(raw) == 0 and survey == 0 then
        call WC3Poc_NativeRepairClear(i)
    endif
    if WC3Poc_NativeEscortNumber(raw) > 0 then
        set opened = WC3Poc_NativeEscortAction(p, i, site, visitor, WC3Poc_NativeEscortNumber(raw))
        set p = null
        return opened
    endif
    if role == WC3PocWorldOutfitter and not IsUnitType(visitor, UNIT_TYPE_HERO) then
        set p = null
        return false
    endif
    if role == WC3PocWorldWharf and action <= 4 and (not WC3Poc_UsesBerth(visitor) or (WC3PocCargoUsed[i] > 0 and WC3PocCarrier[i] != visitor)) then
        set p = null
        return false
    endif
    if (role == WC3PocWorldYard or role == WC3PocWorldWharf) and action == 7 and not WC3Poc_UsesBerth(visitor) then
        set p = null
        return false
    endif
    if role == WC3PocWorldCouncil and action == 10 and i >= 6 then
        set p = null
        return false
    endif
    if raw == 'ZQCM' and WC3Poc_CountryCommendationPort(i, WC3Poc_OriginalSponsor(i)) != WC3PocWorldPort[site] then
        call WC3Poc_Say(p, "尚未符合本港國家嘉獎資格，請查閱國家官階。")
        set p = null
        return false
    endif
    // A rejected shared action must leave the previous binding intact.
    set oldContextSite = WC3PocWorldContextSite[i]
    set oldContextActor = WC3PocWorldContextActor[i]
    set oldContextYardHull = WC3PocWorldContextYardHull[i]
    set oldContextYardSite = WC3PocWorldContextYardSite[i]
    set oldBoundSite = WC3PocWorldBoundSite[i]
    set oldBoundActor = WC3PocWorldBoundActor[i]
    set oldBoundVessel = WC3PocWorldBoundVessel[i]
    set oldBoundCompany = WC3PocWorldBoundCompany[i]
    set oldLastLocation = WC3PocWorldLastLocation[i]
    set oldLastRole = WC3PocWorldLastRole[i]
    set oldLastContact = WC3PocWorldLastContact[i]
    set oldPreferredCarrier = WC3PocPreferredCarrier[i]
    if survey > 0 then
        set opened = WC3Poc_NativeSurveyStart(p, i, site, visitor, survey)
    elseif raw == 'ZQRP' then
        set opened = WC3Poc_NativeRepairAction(p, i, site, visitor)
    elseif WC3Poc_NativeFittingNumber(raw) > 0 then
        set opened = WC3Poc_NativeFittingAction(p, i, site, visitor, WC3Poc_NativeFittingNumber(raw))
    elseif raw == 'ZQTK' or raw == 'ZQOF' then
        set opened = WC3Poc_WorldOpen(p, site, visitor)
    elseif action > 0 or bag > 0 or study >= 0 or muster != 0 or raw == 'ZQFD' or raw == 'ZQFB' or market != 0 or book > 0 or warehouse != 0 or commission > 0 or quest > 0 or civic > 0 then
        // Bind the exact native event customer, never search for a different
        // hero or ship. All service transactions remain in the shared handlers.
        set WC3PocWorldContextSite[i] = site
        set WC3PocWorldContextActor[i] = visitor
        if raw == 'ZQHD' then
            set WC3PocWorldContextYardHull[i] = visitor
            set WC3PocWorldContextYardSite[i] = WC3Poc_WorldServiceYardSite(p, WC3PocWorldPort[site], visitor)
        endif
        set WC3PocWorldBoundSite[i] = site
        set WC3PocWorldBoundActor[i] = visitor
        set WC3PocWorldBoundVessel[i] = null
        set WC3PocWorldBoundCompany[i] = null
        set WC3PocWorldLastLocation[i] = WC3PocWorldPort[site]
        set WC3PocWorldLastRole[i] = role
        set WC3PocWorldLastContact[i] = WC3PocWorldName[site]
        if civic > 16 then
            set opened = WC3Poc_NativeRecoveryAction(p, i, site, visitor, civic)
        elseif civic > 6 then
            set opened = WC3Poc_NativeFaithAction(p, i, site, visitor, civic)
        elseif civic > 0 then
            set opened = WC3Poc_NativeCivicAction(p, i, site, visitor, civic)
        elseif quest > 0 then
            set opened = WC3Poc_NativeQuestAction(p, i, site, visitor, quest)
        elseif commission > 0 then
            set opened = WC3Poc_NativeCommissionAction(p, i, site, visitor, commission)
        elseif bag > 0 then
            set opened = WC3Poc_NativeBagAction(p, i, site, visitor, bag)
        elseif study >= 0 then
            set opened = WC3Poc_NativeStudyAction(p, i, site, visitor, study)
        elseif muster != 0 then
            set opened = WC3Poc_NativeMusterAction(p, i, site, visitor, muster)
        elseif raw == 'ZQFD' or raw == 'ZQFB' then
            set opened = WC3Poc_NativeFreightAction(p, i, site, visitor, raw == 'ZQFD')
        elseif market != 0 then
            set opened = WC3Poc_NativeMarketAction(p, i, site, visitor, market)
        elseif book > 0 then
            set opened = WC3Poc_NativeBookAction(p, i, site, visitor, book)
        elseif warehouse != 0 then
            set opened = WC3Poc_NativeWarehouseAction(p, i, site, visitor, warehouse)
        else
            set opened = WC3Poc_WorldAction(p, i, action)
        endif
    endif
    if not opened then
        set WC3PocWorldContextSite[i] = oldContextSite
        set WC3PocWorldContextActor[i] = oldContextActor
        set WC3PocWorldContextYardHull[i] = oldContextYardHull
        set WC3PocWorldContextYardSite[i] = oldContextYardSite
        set WC3PocWorldBoundSite[i] = oldBoundSite
        set WC3PocWorldBoundActor[i] = oldBoundActor
        set WC3PocWorldBoundVessel[i] = oldBoundVessel
        set WC3PocWorldBoundCompany[i] = oldBoundCompany
        set WC3PocWorldLastLocation[i] = oldLastLocation
        set WC3PocWorldLastRole[i] = oldLastRole
        set WC3PocWorldLastContact[i] = oldLastContact
        set WC3PocPreferredCarrier[i] = oldPreferredCarrier
    endif
    set oldContextActor = null
    set oldContextYardHull = null
    set oldBoundActor = null
    set oldBoundVessel = null
    set oldBoundCompany = null
    set oldPreferredCarrier = null
    set oldLastContact = null
    set p = null
    return opened
endfunction

function WC3Poc_NativeServiceSale takes nothing returns nothing
    call WC3Poc_NativeServiceCommand(GetSellingUnit(), GetBuyingUnit(), GetSoldItem())
endfunction

function WC3Poc_NativeServiceListener takes unit contact returns boolean
    local trigger sold = CreateTrigger()
    local boolean listening = false
    if sold != null then
        if TriggerRegisterUnitEvent(sold, contact, EVENT_UNIT_SELL_ITEM) != null and TriggerAddAction(sold, function WC3Poc_NativeServiceSale) != null then
            set listening = true
        else
            call DestroyTrigger(sold)
        endif
    endif
    set sold = null
    return listening
endfunction

// Called only after the fixture has registered a newly created nvil anchor.
// Existing shop abilities and native original shipyards are never modified.
function WC3Poc_NativeServiceSetup takes unit contact returns nothing
    local integer site = WC3Poc_WorldSiteAt(contact)
    local integer role = 0
    if site <= 0 or WC3PocNativeServiceEnabled[site] or WC3PocWorldSite[site] != contact or GetUnitTypeId(contact) != 'nvil' or GetOwningPlayer(contact) != Player(PLAYER_NEUTRAL_PASSIVE) or GetUnitAbilityLevel(contact, 'Aneu') > 0 or GetUnitAbilityLevel(contact, 'Apit') > 0 then
        return
    endif
    set role = WC3PocWorldRole[site]
    if role < WC3PocWorldQuest or role > WC3PocWorldOutfitter then
        return
    endif
    if not UnitAddAbility(contact, 'Aneu') then
        return
    endif
    if not UnitAddAbility(contact, 'Apit') then
        call UnitRemoveAbility(contact, 'Aneu')
        return
    endif
    if not WC3Poc_NativeServiceListener(contact) then
        call UnitRemoveAbility(contact, 'Apit')
        call UnitRemoveAbility(contact, 'Aneu')
        return
    endif
    call PauseUnit(contact, false)
    if role == WC3PocWorldQuest then
        call AddItemToStock(contact, 'ZQTK', 1, 1)
        call AddItemToStock(contact, 'ZQL1', 1, 1)
        call AddItemToStock(contact, 'ZQL2', 1, 1)
        call AddItemToStock(contact, 'ZQL3', 1, 1)
        call AddItemToStock(contact, 'ZQL4', 1, 1)
        call AddItemToStock(contact, 'ZQL5', 1, 1)
        call AddItemToStock(contact, 'ZQL6', 1, 1)
        call AddItemToStock(contact, 'ZQL7', 1, 1)
        call AddItemToStock(contact, 'ZQL8', 1, 1)
    elseif role == WC3PocWorldWharf and (WC3PocNativeMarketMode[site] == 2 or WC3PocNativeMarketMode[site] == -2) then
        call WC3Poc_NativeWarehouseStock(contact, WC3PocNativeMarketMode[site])
    elseif role == WC3PocWorldWharf and WC3PocNativeMarketMode[site] != 0 then
        call WC3Poc_NativeMarketStock(contact, WC3PocNativeMarketMode[site])
    elseif role == WC3PocWorldWharf then
        call WC3Poc_NativeBookStock(contact, WC3PocWorldPort[site])
        call WC3Poc_NativeEscortStock(contact, WC3PocWorldPort[site])
        call AddItemToStock(contact, 'ZQFD', 1, 1)
        call AddItemToStock(contact, 'ZQFB', 1, 1)
        call AddItemToStock(contact, 'ZQCH', 1, 1)
        call AddItemToStock(contact, 'ZQHD', 1, 1)
        call AddItemToStock(contact, 'ZQIR', 1, 1)
        call AddItemToStock(contact, 'ZQST', 1, 1)
    elseif role == WC3PocWorldYard and WC3PocNativeMarketMode[site] == 7 then
        call AddItemToStock(contact, 'ZYS1', 1, 1)
        call AddItemToStock(contact, 'ZYS2', 1, 1)
        call AddItemToStock(contact, 'ZYS3', 1, 1)
    elseif role == WC3PocWorldYard and WC3PocNativeMarketMode[site] == 3 then
        call WC3Poc_NativeCommissionStock(contact, WC3PocWorldPort[site])
    elseif role == WC3PocWorldYard then
        call AddItemToStock(contact, 'ZQRP', 1, 1)
        call AddItemToStock(contact, 'ZQF1', 1, 1)
        call AddItemToStock(contact, 'ZQF2', 1, 1)
        call AddItemToStock(contact, 'ZQF3', 1, 1)
        call AddItemToStock(contact, 'ZQF5', 1, 1)
        call AddItemToStock(contact, 'ZQF6', 1, 1)
    elseif role == WC3PocWorldCouncil and WC3PocNativeMarketMode[site] == 8 then
        call AddItemToStock(contact, 'ZRR1', 1, 1)
        call AddItemToStock(contact, 'ZRR2', 1, 1)
        call AddItemToStock(contact, 'ZRR3', 1, 1)
        call AddItemToStock(contact, 'ZRR4', 1, 1)
    elseif role == WC3PocWorldCouncil and WC3PocNativeMarketMode[site] == 4 then
        call AddItemToStock(contact, 'ZVU1', 1, 1)
        call AddItemToStock(contact, 'ZVU2', 1, 1)
        call AddItemToStock(contact, 'ZVU3', 1, 1)
        call AddItemToStock(contact, 'ZVU4', 1, 1)
    elseif role == WC3PocWorldCouncil and WC3PocNativeMarketMode[site] == 5 then
        call AddItemToStock(contact, 'ZVU5', 1, 1)
        call AddItemToStock(contact, 'ZVU6', 1, 1)
        call AddItemToStock(contact, 'ZVU7', 1, 1)
        call AddItemToStock(contact, 'ZVU8', 1, 1)
        call AddItemToStock(contact, 'ZVU9', 1, 1)
        call AddItemToStock(contact, 'ZVUA', 1, 1)
    elseif role == WC3PocWorldCouncil then
        call AddItemToStock(contact, 'ZQV1', 1, 1)
        call AddItemToStock(contact, 'ZQV2', 1, 1)
        call AddItemToStock(contact, 'ZQV3', 1, 1)
        call AddItemToStock(contact, 'ZQV4', 1, 1)
        call AddItemToStock(contact, 'ZQV5', 1, 1)
        call AddItemToStock(contact, 'ZQV6', 1, 1)
        call AddItemToStock(contact, 'ZQCO', 1, 1)
        call AddItemToStock(contact, 'ZQDI', 1, 1)
        call AddItemToStock(contact, 'ZQRE', 1, 1)
        call AddItemToStock(contact, 'ZQOR', 1, 1)
        call AddItemToStock(contact, 'ZQCM', 1, 1)
    elseif role == WC3PocWorldSchool then
        call WC3Poc_NativeSchoolStock(contact, WC3PocWorldPort[site])
    elseif role == WC3PocWorldMuster then
        call WC3Poc_NativeMusterStock(contact, WC3PocWorldPort[site])
    elseif role == WC3PocWorldOutfitter then
        call AddItemToStock(contact, 'ZQB1', 1, 1)
        call AddItemToStock(contact, 'ZQB2', 1, 1)
        call AddItemToStock(contact, 'ZQB3', 1, 1)
        call AddItemToStock(contact, 'ZQB4', 1, 1)
        call AddItemToStock(contact, 'ZQB5', 1, 1)
        call AddItemToStock(contact, 'ZQB6', 1, 1)
        call AddItemToStock(contact, 'ZQOF', 1, 1)
    endif
    // AddItemToStock returns nothing; this is attempted setup, not native
    // proof that the stock buttons appear. Context click remains available.
    set WC3PocNativeServiceEnabled[site] = true
endfunction

// Physical market attendants: their exact registered shop handle owns the
// fixed six-command mode. No duplicate goods/economy or decorative proxy.
function WC3Poc_NativeMarketPlace takes integer port, integer mode, real x, real y returns nothing
    local unit contact = null
    local integer site = 0
    local integer n = 1
    local string label = ""
    if port < 1 or port > WC3PocPortCount or (mode != 1 and mode != -1 and mode != 2 and mode != -2 and mode != 3 and mode != 4 and mode != 5 and mode != 6 and mode != 7 and mode != 8) or WC3PocWorldSkin[WC3PocWorldWharf] == 0 or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        return
    endif
    loop
        exitwhen n > WC3PocWorldCount
        if WC3PocWorldPort[n] == port and WC3PocNativeMarketMode[n] == mode then
            return
        endif
        set n = n + 1
    endloop
    if mode == 1 then
        set label = "貨物供應商"
    elseif mode == -1 then
        set label = "貨物收購商"
    elseif mode == 2 then
        set label = "私家貨倉・存貨"
    elseif mode == 3 then
        set label = "船匠・新船建造"
    elseif mode == 4 then
        set label = "本地信仰社群"
    elseif mode == 5 then
        set label = "社群資助公所"
    elseif mode == 6 then
        set label = "船匠・維修與改裝"
    elseif mode == 7 then
        set label = "琉球海圖勘察署"
    elseif mode == 8 then
        set label = "地方重建及救濟公所"
    else
        set label = "私家貨倉・提貨"
    endif
    set contact = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'nvil', x, y, 270.0)
    if contact != null and GetUnitTypeId(contact) == 'nvil' and RAbsBJ(GetUnitX(contact) - x) <= 16.0 and RAbsBJ(GetUnitY(contact) - y) <= 16.0 then
        call SetUnitPathing(contact, false)
        call SetUnitInvulnerable(contact, true)
        call PauseUnit(contact, true)
        call BlzSetUnitName(contact, label)
        if mode == 1 then
            call SetUnitVertexColor(contact, 255, 220, 170, 255)
        elseif mode == -1 then
            call SetUnitVertexColor(contact, 170, 225, 255, 255)
        elseif mode == 2 then
            call SetUnitVertexColor(contact, 185, 235, 170, 255)
        elseif mode == 3 then
            call SetUnitVertexColor(contact, 235, 195, 125, 255)
        else
            call SetUnitVertexColor(contact, 225, 195, 255, 255)
        endif
        if mode == 4 or mode == 5 or mode == 8 then
            set site = WC3Poc_WorldRegister(contact, port, WC3PocWorldCouncil, label)
        elseif mode == 3 or mode == 6 or mode == 7 then
            set site = WC3Poc_WorldRegister(contact, port, WC3PocWorldYard, label)
        else
            set site = WC3Poc_WorldRegister(contact, port, WC3PocWorldWharf, label)
        endif
        if site > 0 then
            set WC3PocNativeMarketMode[site] = mode
            call WC3Poc_NativeServiceSetup(contact)
        endif
    endif
    if site == 0 and contact != null then
        call RemoveUnit(contact)
    endif
    set contact = null
endfunction
