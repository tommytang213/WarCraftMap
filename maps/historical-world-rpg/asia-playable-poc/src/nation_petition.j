// Membership at exact authority-backed land councils (Ming/Annam) or
// original residence-backed coastal council (Portuguese company).
function WC3Poc_NationOfficeOwner takes integer site, integer n returns unit
    local integer region = 0
    local integer port = 0
    local integer k = 1
    local unit seat = null
    local unit result = null
    local integer count = 0
    if site >= 1024 and WC3Poc_RegionSiteRole(site) == 4 and WC3Poc_RegionSiteAt(WC3PocRegionSite[site]) == site then
        set region = WC3Poc_RegionOfSite(site)
        if WC3PocRegionKind[region] != 2 then
            return null
        endif
        loop
            exitwhen k > WC3PocRegionAuthorityCount[region]
            set seat = WC3PocRegionAuthority[region * 4 + k]
            if seat != null and GetUnitTypeId(seat) == 'h00T' and GetWidgetLife(seat) > 0.405 then
                set count = count + 1
                if GetPlayerId(GetOwningPlayer(seat)) != n and not (n == 10 and GetPlayerId(GetOwningPlayer(seat)) == 9) then
                    set seat = null
                    set result = null
                    return null
                endif
                if result == null then
                    set result = seat
                endif
            endif
            set k = k + 1
        endloop
        set seat = null
        return result
    endif
    if site > 0 and site <= WC3PocWorldCount and WC3PocWorldRole[site] == WC3PocWorldCouncil and WC3PocNativeMarketMode[site] == 0 and WC3Poc_WorldSiteAt(WC3PocWorldSite[site]) == site then
        set port = WC3PocWorldPort[site]
        set seat = WC3Poc_OriginalResidence(port)
        if seat != null and GetUnitTypeId(seat) == 'h00T' and GetWidgetLife(seat) > 0.405 and (GetPlayerId(GetOwningPlayer(seat)) == n or (n == 10 and GetPlayerId(GetOwningPlayer(seat)) == 9)) then
            return seat
        endif
    endif
    set seat = null
    return null
endfunction

function WC3Poc_NationOfficeReady takes player p, integer i, integer site, unit hero, integer n returns boolean
    local unit seat = WC3Poc_NationOfficeOwner(site, n)
    local unit prior = null
    local boolean ready = false
    if i < 0 or i >= 6 or GetPlayerId(p) != i or not WC3Poc_NationValid(n) or WC3PocNationImperial[i] or WC3PocNationBusy[i] or not WC3PocBootComplete or GetPlayerController(p) != MAP_CONTROL_USER or GetPlayerSlotState(p) != PLAYER_SLOT_STATE_PLAYING or WC3PocCivicSelectionCount[i] != 1 or WC3PocCivicWoodActor[i] != hero or hero == null or GetOwningPlayer(hero) != p or not IsUnitType(hero, UNIT_TYPE_HERO) or not WC3Poc_PortVisitorValid(hero) or WC3Poc_UsesBerth(hero) or seat == null or IsUnitEnemy(seat, p) or IsPlayerEnemy(p, GetOwningPlayer(seat)) then
        set seat = null
        return false
    endif
    set seat = null
    if site >= 1024 then
        return WC3Poc_RegionActorReady(p, i, site, hero, 4)
    endif
    set prior = WC3PocPortVisitor[i]
    set ready = WC3Poc_WorldActorAllowed(p, site, hero)
    set WC3PocPortVisitor[i] = prior
    set prior = null
    return ready
endfunction

function WC3Poc_NationNearbyOffice takes player p, integer i, integer n returns integer
    local integer site = 1
    local integer region = 1
    local unit hero = WC3PocCivicWoodActor[i]
    loop
        exitwhen site > WC3PocWorldCount
        if WC3Poc_NationOfficeReady(p, i, site, hero, n) then
            set hero = null
            return site
        endif
        set site = site + 1
    endloop
    loop
        exitwhen region > 96
        set site = 1024 + region * 8 + 4
        if WC3Poc_NationOfficeReady(p, i, site, hero, n) then
            set hero = null
            return site
        endif
        set region = region + 1
    endloop
    set hero = null
    return 0
endfunction

function WC3Poc_NationOfficePing takes player p, integer i, integer n returns nothing
    local integer site = 1
    local integer region = 1
    local integer best = 0
    local real bestDistance = 100000000000.
    local real dx = 0.
    local real dy = 0.
    local real distance = 0.
    local unit contact = null
    local unit hero = WC3PocCivicWoodActor[i]
    if i < 0 or i >= 6 or GetPlayerId(p) != i or not WC3Poc_NationValid(n) then
        set hero = null
        return
    endif
    if hero == null or GetOwningPlayer(hero) != p or not WC3Poc_PortVisitorValid(hero) or not IsUnitType(hero, UNIT_TYPE_HERO) then
        set hero = WC3PocStarterCaptain[i]
    endif
    if hero == null or GetOwningPlayer(hero) != p or not WC3Poc_PortVisitorValid(hero) then
        set hero = null
    endif
    loop
        exitwhen site > WC3PocWorldCount
        if WC3Poc_NationOfficeOwner(site, n) != null then
            set contact = WC3PocWorldSite[site]
            if hero == null then
                set distance = 0.
            else
                set dx = GetUnitX(contact) - GetUnitX(hero)
                set dy = GetUnitY(contact) - GetUnitY(hero)
                set distance = dx * dx + dy * dy
            endif
            if best == 0 or distance < bestDistance then
                set best = site
                set bestDistance = distance
            endif
        endif
        set site = site + 1
    endloop
    loop
        exitwhen region > 96
        set site = 1024 + region * 8 + 4
        if WC3Poc_NationOfficeOwner(site, n) != null then
            set contact = WC3PocRegionSite[site]
            if hero == null then
                set distance = 0.
            else
                set dx = GetUnitX(contact) - GetUnitX(hero)
                set dy = GetUnitY(contact) - GetUnitY(hero)
                set distance = dx * dx + dy * dy
            endif
            if best == 0 or distance < bestDistance then
                set best = site
                set bestDistance = distance
            endif
        endif
        set region = region + 1
    endloop
    if best >= 1024 then
        set contact = WC3PocRegionSite[best]
        call WC3Poc_Say(p, WC3Poc_NationName(n) + "｜" + WC3PocRegionName[WC3Poc_RegionOfSite(best)] + "地方治所。請選擇己方船長並在治所附近再次開啟國籍頁。")
    elseif best > 0 then
        set contact = WC3PocWorldSite[best]
        call WC3Poc_Say(p, WC3Poc_NationName(n) + "｜" + WC3PocPortName[WC3PocWorldPort[best]] + "官署。請選擇己方船長並在官署附近再次開啟國籍頁。")
    else
        call WC3Poc_Say(p, "該國沒有仍受其實際管治的可用官署。")
        set contact = null
    endif
    if contact != null then
        call PingMinimapForPlayer(p, GetUnitX(contact), GetUnitY(contact), 5.)
    endif
    set contact = null
    set hero = null
endfunction

function WC3Poc_NationPetitionReady takes player p, integer i, integer n, integer site, unit hero returns boolean
    local integer old = WC3Poc_NationSponsor(i)
    if not WC3Poc_NationOfficeReady(p, i, site, hero, n) then
        return false
    endif
    if old == n then
        return not WC3Poc_NationConflict(p, n) and WC3Poc_NationAllianceIntact(p, n, WC3PocNationCurrent[i] > 0)
    endif
    return old == -1 and not WC3Poc_NationConflict(p, n)
endfunction

function WC3Poc_NationPetitionClear takes integer i returns nothing
    set WC3PocNationPendingSite[i] = 0
    set WC3PocNationPendingHero[i] = null
    set WC3PocNationPendingSeat[i] = null
    set WC3PocNationPendingOld[i] = 0
    set WC3PocNationPendingTarget[i] = 0
endfunction

function WC3Poc_NationPetitionPreview takes player p, integer i, integer n returns boolean
    local integer site = WC3Poc_NationNearbyOffice(p, i, n)
    local unit hero = WC3PocCivicWoodActor[i]
    call WC3Poc_NationPetitionClear(i)
    if site == 0 or not WC3Poc_NationPetitionReady(p, i, n, site, hero) then
        set hero = null
        return false
    endif
    set WC3PocNationPendingSite[i] = site
    set WC3PocNationPendingHero[i] = hero
    set WC3PocNationPendingSeat[i] = WC3Poc_NationOfficeOwner(site, n)
    set WC3PocNationPendingOld[i] = WC3Poc_NationSponsor(i)
    set WC3PocNationPendingTarget[i] = n
    set hero = null
    return true
endfunction

function WC3Poc_NationPetitionCommit takes player p, integer i returns boolean
    local integer n = WC3PocNationPendingTarget[i]
    local integer old = WC3PocNationPendingOld[i]
    local integer site = WC3PocNationPendingSite[i]
    local unit hero = WC3PocNationPendingHero[i]
    local unit seat = WC3PocNationPendingSeat[i]
    call WC3Poc_NationPetitionClear(i)
    if n <= 0 or old != WC3Poc_NationSponsor(i) or seat == null or seat != WC3Poc_NationOfficeOwner(site, n) or not WC3Poc_NationPetitionReady(p, i, n, site, hero) then
        set hero = null
        set seat = null
        return false
    endif
    set hero = null
    set seat = null
    if old == n then
        return WC3Poc_NationChange(p, -1)
    endif
    return WC3Poc_NationChange(p, n)
endfunction
