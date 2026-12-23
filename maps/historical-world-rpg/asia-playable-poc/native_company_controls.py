"""Fixture-only native WC3 company command-card spellbook: no dialog UI."""
import re
from original_captain import ABILITY_DATA,ABILITY_FUNC
from original_vessels import _unit_rows

BOOK=b"ZOCB"
ORDERS=(
    (b"ZOC1","購買口糧","本部隊在開放港口購買一批米糧；先查看確實費用，再次按下確認。","BTNChestOfGold.blp","berserk",(0,0)),
    (b"ZOC2","船上補給","同港指定貨船的一批未預留合法米糧，供給本部隊。","BTNReturnGoods.blp","roar",(1,0)),
    (b"ZOC3","貨倉補給","使用本港私家貨倉的一批米糧，供給本部隊。","BTNBox.blp","stomp",(2,0)),
    (b"ZOC4","攻佔道路","於本方真正的敵港戰役目標執行進攻，消耗2份口糧。","BTNSteelMelee.blp","howlofterror",(0,1)),
    (b"ZOC5","守港解圍","於遭進攻的友方港口執行救援，消耗2份口糧。","BTNDefend.blp","thunderclap",(1,1)),
    (b"ZOC6","港口巡防","在自己管理的高風險開放港口指派本部隊巡防，消耗2份口糧。","BTNSpy.blp","windwalk",(2,1)),
    (b"ZOC7","專業勤務","工兵修復被佔領港口；斥候報告實際前線；傳令騎隊供應戰役預備糧。","BTNHammer.blp","taunt",(3,0)),
    (b"ZOC8","增援前線","將實際部隊投入現有進攻前線，維持於指定據點直至議事審查。","BTNTheCaptain.blp","divineshield",(3,1)),
    (b"ZOC9","前線補給與運糧","首都可確認封存私家米糧一批；已受託部隊標示或交付指定前線；未受託部隊在前線可領取3份口糧。","BTNPackBeast.blp","fanofknives",(0,2)),
    (b"ZOCA","護甲裝備","在本方開放管事港口為有實績及口糧的部隊永久配備護甲；有口糧時護甲+2、傷害-3。費用確認後支付。","BTNHumanArmorUpOne.blp","starfall",(1,2)),
    (b"ZOCX","突擊裝備","在本方開放管事港口為有實績及口糧的部隊永久配備突擊裝備；有口糧時護甲-1、傷害+5。費用確認後支付。","BTNClawsOfAttack.blp","whirlwind",(2,2)),
)

def extend_company_controls(data,profiles,units):
    ids=(BOOK,)+tuple(n[0] for n in ORDERS)
    if any(raw in data or b"["+raw+b"]" in profiles for raw in ids):
        raise ValueError("company control ID collision")
    header=re.search(rb"(?m)^B;X87;Y([0-9]+);D0$",data)
    if not header or not data.endswith(b"\nE"):
        raise ValueError("ability table layout")
    rows=int(header[1])
    if max(map(int,re.findall(rb"(?m)^C;X1;Y(\d+);",data)))!=rows:
        raise ValueError("ability table extent")
    base=(b"hfoo",b"earc",b"hkni")
    skin_ids={b"ZHL"+str(n).encode():base[(n-1)%3] for n in range(1,10)}
    found={raw:(old,props) for raw,old,props in _unit_rows(units,{b"uabi"}) if raw in skin_ids}
    if set(found)!=set(skin_ids) or any(found[raw]!=(old,{}) for raw,old in skin_ids.items()):
        raise ValueError("company skins no longer inherit reviewed base ability lists")
    # Use unique Channel order IDs, not six identical 'channel' orders.
    actions=[]
    row=lambda raw,n:b'C;X1;Y%d;K"%s"\n'%(n,raw)
    count=len(ids)
    data=data[:header.start(1)]+str(rows+count).encode()+data[header.end(1):]
    book=(row(BOOK,rows+1)+b'C;X2;K"Aspb"\nC;X4;K1\nC;X8;K"_"\nC;X16;K"'+b",".join(ids[1:])+b'"\nC;X18;K11\nC;X19;K11\nC;X20;K"spellbook"\nC;X28;K"_"\nC;X48;K"_"\nC;X68;K"_"\n')
    extra=("\n[ZOCB]\nName=補給與軍務\nButtonpos=3,2\nArt=ReplaceableTextures\\CommandButtons\\BTNCommand.blp\nTip=本部隊補給及軍務\nUbertip=在原生指令欄內使用本部隊的補給、進攻、救援及巡防命令。\n").encode()
    for n,(raw,label,detail,icon,order,pos) in enumerate(ORDERS,2):
        art="ReplaceableTextures\\CommandButtons\\"+icon
        if icon.encode() not in profiles:raise ValueError("unwitnessed standard icon")
        actions.append(row(raw,rows+n)+b'C;X2;K"ANcl"\nC;X4;K1\nC;X8;K"_"\nC;X16;K0\nC;X17;K0\nC;X18;K1\nC;X19;K0\nC;X20;K0\nC;X21;K"'+order.encode()+b'"\nC;X28;K"_"\nC;X48;K"_"\nC;X68;K"_"\n')
        extra+=(f"\n[{raw.decode()}]\nName={label}\nButtonpos={pos[0]},{pos[1]}\nArt={art}\nTip={label}\nUbertip={detail}\n").encode()
    return {ABILITY_DATA:data[:-1]+book+b"".join(actions)+b"E",ABILITY_FUNC:profiles+extra}
