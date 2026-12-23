"""Exact original-region registry and independent land service overlay.

This extends the native-review candidate only. No legacy port index is
changed, no original structure replaced, and no maritime cargo is reused.
Internal authored geography; inspect source distribution rights separately.
"""
import json, hashlib, math, re
from pathlib import Path

ROOT=Path(__file__).resolve().parent

GLOBALS=b"""
    hashtable WC3PocRegionObjects = null
    hashtable WC3PocRegionLots = null
    unit array WC3PocRegionSite
    unit array WC3PocRegionAuthority
    integer array WC3PocRegionAuthorityCount
    string array WC3PocRegionName
    integer array WC3PocRegionKind
    integer array WC3PocRegionProfile
    integer array WC3PocRegionStock
    integer array WC3PocRegionTreasury
    integer array WC3PocRegionRestockRound
    integer array WC3PocRegionBagSite
    unit array WC3PocRegionBagActor
    integer array WC3PocRegionQuoteSite
    unit array WC3PocRegionQuoteActor
    integer array WC3PocRegionQuoteGood
    integer array WC3PocRegionQuotePrice
    integer array WC3PocRegionQuoteAction
    integer array WC3PocRegionQuoteLot
    boolean array WC3PocRegionBusy
    integer WC3PocRegionBootBatch = 0
    integer WC3PocRegionBatchCount = 0
    integer WC3PocRegionPlaced = 0
    integer WC3PocRegionFailed = 0
"""
ROLE={"outfitter":(1,"ZVF"),"market":(2,"ZVI"),"warehouse":(3,"ZVJ"),"council":(4,"ZVC")}
GOODS={1:"米糧",2:"瓷器",3:"絲綢",4:"帆布",6:"硬木"}
REGION_TOKEN_LABELS={
 b"ZLST":("陸貨", "查閱本地陸路貨物", "查閱選定船長的陸貨、本地私倉及本地貨價。船貨與原版實物不受影響。"),
 b"ZLCO":("地方治所","原版治所與外交","查閱本地現存治所的實際持有人及勢力關係。"),
 b"ZLHR":("公庫","支援本地補給","捐贈 10 銀至本地補給公庫。再按原指令確認；沒有貨物、金錢或聲望回贈。"),
}
for prefix,action in (("ZLG","買入"),("ZLT","售出"),("ZLW","存入"),("ZLX","提取"),("ZLD","陸貨交運"),("ZLC","陸貨提運")):
    for good,name in GOODS.items():
        REGION_TOKEN_LABELS[(prefix+str(good)).encode()]=(action+name, action+"一批陸貨："+name,
            "請帶領同一船長到本地商行或私人陸路貨倉；每人每地倉位八批，船長陸路貨位八批。"
            "買賣按原指令兩次確認，船貨及原版實物不受影響。")

for prefix,action in (("ZLD","陸轉海"),("ZLC","海轉陸")):
    for good,name in GOODS.items():
        REGION_TOKEN_LABELS[(prefix+str(good)).encode()]=(action+name,action+"一批："+name,
            "以同一名船長在實際港口依法使用原有共用私家貨倉。保留貨物原產地與成本；沒有付款、獎勵或複製新貨物。")

def extend_region_labels(labels):
    if set(REGION_TOKEN_LABELS) & set(labels):
        raise ValueError("region token ID collision")
    labels.update(REGION_TOKEN_LABELS)

def region_icon_entries(private_prefix, existing):
    # Reuse genuine authored goods artwork with a separately labeled land action.
    result={}
    for prefix in ("ZLG","ZLT","ZLW","ZLX","ZLD","ZLC"):
        for good in GOODS:
            result[(prefix+str(good)).encode()]=private_prefix+"native_land_"+prefix.lower()+str(good)+".blp"
    for raw,witness in ((b"ZLCO",b"ZQRE"),(b"ZLHR",b"ZQV1"),(b"ZLST",b"ZQCH")):
        if witness not in existing:
            raise ValueError("regional icon missing approved existing witness")
        result[raw]=existing[witness]
    return result

def region_icon_assets(private_prefix, draw, encode):
    """Compose a crisp action pictogram over each original goods illustration."""
    from PIL import Image,ImageDraw
    out={}
    for prefix in ("ZLG","ZLT","ZLW","ZLX","ZLD","ZLC"):
        inward=prefix in ("ZLG","ZLW","ZLC")
        color = {"ZLG":(44,124,94),"ZLT":(147,73,57),"ZLW":(79,107,143),"ZLX":(145,108,49),"ZLD":(40,96,151),"ZLC":(137,84,119)}[prefix]
        for good in GOODS:
            im=draw("good",good).resize((256,256),Image.Resampling.LANCZOS)
            d=ImageDraw.Draw(im)
            d.rounded_rectangle((126,142,243,245),radius=16,fill=(16,25,29),outline=(250,213,128),width=5)
            d.rounded_rectangle((133,149,236,238),radius=11,fill=color)
            ink=(251,243,211)
            if prefix in ("ZLG","ZLT"):
                d.ellipse((191,156,226,191),fill=(214,154,56),outline=ink,width=3)
                d.line((207,163,207,185),fill=ink,width=5)
            elif prefix in ("ZLW","ZLX"):
                d.rectangle((189,159,226,191),fill=(144,91,49),outline=ink,width=3)
                d.line((189,165,226,165),fill=ink,width=3)
            elif prefix=="ZLD":
                d.polygon([(187,180),(226,180),(219,190),(195,190)],fill=ink)
                d.line((208,160,208,180),fill=ink,width=3)
                d.polygon([(208,160),(195,177),(208,177)],fill=ink)
            else:
                d.rectangle((193,175,225,191),outline=ink,width=4)
                d.polygon([(189,176),(209,159),(229,176)],fill=ink)
            if inward:
                pts=[(144,201),(188,201),(188,191),(215,211),(188,232),(188,221),(144,221)]
            else:
                pts=[(225,201),(181,201),(181,191),(154,211),(181,232),(181,221),(225,221)]
            d.polygon(pts,fill=ink)
            key=private_prefix+"native_land_"+prefix.lower()+str(good)+".blp"
            out[key]=encode(im.resize((128,128),Image.Resampling.LANCZOS))
    if len(out)!=30 or len(set(out.values()))!=30:
        raise ValueError("regional action icons not unique")
    return out

def once(script,a,b):
    if script.count(a)!=1:raise ValueError("regional exact source witness: "+repr(a[:120]))
    return script.replace(a,b,1)

def routine(script,name,fn):
    pattern=rb"(?ms)^function "+name.encode()+rb" takes[^\n]*\n.*?^endfunction$"
    found=list(re.finditer(pattern,script))
    if len(found)!=1:raise ValueError("regional source routine witness "+name)
    m=found[0]
    return script[:m.start()]+fn(m[0])+script[m.end():]

def verify_region_catalog(script, manifest):
    rows=manifest["rows"]
    if manifest["schema"]!=1 or [r["id"] for r in rows]!=list(range(1,97)):
        raise ValueError("stable original region identity changed")
    if manifest["baseline_native_sha256"]!="44681a9157e26b6c0f05905a9a48e1ff8ab13e67749e95d70661c03cd77f44b9":
        raise ValueError("unexpected geographic source")
    source=script.decode("utf-8","strict")
    texts=re.findall(r'CreateTextTagLocBJ\("([^"\n]+)",GetRectCenter\(gg_rct_([A-Za-z0-9_]+)\)',source)
    if len(texts)!=99 or texts[:96]!=[(r["name"],r["region"]) for r in rows]:
        raise ValueError("named original city sequence drift")
    rects={n:tuple(map(float,a)) for n,*a in re.findall(r'(?m)^set gg_rct_(\w+)=Rect\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)$',source)}
    coords=[]; keys=set(); eligible=set();gaps=[]
    for r in rows:
        region=r["id"];rect=tuple(r["rect"])
        if rects[r["region"]]!=rect:
            raise ValueError("region geometry changed")
        if r["kind"] in (0,1) and (r["sites"] or r["authority"]):
            raise ValueError("no extra land authority at landmark or legacy port")
        if len(r["authority"])>3:
            raise ValueError("regional authority array capacity")
        if r["sites"]:eligible.add(region)
        local=set()
        for role,x,y in r["sites"]:
            if role not in ROLE or role in local:
                raise ValueError("duplicate regional service")
            k=1024+region*8+ROLE[role][0];local.add(role)
            if k in keys or k>=8192 or not isinstance(x,int) or not isinstance(y,int):
                raise ValueError("regional service index")
            keys.add(k)
            lo,ly,hi,hy=rect
            if math.hypot(max(lo-x,0,x-hi),max(ly-y,0,y-hy))>224:
                raise ValueError("site detached from exact region")
            if any(math.hypot(x-a,y-b)<128 for a,b in coords):
                raise ValueError("regional service footprint overlap")
            coords.append((x,y))
        if r["kind"]==2 and not {"outfitter","market","warehouse"}.issubset(local):
            gaps.append(region)
        if ("council" in local) != bool(r["seats"] and r["sites"]):
            raise ValueError("regional civic authority does not match actual residence")
    if gaps or len(coords)!=224 or len(eligible)!=65 or {b[0] for b in manifest["blockers"]}!={66,96}:
        raise ValueError("missing authored common land service coverage")
    # Existing 11-port sites may have changed during the parallel placement
    # improvement. Recheck actual generated call coordinates, never overwrite.
    old=[(float(x),float(y)) for x,y in re.findall(
        r'call WC3Poc_(?:WorldPlace|NativeMarketPlace)\(\d+, -?\d+, ([-\d.]+), ([-\d.]+)',source)]
    for xy in coords:
        if any(math.dist(xy,p)<128 for p in old):
            raise ValueError("regional site collides with revised maritime placement")
    return eligible

def _batch_sources(rows):
    batches=[]
    # Initialize every original named region before its own service stock can act.
    for offset in range(0,len(rows),8):
        part=[]
        for r in rows[offset:offset+8]:
            title=json.dumps(r["name"],ensure_ascii=False)
            part.append(f'    call WC3Poc_RegionCatalogRow({r["id"]}, {title}, {r["kind"]}, {r["profile"]}, {len(r["authority"])})')
        batches.append(part)
    sites=[]
    for r in rows:
        suffix="B" if r["profile"]==3 else "C" if r["profile"]==4 else "A"
        for role,x,y in r["sites"]:
            n,skin=ROLE[role]
            sites.append(f"    call WC3Poc_RegionPlace({r['id']}, {n}, '{skin}{suffix}', {x}.0, {y}.0)")
    for offset in range(0,len(sites),4):
        batches.append(sites[offset:offset+4])
    out=[]
    for n,body in enumerate(batches):
        out.append("function WC3Poc_RegionBatch"+str(n)+" takes nothing returns nothing\n"+"\n".join(body)+"\nendfunction\n")
    out.append("function WC3Poc_RegionLoadBatch takes integer n returns nothing")
    for n in range(len(batches)):
        out.append(("    if" if n==0 else "    elseif")+f" n == {n} then\n        call WC3Poc_RegionBatch{n}()")
    out.append("    endif\nendfunction\n")
    return "\n".join(out).encode(),len(batches)

def patch_regional_services(script,manifest=None,service_source=None,native_source=None,bridge_source=None):
    if manifest is None:manifest=json.loads((ROOT/"scenario/regional_manifest.json").read_text())
    if service_source is None:service_source=(ROOT/"src/regional_services.j").read_bytes()
    if native_source is None:native_source=(ROOT/"src/regional_native.j").read_bytes()
    if bridge_source is None:bridge_source=(ROOT/"src/regional_bridge.j").read_bytes()
    verify_region_catalog(script,manifest)
    rows=manifest["rows"]
    # Save exactly the original created residence or explicit facility handle,
    # never infer sovereign via unit-nearest search or overwrite old handle.
    seen=set()
    for r in rows:
        for k,(raw,x,y) in enumerate(r["authority"],1):
            rx=rb"(?m)^set (u|gg_unit_\w+)=CreateUnit\(p,'"+raw.encode()+rb"',([-\d.]+),([-\d.]+),[-\d.]+\)$"
            found=[m for m in re.finditer(rx,script) if float(m[2])==float(x) and float(m[3])==float(y)]
            if len(found)!=1 or found[0][0] in seen:
                raise ValueError("original regional authority witness changed")
            m=found[0];seen.add(m[0])
            line=m[0]+b"\n"
            capture=f"set WC3PocRegionAuthority[{r['id']*4+k}]=".encode()+m[1]+b"\n"
            script=once(script,line,line+capture)
    batches,batch_count=_batch_sources(rows)
    script=once(script,b"\nendglobals\n",GLOBALS+b"\nendglobals\n")
    split=b"function WC3Poc_RegionLandRow takes"
    pos=service_source.index(split)
    early,late=service_source[:pos],service_source[pos:]
    marker=b"function WC3Poc_BagDealAllowed takes"
    script=once(script,marker,early+b"\n"+marker)
    def bag(fn):
        key=b"    local boolean allowed = false\n"
        return once(fn,key,key+b"    if site >= 1024 then\n        set merchant = null\n        return WC3Poc_RegionBagAllowed(p, i, site, hero)\n    endif\n")
    script=routine(script,"WC3Poc_BagDealAllowed",bag)
    def title(fn):
        key='GetUnitName(hero) + " | " + WC3PocPortName[WC3PocWorldPort[site]] + " | " + "碼頭行裝商"'.encode()
        return once(fn,key,b'GetUnitName(hero) + " | " + WC3Poc_RegionOutfitterName(site)')
    script=routine(script,"WC3Poc_BagVendorShow",title)
    native=once(native_source,b"// @REGION_BATCH_FUNCTIONS@",batches)
    native=once(native,b"    set WC3PocRegionObjects = InitHashtable()",f"    set WC3PocRegionBatchCount = {batch_count}\n".encode()+b"    set WC3PocRegionObjects = InitHashtable()")
    marker=b"function WC3Poc_NativeWarehouseStock takes"
    script=once(script,marker,late+b"\n"+bridge_source+b"\n"+marker)
    script=routine(script,"WC3Poc_NativeWarehouseStock",lambda fn:once(fn,b"\nendfunction",b"\n    call WC3Poc_RegionBridgeStock(contact, mode)\nendfunction"))
    def bridge_dispatch(fn):
        return once(fn,b"    set raw = GetItemTypeId(sold)\n",b"    set raw = GetItemTypeId(sold)\n    if WC3Poc_RegionBridgeGood(raw, true) > 0 then\n        call RemoveItem(sold)\n        return WC3Poc_RegionBridge(contact, visitor, WC3Poc_RegionBridgeGood(raw, true), true)\n    elseif WC3Poc_RegionBridgeGood(raw, false) > 0 then\n        call RemoveItem(sold)\n        return WC3Poc_RegionBridge(contact, visitor, WC3Poc_RegionBridgeGood(raw, false), false)\n    endif\n")
    script=routine(script,"WC3Poc_NativeServiceCommand",bridge_dispatch)
    old=b"                    set where = WC3PocPortName[origin]\n                endif"
    script=once(script,old,old.replace(b"                endif",b"                elseif origin >= 101 and origin <= 196 then\n                    set where = WC3PocRegionName[origin - 100]\n                endif"))
    marker=b"function WC3Poc_WorldServicesInit takes"
    script=once(script,marker,native+b"\n"+marker)
    script=routine(script,"WC3Poc_WorldServicesInit",lambda fn:once(fn,b"\nendfunction",b"\n    call WC3Poc_RegionInit()\nendfunction"))
    return script

