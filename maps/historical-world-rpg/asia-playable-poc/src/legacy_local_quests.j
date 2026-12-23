// The original receiving NPC already accepted the object and settled the
// original reward. Recognize that service once in the same local trust ledger.
// No currency, item, affiliation, trad XP or other original reward is issued.
function WC3Poc_ObserveLocalQuest takes player p, integer slot returns nothing
    local integer i = GetPlayerId(p)
    local integer key = i * 8 + slot
    local integer port = 0
    local integer trust = 2
    if i < 0 or i >= 6 or slot < 1 or slot > 5 or WC3PocOriginalQuestReceipt[key] then
        return
    endif
    if slot == 1 then
        set port = 1
    elseif slot == 2 or slot == 3 then
        set port = 2
    else
        set port = 11
        set trust = 3
    endif
    set WC3PocOriginalQuestReceipt[key] = true
    set WC3PocPortRespect[i * 32 + port] = WC3PocPortRespect[i * 32 + port] + trust
    call DisplayTextToPlayer(p, 0, 0, "原有城鎮任務已獲本地認可：" + WC3PocPortName[port] + " 信任 +" + I2S(trust) + "。此信任適用於原港的通商及服務資格，不重複發放原有物品或金錢獎勵。")
endfunction
