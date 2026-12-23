"""Native shop admission repair: exact dynamic-stock prerequisites and patron selector."""
import re
from original_captain import ABILITY_DATA, ABILITY_FUNC
from original_vessels import _unit_rows

PORT_SELECTOR=b"ZPNU"
REGIONAL_SELECTOR=b"ZPNE"
def once(s,a,b):
    if s.count(a)!=1:raise ValueError("shop patch witness "+repr(a[:100]))
    return s.replace(a,b,1)
def routine(script,name,fn):
    m=re.search(rb"(?ms)^function "+name+rb" takes[^\n]*\n.*?^endfunction$",script)
    if not m:raise ValueError("missing shop routine "+str(name))
    return script[:m.start()]+fn(m[0])+script[m.end():]
def extend_shop_selectors(data,profiles,units):
    # Actual inherited dynamic shop 'h03U' uses A05M -> Asid and Ane2;
    # n00F uses stock Asid. Fixed-list merchants use usei without Asid.
    rows={r:p for r,_,p in _unit_rows(units,{b"uabi",b"usei"})}
    market=rows[b"h03U"][b"uabi"].split(b",")
    academy=rows[b"n00F"][b"uabi"].split(b",")
    if not {b"Ane2",b"A05M",b"Apit"}<=set(market) or not {b"Aneu",b"Asid",b"Apit"}<=set(academy):
        raise ValueError("original dynamic shop witness drift")
    if not re.search(rb'(?m)^C;X1;Y\d+;K"A05M"\nC;X2;K"Asid"$',data):
        raise ValueError("original market dynamic ability parent changed")
    if any(raw in data or b"["+raw+b"]" in profiles for raw in (PORT_SELECTOR,REGIONAL_SELECTOR)):
        raise ValueError("native shop selector ID collision")
    row=re.search(rb'(?m)^C;X1;Y\d+;K"Ane2"\n((?:C;X(?!1;)[^\n]*\n)+)',data)
    header=re.search(rb'(?m)^B;X87;Y(\d+);D0$',data)
    profile=re.search(rb'(?ms)^\[Ane2\]\n(.*?)(?=^\[|\Z)',profiles)
    if not row or not header or not profile or b'C;X2;K"Aneu"\n' not in row[1] or b'C;X17;K16\n' not in row[1] or b'UnButtonpos=3,2\n' not in profile[1]:
        raise ValueError("original select unit witness changed")
    count=int(header[1]);data=data[:header.start(1)]+str(count+2).encode()+data[header.end(1):]
    for n,(raw,cast,keep) in enumerate(((PORT_SELECTOR,1200,1250),(REGIONAL_SELECTOR,160,200)),1):
        r=once(row[1],b'C;X15;K350\n',b'C;X15;K%d\n'%cast)
        r=once(r,b'C;X16;K450\n',b'C;X16;K%d\n'%keep)
        data=data[:-1]+b'C;X1;Y%d;K"%s"\n'%(count+n,raw)+r+b'E'
        pr=profile[1].rstrip()+b"\n"
        pr=re.sub(rb'(?m)^Name=.*$',"選擇服務對象".encode(),pr,count=1)
        pr=re.sub(rb'(?m)^Tip=.*$',"選擇自己的船長或船隻 (|cffffcc00U|r)".encode(),pr,count=1)
        pr+=("Ubertip=按 U，再點選實際在服務範圍內的本方船長或船隻。所有動作仍檢查實際距離及資格。\n").encode()
        profiles+=b"\n["+raw+b"]\n"+pr
    return {ABILITY_DATA:data,ABILITY_FUNC:profiles}

def patch_native_shops(script):
    def port(fn):
        fn=once(fn,b"or GetUnitAbilityLevel(contact, 'Apit') > 0 then",b"or GetUnitAbilityLevel(contact, 'Ane2') > 0 or GetUnitAbilityLevel(contact, 'ZPNU') > 0 or GetUnitAbilityLevel(contact, 'Asid') > 0 or GetUnitAbilityLevel(contact, 'Apit') > 0 then")
        fn=fn.replace(b"'Aneu'",b"'ZPNU'") # new selector throughout, retain old Aneu admission explicitly
        fn=once(fn,b"or GetUnitAbilityLevel(contact, 'ZPNU') > 0 or GetUnitAbilityLevel(contact, 'Ane2')",b"or GetUnitAbilityLevel(contact, 'Aneu') > 0 or GetUnitAbilityLevel(contact, 'Ane2')")
        fn=once(fn,b"    if not WC3Poc_NativeServiceListener(contact) then\n",b"    if not UnitAddAbility(contact, 'Asid') then\n        call UnitRemoveAbility(contact, 'Apit')\n        call UnitRemoveAbility(contact, 'ZPNU')\n        return\n    endif\n    if not WC3Poc_NativeServiceListener(contact) then\n        call UnitRemoveAbility(contact, 'Asid')\n")
        return once(fn,b"    call PauseUnit(contact, false)\n",b"    call SetItemTypeSlots(contact, 11)\n    call PauseUnit(contact, false)\n")
    def regional(fn):
        fn=once(fn,b"or GetUnitAbilityLevel(contact, 'Apit') != 0 then",b"or GetUnitAbilityLevel(contact, 'Ane2') != 0 or GetUnitAbilityLevel(contact, 'ZPNE') != 0 or GetUnitAbilityLevel(contact, 'Asid') != 0 or GetUnitAbilityLevel(contact, 'Apit') != 0 then")
        fn=once(fn,b"if not UnitAddAbility(contact, 'Aneu') or not UnitAddAbility(contact, 'Apit') then",b"if not UnitAddAbility(contact, 'ZPNE') or not UnitAddAbility(contact, 'Apit') or not UnitAddAbility(contact, 'Asid') then")
        return once(fn,b"    call SetUnitPathing(contact, false)\n",b"    call SetItemTypeSlots(contact, 11)\n    call SetUnitPathing(contact, false)\n")
    script=routine(script,b"WC3Poc_NativeServiceSetup",port)
    script=routine(script,b"WC3Poc_RegionPlace",regional)
    # Only exact singly selected native service. Auto-select previous valid
    # actor, or a unique eligible one. Never replace a deliberate valid choice
    # with arbitrary nearer visitor, and never initiate a purchase.
    marker=b"function WC3Poc_WorldSelect takes nothing returns nothing"
    helper=(ROOT_HELPER.read_bytes())
    script=once(script,marker,helper+b"\n"+marker)
    def select(fn):
        # Existing log/context close must complete first; no new menu.
        anchor=b"        // Selecting the actual contact at reachable distance can open its"
        return once(fn,anchor,b"        call WC3Poc_NativeShopPatron(p, i, target, site)\n"+anchor)
    return routine(script,b"WC3Poc_WorldSelect",select)

from pathlib import Path
ROOT_HELPER=Path(__file__).resolve().parent/"src/native_shop_patron.j"
