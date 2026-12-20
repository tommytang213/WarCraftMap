"""Connect authored gear claims only in the private authored-item fixture."""


def wire(panel: bytes) -> bytes:
    board_end = b'''    call WC3Poc_StoryMenuOption(i, 9, "Back to the logbook")
    call DialogDisplay(p, WC3PocStoryMenu[i], true)
endfunction

function WC3Poc_StoryMenuQuote'''
    board = b'''    set WC3PocSatchelRewardMenuHero[i] = WC3PocQuestNpcActor[i]
    set WC3PocSatchelRewardMenuKind[i] = WC3Poc_SatchelRewardReady(p, i, WC3PocSatchelRewardMenuHero[i], port)
    if WC3PocSatchelRewardMenuKind[i] > 0 then
        call WC3Poc_StoryMenuOption(i, 18, "Collect a gift from the harbor contact")
    endif
'''
    actions = b'''    local integer n = 0
    if action == 9 then
        call DialogDisplay(p, WC3PocHarborPanel[i], true)
        return
    elseif shown == 0 then'''
    route = b'''    local integer n = 0
    local integer kind = WC3PocSatchelRewardMenuKind[i]
    if action == 18 then
        set WC3PocSatchelRewardMenuKind[i] = 0
        if kind > 0 and not WC3Poc_SatchelRewardClaim(p, i, WC3PocSatchelRewardMenuHero[i], WC3PocStoryMenuAt[i], kind) then
            call WC3Poc_Say(p, "Bring the same hero to the contact and leave an open satchel slot.")
        endif
        call WC3Poc_StoryMenuBoard(p, i, 1)
        return
    elseif action == 9 then
        call DialogDisplay(p, WC3PocHarborPanel[i], true)
        return
    elseif shown == 0 then'''
    if panel.count(board_end) != 1 or panel.count(actions) != 1 or panel.count(b"exitwhen n > 17") != 2:
        raise ValueError("unexpected local story panel slot or routing")
    return (panel.replace(board_end, board + board_end)
                 .replace(actions, route)
                 .replace(b"exitwhen n > 17", b"exitwhen n > 18"))
