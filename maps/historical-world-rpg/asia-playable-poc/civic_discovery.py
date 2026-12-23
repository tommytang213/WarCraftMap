"""Exact global directory and navigation extension, preserving all original
country and research mutations. Apply after global UI + regional overlays.
No new faction identity, fake capital, institution, arbitrary membership or
research remotely; existing local authority checks stay unchanged.
"""
import re

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("directory witness "+repr(a[:100]))
    return s.replace(a,b,1)

def routine(s,n,changes):
    p=rb"(?ms)^function "+n.encode()+rb" takes[^\n]*\n.*?^endfunction$"
    m=list(re.finditer(p,s))
    if len(m)!=1:raise ValueError("directory routine "+n)
    f=m[0][0]
    for a,b in changes:f=once(f,a.encode(),b.encode())
    return s[:m[0].start()]+f+s[m[0].end():]

HELPER="""
// Explicit directory: original national sponsor, coastal commission and alliances
// are independent systems. Only real capital offices can accept a commission.
function WC3Poc_CommissionUnboundPort takes player p, integer i returns integer
    local integer oldSite = WC3PocWorldBoundSite[i]
    local unit oldActor = WC3PocWorldBoundActor[i]
    local unit oldVessel = WC3PocWorldBoundVessel[i]
    local unit oldCompany = WC3PocWorldBoundCompany[i]
    local integer port = 0
    set WC3PocWorldBoundSite[i] = 0
    set WC3PocWorldBoundActor[i] = null
    set WC3PocWorldBoundVessel[i] = null
    set WC3PocWorldBoundCompany[i] = null
    set port = WC3Poc_GlobalCurrentPort(p, i)
    set WC3PocWorldBoundSite[i] = oldSite
    set WC3PocWorldBoundActor[i] = oldActor
    set WC3PocWorldBoundVessel[i] = oldVessel
    set WC3PocWorldBoundCompany[i] = oldCompany
    set oldActor = null
    set oldVessel = null
    set oldCompany = null
    return port
endfunction

function WC3Poc_CommissionDirectoryReady takes player p, integer i, integer target returns boolean
    local integer port = 0
    if i < 0 or i >= 12 or GetPlayerId(p) != i or GetPlayerController(p) != MAP_CONTROL_USER or GetPlayerSlotState(p) != PLAYER_SLOT_STATE_PLAYING or target < 1 or target > WC3PocFactionCount then
        return false
    endif
    set port = WC3PocFactionSeat[target]
    if port <= 0 or port > WC3PocPortCount or WC3PocPoliticalOwner[port] != target or WC3Poc_ServiceLocation(port, WC3PocWorldCouncil) <= 0 or WC3Poc_CommissionUnboundPort(p, i) != port then
        return false
    endif
    if WC3PocAllegiance[i] == target then
        return WC3PocCoastalWar[target] == 0
    endif
    return WC3PocAllegiance[i] == 0 and WC3PocFreePort[i] == 0 and WC3PocPortRespect[i * 32 + port] >= 5 and WC3Poc_PoliticalTradeOpen(p, port) and GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) >= 35
endfunction

function WC3Poc_CommissionDirectoryPing takes player p, integer i, integer target returns nothing
    local integer port = 0
    local integer site = 0
    if i < 0 or i >= 12 or GetPlayerId(p) != i or target < 1 or target > WC3PocFactionCount then
        return
    endif
    set port = WC3PocFactionSeat[target]
    if port <= 0 or port > WC3PocPortCount or WC3PocPoliticalOwner[port] != target then
        call WC3Poc_Say(p, "首府現已不受該勢力控制；暫停接受委任。")
        return
    endif
    set site = WC3Poc_ServiceLocation(port, WC3PocWorldCouncil)
    if site > 0 and WC3Poc_WorldSiteAt(WC3PocWorldSite[site]) == site then
        call PingMinimapForPlayer(p, GetUnitX(WC3PocWorldSite[site]), GetUnitY(WC3PocWorldSite[site]), 5.0)
        call WC3Poc_Say(p, WC3PocFactionName[target] + "｜首府議事處：" + WC3PocPortName[port])
    else
        call WC3Poc_Say(p, "首府議事處尚未開放。")
    endif
endfunction

function WC3Poc_CommissionDirectoryStatus takes player p, integer i, integer target returns nothing
    local integer sponsor = WC3Poc_OriginalSponsor(i)
    if i < 0 or i >= 12 or GetPlayerId(p) != i or target < 1 or target > WC3PocFactionCount then
        return
    endif
    if sponsor >= 0 then
        call WC3Poc_Say(p, "原版國籍與官階屬開局角色：" + GetPlayerName(Player(sponsor)) + "。外交結盟不會改變原版官階。")
    endif
    call WC3Poc_Say(p, "沿海委任是可加入、辭任及轉換的勢力服務；請先辭去舊委任，再到新首府申請。")
    if WC3PocAllegiance[i] > 0 and WC3PocAllegiance[i] != target then
        call WC3Poc_Say(p, "現有委任：" + WC3PocFactionName[WC3PocAllegiance[i]] + "。須於和平時返回原首府辭任。")
    endif
endfunction
""".encode()

def patch_civic_discovery(s):
    s=once(s,b"\nendglobals\n",b"\n    integer array WC3PocCountryDirectoryTarget\nendglobals\n")
    marker=b"function WC3Poc_GlobalDiplomacyShow takes"
    s=once(s,marker,HELPER+b"\n"+marker)
    s=routine(s,"WC3Poc_GlobalDiplomacyShow",[
        ('local integer target = 0','local integer target = 0\n    local integer seat = 0\n    local integer sponsor = 0\n    local string row = ""'),
        ('view < 66 or view > 73','view < 66 or view > 75'),
        ('call WC3Poc_DiplomacyAdd(i, 7, "標示最近議事處（導航）")','call WC3Poc_DiplomacyAdd(i, 8, "加入／辭任／轉換沿海勢力（首府目錄）")\n        call WC3Poc_DiplomacyAdd(i, 7, "標示最近議事處（導航）")'),
        ('call WC3Poc_DiplomacyAdd(i, 3, "原版勢力結盟及宣戰")','call WC3Poc_DiplomacyAdd(i, 3, "原版國家關係：結盟／宣戰（不改國籍）")'),
        ('call WC3Poc_DiplomacyAdd(i, 5, "審查原版邀請書")','call WC3Poc_DiplomacyAdd(i, 5, "原版任務邀請書（不是加入國家）")'),
        ('elseif view == 67 and WC3Poc_GlobalRelationReady(p, i) then','''elseif view == 74 then
        set title = "沿海勢力與首府｜可轉換委任"
        set n = 1
        loop
            exitwhen n > WC3PocFactionCount or n > 12
            set seat = WC3PocFactionSeat[n]
            if seat > 0 and seat <= WC3PocPortCount then
                set row = WC3PocFactionName[n] + "｜" + WC3PocPortName[seat]
                if faction == n then
                    set row = row + "【已加入】"
                endif
                call WC3Poc_DiplomacyAdd(i, n, row)
            endif
            set n = n + 1
        endloop
    elseif view == 75 then
        set target = WC3PocCountryDirectoryTarget[i]
        if target >= 1 and target <= WC3PocFactionCount then
            set seat = WC3PocFactionSeat[target]
            set title = WC3PocFactionName[target]
            call WC3Poc_CommissionDirectoryStatus(p, i, target)
            if seat > 0 and seat <= WC3PocPortCount then
                call WC3Poc_Say(p, "首府：" + WC3PocPortName[seat] + "；當地信任：" + I2S(WC3PocPortRespect[i * 32 + seat]) + "/5；加入需 35 金。")
                call WC3Poc_DiplomacyAdd(i, 1, "標記首府議事處｜信任 " + I2S(WC3PocPortRespect[i * 32 + seat]) + "/5；35 金")
                if WC3PocAllegiance[i] > 0 and WC3PocAllegiance[i] != target then
                    call WC3Poc_DiplomacyAdd(i, 3, "標記現有委任首府（先辭任）")
                endif
                if WC3Poc_CommissionDirectoryReady(p, i, target) then
                    if faction == target then
                        call WC3Poc_DiplomacyAdd(i, 2, "已在本方首府：辦理辭任")
                    else
                        call WC3Poc_DiplomacyAdd(i, 2, "已在目標首府：辦理加入")
                    endif
                endif
            endif
        endif
        call WC3Poc_DiplomacyAdd(i, 12, "返回首府目錄")
    elseif view == 67 and WC3Poc_GlobalRelationReady(p, i) then'''),
    ])
    s=routine(s,"WC3Poc_GlobalDiplomacyAction",[
        ('local integer target = 0','local integer target = 0\n    local integer priorSite = 0\n    local unit priorActor = null\n    local unit priorVessel = null\n    local unit priorCompany = null'),
        ('if view == 66 then','''if view == 74 then
        if action == 13 then
            set view = 66
        elseif action >= 1 and action <= WC3PocFactionCount and action <= 12 and WC3PocFactionSeat[action] > 0 then
            set WC3PocCountryDirectoryTarget[i] = action
            set view = 75
        endif
        call WC3Poc_GlobalDiplomacyShow(p, i, view)
        return
    elseif view == 75 then
        set target = WC3PocCountryDirectoryTarget[i]
        if action == 12 then
            set view = 74
        elseif action == 13 then
            set view = 66
        elseif action == 1 then
            call WC3Poc_CommissionDirectoryPing(p, i, target)
        elseif action == 3 and faction > 0 and faction != target then
            call WC3Poc_CommissionDirectoryPing(p, i, faction)
        elseif action == 2 and WC3Poc_CommissionDirectoryReady(p, i, target) then
            // Exactly the already implemented global current-port entry.
            // Actual payment and mutation remain in its confirmed local path.
            set priorSite = WC3PocWorldBoundSite[i]
            set priorActor = WC3PocWorldBoundActor[i]
            set priorVessel = WC3PocWorldBoundVessel[i]
            set priorCompany = WC3PocWorldBoundCompany[i]
            set WC3PocWorldBoundSite[i] = 0
            set WC3PocWorldBoundActor[i] = null
            set WC3PocWorldBoundVessel[i] = null
            set WC3PocWorldBoundCompany[i] = null
            if WC3Poc_GlobalCurrentPort(p, i) == WC3PocFactionSeat[target] then
                set WC3PocGlobalDiplomacyPortVisit[i] = true
                call WC3Poc_DiplomacyShow(p, i, 0)
                call WC3Poc_DiplomacyShow(p, i, 1)
                set priorActor = null
                set priorVessel = null
                set priorCompany = null
                return
            endif
            set WC3PocWorldBoundSite[i] = priorSite
            set WC3PocWorldBoundActor[i] = priorActor
            set WC3PocWorldBoundVessel[i] = priorVessel
            set WC3PocWorldBoundCompany[i] = priorCompany
            set priorActor = null
            set priorVessel = null
            set priorCompany = null
            call WC3Poc_Say(p, "所選首府並非目前實際所在港口；請選取位於該港的船長。")
        endif
        call WC3Poc_GlobalDiplomacyShow(p, i, view)
        return
    elseif view == 66 then'''),
        ('elseif action == 7 then\n            call WC3Poc_GlobalServicePing(p, i, WC3PocWorldCouncil)','elseif action == 8 then\n            set view = 74\n        elseif action == 7 then\n            call WC3Poc_GlobalServicePing(p, i, WC3PocWorldCouncil)'),
    ])
    for fn in ("WC3Poc_DiplomacyClick","WC3Poc_LocalServicePageExpired","WC3Poc_GlobalUiClick"):
        s=routine(s,fn,[("WC3PocDiplomacyView[i] <= 73","WC3PocDiplomacyView[i] <= 75")])
    s=routine(s,"WC3Poc_GlobalUiClick",[("WC3PocRecordsView[i] == 4 then","(WC3PocRecordsView[i] == 4 or WC3PocRecordsView[i] == 7) then"),("call WC3Poc_RecordsShow(p, i, 4, 1)","call WC3Poc_RecordsShow(p, i, 7, 1)")])
    # Global study directory. Shows only actual school sites. Clicking pings real
    # map contact; no remote purchase, no fake inland college.
    s=routine(s,"WC3Poc_RecordsShow",[
        ('local integer rewardPort = 0','local integer rewardPort = 0\n    local integer tier = 0'),
        ('call WC3Poc_RecordsAdd(i, 12, "標記最近學舍")','call WC3Poc_RecordsAdd(i, 12, "標記最近學舍")\n        call WC3Poc_RecordsAdd(i, 14, "市政研究及專科學舍：完整地圖目錄")'),
        ('elseif view == 5 then\n        set n = WC3Poc_OriginalSponsor(i)','''elseif view == 7 then
        call WC3Poc_UiDialogTitle(WC3PocRecordsMenu[i], "學舍地圖｜點選標記｜研究階級 " + I2S(WC3PocResearchStage[i]) + "/3")
        set n = 1
        loop
            exitwhen n > WC3PocPortCount or n > 11
            if WC3Poc_SchoolLocation(n) > 0 then
                set tier = WC3PocCivicSchool[n]
                set label = WC3PocPortName[n]
                if tier > 0 then
                    set label = label + "｜" + WC3PocTechTitle[tier] + "（第" + I2S(tier) + "階）"
                    if WC3PocResearchStage[i] >= tier then
                        set label = label + "【已完成】"
                    elseif WC3PocResearchStage[i] < WC3PocTechRequires[tier] then
                        set label = label + "【需前置】"
                    endif
                else
                    set label = label + "｜專科學舍"
                endif
                call WC3Poc_RecordsAdd(i, n, label)
            endif
            set n = n + 1
        endloop
        call WC3Poc_RecordsAdd(i, 12, "返回研究與傳統")
        call WC3Poc_Say(p, "市政研究須依階級前往學舍，帶船長靠近後以學舍指令查看學費並確認。原版軍事傳統則按原有經驗累積，不是同一研究系統。")
    elseif view == 5 then
        set n = WC3Poc_OriginalSponsor(i)'''),
        ('if view == 5 or view == 4 then\n        call WC3Poc_RecordsAdd(i, 0, "返回地圖")','if view == 5 or view == 4 or view == 7 then\n        call WC3Poc_RecordsAdd(i, 0, "返回地圖")'),
    ])
    s=routine(s,"WC3Poc_RecordsAction",[
        ('if action == 0 and view == 6 then','''if view == 7 then
        if action == 0 then
            return
        elseif action == 12 then
            call WC3Poc_RecordsShow(p, i, 4, 1)
        elseif action >= 1 and action <= WC3PocPortCount and action <= 11 and WC3Poc_SchoolLocation(action) > 0 then
            call WC3Poc_SchoolMark(p, action)
            set port = WC3PocCivicSchool[action]
            if port > 0 then
                call WC3Poc_Say(p, "需要當地信任：" + I2S(WC3PocTechTrust[port]) + "；當前：" + I2S(WC3PocPortRespect[i * 32 + action]) + "；學費金/木：" + I2S(WC3Poc_CivicStudyLocalPrice(p, port, action)) + "/" + I2S(WC3PocTechLumber[port]))
            endif
        endif
        return
    elseif action == 0 and view == 6 then'''),
        ('elseif action == 12 then\n            call WC3Poc_GlobalServicePing(p, i, WC3PocWorldSchool)','elseif action == 12 then\n            call WC3Poc_GlobalServicePing(p, i, WC3PocWorldSchool)\n        elseif action == 14 then\n            call WC3Poc_RecordsShow(p, i, 7, 1)'),
    ])
    return s
