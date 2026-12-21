"""Compile paid bag storage without changing the older compatibility fixtures."""
import re

def change_once(script, before, after):
    if script.count(before) != 1:
        raise ValueError(f"paid bag seam changed: {before!r}")
    return script.replace(before, after, 1)

def function_body(script, name, mutate):
    pattern = rb"(?ms)^function WC3Poc_" + name + rb" takes .*?^endfunction"
    matches = list(re.finditer(pattern, script))
    if len(matches) != 1:
        raise ValueError(f"not exactly one paid bag target: {name!r}")
    m = matches[0]
    return script[:m.start()] + mutate(m[0]) + script[m.end():]

def cells(script):
    for name, stem in ((b"WC3PocSatchelCellBusy", b"SetBusy"), (b"WC3PocSatchelCell", b"Write")):
        script = re.sub(rb"(?m)^( +)set " + name + rb"\[([^\]\n]+)\] = ([^\n]+)$",
                        rb"\1call WC3Poc_Paid" + stem + rb"(\2, \3)", script)
    for name, stem in ((b"WC3PocSatchelCellBusy", b"Busy"), (b"WC3PocSatchelCell", b"Read")):
        script = re.sub(name + rb"\[([^\]\n]+)\]", rb"WC3Poc_Paid" + stem + rb"(\1)", script)
    return script

def paid_custody(custody, bags, storage):
    custody = function_body(custody, b"SatchelAtCell", lambda x:
        change_once(x, b"cell >= 6144", b"cell >= 40704"))
    custody = function_body(custody, b"SatchelItem", lambda x:
        change_once(x, b"slot >= 24", b"slot >= 180"))
    custody = function_body(custody, b"SatchelStow", lambda x:
        change_once(change_once(x, b"slot >= 24", b"slot >= 180"), b"set cell = index * 32 + slot",
            b"if not WC3Poc_BagSlotUnlocked(index, slot) then\n        return false\n    endif\n    set cell = index * 32 + slot"))
    custody = custody.replace(b"index * 32 + slot", b"WC3Poc_PaidCell(index, slot)")
    custody = function_body(custody, b"SatchelRecoverySource", lambda x:
        change_once(change_once(x, b"exitwhen slot >= 30", b"exitwhen slot >= 186"),
            b"set cell = 32 * n + slot",
            b"if slot < 180 then\n                    set cell = WC3Poc_PaidCell(n, slot)\n                else\n                    set cell = 32 * n + 24 + slot - 180\n                endif"))
    custody = function_body(custody, b"SatchelRecover", lambda x:
        change_once(change_once(change_once(x, b"slot >= 24", b"slot >= 180"),
            b"dest * 32 + slot", b"WC3Poc_PaidCell(dest, slot)"),
            b"if WC3PocSatchelCell[cell] == null", b"if WC3Poc_BagSlotUnlocked(dest, slot) and WC3PocSatchelCell[cell] == null"))
    custody = function_body(custody, b"SatchelInit", lambda x:
        change_once(x, b"    if WC3PocSatchelItems", b"    if WC3PocPaidCells == null then\n        set WC3PocPaidCells = InitHashtable()\n    endif\n    if WC3PocSatchelItems"))
    custody = cells(custody)
    pivot = b"// Bag and gear share"
    return change_once(custody, pivot, bags + b"\n" + storage + b"\n" + pivot)

def paid_equipment(equipment):
    return cells(change_once(change_once(equipment,
        b"local integer bagCell = index * 32 + bag", b"local integer bagCell = WC3Poc_PaidCell(index, bag)"),
        b"bag < 0 or bag >= 24", b"not WC3Poc_BagSlotUnlocked(index, bag)"))

def paid_rewards(rewards):
    routed = change_once(change_once(change_once(rewards, b"exitwhen n >= 24", b"exitwhen n >= 180"),
        b"index * 32 + n", b"WC3Poc_PaidCell(index, n)"),
        b"if WC3PocSatchelCell[cell] == null", b"if WC3Poc_BagSlotUnlocked(index, n) and WC3PocSatchelCell[cell] == null")
    return cells(change_once(routed, b"    if cell == 0 or raw == 0 then\n        return false",
        b'    if cell == 0 then\n        call WC3Poc_Say(p, "This contact will keep your reward until you have a free travel-bag slot.")\n        return false\n    elseif raw == 0 then\n        return false'))

def paid_world(world):
    world = change_once(world, b'        call WC3Poc_WorldActionAdd(i, 5, "Charts and clues")',
        b'''        call WC3Poc_WorldActionAdd(i, 5, "Charts and clues")
        if port == 1 or port == 2 or port == 6 then
            call WC3Poc_WorldActionAdd(i, 13, "Wharf outfitter")
        endif''')
    world = change_once(world, b"    elseif role == WC3PocWorldWharf and action == 5 then",
        b'''    elseif role == WC3PocWorldWharf and action == 13 and (port == 1 or port == 2 or port == 6) and WC3PocWorldBoundSite[i] == site then
        set actor = WC3PocWorldSelectedHero[i]
        if actor == null or not IsUnitType(actor, UNIT_TYPE_HERO) or not WC3Poc_WorldActorAllowed(p, site, actor) then
            set actor = WC3Poc_WorldBestActor(p, site, false, true)
        endif
        if actor == null then
            return false
        endif
        set WC3PocWorldBoundActor[i] = actor
        call WC3Poc_BagVendorShow(p, i, site, actor, 0)
    elseif role == WC3PocWorldWharf and action == 5 then''')
    return change_once(world, b"            set WC3PocWorldContextPage[i] = DialogCreate()",
        b"            set WC3PocWorldContextPage[i] = DialogCreate()\n            set WC3PocBagMenu[i] = DialogCreate()")

def paid_panel(panel):
    return change_once(panel, b"    if source != null and source == WC3PocLedgerMenu[i] then",
        b'''    if source != null and source == WC3PocBagMenu[i] then
        call WC3Poc_BagVendorClick(p, i, pressed)
        set p = null
        return
    endif
    if source != null and source == WC3PocLedgerMenu[i] then''')

def paid_inventory_ui(satchel, gear, sheet):
    satchel = function_body(satchel, b"SatchelUiAct", lambda x:
        x.replace(b"slot < 24", b"slot < 180 and slot / 30 == WC3PocBagPage[i]").replace(
            b"i * 24 + slot", b"i * 180 + slot"))
    satchel = function_body(satchel, b"SatchelUiRefresh", lambda x: x.replace(
        b"    local item it = null", b"""    local item it = null
    local integer page = WC3PocBagPage[i]
    local integer index = WC3Poc_SatchelIndex(p, hero, false)
    local integer capacity = WC3Poc_BagCapacity(WC3Poc_BagTier(index, page + 1))
    local boolean visible = false""",1).replace(
        b"    loop\n        exitwhen n >= 24\n        set it = WC3Poc_SatchelItem(p, hero, n)\n        set WC3PocSatchelUiShown[i * 24 + n] = it",
        b"""    loop
        exitwhen n >= 180
        set visible = n / 30 == page
        set it = null
        if visible then
            set it = WC3Poc_SatchelItem(p, hero, n)
        endif
        set WC3PocSatchelUiShown[i * 180 + n] = it""",1).replace(
        b"            call BlzFrameSetEnable(WC3PocSatchelUiCell[n], hero != null and",
        b"""            call BlzFrameSetVisible(WC3PocSatchelUiCell[n], visible)
            if visible then
                if ModuloInteger(n, 30) < capacity then
                    call BlzFrameSetText(WC3PocSatchelUiCell[n], I2S(ModuloInteger(n, 30) + 1))
                else
                    call BlzFrameSetText(WC3PocSatchelUiCell[n], "-")
                endif
            endif
            call BlzFrameSetEnable(WC3PocSatchelUiCell[n], visible and ModuloInteger(n, 30) < capacity and hero != null and""",1).replace(
        b"        call BlzFrameSetText(WC3PocSatchelUiHint, hint)",b"""        set n = 0
        loop
            exitwhen n >= 6
            call BlzFrameSetEnable(WC3PocBagPageButton[n], n != page and hero != null)
            set n = n + 1
        endloop
        call BlzFrameSetText(WC3PocSatchelUiHint, "Travel bag " + I2S(page + 1) + " | " + I2S(capacity) + " open slots | " + hint)""",1))
    satchel = function_body(satchel, b"SatchelUiClick", lambda x:
        change_once(x, b"    loop\n        exitwhen n >= 24", b"""    loop
        exitwhen n >= 6
        if WC3PocBagPageButton[n] == source then
            call WC3Poc_SatchelUiClear(i)
            call WC3Poc_GearUiClear(i)
            set WC3PocBagPage[i] = n
            return true
        endif
        set n = n + 1
    endloop
    set n = WC3PocBagPage[i] * 30
    loop
        exitwhen n >= WC3PocBagPage[i] * 30 + 30"""))
    satchel = function_body(satchel, b"SatchelUiInit", lambda x:
        change_once(x, b"    loop\n        exitwhen n >= 24", b"""    loop
        exitwhen n >= 6
        set WC3PocBagPageButton[n] = BlzCreateFrame("ScriptDialogButton", root, 0, 6760+n)
        if WC3PocBagPageButton[n] == null then
            set root = null
            return
        endif
        call BlzFrameSetAbsPoint(WC3PocBagPageButton[n], FRAMEPOINT_TOPLEFT, 0.371 + 0.041 * I2R(n), 0.374)
        call BlzFrameSetSize(WC3PocBagPageButton[n], 0.038, 0.021)
        call BlzFrameSetText(WC3PocBagPageButton[n], I2S(n + 1))
        call BlzFrameSetLevel(WC3PocBagPageButton[n], 6)
        call BlzTriggerRegisterFrameEvent(click, WC3PocBagPageButton[n], FRAMEEVENT_CONTROL_CLICK)
        set n = n + 1
    endloop
    set n = 0
    loop
        exitwhen n >= 180""").replace(
            b"0.339 - 0.024 * I2R(n / 6)", b"0.346 - 0.022 * I2R(ModuloInteger(n, 30) / 6)").replace(
            b"0.463, 0.240",b"0.181, 0.193").replace(
            b"6810+n", b"11200+n").replace(
            b"0.367, 0.364",b"0.367, 0.231").replace(
            b"    call BlzFrameSetText(WC3PocSatchelUiCell[n], I2S(n + 7))",
            b"    call BlzFrameSetVisible(WC3PocSatchelUiCell[n], false)"))
    gear = function_body(gear, b"GearUiInput", lambda x: x.replace(
        b"bag >= 24", b"bag >= 180 or (bag >= 0 and bag / 30 != WC3PocBagPage[i])").replace(
        b"i * 24 + bag", b"i * 180 + bag"))
    gear = function_body(gear, b"GearUiClick", lambda x: x.replace(
        b"    set n = 0\n    loop\n        exitwhen n >= 24",
        b"    set n = WC3PocBagPage[i] * 30\n    loop\n        exitwhen n >= WC3PocBagPage[i] * 30 + 30"))
    # Give the next row to gear/item detail; the bag hint uses its own line.
    sheet = change_once(sheet, b"0.173, 0.220, 0.451, 0.024", b"0.173, 0.210, 0.451, 0.021")
    return satchel, gear, sheet

def paid_supply_ui(satchel):
    satchel = function_body(satchel, b"SatchelUiClear", lambda x:
        change_once(x, b"    set WC3PocSatchelUiQuick[i] = null",
            b"    set WC3PocSupplyQuote[i] = null\n    set WC3PocSupplyQuoteLoc[i] = 0\n    set WC3PocSatchelUiQuick[i] = null"))
    satchel = function_body(satchel, b"SatchelUiPrime", lambda x:
        change_once(x, b"    set it = null", b"""    if WC3Poc_SupplyRegistered(p, it) then
        set WC3PocSupplyQuote[i] = it
        set WC3PocSupplyQuoteLoc[i] = -quick - 1
    endif
    set it = null"""))
    satchel = function_body(satchel, b"SatchelUiAct", lambda x:
        change_once(x,b"            call WC3Poc_SatchelUiClear(i)\n            if armed",
            b"""            if armed == null and WC3Poc_SupplyRegistered(p, expected) and (WC3PocSupplyQuote[i] != expected or WC3PocSupplyQuoteLoc[i] != slot) then
                call WC3Poc_SatchelUiClear(i)
                set WC3PocSupplyQuote[i] = expected
                set WC3PocSupplyQuoteLoc[i] = slot
                set expected = null
                set armed = null
                return true
            endif
            call WC3Poc_SatchelUiClear(i)
            if armed"""))
    satchel = function_body(satchel, b"SatchelUiClick", lambda x:
        change_once(x,b"    if source == WC3PocSatchelUiRecover then",b"""    if source == WC3PocSupplyUseButton then
        if not WC3Poc_SupplyUse(p, i, hero, WC3PocSupplyQuoteLoc[i], WC3PocSupplyQuote[i]) then
            call WC3Poc_Say(p, "The supply was not used. Check the stack and what your captain needs.")
        endif
        call WC3Poc_SatchelUiClear(i)
        return true
    endif
    if source == WC3PocSatchelUiRecover then"""))
    satchel = function_body(satchel, b"SatchelUiRefresh", lambda x:
        change_once(x,b'    call WC3Poc_GearUiDraw(p, i, hero)\n    if WC3Poc_GearUiHint(i) != "" then',
            b"""    call WC3Poc_GearUiDraw(p, i, hero)
    if WC3PocSupplyQuote[i] != null and not WC3Poc_SupplyRegistered(p, WC3PocSupplyQuote[i]) then
        call WC3Poc_SatchelUiClear(i)
    endif
    if WC3PocSupplyQuote[i] != null then
        set hint = GetItemName(WC3PocSupplyQuote[i]) + " | " + I2S(GetItemCharges(WC3PocSupplyQuote[i])) + " portions"
    elseif WC3Poc_GearUiHint(i) != "" then""").replace(
            b"        call BlzFrameSetText(WC3PocSatchelUiHint,",
            b"        call BlzFrameSetEnable(WC3PocSupplyUseButton, WC3PocSupplyQuote[i] != null)\n        call BlzFrameSetText(WC3PocSatchelUiHint,",1))
    satchel = function_body(satchel, b"SatchelUiInit", lambda x:
        change_once(x,b"    set WC3PocSatchelUiReady = true",b"""    set WC3PocSupplyUseButton = BlzCreateFrame("ScriptDialogButton", root, 0, 11199)
    if WC3PocSupplyUseButton == null then
        set root = null
        return
    endif
    call BlzFrameSetAbsPoint(WC3PocSupplyUseButton, FRAMEPOINT_TOPLEFT, 0.281, 0.193)
    call BlzFrameSetSize(WC3PocSupplyUseButton, 0.120, 0.021)
    call BlzFrameSetText(WC3PocSupplyUseButton, "Use one portion")
    call BlzFrameSetLevel(WC3PocSupplyUseButton, 6)
    call BlzTriggerRegisterFrameEvent(click, WC3PocSupplyUseButton, FRAMEEVENT_CONTROL_CLICK)
    set WC3PocSatchelUiReady = true"""))
    return satchel
