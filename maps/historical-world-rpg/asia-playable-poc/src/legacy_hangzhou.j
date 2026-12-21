// Native quest has already surrendered the letter and paid its own reward.
function WC3Poc_ObserveHangzhouOpening takes player p returns nothing
    local integer i = GetPlayerId(p)
    if i >= 0 and i < 6 and not WC3PocLegacyHangzhouOpened[i] then
        set WC3PocLegacyHangzhouOpened[i] = true
        call DisplayTextToPlayer(p, 0, 0, "杭州正式開放通商。只要你與大明仍保持雙方友好，新接的杭州船運合約可多用 2 個議事回合；本地擔保優惠不疊加。")
    endif
endfunction
