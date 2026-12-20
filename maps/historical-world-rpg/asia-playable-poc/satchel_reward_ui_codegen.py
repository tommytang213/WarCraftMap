"""Connect authored gear claims to actual town contacts, never a global menu."""


def wire(panel: bytes) -> bytes:
    option = b"function WC3Poc_StoryMenuBoard takes"
    helper = b'''function WC3Poc_StoryGiftOption takes player p, integer i, integer port returns nothing
    set WC3PocSatchelRewardMenuPort[i] = port
    set WC3PocSatchelRewardMenuHero[i] = WC3Poc_SatchelRewardHero(p, i, port)
    set WC3PocSatchelRewardMenuKind[i] = WC3Poc_SatchelRewardReady(p, i, WC3PocSatchelRewardMenuHero[i], port)
    if WC3PocSatchelRewardMenuKind[i] > 0 then
        call WC3Poc_StoryMenuOption(i, 18, "Collect a gift from the harbor contact")
    endif
endfunction

'''
    board_end = b'''    call WC3Poc_StoryMenuOption(i, 9, "Back to the map")
    call DialogDisplay(p, WC3PocStoryMenu[i], true)
endfunction

function WC3Poc_StoryMenuQuote'''
    detail_end = b'''    call DialogDisplay(p, WC3PocStoryMenu[i], true)
endfunction

function WC3Poc_StoryMenuAction'''
    detail = b'''    set WC3PocSatchelRewardMenuKind[i] = 0
    if not confirmAbandon then
        call WC3Poc_StoryGiftOption(p, i, WC3PocQuestNpcPort[i])
    endif
'''
    actions = b'''    local integer n = 0
    if action == 9 then
        return
    elseif shown == 0 then'''
    route = b'''    local integer n = 0
    local integer kind = WC3PocSatchelRewardMenuKind[i]
    if action == 18 then
        set WC3PocSatchelRewardMenuKind[i] = 0
        if kind > 0 and not WC3Poc_SatchelRewardClaim(p, i, WC3PocSatchelRewardMenuHero[i], WC3PocSatchelRewardMenuPort[i], kind) then
            call WC3Poc_Say(p, "Bring the same hero to the contact and leave an open satchel slot.")
        endif
        if shown > 0 and shown == WC3PocCurrentStory[i] and branch == WC3PocCurrentBranch[i] then
            call WC3Poc_StoryMenuDetail(p, i, false)
        else
            call WC3Poc_StoryMenuBoard(p, i, 1)
        endif
        return
    elseif action == 9 then
        return
    elseif shown == 0 then'''
    for anchor in (option,board_end,detail_end,actions):
        if panel.count(anchor) != 1:
            raise ValueError("unexpected local story panel slot or routing")
    if panel.count(b"exitwhen n > 17") != 2:
        raise ValueError("unexpected local story panel slot count")
    return (panel.replace(option, helper + option)
                 .replace(board_end, b"    call WC3Poc_StoryGiftOption(p, i, WC3PocQuestNpcPort[i])\n" + board_end)
                 .replace(detail_end, detail + detail_end)
                 .replace(actions, route)
                 .replace(b"exitwhen n > 17", b"exitwhen n > 18"))
