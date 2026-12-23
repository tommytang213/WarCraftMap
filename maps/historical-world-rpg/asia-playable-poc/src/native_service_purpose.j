// Purpose appears only on actual selected registered service, never a giant map label.
function WC3Poc_NativeServicePurpose takes player p, integer i, integer site returns nothing
    local integer role = 0
    local integer mode = 0
    local string label = ""
    local unit selected = null
    if i < 0 or i >= 12 or GetPlayerId(p) != i then
        return
    endif
    if site <= 0 or site > WC3PocWorldCount then
        set WC3PocLastPurposeSite[i] = 0
        return
    endif
    set selected = WC3PocWorldSite[site]
    if selected == null or WC3Poc_WorldSiteAt(selected) != site or WC3PocCivicSelectionCount[i] != 1 or WC3PocCivicWoodActor[i] != selected or WC3PocLastPurposeSite[i] == site then
        set selected = null
        return
    endif
    set WC3PocLastPurposeSite[i] = site
    set role = WC3PocWorldRole[site]
    set mode = WC3PocNativeMarketMode[site]
    if mode == 1 then
        set label = "買貨：指定自己的載貨船靠泊；右下角選擇貨品並確認。"
    elseif mode == -1 then
        set label = "賣貨：帶實際載貨船靠泊；右下角選擇貨品。"
    elseif mode == 2 then
        set label = "存貨：帶自己的載貨船靠泊，貨物須未被委託預留。"
    elseif mode == -2 then
        set label = "提貨：指定自己的船靠泊；須有私家貨倉存量及空艙。"
    elseif mode == 3 then
        set label = "新船建造：查看船位、學舍、港口要求及費用；確認後下水。"
    elseif mode == 4 then
        set label = "本地信仰：加入、改信、退出或支持社群；按各指令查看條件。"
    elseif mode == 5 then
        set label = "社群資助及民生救濟：查看本地信仰、資金或重建資格。"
    elseif mode == 6 then
        set label = "船身維修及改裝：指定需要服務的本船靠泊；查看費用再確認。"
    elseif mode == 7 then
        set label = "海圖勘察：查看航程、指定船隻及前置研習；未解鎖先到學堂。"
    elseif mode == 8 then
        set label = "地方重建：帶合資格旅人到被佔領港口，查看原木、倉木或救濟政策。"
    elseif role == WC3PocWorldQuest then
        set label = "本地聯絡人：帶船長靠近；右下角選擇一次開局出身、交談、接受或交付故事。"
    elseif role == WC3PocWorldWharf then
        set label = "貨運與關務：安排貨運、護航、交貨、海圖、查閱貨物及船塢服務。"
    elseif role == WC3PocWorldYard then
        set label = "船塢：指定自己的船靠泊，維修或改裝；建造新船請到船匠。"
    elseif role == WC3PocWorldCouncil then
        set label = "港務議事廳：公共工程、軍務及國家嘉獎；一般外交可用上方「外交與勢力」。"
    elseif role == WC3PocWorldSchool then
        set label = "學堂：帶船長靠近，查看本地研習費用及前置條件；上方「研習與傳統」可查全局。"
    elseif role == WC3PocWorldMuster then
        set label = "招募所：帶船長靠近，查看伙伴或士兵資格及費用，確認後招募。"
    elseif role == WC3PocWorldOutfitter then
        set label = "行裝商：帶船長靠近，購買或升級各行囊；船貨另計。"
    endif
    if label != "" then
        call WC3Poc_Say(p, WC3PocPortName[WC3PocWorldPort[site]] + "｜" + WC3PocWorldName[site] + "：" + label)
    endif
    if not WC3PocNativeServiceEnabled[site] then
        call WC3Poc_Say(p, "若未顯示原生指令，請點選此地點名稱的服務鍵。")
    endif
    set selected = null
endfunction
