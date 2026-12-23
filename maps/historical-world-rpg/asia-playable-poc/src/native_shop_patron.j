// Patron choice is a native neutralinteraction order, never an automatic purchase.
// Exact business eligibility is still re-checked at transaction time.
function WC3Poc_NativeShopPatronAllowed takes player p, integer i, integer site, integer regional, unit actor returns boolean
    if actor == null or GetOwningPlayer(actor) != p or UnitInventorySize(actor) <= 0 then
        return false
    endif
    if regional > 0 then
        return WC3Poc_RegionActorReady(p, i, regional, actor, WC3Poc_RegionSiteRole(regional))
    endif
    return WC3Poc_WorldActorAllowed(p, site, actor)
endfunction

function WC3Poc_NativeShopPatron takes player p, integer i, unit contact, integer site returns nothing
    local integer regional = 0
    local unit actor = null
    local unit candidate = null
    local group visitors = null
    local integer count = 0
    local boolean selected = false
    if i < 0 or i >= 12 or GetPlayerId(p) != i or not WC3PocBootComplete or not WC3PocWorldLive or contact == null or WC3PocCivicSelectionCount[i] != 1 or WC3PocCivicWoodActor[i] != contact or WC3PocUiPage[i] != null then
        return
    endif
    if site > 0 then
        if not WC3PocNativeServiceEnabled[site] or WC3PocWorldSite[site] != contact or GetUnitAbilityLevel(contact, 'ZPNU') <= 0 then
            return
        endif
        // Existing selected ship and exact freight carrier priorities.
        set actor = WC3PocWorldSelectedShip[i]
        if not WC3Poc_NativeShopPatronAllowed(p, i, site, 0, actor) then
            set actor = WC3PocWorldSelectedHero[i]
        endif
    else
        set regional = WC3Poc_RegionSiteAt(contact)
        if regional <= 0 or GetUnitAbilityLevel(contact, 'ZPNE') <= 0 then
            return
        endif
        set actor = WC3PocWorldSelectedHero[i]
    endif
    if not WC3Poc_NativeShopPatronAllowed(p, i, site, regional, actor) then
        set actor = null
        set visitors = CreateGroup()
        call GroupEnumUnitsOfPlayer(visitors, p, null)
        loop
            set candidate = FirstOfGroup(visitors)
            exitwhen candidate == null
            call GroupRemoveUnit(visitors, candidate)
            if WC3Poc_NativeShopPatronAllowed(p, i, site, regional, candidate) then
                set count = count + 1
                set actor = candidate
            endif
        endloop
        call DestroyGroup(visitors)
        if count != 1 then
            set actor = null
        endif
    endif
    if actor != null then
        set selected = IssueNeutralTargetOrderById(p, contact, 852566, actor)
    endif
    if selected then
        call WC3Poc_Say(p, "服務對象：" + GetUnitName(actor) + "。右下角可選指令；按 U 可更換合資格的對象。")
    elseif regional > 0 then
        call WC3Poc_Say(p, "請帶自己的船長到陸路服務點旁（160 範圍內），再按右下角 U 選擇；然後按貨物或服務圖示。")
    else
        call WC3Poc_Say(p, "請帶合資格船長到服務點旁，或把本船停在實際泊位，再按右下角 U 選擇服務對象。")
    endif
    set visitors = null
    set candidate = null
    set actor = null
endfunction
