"""Actual original national allegiance for 3 inherited sovereign patrons.
Apply after civic discovery and native service patches. No copied native promotions.
"""
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
GLOBALS=b"""
    integer array WC3PocNationCurrent
    integer array WC3PocNationTax
    boolean array WC3PocNationTaxRecorded
    integer array WC3PocNationService
    integer array WC3PocNationServiceStart
    integer array WC3PocNationScoreWatermark
    boolean array WC3PocNationBusy
    boolean array WC3PocNationImperial
    integer array WC3PocNationDirectoryTarget
    integer array WC3PocNationPendingSite
    integer array WC3PocNationPendingOld
    integer array WC3PocNationPendingTarget
    unit array WC3PocNationPendingHero
    unit array WC3PocNationPendingSeat
"""
def once(s,a,b):
    if s.count(a)!=1:raise ValueError("nation witness "+repr(a[:100]))
    return s.replace(a,b,1)
def edit(s,n,f):
    ms=list(re.finditer(rb"(?ms)^function "+n.encode()+rb" takes[^\n]*\n.*?^endfunction$",s))
    if len(ms)!=1: raise ValueError("national routine "+n)
    m=ms[0];return s[:m.start()]+f(m[0])+s[m.end():]
def change(s,n,edits):
    def f(x):
        for a,b in edits:x=once(x,a.encode(),b.encode())
        return x
    return edit(s,n,f)

def patch_national_allegiance(s,early=None,late=None):
    if early is None:early=(ROOT/"src/nation_identity.j").read_bytes()
    if late is None:late=(ROOT/"src/nation_petition.j").read_bytes()
    s=once(s,b"\nendglobals\n",GLOBALS+b"\nendglobals\n")
    marker=b"function Trig_HERO1CConditions takes"
    s=once(s,marker,early+b"\n"+marker)
    # Initial betrayal remains the original announcement, rank-trigger
    # disablement and permanent diplomatic consequences. Its watcher now
    # remains registered to protect any later formal national affiliation.
    for i,letter,n in ((0,"C",7),(1,"C",7),(2,"P",10),(3,"P",10),(4,"N",11),(5,"N",11)):
        fn="Trig_HERO"+str(i+1)+letter+"S1Actions"
        def betray(x):
            prefix=("set udg_player=Player("+str(i)+")\n").encode()
            guard=(f"if WC3PocNationBusy[{i}] then\nreturn\nelseif WC3PocNationCurrent[{i}] != 0 then\ncall WC3Poc_NationManagedAlliance({i})\nreturn\nendif\n").encode()
            x=once(x,prefix,prefix+guard)
            disable=(f"call DisableTrigger(gg_trg_WANJIA{i+1}_NANJUE)").encode()
            x=once(x,disable,f"call WC3Poc_NationLegacyBetrayal({i})\n".encode()+disable)
            taxes=(f"call SetPlayerTaxRateBJ(0,PLAYER_STATE_RESOURCE_GOLD,Player({i}),Player({n}))\ncall SetPlayerTaxRateBJ(0,PLAYER_STATE_RESOURCE_LUMBER,Player({i}),Player({n}))").encode()
            x=once(x,taxes,f"call WC3Poc_NationClearTax(Player({i}))".encode())
            return once(x,b"call DestroyTrigger(GetTriggeringTrigger())",f"set WC3PocNationBusy[{i}] = false".encode())
        s=edit(s,fn,betray)
        # Historical homeland promotions remain the original one-shot effects,
        # but cannot fire while the player is independent or serving abroad.
        for rank in ("NANJUE","ZIJUE","BOJUE","HOUJUE","GONGJUE"):
            f="Trig_WANJIA"+str(i+1)+"_"+rank+"Conditions"
            s=change(s,f,[("return((","return WC3Poc_NationLegacyEligible("+str(i)+", "+str(n)+") and ((")])
    # The 30 native starter tutorial branches keep original owners and rewards.
    # A former citizen can't exploit the ally-only condition while serving abroad.
    for k,n in (("C",7),("P",10),("N",11)):
        fns=re.findall(rb"(?m)^function (Trig_"+k.encode()+rb"_XINSHOURENWU\w+Conditions) takes nothing returns boolean$",s)
        if len(fns)!=10:raise ValueError("native tutorial nation witness")
        for f in fns:
            s=change(s,f.decode(),[("return((","return WC3Poc_NationLegacyEligible(GetPlayerId(GetOwningPlayer(GetTriggerUnit())), "+str(n)+") and ((")])
    for k,old,new,rate in (("C",7,7,30),("P",9,10,20),("N",11,11,10)):
        s=change(s,"Trig_"+k+"_XINSHOURENWU1SActions",[(f"call SetPlayerTaxRateBJ({rate},PLAYER_STATE_RESOURCE_GOLD,GetOwningPlayer(GetTriggerUnit()),Player({old}))",f"call WC3Poc_NationTaxReduce(GetOwningPlayer(GetTriggerUnit()), {new}, {rate})")])
    # Preserve the one-off imperial accession, but settle foreign service
    # ledger, remove every national tax and prohibit casual re-enlistment as emperor.
    for suffix in ("001","003"):
        fn="Trig_CHUANGUOYUXI2Func"+suffix+"Func001Func002A"
        s=change(s,fn,[("call UnitRemoveAbilityBJ('A053',GetEnumUnit())","call WC3Poc_NationSealStart(GetOwningPlayer(GetEnumUnit()))\ncall UnitRemoveAbilityBJ('A053',GetEnumUnit())"),("call WC3Poc_EndOriginalAccession()","call WC3Poc_NationSealEnd(GetOwningPlayer(GetEnumUnit()))\ncall WC3Poc_EndOriginalAccession()")])
    # Dynamic patron eligibility uses one shared lifetime benefit ledger. Foreign
    # service grades use score earned only during that affiliation; homeland
    # native rank history is retained; no duplicate native stat/food/gold awards.
    s=edit(s,"WC3Poc_OriginalSponsor",lambda f:b"function WC3Poc_OriginalSponsor takes integer i returns integer\n    return WC3Poc_NationSponsor(i)\nendfunction")
    for fn in ("WC3Poc_SponsorAudience","WC3Poc_SponsorPetition","WC3Poc_SponsorWritKind","WC3Poc_SponsorDispatchKind","WC3Poc_SponsorWorksKind"):
        s=change(s,fn,[("WC3PocOriginalRank[i]","WC3Poc_NationRank(i, sponsor)"),("if sponsor < 0 or ","if sponsor < 0 or (WC3PocNationCurrent[i] > 0 and not WC3Poc_NationAllianceIntact(Player(i), sponsor, true)) or ")])
    s=change(s,"WC3Poc_CompanyHire",[("WC3PocOriginalRank[i]","WC3Poc_NationRank(i, WC3PocCompanyOfferSponsor[variant])")])
    s=change(s,"WC3Poc_NativeMusterAction",[("WC3PocOriginalRank[i]","WC3Poc_NationRank(i, WC3PocCompanyOfferSponsor[choice])")])
    s=change(s,"WC3Poc_CountryRankRead",[
       ('if WC3PocOriginalRank[i] > 0 then','call WC3Poc_Say(p, "目前國籍：" + WC3Poc_NationName(sponsor) + "；金稅率 " + I2S(WC3Poc_NationRate(i, sponsor)) + "%。現國服役階級 " + I2S(WC3Poc_NationRank(i, sponsor)) + "/5。")\n    if WC3PocOriginalRank[i] > 0 then'),
       ('原版國家晉升：第 ','開局原屬國的歷史官階：第 '),
    ])
    # Civic global membership directory now distinguishes current actual
    # nationality from historical native hero lineage and coastal commission.
    s=change(s,"WC3Poc_CommissionDirectoryStatus",[
      ('"原版國籍與官階屬開局角色：" + GetPlayerName(Player(sponsor)) + "。外交結盟不會改變原版官階。"','"目前國籍：" + WC3Poc_NationName(sponsor) + "。國籍申請請用「國籍」；沿海委任不會更改國籍。"'),
    ])
    marker=b"function WC3Poc_GlobalDiplomacyShow takes"
    s=once(s,marker,late+b"\n"+marker)
    s=change(s,"WC3Poc_GlobalDiplomacyShow",[
        ("view > 75","view > 78"),
        ('call WC3Poc_DiplomacyAdd(i, 8, "加入／辭任／轉換沿海勢力（首府目錄）")','call WC3Poc_DiplomacyAdd(i, 9, "國籍：加入／辭去／轉換明、葡、安南")\n        call WC3Poc_DiplomacyAdd(i, 8, "加入／辭任／轉換沿海勢力（首府目錄）")'),
        ('elseif view == 74 then','''elseif view == 76 then
        set title = "實際國籍｜" + WC3Poc_NationName(WC3Poc_NationSponsor(i))
        call WC3Poc_DiplomacyAdd(i, 1, "明帝國")
        call WC3Poc_DiplomacyAdd(i, 2, "葡萄牙東印度公司")
        call WC3Poc_DiplomacyAdd(i, 3, "安南國")
        call WC3Poc_Say(p, "國籍改變原版雙向盟約、實際稅率及國家服務資格；沿海委任獨立。已領的原版獎勵不重發。")
    elseif view == 77 then
        set target = WC3PocNationDirectoryTarget[i]
        set title = WC3Poc_NationName(target) + "｜實際國籍"
        if WC3Poc_NationValid(target) then
            call WC3Poc_DiplomacyAdd(i, 1, "標記最近實際官署｜金稅 " + I2S(WC3Poc_NationRate(i, target)) + "%")
            if WC3Poc_NationSponsor(i) > 0 and WC3Poc_NationSponsor(i) != target then
                call WC3Poc_DiplomacyAdd(i, 3, "先標記現有國籍官署：辭去效忠")
            endif
            set seat = WC3Poc_NationNearbyOffice(p, i, target)
            if seat > 0 and WC3Poc_NationPetitionReady(p, i, target, seat, WC3PocCivicWoodActor[i]) then
                if WC3Poc_NationSponsor(i) == target then
                    call WC3Poc_DiplomacyAdd(i, 2, "辭去國籍，恢復獨立")
                else
                    call WC3Poc_DiplomacyAdd(i, 2, "申請加入該國")
                endif
            else
                call WC3Poc_Say(p, "請選取己方船長，前往未被攻佔的實際官署附近。若與對方原版勢力交戰，須先議和。")
            endif
            if WC3PocNationImperial[i] then
                call WC3Poc_Say(p, "你已使用傳國玉璽建立原版帝業，不能以普通入籍取代該狀態。")
            endif
        endif
        call WC3Poc_DiplomacyAdd(i, 12, "返回國籍列表")
    elseif view == 78 then
        set target = WC3PocNationPendingTarget[i]
        if WC3PocNationPendingOld[i] == target then
            set title = "確認辭去" + WC3Poc_NationName(target) + "？"
        else
            set title = "確認加入" + WC3Poc_NationName(target) + "？金稅 " + I2S(WC3Poc_NationRate(i, target)) + "%"
        endif
        if target > 0 and WC3PocNationPendingHero[i] != null then
            call WC3Poc_DiplomacyAdd(i, 1, "確認國籍及實際稅率／盟約改變")
            call WC3Poc_DiplomacyAdd(i, 2, "取消並維持現狀")
        endif
    elseif view == 74 then'''),
    ])
    s=change(s,"WC3Poc_GlobalDiplomacyAction",[
       ('if action == 14 then\n        set WC3PocDiplomacyPendingAction[i] = 0','if action == 14 then\n        call WC3Poc_NationPetitionClear(i)\n        set WC3PocDiplomacyPendingAction[i] = 0'),
       ('if view == 74 then','''if view == 76 then
        if action == 13 then
            set view = 66
        elseif action >= 1 and action <= 3 then
            if action == 1 then
                set WC3PocNationDirectoryTarget[i] = 7
            elseif action == 2 then
                set WC3PocNationDirectoryTarget[i] = 10
            else
                set WC3PocNationDirectoryTarget[i] = 11
            endif
            set view = 77
        endif
        call WC3Poc_GlobalDiplomacyShow(p, i, view)
        return
    elseif view == 77 then
        set target = WC3PocNationDirectoryTarget[i]
        if action == 12 then
            set view = 76
        elseif action == 13 then
            set view = 66
        elseif action == 1 then
            call WC3Poc_NationOfficePing(p, i, target)
        elseif action == 3 then
            call WC3Poc_NationOfficePing(p, i, WC3Poc_NationSponsor(i))
        elseif action == 2 and WC3Poc_NationPetitionPreview(p, i, target) then
            set view = 78
        endif
        call WC3Poc_GlobalDiplomacyShow(p, i, view)
        return
    elseif view == 78 then
        if action == 1 then
            if not WC3Poc_NationPetitionCommit(p, i) then
                call WC3Poc_Say(p, "官署、船長、國籍或外交條件已變，未作任何國籍／稅率改變。")
            endif
        else
            call WC3Poc_NationPetitionClear(i)
        endif
        call WC3Poc_GlobalDiplomacyShow(p, i, 77)
        return
    elseif view == 74 then'''),
       ('elseif action == 8 then\n            set view = 74','elseif action == 9 then\n            call WC3Poc_NationPetitionClear(i)\n            set view = 76\n        elseif action == 8 then\n            set view = 74'),
    ])
    for fn in ("WC3Poc_DiplomacyClick","WC3Poc_LocalServicePageExpired","WC3Poc_GlobalUiClick"):
        s=change(s,fn,[("WC3PocDiplomacyView[i] <= 75","WC3PocDiplomacyView[i] <= 78")])
    s=change(s,"WC3Poc_RegionInit",[("call TimerStart(CreateTimer(), 0.25, true, function WC3Poc_RegionTick)","call TimerStart(CreateTimer(), 0.25, true, function WC3Poc_RegionTick)\n    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_NationMonitor)")])
    return s
