// One selected-hero view using the original bag and existing gear authority.
function WC3Poc_InvViewRelicArt takes integer id returns string
    if id < 1 or id > 25 then
        return ""
    endif
    if id < 10 then
        return "war3mapImported\\HarborTrials\\relic0" + I2S(id) + ".blp"
    endif
    return "war3mapImported\\HarborTrials\\relic" + I2S(id) + ".blp"
endfunction

function WC3Poc_InvQuoteClear takes integer i returns nothing
    set WC3PocInvQuoteOn[i] = false
    set WC3PocInvQuoteHero[i] = null
    set WC3PocInvQuoteSlot[i] = 0
endfunction

function WC3Poc_InvQuoteStart takes player p, integer i, unit hero, integer slot, boolean cycle returns nothing
    local integer before = WC3Poc_InvGearId(p, hero, slot)
    local integer port = WC3Poc_FindPort(p, hero)
    local integer seed = -1
    local integer next = -1
    if cycle and WC3PocInvQuoteOn[i] and WC3PocInvQuoteHero[i] == hero and WC3PocInvQuoteSlot[i] == slot and WC3PocInvQuotePort[i] == port and WC3PocInvQuoteBefore[i] == before then
        set seed = WC3PocInvQuoteAfter[i]
    endif
    call WC3Poc_InvQuoteClear(i)
    set next = WC3Poc_InvNextGear(p, hero, port, slot, before, seed)
    if next < 0 and seed >= 0 then
        set next = WC3Poc_InvNextGear(p, hero, port, slot, before, -1)
    endif
    if next >= 0 then
        set WC3PocInvQuoteBank[i] = 1 - WC3PocInvQuoteBank[i]
        set WC3PocInvQuoteOn[i] = true
        set WC3PocInvQuoteHero[i] = hero
        set WC3PocInvQuoteSlot[i] = slot
        set WC3PocInvQuotePort[i] = port
        set WC3PocInvQuoteBefore[i] = before
        set WC3PocInvQuoteAfter[i] = next
    endif
endfunction

function WC3Poc_InvQuoteConfirm takes player p, integer i, integer bank returns boolean
    local unit hero = WC3PocInvQuoteHero[i]
    local integer slot = WC3PocInvQuoteSlot[i]
    local integer port = WC3PocInvQuotePort[i]
    local integer before = WC3PocInvQuoteBefore[i]
    local integer after = WC3PocInvQuoteAfter[i]
    local boolean changed = false
    if WC3PocInvViewVisible[i] and WC3PocInvQuoteOn[i] and bank == WC3PocInvQuoteBank[i] and hero != null and slot == WC3PocInvViewCell[i] + 1 then
        // Consume the quote before invoking any existing mutation.
        call WC3Poc_InvQuoteClear(i)
        if hero == WC3Poc_InvSelectedHero(p) then
            set changed = WC3Poc_InvApplyGear(p, hero, port, slot, before, after)
        endif
    endif
    set hero = null
    return changed
endfunction

function WC3Poc_InvViewRender takes player p returns nothing
    local integer i = GetPlayerId(p)
    local unit hero = null
    local item bagItem = null
    local integer n = 0
    local integer g = 0
    local string icon = ""
    local string title = "Harbor inventory caption 1"
    local string label = ""
    local string detail = "Harbor inventory caption 2"
    local boolean quoted = false
    if i >= 12 or WC3PocInvViewRoot == null or not WC3PocInvViewVisible[i] then
        return
    endif
    set hero = WC3Poc_InvSelectedHero(p)
    if hero != WC3PocInvViewHeroToken[i] then
        set WC3PocInvViewHeroToken[i] = hero
        set WC3PocInvViewCell[i] = -1
        call WC3Poc_InvQuoteClear(i)
    endif
    if hero != null then
        set title = GetUnitName(hero)
    else
        set detail = "Harbor inventory caption 3"
    endif
    loop
        exitwhen n >= 9
        set icon = ""
        set label = ""
        set bagItem = null
        if hero != null then
            if n < 3 then
                set g = WC3Poc_InvGearId(p, hero, n + 1)
                if g > 0 then
                    set label = WC3Poc_InvGearLabel(p, hero, n + 1)
                    if n == 2 then
                        set icon = WC3Poc_InvViewRelicArt(g)
                    elseif g <= 2 and n == 0 then
                        set icon = "war3mapImported\\HarborTrials\\inventory_coat" + I2S(g) + ".blp"
                    elseif g <= 2 and n == 1 then
                        set icon = "war3mapImported\\HarborTrials\\inventory_kit" + I2S(g) + ".blp"
                    endif
                elseif g == 0 then
                    set label = "Harbor inventory caption 4"
                else
                    set label = "Harbor inventory caption 5"
                endif
            elseif n - 3 < WC3Poc_InvBagSize(p, hero) then
                set bagItem = WC3Poc_InvBagItem(p, hero, n - 3)
                if bagItem != null then
                    set icon = WC3Poc_InvBagIcon(p, hero, n - 3)
                    set label = GetItemName(bagItem)
                else
                    set label = "Harbor inventory caption 4"
                endif
            else
                set label = "Harbor inventory caption 6"
            endif
        endif
        if n == WC3PocInvViewCell[i] and hero != null then
            set detail = label
        endif
        if GetLocalPlayer() == p then
            if icon != "" then
                call BlzFrameSetTexture(WC3PocInvViewIcon[n], icon, 0, true)
            endif
            call BlzFrameSetVisible(WC3PocInvViewIcon[n], icon != "")
            call BlzFrameSetText(WC3PocInvViewCellLabel[n], label)
            call BlzFrameSetEnable(WC3PocInvViewButton[n], hero != null)
        endif
        set n = n + 1
    endloop
    if WC3PocInvQuoteOn[i] and WC3PocInvQuoteHero[i] == hero then
        set g = WC3PocInvQuoteAfter[i]
        if WC3Poc_InvNextGear(p, hero, WC3PocInvQuotePort[i], WC3PocInvQuoteSlot[i], WC3PocInvQuoteBefore[i], g - 1) == g then
            set quoted = true
            if g == 0 then
                set detail = detail + " | Store equipped piece"
            else
                set detail = detail + " | Equip: " + WC3Poc_InvGearName(WC3PocInvQuoteSlot[i], g)
            endif
        else
            call WC3Poc_InvQuoteClear(i)
        endif
    endif
    if GetLocalPlayer() == p then
        call BlzFrameSetText(WC3PocInvViewHero, title)
        call BlzFrameSetText(WC3PocInvViewDetail, detail)
        call BlzFrameSetVisible(WC3PocInvViewCycle, quoted)
        call BlzFrameSetVisible(WC3PocInvViewConfirm[0], quoted and WC3PocInvQuoteBank[i] == 0)
        call BlzFrameSetVisible(WC3PocInvViewConfirm[1], quoted and WC3PocInvQuoteBank[i] == 1)
    endif
    set hero = null
    set bagItem = null
endfunction

function WC3Poc_InvViewClose takes player p returns nothing
    local integer i = GetPlayerId(p)
    if i < 0 or i >= 12 or not WC3PocInvViewVisible[i] then
        return
    endif
    call WC3Poc_InvQuoteClear(i)
    set WC3PocInvViewVisible[i] = false
    set WC3PocInvViewHeroToken[i] = null
    set WC3PocInvViewCell[i] = -1
    if WC3PocInvViewRoot != null and GetLocalPlayer() == p then
        call BlzFrameSetVisible(WC3PocInvViewRoot, false)
    endif
endfunction

function WC3Poc_InvViewOpen takes player p returns nothing
    local integer i = GetPlayerId(p)
    if i < 0 or i >= 12 then
        return
    elseif WC3PocInvViewRoot == null or not WC3PocInvInputReady then
        call WC3Poc_Say(p, "The equipment panel is unavailable. Your original inventory still works.")
        return
    elseif WC3Poc_InvSelectedHero(p) == null then
        // A ship or ground selection must never open an empty overlay.
        return
    endif
    call WC3Poc_UiDismiss(p)
    call WC3Poc_InvQuoteClear(i)
    set WC3PocInvViewVisible[i] = true
    set WC3PocInvViewCell[i] = -1
    call WC3Poc_InvViewRender(p)
    if GetLocalPlayer() == p then
        call BlzFrameSetVisible(WC3PocInvViewRoot, true)
    endif
endfunction

function WC3Poc_InvViewClick takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local framehandle f = BlzGetTriggerFrame()
    local integer n = 0
    local unit hero = null
    if i < 12 and f == WC3PocInvLauncher then
        if WC3PocInvViewVisible[i] then
            call WC3Poc_InvViewClose(p)
        elseif WC3Poc_InvSelectedHero(p) != null then
            call WC3Poc_InvViewOpen(p)
        endif
    elseif i < 12 and WC3PocInvViewVisible[i] then
        if f == WC3PocInvViewCloseButton then
            call WC3Poc_InvViewClose(p)
        elseif f == WC3PocInvViewConfirm[0] then
            call WC3Poc_InvQuoteConfirm(p, i, 0)
            call WC3Poc_InvViewRender(p)
        elseif f == WC3PocInvViewConfirm[1] then
            call WC3Poc_InvQuoteConfirm(p, i, 1)
            call WC3Poc_InvViewRender(p)
        else
            set hero = WC3Poc_InvSelectedHero(p)
            if hero != null and hero == WC3PocInvViewHeroToken[i] then
                if f == WC3PocInvViewCycle and WC3PocInvQuoteOn[i] then
                    call WC3Poc_InvQuoteStart(p, i, hero, WC3PocInvViewCell[i] + 1, true)
                    set n = 9
                endif
                loop
                    exitwhen n >= 9
                    if f == WC3PocInvViewButton[n] then
                        set WC3PocInvViewCell[i] = n
                        if n < 3 then
                            call WC3Poc_InvQuoteStart(p, i, hero, n + 1, false)
                        else
                            call WC3Poc_InvQuoteClear(i)
                        endif
                        set n = 9
                    else
                        set n = n + 1
                    endif
                endloop
            endif
            call WC3Poc_InvViewRender(p)
        endif
    endif
    set hero = null
    set f = null
    set p = null
endfunction

function WC3Poc_InvViewEscape takes nothing returns nothing
    call WC3Poc_InvViewClose(GetTriggerPlayer())
endfunction

function WC3Poc_InvViewRefreshOpen takes nothing returns nothing
    local integer i = 0
    local boolean showBag = false
    local unit hero = null
    loop
        exitwhen i >= 12
        set hero = WC3Poc_InvSelectedHero(Player(i))
        set showBag = hero != null and WC3PocInvInputReady and GetUnitAbilityLevel(hero, 'ZQ01') == 0
        if WC3PocInvLauncher != null and GetLocalPlayer() == Player(i) then
            call BlzFrameSetVisible(WC3PocInvLauncher, showBag)
        endif
        if WC3PocInvViewVisible[i] then
            if hero != null and WC3PocInvInputReady and WC3PocInvViewRoot != null and WC3PocUiPage[i] == null then
                call WC3Poc_InvViewRender(Player(i))
            else
                call WC3Poc_InvViewClose(Player(i))
            endif
        endif
        set i = i + 1
    endloop
    set hero = null
endfunction

function WC3Poc_InvViewArt takes string name, string leaf, real x, real y, real w, real h, integer depth returns framehandle
    local framehandle f = BlzCreateFrameByType("BACKDROP", name, WC3PocInvViewRoot, "", 0)
    if f == null then
        return null
    endif
    call BlzFrameSetAbsPoint(f, FRAMEPOINT_TOPLEFT, x, y)
    call BlzFrameSetSize(f, w, h)
    call BlzFrameSetTexture(f, "war3mapImported\\HarborTrials\\" + leaf + ".blp", 0, true)
    call BlzFrameSetEnable(f, false)
    call BlzFrameSetLevel(f, depth)
    return f
endfunction

function WC3Poc_InvViewText takes string name, string value, real x, real y, real w, real h, real scale returns framehandle
    local framehandle f = BlzCreateFrameByType("TEXT", name, WC3PocInvViewRoot, "", 0)
    if f == null then
        return null
    endif
    call BlzFrameSetAbsPoint(f, FRAMEPOINT_TOPLEFT, x, y)
    call BlzFrameSetSize(f, w, h)
    call BlzFrameSetTextAlignment(f, TEXT_JUSTIFY_MIDDLE, TEXT_JUSTIFY_LEFT)
    call BlzFrameSetText(f, value)
    call BlzFrameSetScale(f, scale)
    call BlzFrameSetEnable(f, false)
    call BlzFrameSetLevel(f, 3)
    return f
endfunction

function WC3Poc_OriginalCaptainAction takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local unit captain = GetTriggerUnit()
    if GetSpellAbilityId() == 'ZQ01' and captain != null and (GetUnitTypeId(captain) == 'H00U' or GetUnitTypeId(captain) == 'H001') and captain == WC3Poc_InvSelectedHero(p) then
        call WC3Poc_InvViewOpen(p)
    endif
    set captain = null
    set p = null
endfunction

// Partial inventory setup must not interrupt world startup or leave an
// invisible click surface. The original command card and bag keep working.
function WC3Poc_InvViewBootAbort takes trigger click, trigger escape returns nothing
    if click != null then
        call DestroyTrigger(click)
    endif
    if escape != null then
        call DestroyTrigger(escape)
    endif
    set WC3PocInvInputReady = false
    if WC3PocInvLauncher != null then
        call BlzDestroyFrame(WC3PocInvLauncher)
        set WC3PocInvLauncher = null
    endif
    if WC3PocInvViewRoot != null then
        call BlzDestroyFrame(WC3PocInvViewRoot)
        set WC3PocInvViewRoot = null
    endif
endfunction

function WC3Poc_InvViewInit takes nothing returns nothing
    local trigger captainAction = null
    local framehandle origin = BlzGetOriginFrame(ORIGIN_FRAME_GAME_UI, 0)
    local framehandle art = null
    local trigger click = null
    local trigger escape = null
    local integer i = 0
    local integer n = 0
    local real x = 0.
    local real y = 0.
    local string k = ""
    if WC3PocInvBootAttempted then
        set origin = null
        return
    endif
    set WC3PocInvBootAttempted = true
    // Register the native action independently of optional frame creation.
    set captainAction = CreateTrigger()
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerUnitEvent(captainAction, Player(i), EVENT_PLAYER_UNIT_SPELL_EFFECT, null)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(captainAction, function WC3Poc_OriginalCaptainAction)
    set captainAction = null
    set i = 0
    if origin == null then
        return
    endif
    set WC3PocInvViewRoot = BlzCreateFrameByType("FRAME", "HarborInventoryRoot", origin, "", 0)
    if WC3PocInvViewRoot == null then
        set origin = null
        return
    endif
    call BlzFrameSetAbsPoint(WC3PocInvViewRoot, FRAMEPOINT_TOPLEFT, 0.147, 0.491)
    call BlzFrameSetSize(WC3PocInvViewRoot, 0.506, 0.357)
    call BlzFrameSetVisible(WC3PocInvViewRoot, false)
    set art = WC3Poc_InvViewArt("HarborInvLacquer", "inventory_frame", 0.147, 0.491, 0.506, 0.357, 1)
    if art == null then
        call WC3Poc_InvViewBootAbort(null, null)
        set origin = null
        return
    endif
    set art = WC3Poc_InvViewArt("HarborInvFigure", "inventory_figure", 0.242, 0.405, 0.092, 0.168, 2)
    if art == null then
        call WC3Poc_InvViewBootAbort(null, null)
        set origin = null
        return
    endif
    set art = WC3Poc_InvViewText("HarborInvTitle", "|cffefcd8dHarbor inventory caption 7|r", 0.173, 0.470, 0.157, 0.026, 1.35)
    if art == null then
        call WC3Poc_InvViewBootAbort(null, null)
        set origin = null
        return
    endif
    set WC3PocInvViewHero = WC3Poc_InvViewText("HarborInvHero", "", 0.344, 0.465, 0.218, 0.022, 1.0)
    set art = WC3Poc_InvViewText("HarborInvGearHeading", "|cffefcd8dHarbor inventory caption 8|r", 0.173, 0.424, 0.110, 0.023, 1.10)
    if art == null then
        call WC3Poc_InvViewBootAbort(null, null)
        set origin = null
        return
    endif
    set art = WC3Poc_InvViewText("HarborInvBagHeading", "|cffefcd8dHarbor inventory caption 9|r", 0.372, 0.424, 0.184, 0.023, 1.10)
    if art == null then
        call WC3Poc_InvViewBootAbort(null, null)
        set origin = null
        return
    endif
    set WC3PocInvViewDetail = WC3Poc_InvViewText("HarborInvDetail", "", 0.173, 0.220, 0.451, 0.024, 0.95)
    set art = WC3Poc_InvViewText("HarborInvSeparateCargo", "Harbor inventory caption 10", 0.173, 0.171, 0.448, 0.018, 0.84)
    if art == null then
        call WC3Poc_InvViewBootAbort(null, null)
        set origin = null
        return
    endif
    if WC3PocInvViewHero == null or WC3PocInvViewDetail == null then
        call WC3Poc_InvViewBootAbort(null, null)
        set origin = null
        set art = null
        return
    endif
    set click = CreateTrigger()
    set escape = CreateTrigger()
    set WC3PocInvInputReady = click != null and escape != null
    loop
        exitwhen n >= 9
        if n == 0 then
            set x = 0.172
            set y = 0.392
            set k = "Harbor inventory caption 11"
        elseif n == 1 then
            set x = 0.172
            set y = 0.306
            set k = "Harbor inventory caption 12"
        elseif n == 2 then
            set x = 0.294
            set y = 0.345
            set k = "Harbor inventory caption 13"
        else
            set x = 0.372 + 0.087 * I2R(ModuloInteger(n - 3, 3))
            set y = 0.392 - 0.084 * I2R((n - 3) / 3)
            set k = I2S(n - 2)
        endif
        set art = WC3Poc_InvViewArt("HarborInvSlot" + I2S(n), "inventory_slot", x, y, 0.045, 0.045, 3)
        set WC3PocInvViewIcon[n] = WC3Poc_InvViewArt("HarborInvIcon" + I2S(n), "inventory_slot", x + 0.002, y - 0.002, 0.041, 0.041, 4)
        if art == null or WC3PocInvViewIcon[n] == null then
            call WC3Poc_InvViewBootAbort(click, escape)
            set click = null
            set escape = null
            set origin = null
            set art = null
            return
        endif
        call BlzFrameSetVisible(WC3PocInvViewIcon[n], false)
        set WC3PocInvViewCellLabel[n] = WC3Poc_InvViewText("HarborInvCellLabel" + I2S(n), "", x + 0.001, y - 0.046, 0.068, 0.017, 0.68)
        // A labeled native frame is the hit area, deliberately outside the art.
        set WC3PocInvViewButton[n] = BlzCreateFrame("ScriptDialogButton", WC3PocInvViewRoot, 0, 6700 + n)
        if WC3PocInvViewButton[n] == null or WC3PocInvViewCellLabel[n] == null then
            call WC3Poc_InvViewBootAbort(click, escape)
            set click = null
            set escape = null
            set origin = null
            set art = null
            return
        endif
        call BlzFrameSetAbsPoint(WC3PocInvViewButton[n], FRAMEPOINT_TOPLEFT, x + 0.045, y - 0.007)
        call BlzFrameSetSize(WC3PocInvViewButton[n], 0.033, 0.024)
        call BlzFrameSetText(WC3PocInvViewButton[n], k)
        call BlzFrameSetLevel(WC3PocInvViewButton[n], 5)
        call WC3Poc_InvViewBindFrame(click, WC3PocInvViewButton[n])
        set n = n + 1
    endloop
    set WC3PocInvViewCycle = BlzCreateFrame("ScriptDialogButton", WC3PocInvViewRoot, 0, 6712)
    set WC3PocInvViewConfirm[0] = BlzCreateFrame("ScriptDialogButton", WC3PocInvViewRoot, 0, 6713)
    set WC3PocInvViewConfirm[1] = BlzCreateFrame("ScriptDialogButton", WC3PocInvViewRoot, 0, 6714)
    if WC3PocInvViewCycle == null or WC3PocInvViewConfirm[0] == null or WC3PocInvViewConfirm[1] == null then
        call WC3Poc_InvViewBootAbort(click, escape)
        set click = null
        set escape = null
        set origin = null
        set art = null
        return
    endif
    call BlzFrameSetAbsPoint(WC3PocInvViewCycle, FRAMEPOINT_TOPLEFT, 0.440, 0.194)
    call BlzFrameSetSize(WC3PocInvViewCycle, 0.091, 0.027)
    call BlzFrameSetText(WC3PocInvViewCycle, "Next owned piece")
    call BlzFrameSetLevel(WC3PocInvViewCycle, 5)
    call BlzFrameSetVisible(WC3PocInvViewCycle, false)
    call WC3Poc_InvViewBindFrame(click, WC3PocInvViewCycle)
    set n = 0
    loop
        exitwhen n > 1
        call BlzFrameSetAbsPoint(WC3PocInvViewConfirm[n], FRAMEPOINT_TOPLEFT, 0.535, 0.194)
        call BlzFrameSetSize(WC3PocInvViewConfirm[n], 0.091, 0.027)
        call BlzFrameSetText(WC3PocInvViewConfirm[n], "Apply equipment")
        call BlzFrameSetLevel(WC3PocInvViewConfirm[n], 5)
        call BlzFrameSetVisible(WC3PocInvViewConfirm[n], false)
        call WC3Poc_InvViewBindFrame(click, WC3PocInvViewConfirm[n])
        set n = n + 1
    endloop
    set WC3PocInvViewCloseButton = BlzCreateFrame("ScriptDialogButton", WC3PocInvViewRoot, 0, 6710)
    if WC3PocInvViewCloseButton == null then
        call WC3Poc_InvViewBootAbort(click, escape)
        set click = null
        set escape = null
        set origin = null
        set art = null
        return
    endif
    call BlzFrameSetAbsPoint(WC3PocInvViewCloseButton, FRAMEPOINT_TOPLEFT, 0.581, 0.468)
    call BlzFrameSetSize(WC3PocInvViewCloseButton, 0.049, 0.026)
    call BlzFrameSetText(WC3PocInvViewCloseButton, "Harbor inventory caption 14")
    call BlzFrameSetLevel(WC3PocInvViewCloseButton, 5)
    call WC3Poc_InvViewBindFrame(click, WC3PocInvViewCloseButton)
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            if WC3PocInvInputReady and BlzTriggerRegisterPlayerKeyEvent(escape, Player(i), OSKEY_ESCAPE, 0, true) == null then
                set WC3PocInvInputReady = false
            endif
        endif
        set i = i + 1
    endloop
    set WC3PocInvLauncher = BlzCreateFrame("ScriptDialogButton", origin, 0, 6711)
    if WC3PocInvLauncher != null then
        call BlzFrameSetAbsPoint(WC3PocInvLauncher, FRAMEPOINT_BOTTOMRIGHT, 0.682, 0.147)
        call BlzFrameSetSize(WC3PocInvLauncher, 0.080, 0.031)
        call BlzFrameSetText(WC3PocInvLauncher, "Hero equipment and bag")
        call BlzFrameSetVisible(WC3PocInvLauncher, false)
        call WC3Poc_InvViewBindFrame(click, WC3PocInvLauncher)
    endif
    if not WC3PocInvInputReady or TriggerAddAction(click, function WC3Poc_InvViewClick) == null or TriggerAddAction(escape, function WC3Poc_InvViewEscape) == null then
        call WC3Poc_InvViewBootAbort(click, escape)
    else
        call TimerStart(CreateTimer(), 0.50, true, function WC3Poc_InvViewRefreshOpen)
    endif
    set art = null
    set origin = null
    set click = null
    set escape = null
endfunction
