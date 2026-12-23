import importlib, pathlib, unittest, jass_subset, re, tempfile
from build import MpqReader
from native_talk_fixture import SERVICE_LABELS
p=pathlib.Path("../../../../Harbor-Trials-reviewed-marker.native-review.w3x")
a=MpqReader(p)
packed=p.with_name("native-role-logistics-packed.j")
packed.write_bytes(a.read("war3map.j"))
original=jass_subset.run_functions
# Each test loads exact byte-for-byte routine bodies extracted once from the MPQ.
# Avoid reading the complete 3 MB script for every individual JASS routine.
exact_dir=pathlib.Path(tempfile.mkdtemp(prefix="harbor-exact-jass-"))
script=a.read("war3map.j")
bodies={}
for match in re.finditer(rb"(?m)^function (\w+) takes [^\n]+\n[\s\S]*?^endfunction$",script):
    name=match[1].decode()
    if name in bodies: raise ValueError("duplicate function "+name)
    bodies[name]=match[0]
def exact_path(n):
    path=exact_dir/(n+".j")
    if not path.exists(): path.write_bytes(bodies[n]+b"\n")
    return path
def run_actual(env, functions):
    names=[n for _,n in functions]
    if "WC3Poc_StoryResultIndex" not in names and "WC3Poc_StoryResultIndex" not in env:
        names.insert(0,"WC3Poc_StoryResultIndex")
    if "WC3Poc_VeteranUpdate" in names and "WC3Poc_TraditionAttack" not in env:
        names.insert(0,"WC3Poc_TraditionAttack")
    return original(env,[(exact_path(n),n) for n in names])
jass_subset.run_functions=run_actual
mods=["test_native_"+kind+"_actions" for kind in ("bag","repair","study","muster","freight","market","book","warehouse","fitting","commission","company","quest","civic","faith","survey","recovery")]+["test_native_market_sites","test_native_ship_orders","test_native_escort_actions"]
suite=unittest.TestSuite()
for name in mods:
    m=importlib.import_module(name)
    for k,v in vars(m).items():
        if isinstance(v,type) and issubclass(v,unittest.TestCase) and v.__module__==name:
            suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(v))
r=unittest.TextTestRunner(verbosity=2).run(suite)
assert r.wasSuccessful()
for n in (1,2,3,5,6):
    raw=("ZQF"+str(n)).encode()
    assert raw in a.read("war3map.w3t") and SERVICE_LABELS[raw][0].encode() in a.read("war3map.w3t")
from native_commission_sites import SHIPWRIGHTS
for n in range(1,7):
    raw=("ZQN"+str(n)).encode()
    assert raw in a.read("war3map.w3t") and SERVICE_LABELS[raw][0].encode() in a.read("war3map.w3t")
for p,x,y in SHIPWRIGHTS:
    assert f"call WC3Poc_NativeMarketPlace({p}, 3, {x}.0, {y}.0)".encode() in a.read("war3map.j")
assert b"set WC3PocWorldExpected = 145" in a.read("war3map.j")
from native_company_controls import BOOK, ORDERS, ABILITY_DATA, ABILITY_FUNC
from test_native_company_actions import NativeCompanyTests
from collections import defaultdict
data=a.read(ABILITY_DATA);profiles=a.read(ABILITY_FUNC)
for raw,label,detail,icon,order,pos in ORDERS:
    assert b'K"'+raw+b'"' in data and b'K"'+order.encode()+b'"' in data
    assert b"["+raw+b"]" in profiles and label.encode() in profiles
assert b'K"'+b",".join(n[0] for n in ORDERS)+b'"' in data
assert b'call TriggerAddAction(starterOrders, function WC3Poc_NativeCompanyCast)' in a.read("war3map.j")
f=NativeCompanyTests();f.setUp();g=f.g
g.update(GetWidgetLife=lambda _:100,BlzSetUnitArmor=lambda *_:None,BlzSetUnitBaseDamage=lambda *_:None,WC3PocCompanyLaunchArmor=defaultdict(int),WC3PocCompanyLaunchDamage=defaultdict(int),WC3PocCompanyKit=defaultdict(int))
run_actual(g,[(packed,"WC3Poc_CompanyRelease")])
g["WC3Poc_CompanyRelease"](1,"guard")
assert "ZOCB" not in f.ability["guard"] and g["WC3PocCompanyUnit"][1] is None
print("Exact packed release, eleven native company spellbook actions and unique order IDs verified")
from native_ship_orders import SHIP_ORDERS
from test_native_ship_orders import NativeShipOrderTests
import re
row=re.search(rb'(?m)^C;X1;Y\d+;K"ZQ02"\n((?:C;X(?!1;)[^\n]*\n)+)',data)[1]
assert b'C;X2;K"Aspb"' in row and b'K"'+b",".join(x[0] for x in SHIP_ORDERS)+b'"' in row
assert b"[ZQ02]\nName="+ "船務指令".encode()+b"\nButtonpos=3,2\n" in profiles
assert len(set(x[4] for x in SHIP_ORDERS))==11
for raw,label,detail,icon,order,pos in SHIP_ORDERS:
    assert b'K"'+raw+b'"' in data and b'K"'+order.encode()+b'"' in data
    assert b"["+raw+b"]" in profiles and label.encode() in profiles
f=NativeShipOrderTests();f.setUp();g=f.g
g.update(GetTriggerUnit=lambda:"fleet",WC3Poc_VeteranUpdate=lambda *_:None)
run_actual(g,[(packed,"WC3Poc_ShipOwnerChanged")])
g["WC3Poc_ShipOwnerChanged"]()
assert "ZQ02" not in f.ability["fleet"]
assert b"call TriggerAddAction(starterOrders, function WC3Poc_NativeShipOrderCast)" in a.read("war3map.j")
print("Exact packed 11 ship orders, original slot and transfer cleanup verified")
for n in range(1,6):
    raw=("ZQL"+str(n)).encode()
    assert raw in a.read("war3map.w3t") and SERVICE_LABELS[raw][0].encode() in a.read("war3map.w3t")
    assert b"call AddItemToStock(contact, '"+raw+b"', 1, 1)" in a.read("war3map.j")
print("All 5 native quest actions and narrative board stock verified")
for n in range(1,7):
    raw=("ZQV"+str(n)).encode()
    assert raw in a.read("war3map.w3t") and SERVICE_LABELS[raw][0].encode() in a.read("war3map.w3t")
    assert b"call AddItemToStock(contact, '"+raw+b"', 1, 1)" in a.read("war3map.j")
print("All six direct council stock actions verified")

from native_community_sites import CONTACTS,validate_community_sites
baseline=MpqReader(pathlib.Path("../../../../Harbor-Trials-Asia-Integrated-3d33ff2.w3x"))
assert validate_community_sites(*(baseline.read(n) for n in ("war3map.j","war3map.w3e","war3map.wpm")))==CONTACTS
for port,mode,x,y in CONTACTS:
    assert f"call WC3Poc_NativeMarketPlace({port}, {mode}, {x}.0, {y}.0)".encode() in script
for n in range(1,11):
    raw=("ZVU"+format(n,"X")).encode()
    assert raw in a.read("war3map.w3t") and SERVICE_LABELS[raw][0].encode() in a.read("war3map.w3t")
    assert b"call AddItemToStock(contact, '"+raw+b"', 1, 1)" in script
print("Exact 17 physical community sites and ten stock action definitions verified")
from test_native_talk_fixture import NativeTalkFixture
r2=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([NativeTalkFixture("test_faith_native_commands_require_exact_contact_mode")]))
assert r2.wasSuccessful()
from native_community_sites import REFIT_CONTACTS,validate_refit_sites
assert validate_refit_sites(*(baseline.read(n) for n in ("war3map.j","war3map.w3e","war3map.wpm")))==REFIT_CONTACTS
for port,mode,x,y in REFIT_CONTACTS:
    assert f"call WC3Poc_NativeMarketPlace({port}, {mode}, {x}.0, {y}.0)".encode() in script
r3=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([NativeTalkFixture("test_refit_contact_accepts_only_repair_and_fitting_tokens")]))
assert r3.wasSuccessful()
print("Refit contact placements and exact mode isolation verified")
from native_community_sites import SURVEY_CONTACTS,validate_survey_sites
assert validate_survey_sites(*(baseline.read(n) for n in ("war3map.j","war3map.w3e","war3map.wpm")))==SURVEY_CONTACTS
for port,mode,x,y in SURVEY_CONTACTS:
    assert f"call WC3Poc_NativeMarketPlace({port}, {mode}, {x}.0, {y}.0)".encode() in script
for n in range(1,4):
    raw=("ZYS"+str(n)).encode()
    assert raw in a.read("war3map.w3t") and SERVICE_LABELS[raw][0].encode() in a.read("war3map.w3t")
    assert b"call AddItemToStock(contact, '"+raw+b"', 1, 1)" in script
r4=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([NativeTalkFixture("test_survey_contacts_require_mode_and_exact_cutter_event")]))
assert r4.wasSuccessful()
print("Three exact chart office course commands verified")
assert b'C;X18;K11\nC;X19;K11\n' in row
assert b"call WC3Poc_NativeShipSurveySelect(i, target)" in script
assert b"call WC3Poc_NativeShipSurveyMaintain(p, i)" in script
from native_hull_controls import HULLS_WITH_INVENTORY,HULLS_WITHOUT_INVENTORY
from original_vessels import _unit_rows
known=HULLS_WITH_INVENTORY|HULLS_WITHOUT_INVENTORY|{b'o005',b'h003'}|{b'ZHS'+str(n).encode() for n in range(1,7)}
observed=set()
for raw,old,props in _unit_rows(a.read('war3map.w3u'),{b'uabi'}):
    if raw in known:
        observed.add(raw)
        assert not any(x in props.get(b'uabi',b'') for x in (b'A07E',b'AEfk',b'A07A',b'AEsf',b'A03V',b'AOww'))
assert observed==known
print("Eleven exact distinct ship slots and new base-class collision guards verified")
company_row=re.search(rb'(?m)^C;X1;Y\d+;K"ZOCB"\n((?:C;X(?!1;)[^\n]*\n)+)',data)[1]
assert b'C;X18;K11\nC;X19;K11\n' in company_row
assert len(set(x[4] for x in ORDERS))==11
assert len(set(x[5] for x in ORDERS))==11
print("Eleven native company slots and distinct command IDs verified")
from native_community_sites import RECOVERY_CONTACTS,validate_recovery_sites
assert validate_recovery_sites(*(baseline.read(n) for n in ("war3map.j","war3map.w3e","war3map.wpm")))==RECOVERY_CONTACTS
for port,mode,x,y in RECOVERY_CONTACTS:assert f"call WC3Poc_NativeMarketPlace({port}, {mode}, {x}.0, {y}.0)".encode() in script
for n in range(1,5):
    raw=("ZRR"+str(n)).encode()
    assert raw in a.read("war3map.w3t") and SERVICE_LABELS[raw][0].encode() in a.read("war3map.w3t")
    assert b"call AddItemToStock(contact, '"+raw+b"', 1, 1)" in script
r5=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([NativeTalkFixture("test_recovery_contacts_require_mode_and_actual_visitor")]))
assert r5.wasSuccessful()
print("Eleven exact recovery offices and four action stock definitions verified")
from native_service_icons import dispatch_catalog,assets_for,icon_catalog,verify_catalog
from original_vessels import _unit_rows
dispatches=dispatch_catalog();art=assets_for(dispatches);icons=icon_catalog(SERVICE_LABELS,dispatches)
verify_catalog(icons,profiles,art)
assert {raw:f[b"iico"].decode() for raw,old,f in _unit_rows(a.read("war3map.w3t"),{b"iico"}) if raw in icons}==icons
assert all(a.read(n)==v for n,v in art.items())
from import_pack import import_table
imp=a.read("war3map.imp")
assert all(n.encode()+b"\0" in imp for n in art)
print(f"All {len(icons)} stock object icon paths and {len(art)} exact private BLP imports match; all artwork witnessed")
assert "前線補給與運糧".encode() in profiles
assert b"if WC3Poc_FieldSupplyPickup(" in script
print("Exact native field logistics label and bound route handler witnessed")
r6=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([NativeTalkFixture("test_escort_action_invalidates_pending_book_quote")]))
assert r6.wasSuccessful()
from native_ship_orders import verify_original_escort_marker_witness
# Exact base witness rechecked against source input; packed candidate adds only standalone ZOS8.
verify_original_escort_marker_witness(baseline.read(ABILITY_DATA),baseline.read(ABILITY_FUNC),baseline.read("war3map.w3u"))
assert b"unit array WC3PocNativeShipEscortMarker" in script
assert b"call WC3Poc_NativeShipEscortMarkerSync(p, i, WC3PocCivicWoodActor[i])" in script
assert b"call RemoveSavedHandle(WC3PocNativeShipOrderRegistry, GetHandleId(hull), 1)" in script
print("Original escort standalone marker, quote invalidation, and exact packed cleanup verified")
