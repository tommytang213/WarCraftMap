function WC3Poc_AllyOf takes integer f returns integer
    local integer partner = WC3PocFactionAlly[f]
    if f <= 0 or partner <= 0 or partner == f or WC3PocFactionAlly[partner] != f or WC3PocFactionAllyUntil[f] <= WC3PocCouncilRounds or WC3PocFactionAllyUntil[partner] <= WC3PocCouncilRounds then
        return 0
    endif
    return partner
endfunction

function WC3Poc_AllianceClear takes integer f returns nothing
    local integer partner = WC3PocFactionAlly[f]
    set WC3PocFactionAlly[f] = 0
    set WC3PocFactionAllyUntil[f] = 0
    set WC3PocFactionAidSpent[f] = 0
    if partner > 0 and WC3PocFactionAlly[partner] == f then
        set WC3PocFactionAlly[partner] = 0
        set WC3PocFactionAllyUntil[partner] = 0
        set WC3PocFactionAidSpent[partner] = 0
    endif
endfunction

function WC3Poc_AllianceSign takes player p, integer i, integer seat returns nothing
    local integer f = WC3PocAllegiance[i]
    local integer partner = WC3PocPoliticalOwner[seat]
    local integer home = WC3PocFactionSeat[f]
    if seat <= 0 or home <= 0 or f <= 0 or partner <= 0 or partner == f or seat != WC3PocFactionSeat[partner] or WC3PocPoliticalOwner[home] != f then
        call WC3Poc_Say(p, "A commissioned envoy must visit another faction's seat to negotiate an alliance.")
        return
    endif
    if not WC3Poc_PoliticalTradeOpen(p, home) or not WC3Poc_PoliticalTradeOpen(p, seat) then
        call WC3Poc_Say(p, "An alliance needs both seats open to your captain. Nothing charged.")
        return
    endif
    if WC3PocFactionRival[f] == partner or WC3PocFactionRival[partner] == f or WC3PocCoastalWar[f] != 0 or WC3PocCoastalWar[partner] != 0 or WC3Poc_AllyOf(f) != 0 or WC3Poc_AllyOf(partner) != 0 then
        call WC3Poc_Say(p, "Both factions must be at peace, unrelated by rivalry, and free of another alliance.")
        return
    endif
    if WC3PocPortRespect[i * 32 + home] < 8 or WC3PocPortRespect[i * 32 + seat] < 5 then
        call WC3Poc_Say(p, "An alliance needs 8 trust at home and 5 trust at the foreign seat.")
        return
    endif
    if not WC3Poc_StoryCost(p, 105, 15) then
        call WC3Poc_Say(p, "A defensive alliance costs 105 gold and 15 lumber.")
        return
    endif
    call WC3Poc_AllianceClear(f)
    call WC3Poc_AllianceClear(partner)
    set WC3PocFactionAlly[f] = partner
    set WC3PocFactionAlly[partner] = f
    set WC3PocFactionAllyUntil[f] = WC3PocCouncilRounds + 16
    set WC3PocFactionAllyUntil[partner] = WC3PocCouncilRounds + 16
    call WC3Poc_Say(p, "Defensive alliance signed for 16 rounds. Either treasury can fund up to 4 relief deliveries to the other.")
endfunction

function WC3Poc_AlliedRelief takes integer defending, integer attacking, integer port, integer pressure returns integer
    local integer partner = WC3Poc_AllyOf(defending)
    local integer depot = WC3PocFactionSeat[partner]
    local integer rice = depot * 16 + 1
    if partner == 0 or pressure <= 0 or port == 0 or WC3PocPoliticalOwner[port] != defending or WC3PocCoastalWar[defending] != attacking or WC3PocCoastalWar[attacking] != defending or WC3PocFactionCampaignGoal[attacking] != port then
        return 0
    endif
    if partner == attacking or WC3PocCoastalWar[partner] != 0 or depot == 0 or WC3PocPoliticalOwner[depot] != partner or WC3PocFactionAidSpent[partner] >= 4 or WC3PocFactionWarChest[partner] <= 4 or WC3PocMarketOffer[rice] <= 0 then
        return 0
    endif
    set WC3PocFactionAidSpent[partner] = WC3PocFactionAidSpent[partner] + 1
    set WC3PocFactionWarChest[partner] = WC3PocFactionWarChest[partner] - 1
    set WC3PocMarketOffer[rice] = WC3PocMarketOffer[rice] - 1
    return 1
endfunction

function WC3Poc_AllianceWithdraw takes player p, integer i, integer seat returns nothing
    local integer f = WC3PocAllegiance[i]
    local integer partner = WC3Poc_AllyOf(f)
    if partner <= 0 then
        call WC3Poc_Say(p, "No defensive alliance can be ended here.")
        return
    endif
    if seat <= 0 or seat != WC3PocFactionSeat[f] or WC3PocPoliticalOwner[seat] != f or WC3PocPortRespect[i * 32 + seat] < 8 or not WC3Poc_PoliticalTradeOpen(p, seat) then
        call WC3Poc_Say(p, "Only a trusted envoy at their own open seat can withdraw from a defensive alliance.")
        return
    endif
    if WC3PocCoastalWar[f] != 0 or WC3PocCoastalWar[partner] != 0 then
        call WC3Poc_Say(p, "An alliance cannot be dissolved while either side is at war.")
        return
    endif
    call WC3Poc_AllianceClear(f)
    call WC3Poc_Say(p, "Defensive alliance ended on both sides. Independent trade accords and truces are unchanged.")
endfunction

function WC3Poc_AllianceRenew takes player p, integer i, integer seat returns boolean
    local integer f = WC3PocAllegiance[i]
    local integer partner = WC3Poc_AllyOf(f)
    local integer home = WC3PocFactionSeat[f]
    local integer foreign = WC3PocFactionSeat[partner]
    local integer ending = IMinBJ(WC3PocFactionAllyUntil[f], WC3PocFactionAllyUntil[partner])
    if partner == 0 or seat <= 0 or foreign <= 0 or seat != home or WC3PocPoliticalOwner[home] != f or WC3PocPoliticalOwner[foreign] != partner or WC3PocPortRespect[i * 32 + home] < 8 or WC3PocPortRespect[i * 32 + foreign] < 5 then
        call WC3Poc_Say(p, "Renew from your own seat with the same allied faction, 8 home trust and 5 trust at its seat.")
        return false
    endif
    if ending <= WC3PocCouncilRounds or ending > WC3PocCouncilRounds + 4 or WC3PocCoastalWar[f] != 0 or WC3PocCoastalWar[partner] != 0 or not WC3Poc_PoliticalTradeOpen(p, home) or not WC3Poc_PoliticalTradeOpen(p, foreign) then
        call WC3Poc_Say(p, "Renew only in the final 4 rounds, with both seats open and both factions at peace.")
        return false
    endif
    if not WC3Poc_StoryCost(p, 65, 10) then
        call WC3Poc_Say(p, "Extending a defensive alliance costs 65 gold and 10 lumber.")
        return false
    endif
    // Continue the reciprocal pact; spent relief is not replenished.
    set WC3PocFactionAllyUntil[f] = ending + 12
    set WC3PocFactionAllyUntil[partner] = ending + 12
    call WC3Poc_Say(p, "Defensive alliance extended by 12 rounds. Used relief deliveries are not restored.")
    return true
endfunction

function WC3Poc_AllianceStatus takes player p, integer f returns nothing
    local integer partner = WC3Poc_AllyOf(f)
    if partner != 0 then
        call WC3Poc_Say(p, "Defensive ally: " + WC3PocFactionName[partner] + " | Rounds left: " + I2S(WC3PocFactionAllyUntil[f] - WC3PocCouncilRounds) + " | Relief still available from ally: " + I2S(4 - WC3PocFactionAidSpent[partner]) + ".")
        call WC3Poc_Say(p, "In the final 4 rounds, choose Renew defensive alliance at your home council (65 gold, 10 lumber). Spent relief stays spent.")
        call WC3Poc_Say(p, "At your own seat in peacetime: -pact endalliance. Withdrawal ends relief in both directions.")
    else
        call WC3Poc_Say(p, "No defensive ally. Visit a non-rival faction's council at its seat and choose Sign defensive alliance (105 gold, 15 lumber).")
    endif
endfunction
