"""Native paid bag screen layout retrofit, scoped to reviewed packed functions.

All item, custody, equipped gear, supply, quote and page authority stays in
existing routines. This changes frame geometry, z-order, and visible labels only.
"""
import re
def routine_replace(script, name, changes):
    rx=rb"(?ms)^function "+name.encode()+rb" takes[^\n]*\n.*?^endfunction$"
    matches=list(re.finditer(rx,script))
    if len(matches)!=1:raise ValueError("inventory layout routine witness: "+name)
    m=matches[0];body=m[0]
    for a,b in changes:
        a,b=a.encode(),b.encode()
        if body.count(a)!=1:raise ValueError("inventory layout exact witness: "+name+" / "+repr(a))
        body=body.replace(a,b,1)
    return script[:m.start()]+body+script[m.end():]

def patch_inventory_layout(script):
    # Root and artwork coordinates are distinct exact call witnesses.
    changes=[
        ("WC3PocInvViewRoot, FRAMEPOINT_TOPLEFT, 0.147, 0.491","WC3PocInvViewRoot, FRAMEPOINT_TOPLEFT, 0.080, 0.560"),
        ("WC3PocInvViewRoot, 0.506, 0.357","WC3PocInvViewRoot, 0.640, 0.390"),
        ('"inventory_frame", 0.147, 0.491, 0.506, 0.357, 1','"inventory_frame", 0.080, 0.560, 0.640, 0.390, 1'),
        ('"inventory_figure", 0.245, 0.267, 0.043, 0.042, 2','"inventory_figure", 0.092, 0.280, 0.028, 0.028, 2'),
        ('set art = WC3Poc_InvViewText("HarborInvTitle"', 'call BlzFrameSetVisible(art, false)\n    set art = WC3Poc_InvViewText("HarborInvTitle"'),
        ("0.173, 0.470, 0.157, 0.026, 1.35","0.100, 0.548, 0.180, 0.025, 1.15"),
        ("0.344, 0.465, 0.218, 0.022, 1.0","0.290, 0.548, 0.300, 0.025, 1.0"),
        ("0.173, 0.424, 0.110, 0.023, 1.10","0.100, 0.522, 0.220, 0.023, 1.05"),
    ]
    changes += [
        ('"|cffefcd8d隨身物品|r", 0.372, 0.424, 0.184, 0.023, 1.10','"|cffefcd8d隨身物品（船貨另計）|r", 0.343, 0.522, 0.337, 0.023, 1.0'),
        ("0.173, 0.210, 0.451, 0.021, 0.95","0.100, 0.262, 0.232, 0.055, 0.92"),
        ('"船貨請查看船隻面板，不佔隨身格位。", 0.173, 0.171, 0.448, 0.018, 0.84','"", 0.100, 0.207, 0.001, 0.001, 1.0'),
        ("set x = 0.172\n            set y = 0.392","set x = 0.102\n            set y = 0.495"),
        ("set x = 0.236\n            set y = 0.392","set x = 0.176\n            set y = 0.495"),
        ("set x = 0.300\n            set y = 0.392","set x = 0.250\n            set y = 0.495"),
        ("set x = 0.371 + 0.041 * I2R(n - 3)\n            set y = 0.399","set x = 0.344 + 0.058 * I2R(n - 3)\n            set y = 0.495"),
        ('"inventory_slot", x, y, 0.045, 0.045, 3','"inventory_slot", x, y, 0.050, 0.042, 3'),
        ('"inventory_slot", x + 0.002, y - 0.002, 0.041, 0.041, 4','"inventory_slot", x + 0.006, y - 0.003, 0.038, 0.036, 8'),
        ('WC3Poc_InvViewText("HarborInvCellLabel" + I2S(n), "", x + 0.001, y - 0.046, 0.068, 0.017, 0.68)','WC3Poc_InvViewText("HarborInvCellLabel" + I2S(n), k, x + 0.002, y - 0.043, 0.067, 0.018, 0.95)'),
        ('''call BlzFrameSetAbsPoint(WC3PocInvViewButton[n], FRAMEPOINT_TOPLEFT, x + 0.045, y - 0.007)
        call BlzFrameSetSize(WC3PocInvViewButton[n], 0.033, 0.024)
        if n < 3 then
            call BlzFrameSetSize(art, 0.026, 0.026)
            call BlzFrameSetSize(WC3PocInvViewIcon[n], 0.022, 0.022)
            call BlzFrameSetSize(WC3PocInvViewCellLabel[n], 0.061, 0.015)
            call BlzFrameClearAllPoints(WC3PocInvViewCellLabel[n])
            call BlzFrameSetAbsPoint(WC3PocInvViewCellLabel[n], FRAMEPOINT_TOPLEFT, x, y - 0.027)
            call BlzFrameSetSize(WC3PocInvViewButton[n], 0.033, 0.024)
            call BlzFrameClearAllPoints(WC3PocInvViewButton[n])
            call BlzFrameSetAbsPoint(WC3PocInvViewButton[n], FRAMEPOINT_TOPLEFT, x + 0.026, y)
        else
            call BlzFrameSetVisible(art, false)
            call BlzFrameSetSize(WC3PocInvViewIcon[n], 0.019, 0.019)
            call BlzFrameSetSize(WC3PocInvViewCellLabel[n], 0.0001, 0.0001)
            call BlzFrameSetSize(WC3PocInvViewButton[n], 0.021, 0.021)
            call BlzFrameClearAllPoints(WC3PocInvViewButton[n])
            call BlzFrameSetAbsPoint(WC3PocInvViewButton[n], FRAMEPOINT_TOPLEFT, x + 0.018, y)
        endif
        call BlzFrameSetText(WC3PocInvViewButton[n], k)
        call BlzFrameSetLevel(WC3PocInvViewButton[n], 5)''',
        '''call BlzFrameSetAbsPoint(WC3PocInvViewButton[n], FRAMEPOINT_TOPLEFT, x, y)
        call BlzFrameSetSize(WC3PocInvViewButton[n], 0.050, 0.042)
        call BlzFrameSetVisible(art, false)
        if n >= 3 then
            call BlzFrameSetVisible(WC3PocInvViewCellLabel[n], false)
        endif
        call BlzFrameSetText(WC3PocInvViewButton[n], "")
        call BlzFrameSetLevel(WC3PocInvViewButton[n], 7)'''),
        ("0.440, 0.194","0.344, 0.199"),
        ("WC3PocInvViewCycle, 0.091, 0.027","WC3PocInvViewCycle, 0.160, 0.024"),
        ("0.535, 0.194","0.511, 0.199"),
        ("WC3PocInvViewConfirm[n], 0.091, 0.027","WC3PocInvViewConfirm[n], 0.175, 0.024"),
        ("0.581, 0.468","0.610, 0.548"),
        ("WC3PocInvViewCloseButton, 0.049, 0.026","WC3PocInvViewCloseButton, 0.061, 0.025"),
        ("0.682, 0.147","0.682, 0.171"),
    ]
    script=routine_replace(script,"WC3Poc_InvViewInit",changes)
    script=routine_replace(script,"WC3Poc_InvViewRender",[
        ("            call BlzFrameSetText(WC3PocInvViewCellLabel[n], label)",'''            if icon != "" then
                call BlzFrameSetText(WC3PocInvViewButton[n], "")
            elseif n < 3 then
                call BlzFrameSetText(WC3PocInvViewButton[n], label)
            else
                call BlzFrameSetText(WC3PocInvViewButton[n], I2S(n - 2))
            endif'''),
    ])
    script=routine_replace(script,"WC3Poc_SatchelUiInit",[
        ("0.181, 0.193","0.100, 0.199"),
        ("WC3PocSatchelUiRecover, 0.095, 0.020","WC3PocSatchelUiRecover, 0.105, 0.024"),
        ("0.367, 0.231","0.344, 0.226"),
        ("WC3PocSatchelUiHint, 0.244, 0.020","WC3PocSatchelUiHint, 0.342, 0.024"),
        ("WC3PocSatchelUiHint, 0.76","WC3PocSatchelUiHint, 0.95"),
        ("0.371 + 0.041 * I2R(n), 0.374","0.344 + 0.058 * I2R(n), 0.451"),
        ("WC3PocBagPageButton[n], 0.038, 0.021","WC3PocBagPageButton[n], 0.052, 0.023"),
        ("0.371 + 0.041 * I2R(ModuloInteger(n, 6))","0.344 + 0.058 * I2R(ModuloInteger(n, 6))"),
        ("0.346 - 0.022 * I2R(ModuloInteger(n, 30) / 6)","0.424 - 0.039 * I2R(ModuloInteger(n, 30) / 6)"),
        ("WC3PocSatchelUiIcon[n], FRAMEPOINT_TOPLEFT, x, y","WC3PocSatchelUiIcon[n], FRAMEPOINT_TOPLEFT, x + 0.007, y - 0.002"),
        ("WC3PocSatchelUiIcon[n], 0.019, 0.019","WC3PocSatchelUiIcon[n], 0.038, 0.031"),
        ("WC3PocSatchelUiIcon[n], 6","WC3PocSatchelUiIcon[n], 8"),
        ("WC3PocSatchelUiCell[n], FRAMEPOINT_TOPLEFT, x + 0.019, y","WC3PocSatchelUiCell[n], FRAMEPOINT_TOPLEFT, x, y"),
        ("WC3PocSatchelUiCell[n], 0.021, 0.021","WC3PocSatchelUiCell[n], 0.052, 0.035"),
        ("WC3PocSatchelUiCell[n], 0.77","WC3PocSatchelUiCell[n], 1.0"),
        ("WC3PocSatchelUiCell[n], 6","WC3PocSatchelUiCell[n], 7"),
        ("0.281, 0.193","0.212, 0.199"),
        ("WC3PocSupplyUseButton, 0.120, 0.021","WC3PocSupplyUseButton, 0.120, 0.024"),
    ])
    script=routine_replace(script,"WC3Poc_SatchelUiRefresh",[
        ('''if ModuloInteger(n, 30) < capacity then
                    call BlzFrameSetText(WC3PocSatchelUiCell[n], I2S(ModuloInteger(n, 30) + 1))
                else
                    call BlzFrameSetText(WC3PocSatchelUiCell[n], "-")
                endif''',
         '''if ModuloInteger(n, 30) >= capacity then
                    call BlzFrameSetText(WC3PocSatchelUiCell[n], "鎖")
                elseif icon != "" then
                    call BlzFrameSetText(WC3PocSatchelUiCell[n], "")
                else
                    call BlzFrameSetText(WC3PocSatchelUiCell[n], I2S(ModuloInteger(n, 30) + 1))
                endif'''),
    ])
    script=routine_replace(script,"WC3Poc_GearUiInit",[
        ("local framehandle root = WC3PocInvViewRoot","local framehandle root = WC3PocInvViewRoot\n    local framehandle gearLabel = null"),
        ("0.174 + 0.064 * I2R(ModuloInteger(n, 3))","0.102 + 0.074 * I2R(ModuloInteger(n, 3))"),
        ("0.335 - 0.047 * I2R(n / 3)","0.416 - 0.075 * I2R(n / 3)"),
        ("WC3PocGearUiIcon[n], FRAMEPOINT_TOPLEFT, x, y","WC3PocGearUiIcon[n], FRAMEPOINT_TOPLEFT, x + 0.006, y - 0.003"),
        ("WC3PocGearUiIcon[n], 0.024, 0.024","WC3PocGearUiIcon[n], 0.038, 0.036"),
        ("WC3PocGearUiIcon[n], 6","WC3PocGearUiIcon[n], 8"),
        ("WC3PocGearUiButton[n], FRAMEPOINT_TOPLEFT, x + 0.024, y","WC3PocGearUiButton[n], FRAMEPOINT_TOPLEFT, x, y"),
        ("WC3PocGearUiButton[n], 0.035, 0.024","WC3PocGearUiButton[n], 0.050, 0.042"),
        ("call BlzFrameSetText(WC3PocGearUiButton[n], WC3Poc_GearUiLabel(n))",'''call BlzFrameSetText(WC3PocGearUiButton[n], "空")
        set gearLabel = BlzCreateFrameByType("TEXT", "HarborGearLabel" + I2S(n), root, "", 0)
        if gearLabel == null then
            set WC3PocInvInputReady = false
            set root = null
            return
        endif
        call BlzFrameSetAbsPoint(gearLabel, FRAMEPOINT_TOPLEFT, x + 0.002, y - 0.043)
        call BlzFrameSetSize(gearLabel, 0.067, 0.018)
        call BlzFrameSetText(gearLabel, WC3Poc_GearUiLabel(n))
        call BlzFrameSetScale(gearLabel, 0.95)
        call BlzFrameSetEnable(gearLabel, false)
        call BlzFrameSetLevel(gearLabel, 8)'''),
        ("WC3PocGearUiButton[n], 6","WC3PocGearUiButton[n], 7"),
        ("    set root = null\nendfunction","    set gearLabel = null\n    set root = null\nendfunction"),
    ])
    script=routine_replace(script,"WC3Poc_GearUiDraw",[
        ('call BlzFrameSetVisible(WC3PocGearUiIcon[n], art != "")','''call BlzFrameSetVisible(WC3PocGearUiIcon[n], art != "")
            if art != "" then
                call BlzFrameSetText(WC3PocGearUiButton[n], "")
            else
                call BlzFrameSetText(WC3PocGearUiButton[n], "空")
            endif'''),
    ])
    script=routine_replace(script,"WC3Poc_InvViewRefreshOpen",[
        ("call BlzFrameSetVisible(WC3PocInvLauncher, showBag)", "call BlzFrameSetVisible(WC3PocInvLauncher, showBag and not WC3PocInvViewVisible[i])"),
    ])
    script=routine_replace(script,"WC3Poc_InvViewOpen",[
        ("call BlzFrameSetVisible(WC3PocInvViewRoot, true)", """call BlzFrameSetVisible(WC3PocInvViewRoot, true)
        if WC3PocInvLauncher != null then
            call BlzFrameSetVisible(WC3PocInvLauncher, false)
        endif"""),
    ])
    verify_inventory_layout(script)
    return script


def inventory_control_rectangles():
    # top-left coordinates in the engine's 0.8 x 0.6 virtual viewport.
    # Page banks share the same grid but only current page is visible.
    boxes = {
        "close": (0.610, 0.548, 0.061, 0.025),
        "recover": (0.100, 0.199, 0.105, 0.024),
        "use": (0.212, 0.199, 0.120, 0.024),
        "cycle": (0.344, 0.199, 0.160, 0.024),
        "apply": (0.511, 0.199, 0.175, 0.024),
    }
    for n in range(3):
        boxes[f"legacy{n}"] = (0.102 + 0.074*n, 0.495, 0.050, 0.042)
    for n in range(6):
        boxes[f"gear{n}"] = (0.102 + 0.074*(n%3), 0.416 - 0.075*(n//3), 0.050, 0.042)
        boxes[f"quick{n}"] = (0.344 + 0.058*n, 0.495, 0.050, 0.042)
        boxes[f"tab{n}"] = (0.344 + 0.058*n, 0.451, 0.052, 0.023)
    for n in range(30):
        boxes[f"slot{n}"] = (0.344 + 0.058*(n%6), 0.424 - 0.039*(n//6), 0.052, 0.035)
    return boxes


def verify_inventory_layout(script):
    # These are exact packed witnesses for the reviewed geometry, not an
    # estimate of native rendering. The two quote banks remain exclusive.
    witnesses = (
        b"0.080, 0.560", b"0.640, 0.390", b"0.344 + 0.058 * I2R(n - 3)",
        b"0.344 + 0.058 * I2R(ModuloInteger(n, 6))",
        b"0.424 - 0.039 * I2R(ModuloInteger(n, 30) / 6)",
        b"WC3PocSatchelUiCell[n], 0.052, 0.035",
        b"WC3PocSatchelUiCell[n], FRAMEPOINT_TOPLEFT, x, y",
        b"WC3PocInvViewButton[n], FRAMEPOINT_TOPLEFT, x, y",
        b"WC3PocGearUiButton[n], FRAMEPOINT_TOPLEFT, x, y",
        b"WC3PocSatchelUiCell[n], visible and ModuloInteger(n, 30) < capacity",
        b"set visible = n / 30 == page", b"showBag and not WC3PocInvViewVisible[i]",
    )
    if any(w not in script for w in witnesses):
        raise ValueError("inventory geometry / active-page lock witness drift")
    boxes=inventory_control_rectangles()
    for name,(x,y,w,h) in boxes.items():
        if x < .08 or x+w > .720000001 or y > .56 or y-h < .169999999:
            raise ValueError("inventory outside safe viewport: "+name)
    items=list(boxes.items())
    for n,(name,(x,y,w,h)) in enumerate(items):
        for other,(a,b,c,d) in items[n+1:]:
            if min(x+w,a+c)-max(x,a)>1e-7 and min(y,b)-max(y-h,b-d)>1e-7:
                raise ValueError("overlapping inventory click areas: "+name+" / "+other)
    return len(boxes)
