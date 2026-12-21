"""Extend the isolated satchel sheet with six interoperable equipment controls."""


def apply(source, edits):
    for before, after in edits:
        if source.count(before) != 1:
            raise ValueError("satchel gear sheet integration witness changed")
        source = source.replace(before, after, 1)
    return source


def wire(sheet, satchel):
    sheet = apply(sheet, [
        (b"        call WC3Poc_SatchelUiClear(i)\n    endif",
         b"        call WC3Poc_SatchelUiClear(i)\n        call WC3Poc_GearUiClear(i)\n    endif"),
        (b"    set WC3PocInvViewVisible[i] = false\n    call WC3Poc_SatchelUiClear(i)",
         b"    set WC3PocInvViewVisible[i] = false\n    call WC3Poc_SatchelUiClear(i)\n    call WC3Poc_GearUiClear(i)"),
        (b"                if WC3Poc_SatchelUiClick(p, i, f, hero) then",
         b"""                if WC3Poc_GearUiClick(p, i, f, hero) then
                    call WC3Poc_InvQuoteClear(i)
                    set n = 9
                elseif WC3Poc_SatchelUiClick(p, i, f, hero) then"""),
        (b"                            call WC3Poc_SatchelUiPrime(p, i, hero, n - 3)",
         b"                            call WC3Poc_GearUiClear(i)\n                            call WC3Poc_SatchelUiPrime(p, i, hero, n - 3)"),
        (b"                            call WC3Poc_SatchelUiClear(i)\n                            call WC3Poc_InvQuoteStart",
         b"                            call WC3Poc_SatchelUiClear(i)\n                            call WC3Poc_GearUiClear(i)\n                            call WC3Poc_InvQuoteStart"),
        (b'    set art = WC3Poc_InvViewArt("HarborInvFigure", "inventory_figure", 0.242, 0.405, 0.092, 0.168, 2)',
         b'    set art = WC3Poc_InvViewArt("HarborInvFigure", "inventory_figure", 0.245, 0.267, 0.043, 0.042, 2)'),
        (b"            set x = 0.172\n            set y = 0.306",
         b"            set x = 0.236\n            set y = 0.392"),
        (b"            set x = 0.294\n            set y = 0.345",
         b"            set x = 0.300\n            set y = 0.392"),
        (b"        if n >= 3 then\n            call BlzFrameSetVisible(art, false)",
         b"""        if n < 3 then
            call BlzFrameSetSize(art, 0.026, 0.026)
            call BlzFrameSetSize(WC3PocInvViewIcon[n], 0.022, 0.022)
            call BlzFrameSetSize(WC3PocInvViewCellLabel[n], 0.061, 0.015)
            call BlzFrameClearAllPoints(WC3PocInvViewCellLabel[n])
            call BlzFrameSetAbsPoint(WC3PocInvViewCellLabel[n], FRAMEPOINT_TOPLEFT, x, y - 0.027)
            call BlzFrameSetSize(WC3PocInvViewButton[n], 0.033, 0.024)
            call BlzFrameClearAllPoints(WC3PocInvViewButton[n])
            call BlzFrameSetAbsPoint(WC3PocInvViewButton[n], FRAMEPOINT_TOPLEFT, x + 0.026, y)
        else
            call BlzFrameSetVisible(art, false)"""),
        (b"    call WC3Poc_SatchelUiInit(click)\n    if not WC3PocInvInputReady or TriggerAddAction",
         b"    call WC3Poc_SatchelUiInit(click)\n    if WC3PocInvInputReady and WC3PocSatchelUiReady then\n        call WC3Poc_GearUiInit(click)\n    endif\n    set WC3PocInvInputReady = WC3PocInvInputReady and WC3PocSatchelUiReady and WC3PocGearUiReady\n    if not WC3PocInvInputReady or TriggerAddAction"),
    ])
    satchel = apply(satchel, [
        (b"    if WC3PocSatchelUiQuick[i] != null then\n        set hint",
         b"""    call WC3Poc_GearUiDraw(p, i, hero)
    if WC3Poc_GearUiHint(i) != "" then
        set hint = WC3Poc_GearUiHint(i)
    elseif WC3PocSatchelUiQuick[i] != null then
        set hint"""),
        (b"(it == null and WC3PocSatchelUiQuick[i] != null)",
         b"(it == null and (WC3PocSatchelUiQuick[i] != null or (WC3PocGearUiWorn[i] != null and WC3PocGearUiItem[i] == null)))"),
        (b"    if source == WC3PocSatchelUiIssue then\n        if not WC3Poc_SatchelIssue",
         b"""    if source == WC3PocSatchelUiIssue and not WC3PocGearUiReady then
        if not WC3Poc_SatchelIssue"""),
    ])
    return sheet, satchel
