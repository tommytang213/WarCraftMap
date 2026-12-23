"""Actual transformed JASS scalar harness + exact archive spatial regression.

Usage: python -B tests/test_harbor_layout_exact.py <native-reviewed-or-baseline.w3x>
The input can be exact prior native-loaded candidate (old placement count145)
or final integrated artifact (new count140). No filesystem writes; harness
uses an in-memory script wrapper, and native rendering remains separate.
"""
from collections import defaultdict
from pathlib import Path
import json,sys
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build import MpqReader
import harbor_layout as L
from harbor_layout_geometry import verify_geometry
from jass_subset import run_functions

class Memory:
    def __init__(self,source):self.source=source
    def read_text(self):return self.source

def expect_failure(f,needle):
    try:f()
    except ValueError as e:
        assert needle in str(e),str(e)
    else:raise AssertionError("negative geometry control unexpectedly passed")

def behavior(script,receipt):
    # Exact transformed scalar code, only game engine APIs are mocked.
    s=Memory(script.decode("utf8"))
    loc={"actor":(0,0),"foreign":(0,0),"ship":(0,0)}
    owner={"actor":0,"foreign":1,"ship":0}
    P={};R={};U={};npc={};sites={}
    for port in receipt:
        i=port["port"]
        for row in port["contacts"]:
            site=len(P)+1;name="site"+str(site);kind=row["key"][0];r=int(row["key"][1:])
            P[site]=i;R[site]=r if kind=="W" else (4 if r in (4,5) else 3 if r in (3,6,7) else 2)
            U[site]=name;loc[name]=tuple(row["site"]);owner[name]=15;sites[site]=row
            if kind=="W" and r==1:npc[i]=name
    # Exact berth coordinates independent from land membership.
    import re
    def vec(name):
        return {int(i):float(v) for i,v in re.findall(r'(?m)^    set WC3PocPort'+name+r'\[(\d+)\] = ([-\d.]+)$',s.source)}
    g=dict(
        GetUnitX=lambda u:loc[u][0],GetUnitY=lambda u:loc[u][1],GetOwningPlayer=lambda u:owner[u],GetPlayerId=int,
        GetWidgetLife=lambda u:100,GetUnitTypeId=lambda u:1,IsUnitHidden=lambda u:False,IsUnitType=lambda u,t:u=="actor",
        UNIT_TYPE_HERO=1,PLAYER_NEUTRAL_PASSIVE=15,Player=int,
        WC3PocPortX=vec("X"),WC3PocPortY=vec("Y"),WC3PocPortBerthX=vec("BerthX"),WC3PocPortBerthY=vec("BerthY"),
        WC3PocPortCount=11,WC3PocPortVisitor=defaultdict(lambda:None),
        WC3Poc_PortVisitorValid=lambda u:u in ("actor","ship","foreign"),WC3Poc_UsesBerth=lambda u:u=="ship",
        WC3PocWorldPort=P,WC3PocWorldRole=R,WC3PocWorldSite=U,WC3PocQuestNpcUnit=npc,
        WC3Poc_WorldSiteAt=lambda u:{name:k for k,name in U.items()}.get(u,0),
        WC3PocWorldYard=3,WC3PocWorldCouncil=4,WC3PocWorldOutfitter=7,
        WC3PocOriginalYard=defaultdict(lambda:None),WC3Poc_OriginalYardAccess=lambda *args:False,
        WC3PocWorldBoundSite={0:0},WC3PocWorldBoundActor={0:"actor"},WC3PocWorldBoundCompany={0:None},WC3PocWorldBoundVessel={0:None},
        WC3PocCivicSelectionCount={0:1},WC3PocCivicWoodActor={0:"actor"},
        CreateGroup=lambda:[],GroupEnumUnitsOfPlayer=lambda group,p,flt:group.extend(("actor",)),FirstOfGroup=lambda group:group[0] if group else None,
        GroupRemoveUnit=lambda group,u:group.remove(u),DestroyGroup=lambda group:None,GetHandleId=lambda u:0 if u=="actor" else 1,
    )
    names=("WC3Poc_PortDistance","WC3Poc_PortTownContains","WC3Poc_PortMatchingDistance","WC3Poc_FindPortMatching","WC3Poc_FindPort","WC3Poc_ExactVesselPort","WC3Poc_QuestNpcNear","WC3Poc_WorldActorAllowed","WC3Poc_LocalPort")
    run_functions(g,[(s,n) for n in names])
    checks=0
    for site,row in sites.items():
        p=P[site];loc["actor"]=tuple(row["approach"])
        assert g["WC3Poc_FindPortMatching"](0,"actor",p)==p
        assert g["WC3Poc_FindPortMatching"](0,"actor",0)==p
        assert g["WC3Poc_FindPortMatching"](0,None,p)==p
        assert all(g["WC3Poc_FindPortMatching"](0,"actor",other)==0 for other in range(1,12) if other!=p)
        assert g["WC3Poc_WorldActorAllowed"](0,site,"actor")
        g["WC3PocWorldBoundSite"][0]=site
        assert g["WC3Poc_LocalPort"](0)==p
        if row["key"]=="W1":assert g["WC3Poc_QuestNpcNear"](0,npc[p],"actor",p)
        loc["foreign"]=loc["actor"];assert not g["WC3Poc_WorldActorAllowed"](0,site,"foreign")
        assert g["WC3Poc_FindPortMatching"](0,"foreign",p)==0
        loc["ship"]=loc["actor"];assert g["WC3Poc_PortMatchingDistance"]("ship",p,True)==g["WC3Poc_PortDistance"]("ship",p,True)
        checks+=1
    # Region boundary inclusive, old shore radius unchanged, no naval city alias.
    for p,(_,rect) in enumerate(L.REGIONS,1):
        a,b,c,d=rect;loc["actor"]=(a,b);assert g["WC3Poc_PortTownContains"]("actor",p)
        loc["actor"]=(a-1,b);assert not g["WC3Poc_PortTownContains"]("actor",p)
        x,y=L.CENTERS[p-1];loc["actor"]=(x,y+400);assert g["WC3Poc_FindPortMatching"](0,"actor",p)==p
        loc["ship"]=(g["WC3PocPortBerthX"][p],g["WC3PocPortBerthY"][p]+401)
        assert g["WC3Poc_FindPortMatching"](0,"ship",p)==0
    return checks

def recovery_behavior(script):
    import test_native_recovery_actions as rec
    import test_native_talk_fixture as native
    src=Memory(script.decode("utf8"))
    # Actual four recovery payment/control tests, adapted to the same
    # aid/grants office mode5; no business-handler modifications.
    count=0
    for test in sorted(n for n in dir(rec.NativeRecoveryTests) if n.startswith("test_")):
        case=rec.NativeRecoveryTests(test);case.setUp();case.g["WC3PocNativeMarketMode"][1]=5
        run_functions(case.g,[(src,"WC3Poc_NativeRecoveryAction")])
        getattr(case,test)();count+=1
    case=rec.NativeRecoveryTests("test_warehouse_recovery_uses_one_actual_lot_not_original_item");case.setUp()
    run_functions(case.g,[(src,"WC3Poc_NativeRecoveryAction")])
    for wrong in (0,4,8):
        case.g["WC3PocNativeMarketMode"][1]=wrong
        assert not case.click(17)
    # Native stock dispatch rejects ordinary administration and old mode8,
    # accepts all four recovery buttons at mode5.
    fixture=native.NativeTalkFixture("test_recovery_contacts_require_mode_and_actual_visitor");fixture.setUp()
    fixture.env["WC3PocCivicWoodActor"][0]="council"
    calls=[];fixture.env["WC3Poc_NativeRecoveryAction"]=lambda p,i,s,a,k:calls.append((s,a,k)) or True
    if "function WC3Poc_RegionBridgeGood takes" in src.source:
        run_functions(fixture.env,[(src,"WC3Poc_RegionBridgeGood")])
        fixture.env["WC3Poc_RegionBridge"]=lambda *args:False # recovery tokens never use regional bridge
    run_functions(fixture.env,[(src,"WC3Poc_NativeServiceCommand")])
    cmd=fixture.env["WC3Poc_NativeServiceCommand"]
    for wrong in (0,4,8):
        fixture.env["WC3PocNativeMarketMode"][4]=wrong
        assert not cmd("council","captain","ZRR1")
    fixture.env["WC3PocNativeMarketMode"][4]=5
    for n in range(1,5):assert cmd("council","captain","ZRR"+str(n))
    assert not cmd("council","captain","ZQV1")
    assert not cmd("council","captain","ZVU1")
    assert calls==[(4,"captain",n) for n in range(17,21)]
    # 6 grant + 4 recovery, no extra vendor and no >11 native stock overflow.
    text=src.source
    start=text.index("    elseif role == WC3PocWorldCouncil and WC3PocNativeMarketMode[site] == 5 then")
    body=text[start:text.index("    elseif role == WC3PocWorldCouncil then",start)]
    assert body.count("call AddItemToStock(")==10
    assert "WC3PocNativeMarketMode[site] == 8 then" not in text[text.index("function WC3Poc_NativeServiceSetup takes"):text.index("function WC3Poc_NativeMarketPlace takes")]
    return count

def run(path):
    a=MpqReader(Path(path));old=a.read("war3map.j")
    final=L.patch_harbor_layout(old) if b"    set WC3PocWorldExpected = 145\n" in old else old
    receipt=verify_geometry(a,final)
    assert len(receipt)==11 and sum(r["count"] for r in receipt)==137
    assert min(r["minimum_spacing"] for r in receipt)>=128
    # Tampered packed placement never passes readback.
    b=final.replace(b"WC3Poc_WorldPlace(1, 1, -5712.0, -6704.0",b"WC3Poc_WorldPlace(1, 1, -5712.0, -6703.0",1)
    assert b!=final;expect_failure(lambda:verify_geometry(a,b),"packed service layout drift")
    # Collision in the catalogue itself rejected before producing candidate.
    prior=deepcopy(L.LAYOUT)
    try:
        f,r,x,y=L.LAYOUT[1][0];L.LAYOUT[1][1]=(*L.LAYOUT[1][1][:2],x,y)
        expect_failure(L.verify_layout_catalog,"mutual site footprint clearance")
    finally:L.LAYOUT.clear();L.LAYOUT.update(prior)
    print("All 137 exact site access/ownership and boundary cases:",behavior(final,receipt))
    print("Existing recovery transaction tests migrated to mode5:",recovery_behavior(final))
    print("Exact geometric controls and two deliberate negative cases passed.")
    return receipt

if __name__=="__main__":
    run(sys.argv[1])
