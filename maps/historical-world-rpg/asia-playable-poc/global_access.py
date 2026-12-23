"""Keep global UI entry points distinct from native local-service actions."""
from pathlib import Path
from inventory_layout import routine_replace
ROOT=Path(__file__).resolve().parent

def patch_global_access(script):
    decl = b"\n    framehandle WC3PocGlobalDiplomacyButton = null\n    framehandle WC3PocGlobalResearchButton = null\n    boolean array WC3PocGlobalDiplomacyPortVisit\n"
    def once(a,b):
        nonlocal script
        if script.count(a)!=1:raise ValueError("global access exact witness: "+repr(a))
        script=script.replace(a,b,1)
    once(b"\nendglobals\n",decl+b"endglobals\n")
    code=(ROOT/"src/global_diplomacy.j").read_bytes()
    before,after=code.split(b"function WC3Poc_GlobalDiplomacyAction takes",1)
    once(b"function WC3Poc_DiplomacyShow takes",before+b"\nfunction WC3Poc_DiplomacyShow takes")
    once(b"function WC3Poc_DiplomacyClick takes",b"function WC3Poc_GlobalDiplomacyAction takes"+after+b"\nfunction WC3Poc_DiplomacyClick takes")
    script=routine_replace(script,"WC3Poc_DiplomacyShow",[
        ("if WC3PocWorldLive and (view == 0 or view == 62 or view == 63) then","""if WC3PocWorldLive and (view == 0 or view == 62 or view == 63) then
        if WC3PocWorldBoundSite[i] > 0 or view == 62 or view == 63 then
            set WC3PocGlobalDiplomacyPortVisit[i] = false
        endif"""),
    ])
    script=routine_replace(script,"WC3Poc_DiplomacyClick",[
        ("call WC3Poc_DiplomacyAction(p, i, n)","""if WC3PocDiplomacyView[i] >= 66 and WC3PocDiplomacyView[i] <= 73 then
                    call WC3Poc_GlobalDiplomacyAction(p, i, n)
                else
                    call WC3Poc_DiplomacyAction(p, i, n)
                endif"""),
    ])
    script=routine_replace(script,"WC3Poc_LocalServicePageExpired",[
        ("elseif page == WC3PocDiplomacyMenu[i] then","""elseif page == WC3PocDiplomacyMenu[i] then
        if WC3PocDiplomacyView[i] >= 66 and WC3PocDiplomacyView[i] <= 73 then
            return false
        endif
        if WC3PocGlobalDiplomacyPortVisit[i] and site == 0 and WC3PocDiplomacyPort[i] > 0 then
            return WC3Poc_GlobalCurrentPort(p, i) != WC3PocDiplomacyPort[i]
        endif"""),
    ])
    script=routine_replace(script,"WC3Poc_RecordsShow",[
        ("call WC3Poc_UiDialogTitle(WC3PocRecordsMenu[i], \"快報、傳統與戰線地圖\")","call WC3Poc_UiDialogTitle(WC3PocRecordsMenu[i], \"研習、傳統及戰線地圖\")"),
        ('call WC3Poc_RecordsAdd(i, 7, "標記防守目標據點")','''call WC3Poc_RecordsAdd(i, 7, "標記防守目標據點")
        call WC3Poc_RecordsAdd(i, 8, "查閱專門研習及前置要求")
        call WC3Poc_RecordsAdd(i, 9, "標記最近學舍")'''),
    ])
    # Existing action 8 is intercepted by generic pager BEFORE view 4.
    # Assign the 2 new research actions 11,12 rather than conflict with pager.
    script=routine_replace(script,"WC3Poc_RecordsShow",[
        ('WC3Poc_RecordsAdd(i, 8, "查閱專門研習及前置要求")','WC3Poc_RecordsAdd(i, 11, "查閱專門研習及前置要求")'),
        ('WC3Poc_RecordsAdd(i, 9, "標記最近學舍")','WC3Poc_RecordsAdd(i, 12, "標記最近學舍")'),
    ])
    script=routine_replace(script,"WC3Poc_RecordsAction",[
        ("call WC3Poc_RouteInland(p, action == 7)","""call WC3Poc_RouteInland(p, action == 7)
        elseif action == 11 then
            call WC3Poc_BranchStudyBoard(p)
        elseif action == 12 then
            call WC3Poc_GlobalServicePing(p, i, WC3PocWorldSchool)"""),
    ])
    script=routine_replace(script,"WC3Poc_RecordsShow",[
        ('if view == 5 then\n        call WC3Poc_RecordsAdd(i, 0, "返回地圖")','if view == 5 or view == 4 then\n        call WC3Poc_RecordsAdd(i, 0, "返回地圖")'),
    ])
    script=routine_replace(script,"WC3Poc_RecordsAction",[
        ("elseif action == 0 and view == 5 then","elseif action == 0 and (view == 5 or view == 4) then"),
    ])
    # Existing private candidate deliberately removed the old root launcher;
    # install 3 compact separate global controls, not another logbook menu.
    once(b"function WC3Poc_PanelInit takes",(ROOT/"src/global_ui.j").read_bytes()+b"\nfunction WC3Poc_PanelInit takes")
    script=routine_replace(script,"WC3Poc_PanelInit",[
        ("call TriggerAddAction(chat, function WC3Poc_PanelOpen)","call TriggerAddAction(chat, function WC3Poc_PanelOpen)\n    call WC3Poc_GlobalUiInit()"),
    ])
    # The inventory occupies the center upper viewport; hide header buttons
    # locally while it is open rather than drawing overlapping controls.
    for function, visible in (("WC3Poc_InvViewOpen", False), ("WC3Poc_InvViewClose", True)):
        value = "true" if visible else "false"
        root = "false" if visible else "true"
        anchor = "call BlzFrameSetVisible(WC3PocInvViewRoot, " + root + ")"
        extra = ""
        for button in ("WC3PocHarborButton", "WC3PocGlobalDiplomacyButton", "WC3PocGlobalResearchButton"):
            extra += "\n        if " + button + " != null then\n            call BlzFrameSetVisible(" + button + ", " + value + ")\n        endif"
        script=routine_replace(script,function,[(anchor,anchor+extra)])
    return script
