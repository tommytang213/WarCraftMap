"""Fixture-only conversion of existing reviewed hull slot into native spellbook."""
import re
from original_captain import ABILITY_DATA,ABILITY_FUNC
from original_vessels import _unit_rows
BOOK=b"ZQ02"
SHIP_ORDERS=(
    (b"ZOS1","船況與載貨","查看這艘船身、實際原有物品以及貨單，不改動航行。","BTNSpy.blp","berserk",(0,0)),
    (b"ZOS2","指定載貨船","空艙且沒有進行中貨運委託時，指定本船為未來載貨船。","BTNLoad.blp","roar",(1,0)),
    (b"ZOS3","轉移貨物至本船","兩艘船在同一開放港口、有足夠容量及無貨運委託時，轉移未標記貨物。","BTNReturnGoods.blp","stomp",(2,0)),
    (b"ZOS4","自動選船","只解除未來載貨船偏好，不移動或刪除現有貨物。","BTNUnLoad.blp","howlofterror",(3,0)),
    (b"ZOS5","修理船身","停泊在可以服務的實際船廠；先查看損傷及確實費用，再按確認。","BTNRepairOn.blp","thunderclap",(0,1)),
    (b"ZOS6","出海巡防","已建造的護航艦在合資格港口展開實際海上遭遇。","BTNSteelMelee.blp","windwalk",(1,1)),
    (b"ZOS7","阻擊敵方船隊","以已建造護航艦或合資格原有軍艦在指定戰役港口阻擊敵方船隊。","BTNDefend.blp","taunt",(2,1)),
    (b"ZOS8","護航與專用服務","已護航船隻標示本船商船隊；否則合資格的馬尼拉補給帆船或杭州重型護航船執行原有服務。","BTNBox.blp","divineshield",(3,1)),
    (b"ZOS9","勘察航程","指定勘察中的本船：尚未到達則標示下一泊位，到達後記錄勘察。","BTNFarSight.blp","fanofknives",(0,2)),
    (b"ZOSA","放棄勘察","只限實際受託船隻；費用不退，再按確認。","BTNCrystalBall.blp","starfall",(1,2)),
    (b"ZOSB","突襲貨船","無隸屬且合資格的港灣護航艦在指定港口開始原有海上突襲；可能增加惡名。","BTNDwarvenPirate.blp","whirlwind",(2,2)),
)

ORIGINAL_ESCORT_LOADOUT={
    b"h01R":b"A09U,A02W,S002,Slo3,Sdro", b"h01X":b"A09U,A02W,S000,Slo3,Sdro",
    b"h01S":b"A06R,A02W,S000,Slo3,Sdro", b"h01U":b"A09X,A02W,S000,Slo3,Sdro",
    b"h01M":b"A01T,A02W,S000,Slo3,Sdro", b"h01N":b"A04D,A02W,S000,Slo3,Sdro",
}

def verify_original_escort_marker_witness(data, profiles, units):
    found={raw:props.get(b"uabi") for raw,old,props in _unit_rows(units,{b"uabi"}) if raw in ORIGINAL_ESCORT_LOADOUT}
    if found!=ORIGINAL_ESCORT_LOADOUT:
        raise ValueError("original escort ability witness drift")
    slots={b"A09U":b"3,2",b"A06R":b"3,2",b"A09X":b"3,2",b"A02W":b"2,2",
           b"Slo3":b",2",b"Sdro":b"1,2",b"A01T":None,b"A04D":None,b"S000":None,b"S002":None}
    for abi,slot in slots.items():
        matches=re.findall(rb"(?ms)^\["+abi+rb"\]\n(.*?)(?=^\[|\Z)",profiles)
        if not matches:
            if slot is not None:raise ValueError("missing original escort slot witness")
            continue
        actual=re.findall(rb"(?m)^Buttonpos=([^\r\n]+)$",matches[0])
        if len(matches)!=1 or actual!=([] if slot is None else [slot]):
            raise ValueError("original escort marker slot collision")
        row=re.search(rb'(?m)^C;X1;Y\d+;K"'+abi+rb'"\n((?:C;X(?!1;)[^\n]*\n)+)',data)
        if row and (b'K"divineshield"' in row[1] or b'K"Acht"' in row[1]):
            raise ValueError("original escort marker order collision")

def extend_ship_orders(data,profiles,units):
    verify_original_escort_marker_witness(data,profiles,units)
    raw_ids=tuple(n[0] for n in SHIP_ORDERS)
    for actual,base in ((b"A07E",b"AEfk"),(b"A07A",b"AEsf"),(b"A03V",b"AOww")):
        if not re.search(rb'(?m)^C;X1;Y\d+;K"'+actual+rb'"\nC;X2;K"'+base+rb'"',data):
            raise ValueError("native survey/raid base ability witness drift")

    if any(raw in data or b"["+raw+b"]" in profiles for raw in raw_ids):
        raise ValueError("ship command ID collision")
    header=re.search(rb"(?m)^B;X87;Y([0-9]+);D0$",data)
    if not header or not data.endswith(b"\nE"):raise ValueError("ability table")
    rows=int(header[1])
    if max(map(int,re.findall(rb"(?m)^C;X1;Y(\d+);",data)))!=rows:
        raise ValueError("row extent")
    original=re.findall(rb'(?m)^C;X1;Y([0-9]+);K"ZQ02"\n((?:C;X(?!1;)[^\n]*\n)+)',data)
    if len(original)!=1 or b'C;X2;K"ANcl"' not in original[0][1] or b'C;X21;K"channel"' not in original[0][1]:
        raise ValueError("original reviewed hull slot drift")
    positions={b"A029":b"2,2",b"Slo3":b",2",b"Sdro":b"1,2",BOOK:b"3,2"}
    for raw,pos in positions.items():
        p=re.findall(rb"(?ms)^\["+raw+rb"\]\n(.*?)(?=^\[|\Z)",profiles)
        if len(p)!=1 or re.findall(rb"(?m)^Buttonpos=([^\r\n]+)$",p[0])!=[pos]:
            raise ValueError("original native hull slot collision")
    skins={b"ZHS"+str(n).encode():(b"hbsh" if n in (2,5,6) else b"hbot") for n in range(1,7)}
    found={raw:(old,props) for raw,old,props in _unit_rows(units,{b"uabi"}) if raw in skins}
    if found!={raw:(old,{}) for raw,old in skins.items()}:raise ValueError("commissioned skin ability witness")
    head=b'C;X1;Y'+original[0][0]+b';K"ZQ02"\n'
    book=head+b'C;X2;K"Aspb"\nC;X4;K1\nC;X8;K"_"\nC;X16;K"'+b",".join(raw_ids)+b'"\nC;X18;K11\nC;X19;K11\nC;X20;K"spellbook"\nC;X28;K"_"\nC;X48;K"_"\nC;X68;K"_"\n'
    data=data.replace(head+original[0][1],book,1)
    data=re.sub(rb'(?m)^B;X87;Y[0-9]+;D0$',b"B;X87;Y"+str(rows+len(raw_ids)).encode()+b";D0",data,count=1)
    profile=re.search(rb"(?ms)^\[ZQ02\]\n.*?(?=^\[|\Z)",profiles)
    if not profile:raise ValueError("hull profile")
    replacement=("[ZQ02]\nName=船務指令\nButtonpos=3,2\nArt=ReplaceableTextures\\CommandButtons\\BTNCommand.blp\nTip=本船船務\nUbertip=原生指令欄內查看船況、調配貨物、靠泊維修及海上勤務。\n\n").encode()
    profiles=profiles[:profile.start()]+replacement+profiles[profile.end():]
    for n,(raw,label,detail,icon,order,pos) in enumerate(SHIP_ORDERS,1):
        if icon.encode() not in profiles:raise ValueError("unwitnessed ship icon")
        row=(b'C;X1;Y%d;K"%s"\n'%(rows+n,raw)+b'C;X2;K"ANcl"\nC;X4;K1\nC;X8;K"_"\nC;X16;K0\nC;X17;K0\nC;X18;K1\nC;X19;K0\nC;X20;K0\nC;X21;K"'+order.encode()+b'"\nC;X28;K"_"\nC;X48;K"_"\nC;X68;K"_"\n')
        data=data[:-1]+row+b"E"
        profiles+=(f"\n[{raw.decode()}]\nName={label}\nButtonpos={pos[0]},{pos[1]}\nArt=ReplaceableTextures\\CommandButtons\\{icon}\nTip={label}\nUbertip={detail}\n").encode()
    return {ABILITY_DATA:data,ABILITY_FUNC:profiles}
