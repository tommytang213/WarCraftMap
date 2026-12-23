"""Carry the reviewed opening fix into the exact preserved integrated script."""
import re

def patch_opening_ux(script: bytes) -> bytes:
    """Patch only the named routines, preserving every unrelated packed byte.

    A rebuilt integrated source already contains these changes. The private
    pinned baseline has their localized pre-fix forms; reject unknown drift.
    """
    edits = {
        "WC3Poc_ChooseOrigin": [
            ('    elseif WC3PocCouncilRounds >= 3 then\n        call WC3Poc_Say(p, "請在開局後 3 分鐘內選定出身。")','    elseif kind < 1 or kind > 3 then\n        return'),
        ],
        "WC3Poc_WorldOriginReady": [
            (" and WC3PocCouncilRounds < 3 and WC3Poc_WorldActorAllowed(p, site, actor)", " and WC3Poc_WorldActorAllowed(p, site, actor)"),
        ],
        "WC3Poc_PoliticsBoard": [
            ("WC3PocBackground[i] == 0 and WC3PocCouncilRounds < 3","WC3PocBackground[i] == 0"),
            ("前 3 輪議事內，靠泊後選取碼頭的出身選項：商人（資金）、領航員（琉球信任）或商務代理（廣州信任）。","準備好後，請到本地聯絡人選擇一次開局出身：商人、領航員或商行管事。"),
        ],
        "WC3Poc_PoliticsIntro": [
            ("開局後 3 分鐘內，請到碼頭選擇「選擇開局出身」。","請帶船長前往標有「！」的本地聯絡人，選擇開局出身。沒有時間限制。"),
        ],
        "WC3Poc_DiplomacyShow": [
            ("WC3PocBackground[i] == 0 and WC3PocCouncilRounds < 3","WC3PocBackground[i] == 0"),
        ],
        "WC3Poc_StarterCaptainLead": [
            ("    local integer vendor = 1", "    local integer vendor = 1\n    local texttag marker = null"),
            ("call PingMinimapForPlayer(p, GetUnitX(contact), GetUnitY(contact), 5.0)", """call PingMinimapForPlayer(p, GetUnitX(contact), GetUnitY(contact), 8.0)
        set marker = CreateTextTag()
        if marker != null then
            call SetTextTagText(marker, "!", 0.018)
            call SetTextTagColor(marker, 255, 216, 72, 255)
            call SetTextTagPosUnit(marker, contact, 80.0)
            call SetTextTagPermanent(marker, false)
            call SetTextTagLifespan(marker, 30.0)
            call SetTextTagFadepoint(marker, 25.0)
            call SetTextTagVisibility(marker, GetLocalPlayer() == p)
        endif
        set marker = null"""),
            ("帶船長到標記位置找聯絡人，便可打聽本地差事。","帶船長到標有「！」的聯絡人。選擇開局出身或交談接辦差事。"),
        ],
        "WC3Poc_WorldSelect": [
            ("        // Native selection is still available while a contact panel is open.","        if site > 0 and WC3PocUiPage[i] != null and (WC3PocUiPage[i] == WC3PocHarborPanel[i] or WC3PocUiPage[i] == WC3PocLogbookDetails[i]) then\n            call WC3Poc_UiDisplay(p, WC3PocUiPage[i], false)\n        endif\n        // Native selection is still available while a contact panel is open."),
        ],
        "WC3Poc_UiInit": [
            ("FRAMEPOINT_TOPRIGHT, 0.779, 0.469","FRAMEPOINT_TOPRIGHT, 0.779, 0.475"),
            ("WC3PocUiHeading, 0.287, 0.055","WC3PocUiHeading, 0.287, 0.039"),
            ("FRAMEPOINT_TOPRIGHT, 0.786, 0.477","FRAMEPOINT_TOPRIGHT, 0.786, 0.507"),
            ("WC3PocUiCover, 0.302, 0.382","WC3PocUiCover, 0.302, 0.346"),
            ("FrameSetLevel(WC3PocUiCover, 0)","FrameSetLevel(WC3PocUiCover, 8)"),
            ("FrameSetLevel(WC3PocUiHeading, 2)","FrameSetLevel(WC3PocUiHeading, 9)"),
            ("0.413 - I2R(n) * 0.027","0.432 - I2R(n) * 0.027"),
            ("0.585 + I2R(n - 10) * 0.096, 0.140","0.585 + I2R(n - 10) * 0.096, 0.502"),
            ('BlzFrameSetText(row, "關閉")','BlzFrameSetText(row, "關閉（Esc）")'),
            ("FrameSetLevel(row, 3)","FrameSetLevel(row, 10)"),
        ],
    }
    for name, changes in edits.items():
        marker = re.compile(rb"(?ms)^function " + name.encode() + rb" takes[^\n]*\n.*?^endfunction$")
        matches = list(marker.finditer(script))
        if len(matches) != 1:
            raise ValueError(f"opening UX function witness drift: {name}")
        old = matches[0][0]
        body = old
        for before, after in changes:
            a,b = before.encode(),after.encode()
            if b in body and a in b:
                continue
            if body.count(a) == 1:
                body = body.replace(a,b,1)
            elif body.count(b) != 1:
                raise ValueError(f"opening UX exact replacement witness drift: {name}")
        script = script[:matches[0].start()] + body + script[matches[0].end():]
    return script
