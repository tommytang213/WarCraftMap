// Read-only snapshot of native research solely for detecting changed stats.
// No separate experience, advancement, or technology is stored here.
function WC3Poc_TraditionRefresh takes nothing returns nothing
    local integer i = 0
    local integer n = 0
    local integer offset = 0
    local integer attack = 0
    local integer key = 0
    local boolean revised = false
    local unit u = null
    local player p = null
    loop
        exitwhen i >= 12
        set p = Player(i)
        if GetPlayerController(p) == MAP_CONTROL_USER and GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING then
            set n = 0
            set revised = false
            loop
                exitwhen n >= 4
                set offset = i * 4 + n
                set attack = WC3Poc_TraditionAttack(p, n)
                if WC3PocTraditionLastAttack[offset] != attack then
                    set WC3PocTraditionLastAttack[offset] = attack
                    set revised = true
                endif
                set n = n + 1
            endloop
            if revised then
                set n = 1
                loop
                    exitwhen n > 6
                    set key = i * 8 + n
                    set u = WC3PocShip[key]
                    if WC3PocShipClass[key] == 2 and u != null and GetOwningPlayer(u) == p and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
                        call WC3Poc_VeteranUpdate(key)
                    endif
                    if n <= 4 then
                        set u = WC3PocCompanyUnit[key]
                        if u != null and GetOwningPlayer(u) == p and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
                            call WC3Poc_DoctrineLandApply(i, key)
                        endif
                    endif
                    set n = n + 1
                endloop
            endif
        endif
        set i = i + 1
    endloop
    set u = null
    set p = null
endfunction
