function WC3Poc_DoctrineLandApply takes integer i, integer key returns nothing
    local unit u = WC3PocCompanyUnit[key]
    local real service = WC3Poc_EffectiveService(WC3PocLandDrills[i])
    local integer kit = WC3PocCompanyKit[key]
    local integer role = WC3PocCompanyRole[key]
    local real armor = WC3PocCompanyLaunchArmor[key]
    local integer damage = WC3PocCompanyLaunchDamage[key]
    if WC3PocCompanyRations[key] <= 0 then
        set service = 0.0
    endif
    if role == 1 then
        set armor = armor + service * WC3PocGuardArmorPerService
    elseif role == 3 then
        set armor = armor + service * WC3PocGuardArmorPerService * 0.5
    else
        set damage = damage + R2I(service * WC3PocBowDamagePerService)
    endif
    if WC3PocCompanyRations[key] > 0 then
        if kit == 1 then
            set armor = armor + 2.0
            set damage = IMaxBJ(1, damage - 3)
        elseif kit == 2 then
            set armor = armor - 1.0
            set damage = damage + 5
        endif
    endif
    if role == 1 or role == 3 or kit > 0 then
        call BlzSetUnitArmor(u, armor)
    endif
    if role == 2 or kit > 0 then
        call BlzSetUnitBaseDamage(u, damage, 0)
    endif
    set u = null
endfunction

function WC3Poc_DoctrineLandAward takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer n = 1
    local integer key = 0
    local unit u = null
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

// Read the existing map's actual controller progression. Do not award XP or set tech levels.
function WC3Poc_LegacyTraditionView takes player p returns nothing
    local integer slot = GetPlayerId(p) * 5
    local integer n = 0
    local integer tech = 0
    local string label = ""
    call WC3Poc_Say(p, "Original map traditions | experience / actual technology level")
    loop
        exitwhen n >= 4
        set tech = udg_KeJiLeiXing[n]
        if n == 0 then
            set label = "Legacy naval"
        elseif n == 1 then
            set label = "Legacy infantry"
        elseif n == 2 then
            set label = "Legacy cavalry"
        else
            set label = "Legacy ranged"
        endif
        if tech != 0 then
            call WC3Poc_Say(p, label + ": " + I2S(udg_JunShiChuangTong5_12[slot + n]) + " / " + I2S(GetPlayerTechCount(p, tech, true)))
        else
            call WC3Poc_Say(p, label + ": not initialized")
        endif
        set n = n + 1
    endloop
endfunction

function WC3Poc_DoctrineRead takes player p returns nothing
    local integer i = GetPlayerId(p)
    local integer land = WC3PocLandDrills[i]
    local integer sea = WC3PocSeaDrills[i]
    local integer f = 1
    call WC3Poc_Say(p, "Original map traditions are listed separately in the harbor menu.")
    call WC3Poc_Say(p, "Land service: " + I2S(land) + ". Supplied Guards gain " + R2SW(WC3Poc_EffectiveService(land) * WC3PocGuardArmorPerService, 1, 1) + " armor; Bowmen gain " + I2S(R2I(WC3Poc_EffectiveService(land) * WC3PocBowDamagePerService)) + " base damage for Bowmen. Lancers use half the Guard armor bonus.")
    call WC3Poc_Say(p, "Sea service: " + I2S(sea) + ". All your Escorts gain " + I2S(R2I(WC3Poc_EffectiveService(sea) * WC3PocEscortDamagePerService)) + " damage, separate from individual veterancy.")
    call WC3Poc_Say(p, "Paid land watches and qualifying patrol victories train your command. Faction land service improves future inland forces; naval service improves new flotillas and guards.")
    loop
        exitwhen f > WC3PocFactionCount
        call WC3Poc_Say(p, WC3PocFactionName[f] + " | land service: " + I2S(WC3PocFactionLandService[f]) + " | naval service: " + I2S(WC3PocFactionSeaService[f]))
        set f = f + 1
    endloop
endfunction

function WC3Poc_DoctrineChat takes nothing returns nothing
    if GetEventPlayerChatString() == "-doctrine legacy" then
        call WC3Poc_LegacyTraditionView(GetTriggerPlayer())
    else
        call WC3Poc_DoctrineRead(GetTriggerPlayer())
    endif
endfunction

function WC3Poc_DoctrineInit takes nothing returns nothing
    local trigger chat = CreateTrigger()
    local integer i = 0
    // @DOCTRINE_COEFFICIENTS@
    loop
        exitwhen i >= 12
        if GetPlayerController(Player(i)) == MAP_CONTROL_USER and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-doctrine", true)
            call TriggerRegisterPlayerChatEvent(chat, Player(i), "-doctrine legacy", true)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(chat, function WC3Poc_DoctrineChat)
    set chat = null
endfunction
