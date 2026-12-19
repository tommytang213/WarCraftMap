function WC3Poc_DoctrineLevel takes integer wins returns integer
    if wins >= 3 then
        return 2
    elseif wins >= 1 then
        return 1
    endif
    return 0
endfunction

function WC3Poc_DoctrineLandApply takes integer i, integer key returns nothing
    local unit u = WC3PocCompanyUnit[key]
    local integer tier = WC3Poc_DoctrineLevel(WC3PocLandDrills[i])
    if WC3PocCompanyRations[key] <= 0 then
        set tier = 0
    endif
    if WC3PocCompanyRole[key] == 1 then
        call BlzSetUnitArmor(u, WC3PocCompanyLaunchArmor[key] + I2R(tier))
    else
        call BlzSetUnitBaseDamage(u, WC3PocCompanyLaunchDamage[key] + tier * 2, 0)
    endif
    set u = null
endfunction

function WC3Poc_DoctrineLandAward takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer n = 1
    local integer key = 0
    local unit u = null
    if WC3PocLandDrills[i] >= 3 then
        return
    endif
    set WC3PocLandDrills[i] = WC3PocLandDrills[i] + 1
    loop
        exitwhen n > 4
        set key = i * 8 + n
        set u = WC3PocCompanyUnit[key]
        if u != null and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 then
            call WC3Poc_DoctrineLandApply(i, key)
        endif
        set n = n + 1
    endloop
    set u = null
endfunction

function WC3Poc_DoctrineChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer land = WC3Poc_DoctrineLevel(WC3PocLandDrills[i])
    local integer sea = WC3Poc_DoctrineLevel(WC3PocSeaDrills[i])
    call WC3Poc_Say(p, "Land doctrine tier " + I2S(land) + "/2. Supplied Guards receive +" + I2S(land) + " armor, Bowmen +" + I2S(land * 2) + " base damage.")
    call WC3Poc_Say(p, "Sea doctrine tier " + I2S(sea) + "/2. All your Escorts receive +" + I2S(sea * 2) + " base damage, separate from individual veterancy.")
    call WC3Poc_Say(p, "Earn tiers on your first and third paid land watches or qualifying patrol victories. Doctrine belongs to your command, not to a single surviving unit.")
    set p = null
endfunction

function WC3Poc_DoctrineInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-doctrine", true)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_DoctrineChat)
    set chat = null
endfunction
