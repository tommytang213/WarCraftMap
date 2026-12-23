// Global read/navigation and original player relations. Genuine local
// transactions continue through the original exact registered service.
function WC3Poc_GlobalServicePing takes player p, integer i, integer role returns nothing
    local unit traveler = WC3PocWorldSelectedHero[i]
    local unit prior = WC3PocPortVisitor[i]
    local integer port = WC3Poc_LocalPort(p)
    local integer site = WC3Poc_ServiceLocation(port, role)
    local integer n = 1
    local real distance = 1000000000.0
    local real dx = 0.0
    local real dy = 0.0
    local real candidate = 0.0
    set WC3PocPortVisitor[i] = prior
    if traveler == null or GetOwningPlayer(traveler) != p or not WC3Poc_PortVisitorValid(traveler) then
        set traveler = WC3PocWorldSelectedShip[i]
    endif
    if traveler != null and (GetOwningPlayer(traveler) != p or not WC3Poc_PortVisitorValid(traveler)) then
        set traveler = null
    endif
    if site == 0 and WC3PocWorldLive then
        loop
            exitwhen n > WC3PocWorldCount
            if WC3PocWorldRole[n] == role and WC3Poc_WorldSiteAt(WC3PocWorldSite[n]) == n then
                if traveler == null then
                    if site == 0 then
                        set site = n
                    endif
                else
                    set dx = GetUnitX(traveler) - GetUnitX(WC3PocWorldSite[n])
                    set dy = GetUnitY(traveler) - GetUnitY(WC3PocWorldSite[n])
                    set candidate = dx * dx + dy * dy
                    if site == 0 or candidate < distance then
                        set distance = candidate
                        set site = n
                    endif
                endif
            endif
            set n = n + 1
        endloop
    endif
    if site > 0 then
        call PingMinimapForPlayer(p, GetUnitX(WC3PocWorldSite[site]), GetUnitY(WC3PocWorldSite[site]), 8.0)
        call WC3Poc_Say(p, WC3PocPortName[WC3PocWorldPort[site]] + "｜" + WC3PocWorldName[site] + "：已在小地圖標記。帶船長靠近實際地點，再選擇服務。")
    else
        call WC3Poc_Say(p, "目前沒有可標記的服務地點。")
    endif
    set traveler = null
    set prior = null
endfunction

function WC3Poc_GlobalCurrentPort takes player p, integer i returns integer
    local unit prior = WC3PocPortVisitor[i]
    local integer result = WC3Poc_LocalPort(p)
    set WC3PocPortVisitor[i] = prior
    set prior = null
    return result
endfunction

function WC3Poc_GlobalRelationReady takes player p, integer i returns boolean
    return i >= 0 and i < 6 and GetPlayerId(p) == i and GetPlayerController(p) == MAP_CONTROL_USER and GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING
endfunction

function WC3Poc_GlobalDiplomacyShow takes player p, integer i, integer view returns nothing
    local integer n = 0
    local integer faction = 0
    local integer target = 0
    local unit hero = null
    local string title = "外交與勢力"
    if i < 0 or i >= 12 or i != GetPlayerId(p) or view < 66 or view > 73 then
        return
    endif
    set faction = WC3PocAllegiance[i]
    call WC3Poc_UiDialogClear(WC3PocDiplomacyMenu[i])
    loop
        exitwhen n >= 16
        set WC3PocDiplomacyButton[i * 16 + n] = null
        set n = n + 1
    endloop
    set WC3PocDiplomacyView[i] = view
    if view == 66 then
        set WC3PocDiplomacyPendingAction[i] = 0
        if faction > 0 then
            set title = title + "｜" + WC3PocFactionName[faction]
        else
            set title = title + "｜獨立船長"
        endif
        call WC3Poc_DiplomacyAdd(i, 1, "查閱盟約、戰線及勢力狀態")
        if WC3Poc_GlobalCurrentPort(p, i) > 0 then
            call WC3Poc_DiplomacyAdd(i, 2, "當前港口：委任／條約／和約")
        else
            call WC3Poc_DiplomacyAdd(i, 2, "委任／條約／和約：須到適用港口")
        endif
        call WC3Poc_DiplomacyAdd(i, 7, "標示最近議事處（導航）")
        if WC3Poc_GlobalRelationReady(p, i) then
            call WC3Poc_DiplomacyAdd(i, 3, "原版勢力結盟及宣戰")
            call WC3Poc_DiplomacyAdd(i, 5, "審查原版邀請書")
            if WC3Poc_OriginalAccessionCandidate(p) != null then
                call WC3Poc_DiplomacyAdd(i, 6, "審查傳國玉璽及歸附")
            endif
        endif
        call WC3Poc_DiplomacyAdd(i, 4, "標記前線及查閱私掠許可")
    elseif view == 67 and WC3Poc_GlobalRelationReady(p, i) then
        set title = "原版勢力關係"
        call WC3Poc_DiplomacyAdd(i, 1, "選擇結盟勢力")
        call WC3Poc_DiplomacyAdd(i, 2, "選擇宣戰勢力")
    elseif (view == 68 or view == 69) and WC3Poc_GlobalRelationReady(p, i) then
        set title = "選擇對方勢力"
        set n = 1
        loop
            exitwhen n > 12
            if WC3Poc_OriginalRelationTarget(p, n) then
                call WC3Poc_DiplomacyAdd(i, n, GetPlayerName(Player(n - 1)))
            endif
            set n = n + 1
        endloop
        call WC3Poc_DiplomacyAdd(i, 13, "返回勢力關係")
    elseif view == 70 and WC3Poc_GlobalRelationReady(p, i) then
        set title = "確認簽署符合原版條件的邀請書？"
        call WC3Poc_DiplomacyAdd(i, 1, "確認簽署")
    elseif view == 71 and WC3Poc_GlobalRelationReady(p, i) then
        set title = "歸附將消耗玉璽並改變原版忠誠及能力"
        set hero = WC3Poc_OriginalAccessionCandidate(p)
        set WC3PocOriginalAccessionHero[i] = hero
        set WC3PocOriginalAccessionSeal[i] = null
        if hero != null then
            set WC3PocOriginalAccessionSeal[i] = GetItemOfTypeFromUnitBJ(hero, 'I07E')
            call WC3Poc_DiplomacyAdd(i, 1, "確認歸附：" + GetHeroProperName(hero))
        endif
    elseif (view == 72 or view == 73) and WC3Poc_GlobalRelationReady(p, i) then
        set target = WC3PocDiplomacyPendingAction[i]
        if WC3Poc_OriginalRelationTarget(p, target) then
            if view == 72 then
                set title = "確認結盟：" + GetPlayerName(Player(target - 1))
            else
                set title = "確認宣戰：" + GetPlayerName(Player(target - 1))
            endif
            call WC3Poc_DiplomacyAdd(i, 1, "確認")
        endif
        call WC3Poc_DiplomacyAdd(i, 2, "取消")
    endif
    if view != 66 and view != 68 and view != 69 then
        call WC3Poc_DiplomacyAdd(i, 13, "返回外交")
    endif
    call WC3Poc_DiplomacyAdd(i, 14, "返回地圖")
    call WC3Poc_UiDialogTitle(WC3PocDiplomacyMenu[i], title)
    call WC3Poc_UiDisplay(p, WC3PocDiplomacyMenu[i], true)
    set hero = null
endfunction

function WC3Poc_GlobalDiplomacyAction takes player p, integer i, integer action returns nothing
    local integer view = 0
    local integer faction = 0
    local integer target = 0
    if i < 0 or i >= 12 or i != GetPlayerId(p) then
        return
    endif
    set view = WC3PocDiplomacyView[i]
    set faction = WC3PocAllegiance[i]
    if action == 14 then
        set WC3PocDiplomacyPendingAction[i] = 0
        return
    endif
    if view == 66 then
        if action == 1 then
            if faction > 0 then
                call WC3Poc_AllianceStatus(p, faction)
                call WC3Poc_AccordStatus(p, faction)
                call WC3Poc_WarBrief(p, faction)
            else
                call WC3Poc_Say(p, "你目前未接受勢力委任。可前往本地議事處查看條件。")
            endif
        elseif action == 2 then
            if WC3Poc_GlobalCurrentPort(p, i) > 0 then
                set WC3PocWorldBoundSite[i] = 0
                set WC3PocWorldBoundActor[i] = null
                set WC3PocWorldBoundVessel[i] = null
                set WC3PocWorldBoundCompany[i] = null
                set WC3PocGlobalDiplomacyPortVisit[i] = true
                call WC3Poc_Say(p, "當前港口只顯示符合原有地點及勢力條件的政治選項；信任及費用要求照常。")
                call WC3Poc_DiplomacyShow(p, i, 0)
                return
            endif
            call WC3Poc_Say(p, "委任、條約及和議須到規定港口或勢力首府，保留原有信任及費用要求。一般原版結盟、宣戰可隨時使用。")
        elseif action == 7 then
            call WC3Poc_GlobalServicePing(p, i, WC3PocWorldCouncil)
        elseif action == 3 and WC3Poc_GlobalRelationReady(p, i) then
            set view = 67
        elseif action == 4 then
            call WC3Poc_RouteInland(p, false)
            call WC3Poc_LetterStatus(p, i)
        elseif action == 5 and WC3Poc_GlobalRelationReady(p, i) then
            set view = 70
        elseif action == 6 and WC3Poc_GlobalRelationReady(p, i) then
            set view = 71
        endif
    elseif action == 13 then
        set WC3PocDiplomacyPendingAction[i] = 0
        if view == 68 or view == 69 then
            set view = 67
        else
            set view = 66
        endif
    elseif WC3Poc_GlobalRelationReady(p, i) then
        if view == 67 and (action == 1 or action == 2) then
            set view = 67 + action
        elseif (view == 68 or view == 69) and WC3Poc_OriginalRelationTarget(p, action) then
            set WC3PocDiplomacyPendingAction[i] = action
            set view = view + 4
        elseif view == 70 and action == 1 then
            call WC3Poc_OriginalInvitation(p)
            set view = 66
        elseif view == 71 and action == 1 then
            call WC3Poc_OriginalAccessionClick(p, i)
            set view = 66
        elseif view == 72 or view == 73 then
            set target = WC3PocDiplomacyPendingAction[i]
            set WC3PocDiplomacyPendingAction[i] = 0
            if action == 1 and WC3Poc_OriginalRelationTarget(p, target) then
                call WC3Poc_OriginalRelationCommit(p, Player(target - 1), view - 59)
            endif
            set view = 67
        endif
    endif
    call WC3Poc_GlobalDiplomacyShow(p, i, view)
endfunction
