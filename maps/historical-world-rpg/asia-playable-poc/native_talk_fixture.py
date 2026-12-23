"""Private opt-in proof map; never a standard build or handoff."""
import argparse
from pathlib import Path
import re
import struct
import tempfile

from build import (
    GEAR_IDS, HERE, MAP_NAME, MEMBERS, SUPPLY_IDS, MpqReader,
    _member_index, digest, replace_members, replace_once, verify_original_bank_witness,
)
from satchel_event_audit import fixture_guard, compact_guard_helper, compact_fixture_guard, COMPACT_GUARD_NAME
from original_vessels import _unit_rows
from skin_bindings import _custom_count_offset
from jass_order import verify_order, verify_native_expression_budget
from native_ship_orders import extend_ship_orders, SHIP_ORDERS
from native_company_controls import extend_company_controls, BOOK, ORDERS
from original_captain import NATIVE_MEMBERS, ABILITY_FUNC
from native_service_icons import icon_catalog, dispatch_catalog, assets_for, verify_catalog
from import_pack import append_imports, LIST, IMP
from native_community_sites import validate_community_sites, community_placement_calls, validate_refit_sites, refit_placement_calls, validate_survey_sites, survey_placement_calls, validate_recovery_sites, recovery_placement_calls
from native_commission_sites import validate_commission_sites, commission_placement_calls
from native_market_sites import validate_market_sites, market_placement_calls, warehouse_placement_calls, WAREHOUSES

from native_hull_controls import (HULLS_WITH_INVENTORY, HULLS_WITHOUT_INVENTORY,
                                  verify_acquired_hull_witness, wire_hull_source, verify_hull_wiring, GLOBALS)

TOKEN = b"ZQTK"
FREIGHT = b"ZQFR"
# Role/action catalog mirrors the fixture-only JASS dispatcher. No cost,
# persistent item, new transaction logic, or ordinary-map registration.
SERVICE_LABELS = {
    TOKEN: ("交談", "與港口聯絡人交談", "請先帶領船長靠近，再按此交談。"),
    FREIGHT: ("貨單", "查看本地貨單", "帶同一艘船靠泊，再查看這個碼頭的貨單。"),
    b"ZQBU": ("買貨", "在本港購貨", "帶同本船靠泊，再查看本港貨物。"),
    b"ZQSE": ("賣貨", "在本港出售貨物", "帶同實際載貨的本船靠泊。"),
    b"ZQWH": ("貨倉", "查閱本港私家貨倉", "使用本船及本港原有貨倉規則。"),
    b"ZQFD": ("交貨", "交付當前貨運委託", "帶指定載貨船隻至收貨碼頭並交貨。"),
    b"ZQFB": ("退還保證金", "閉港時返回出發港", "目的港閉港且期限未過方可申請；結束委託，保留貨物。"),
    b"ZQCH": ("海圖", "查看海圖及線索", "請讓符合資格的旅人靠近碼頭。"),
    b"ZQHD": ("本船船塢服務", "使用本港實際船塢的本船服務", "本船須靠泊且原有船塢可使用。"),
    b"ZQYD": ("船塢", "在本港選購船隻", "按船塢原有條件選擇船隻。"),
    b"ZQRP": ("維修", "修復本船船身", "點選查看本船維修費用，再按同一圖示確認。"),
    b"ZQSD": ("船務", "本船維修及改裝", "帶同要維修的本船靠泊。"),
    b"ZQCO": ("議事", "港口議事及公庫", "查看本港議事處的服務。"),
    b"ZQDI": ("外交", "外交與委任", "查看本港可商議的外交條款。"),
    b"ZQRE": ("宣戰結盟", "原有勢力關係", "查閱原有的宣戰及結盟選擇。"),
    b"ZQOR": ("軍務", "戰線補給與命令", "查看本港的軍務。"),
    b"ZQFA": ("信仰", "信仰與社群", "查閱本港信仰及社群。"),
    b"ZQCM": ("國家嘉獎", "查閱本港國家嘉獎資格", "完成原有官階委託，才能領取符合條件的嘉獎。"),
    b"ZQRS": ("研習", "本港學校與制度", "查閱本港可以研習的制度。"),
    b"ZQCP": ("伙伴", "招募伙伴", "查閱本站可招募的伙伴。"),
    b"ZQMU": ("募兵", "招募本港部隊", "查閱本港可招募的部隊。"),
    b"ZQOF": ("行裝", "購買及擴充背包", "請帶同要使用背包的船長。"),
}
for n, route in enumerate(("廣州至濠鏡","泉州至溫州","杭州至溫州","琉球至臺南","馬尼拉至琉球","巴沙倫至馬尼拉","順化至長崎","長崎至順化"),1):
    SERVICE_LABELS[f"ZEV{n}".encode()] = ("護航："+route, "為"+route+"的商船護航", "帶合資格護航艦到出發港，按此加入當前商船隊。保持本船靠近直至卸貨。")
for bag in range(1, 7):
    SERVICE_LABELS[("ZQB" + str(bag)).encode()] = (
        "行囊 " + str(bag), "購買或擴充指定行囊",
        "點選查看確實金額及容量；再按同一圖示確認。請帶原來的船長靠近。")
SERVICE_LABELS[b"ZQSC"] = ("本港研習", "資助本港公民學舍", "查看本港前置研習及費用；再按確認。")
for n, title in enumerate(("港防點兵冊","沿岸旗訊學舍","傳令騎術院","絲綢驗貨公所","貨物檢驗所","珠江營造學舍","琉球驛傳署","馬尼拉軍馬場","順化貨單見證所","長崎帆布驗收桌"),1):
    SERVICE_LABELS[("ZQS" + (str(n) if n < 10 else "A")).encode()] = (title, "資助" + title, "僅限指定學舍；查看前置條件及當前費用，再按確認。")
for n, title in enumerate(("港灣守衛","沿岸弓兵","驛路槍騎兵","珠江盾衛隊","琉球巡防弓隊","馬尼拉傳令騎隊","珠江工兵隊","琉球驛站斥候","馬尼拉邊防槍騎隊"),1):
    SERVICE_LABELS[("ZQM"+str(n)).encode()] = (title, "招募"+title, "查看當前招募費及條件；再按確認。")
for n, title in enumerate(("林守義，珠江船長","鄭素雲，泉州測繪師","知念松，琉球軍需官","費莉莎・桑托斯，馬尼拉領航員"),1):
    SERVICE_LABELS[("ZQC"+str(n)).encode()] = (title, "招募或復甦 "+title, "僅限本港；查看費用後再按確認。")
for n, title in enumerate(("稻米","瓷器","絲綢","帆布","丁香","硬木"),1):
    SERVICE_LABELS[("ZQG"+str(n)).encode()] = ("買入"+title,"買入一批"+title,"選擇載貨船隻；查看當前價格，再按確認。")
    SERVICE_LABELS[("ZQT"+str(n)).encode()] = ("售出"+title,"售出一批"+title,"選擇實際載貨船隻；查看價格，再按確認。")
for n, title in enumerate(('島嶼巡隊的米糧', '節慶用的絲綢', '新病房的瓷碗', '濠鏡餐具訂單', '渡船防雨帆布', '三卷新遮篷', '送往交易所的絲綢', '皮拉爾的追加訂單', '夜班船員的米糧', '阿晃急需硬木', '河畔新遮篷', '過磅房的厚帆布', '逆風時的三批米糧', '船塢滑道換木', '渡海運硬木', '軍需官要的木料', '伊莎貝爾的簽收貨箱', '范山渡船的布料', '運河市集的香料', '送往長崎的乾木條', '水漲季節的帆布', '送往泉州的封存帆布', '信旗坊的驗貨絲綢', '臺南貨倉的樑木', '琉球見證米糧單', '運往大員的驗收帆布', '溫州布行的一匹絲絹', '濠鏡渡船的米糧'),1):
    SERVICE_LABELS[("ZQK"+(str(n) if n<10 else chr(65+n-10))).encode()] = (title,"接單："+title,"指定船隻備妥貨物，查看交貨條款，再按確認；已履約者可申請常設委託。")
for n, title in enumerate(("稻米","瓷器","絲綢","帆布","丁香","硬木"),1):
    SERVICE_LABELS[("ZQW"+str(n)).encode()] = ("存入"+title,"存入一批"+title,"把未預留的合法貨物存入本港私家貨倉。")
    SERVICE_LABELS[("ZQX"+str(n)).encode()] = ("取出"+title,"取出一批"+title,"從本港私家貨倉取貨至指定船隻。")
for number, title, detail in (
    (1, "加固船身", "增加150船身生命值及1.5護甲。"),
    (2, "改良帆索", "航速增加35，受遊戲上限限制。"),
    (3, "炮組操練", "需有擊退海盜經驗的護衛艦；增加傷害及裝填速度。"),
    (5, "加深貨艙", "馬尼拉貨物檢驗研習後，增加3批貨物容量，減少航速。"),
    (6, "快遞帆裝", "需沿岸旗訊研習及本船送貨經驗；提高航速，不增加貨艙。"),
):
    SERVICE_LABELS[("ZQF"+str(number)).encode()] = (title, title, detail+"查看確實費用，再按同一指令確認。")
for n,title in enumerate(("沿岸貨船","港灣護航艦","遠洋商船","馬尼拉補給帆船","琉球信號快艇","杭州重型護航船"),1):
    SERVICE_LABELS[("ZQN"+str(n)).encode()] = (title,"建造"+title,"查看船位、條件及費用；再按確認，由本港真實下水點出航。")
for n,label,detail in (
    (1,"交付任務","原本受託的旅人在指定目的港聯絡人處完成任務。"),
    (2,"放棄任務","已付費用不退且信任下降1點；查看確實任務，再按確認。"),
    (3,"標示目的港","在小地圖標示本來受託旅人的目的港，不改動旅人位置。"),
    (4,"接受方案甲","先在交談中查看本地故事；顯示方案、旅人及費用，再按確認。"),
    (5,"接受方案乙","先在交談中查看本地故事；顯示方案、旅人及費用，再按確認。"),
):
    SERVICE_LABELS[("ZQL"+str(n)).encode()] = (label,label,detail)
for n,label,detail in (
    (1,"申請管事特許","本港信任6點及未有管事方可申請；只取得港務管事，不改變原有領土主權。"),
    (2,"升級地方工坊","只限本港管事；查看研習、級別及確實費用，確認後增加本港實際生產。"),
    (3,"領取生產收入","管事領取本地已累積的生產金，不會重複領取。"),
    (4,"自資重建","用自己的金及木材提早恢復本港受損工坊。"),
    (5,"公庫重建","國民共同體的公庫支付，另用公營市集1批硬木；非私人存款。"),
    (6,"建設糧倉","合資格米糧工坊，50金及私家貨倉2批硬木，2回合後增加地方儲備。"),
):
    SERVICE_LABELS[("ZQV"+str(n)).encode()] = (label,label,detail)
for n,label,detail in (
    (1,"加入社群","未有信仰，需本港信任5點及10金。"),
    (2,"改信社群","需本港信任5點及10金，信任減1。"),
    (3,"退出信仰","原有支持不退還；改信冷卻3回合。"),
    (4,"支持信仰","支持本來信仰，分5及10金兩級。"),
    (5,"資助佛教學舍","聯盟首都安定及信任12點，45金。"),
    (6,"撤回佛教資助","不退還原有資助。"),
    (7,"資助媽祖廟宇","聯盟首都安定及信任12點，45金。"),
    (8,"撤回媽祖資助","不退還原有資助。"),
    (9,"公帑支持社群","國民共同體首都支付9公庫金。"),
    (10,"結束公營資助","不退還原有公帑。"),
):
    SERVICE_LABELS[("ZVU"+format(n,"X")).encode()] = (label,label,detail+"再按同一指令確認。")
for n,label,detail in (
    (1,"大員海圖勘察","往返大員和琉球，須研習沿岸旗訊學舍。"),
    (2,"馬尼拉海圖勘察","往返馬尼拉和琉球，須研習琉球驛傳署。"),
    (3,"三港海圖勘察","琉球、長崎、泉州及返琉球，須完成前兩次勘察及長崎帆布驗收研習。"),
):
    SERVICE_LABELS[("ZYS"+str(n)).encode()]=(label,label,detail+"查看指定本船費用並確認。")
for n,label,detail in (
    (1,"原木重建","使用當前旅人的一件原有木材道具，35金及6木。"),
    (2,"倉木重建","使用本港私家貨倉一批硬木，35金及6木。"),
    (3,"賑濟政策","同一征服期只能選一次，24金及私家米糧一批，加快重建。"),
    (4,"預備軍糧","同一征服期只能選一次，18金及兩批公營米糧換取1預備糧。"),
):
    SERVICE_LABELS[("ZRR"+str(n)).encode()]=(label,label,detail+"再按確認。")
SERVICE_LABELS[b"ZQL6"] = ("出身：商人", "商人出身", "一次性開局選擇：獲得50金及5木。沒有時間限制。")
SERVICE_LABELS[b"ZQL7"] = ("出身：領航員", "領航員出身", "一次性開局選擇：獲得18金、15木及琉球信任2點。沒有時間限制。")
SERVICE_LABELS[b"ZQL8"] = ("出身：管事", "商行管事出身", "一次性開局選擇：獲得25金、10木及廣州信任3點。沒有時間限制。")
SERVICE_LABELS[b"ZQIR"] = ("貨物及珍品", "查閱本船貨物與珍品", "帶指定載貨船靠泊，查閱貨物與當地珍品。")
SERVICE_LABELS[b"ZQST"] = ("港口委託", "查閱入門港口委託", "帶指定旅人或載貨船到碼頭，查看尚未完成的港口委託。")
from regional_services import extend_region_labels
extend_region_labels(SERVICE_LABELS)
TOKENS = tuple(SERVICE_LABELS)
SUFFIX = ".native-talk-fixture.w3x"
TITLE = MAP_NAME + "（交談測試）".encode()
FIELDS = {
    b"iabi": "", b"icla": "PowerUp", b"idrp": 0, b"idro": 0,
    b"iper": 0, b"ipow": 1, b"iusa": 1, b"iuse": 1,
    b"iprn": 0, b"isel": 0, b"ipaw": 0, b"imor": 0,
    b"igol": 0, b"ilum": 0, b"isto": 1, b"isst": 1, b"istr": 1,
    b"unam": "交談", b"utip": "與港口聯絡人交談", b"utub": "請先帶領船長靠近，再按此交談。",
    b"iico": r"ReplaceableTextures\CommandButtons\BTNScroll.blp",
}


FREIGHT_FIELDS = {**FIELDS, b"unam": "貨單", b"utip": "查看本地貨單",
                  b"utub": "帶同一艘船靠泊，再查看這個碼頭的貨單。"}


def add_service_tokens(data, icons=None):
    old = list(_unit_rows(data, frozenset()))
    if any(token in row[:2] for row in old for token in TOKENS):
        raise ValueError("fixture item ID collision")
    index = _custom_count_offset(data)
    count, = struct.unpack_from("<I", data, index)
    if count > 4096 - len(TOKENS):
        raise ValueError("too many fixture item rows")
    fields = bytearray()
    if icons is not None and set(icons) != set(TOKENS):
        raise ValueError("unvalidated icon coverage")
    for token, (label, tip, detail) in SERVICE_LABELS.items():
        metadata = {**FIELDS, b"unam": label, b"utip": tip, b"utub": detail}
        if icons is not None:
            metadata[b"iico"] = icons[token]
        elif token.startswith(b"ZQB") and token != b"ZQBU":
            metadata[b"iico"] = r"war3mapImported\HarborTrials\inventory_kit1.blp"
        fields += struct.pack("<4s4sI", b"phea", token, len(metadata))
        for name, value in sorted(metadata.items()):
            if type(value) is int:
                fields += struct.pack("<4sII", name, 0, value)
            else:
                fields += struct.pack("<4sI", name, 3) + value.encode() + b"\0"
            fields += token
    result = data[:index] + struct.pack("<I", count + len(TOKENS)) + data[index + 4:] + fields
    if list(_unit_rows(result, frozenset())) != [*old, *((token, b"phea", {}) for token in TOKENS)]:
        raise ValueError("fixture object readback failed")
    return result


def fence_legacy_item_triggers(script):
    # These exact guards already protect the audited baseline gear and
    # supplies. Preserve every inherited action, only broaden its early
    # return to ignore the private command token in this proof map.
    current = GEAR_IDS + SUPPLY_IDS
    for native, count in ((b"GetManipulatedItem", 23), (b"GetSoldItem", 3)):
        old = fixture_guard(current, native)
        if script.count(old) != count:
            raise ValueError("inherited item event guard count changed")
        script = script.replace(old, compact_fixture_guard(native))
    # Every inherited caller must see the helper definition before its body.
    if script.count(b"\nendglobals\n") != 1 or b"function " + COMPACT_GUARD_NAME + b" takes" in script:
        raise ValueError("native compact item guard declaration witness changed")
    return script.replace(b"\nendglobals\n", b"\nendglobals\n" + compact_guard_helper(current + TOKENS), 1)


def fixture_script(script, *, market_sites=False):
    # Only tagged opt-in fixture. Registered nvil anchors get role stock;
    # original shipyards are never passed through WorldPlace's setup call.
    old = b"                set WC3PocQuestNpcUnit[port] = contact\n            endif"
    new = old + b"\n            call WC3Poc_NativeServiceSetup(contact)"
    anchor = b"function WC3Poc_WorldRoute takes"
    adapter = (HERE / "src/world_native_contacts.j").read_bytes()
    wired = b"function WC3Poc_NativeHullCompatible takes" in script
    if wired:
        verify_hull_wiring(script)
    declarations = (b"\n    boolean array WC3PocNativeServiceEnabled\n"
                    b"    integer array WC3PocNativeBagSite\n"
                    b"    unit array WC3PocNativeBagHero\n"
                    b"    integer array WC3PocNativeBagNumber\n"
                    b"    integer array WC3PocNativeBagPrior\n"
                    b"    integer array WC3PocNativeBagPrice\n"
                    b"    integer array WC3PocNativeRepairSite\n"
                    b"    unit array WC3PocNativeRepairHull\n"
                    b"    integer array WC3PocNativeRepairDamage\n"
                    b"    integer array WC3PocNativeRepairGold\n"
                    b"    integer array WC3PocNativeRepairWood\n"
                    b"    integer array WC3PocNativeStudySite\n"
                    b"    unit array WC3PocNativeStudyActor\n"
                    b"    integer array WC3PocNativeStudyChoice\n"
                    b"    integer array WC3PocNativeStudyGold\n"
                    b"    integer array WC3PocNativeStudyWood\n"
                    b"    integer array WC3PocNativeStudyStage\n"
                    b"    integer array WC3PocNativeMusterSite\n"
                    b"    unit array WC3PocNativeMusterActor\n"
                    b"    integer array WC3PocNativeMusterChoice\n"
                    b"    unit array WC3PocNativeMusterUnit\n"
                    b"    integer array WC3PocNativeMusterGold\n"
                    b"    integer array WC3PocNativeMusterWood\n"
                    b"    integer array WC3PocNativeCivicSite\n"
                    b"    unit array WC3PocNativeCivicActor\n"
                    b"    item array WC3PocNativeCivicTimber\n"
                    b"    integer array WC3PocNativeCivicKind\n"
                    b"    integer array WC3PocNativeCivicGold\n"
                    b"    integer array WC3PocNativeCivicWood\n"
                    b"    integer array WC3PocNativeCivicTier\n"
                    b"    integer array WC3PocNativeCivicEpisode\n"
                    b"    integer array WC3PocNativeCivicEnd\n"
                    b"    integer array WC3PocNativeCivicForm\n"
                    b"    integer array WC3PocNativeQuestSite\n"
                    b"    unit array WC3PocNativeQuestActor\n"
                    b"    unit array WC3PocNativeQuestTraveler\n"
                    b"    integer array WC3PocNativeQuestStory\n"
                    b"    integer array WC3PocNativeQuestBranch\n"
                    b"    integer array WC3PocNativeQuestAction\n"
                    b"    integer array WC3PocNativeQuestGold\n"
                    b"    integer array WC3PocNativeQuestWood\n"
                    b"    integer array WC3PocNativeCommissionSite\n"
                    b"    unit array WC3PocNativeCommissionActor\n"
                    b"    integer array WC3PocNativeCommissionKind\n"
                    b"    integer array WC3PocNativeCommissionKey\n"
                    b"    integer array WC3PocNativeMarketMode\n"
                    b"    integer array WC3PocNativeMarketSite\n"
                    b"    unit array WC3PocNativeMarketHull\n"
                    b"    integer array WC3PocNativeMarketChoice\n"
                    b"    integer array WC3PocNativeMarketPrice\n"
                    b"    integer array WC3PocNativeMarketBasis\n"
                    b"    integer array WC3PocNativeMarketOrigin\n"
                    b"    integer array WC3PocNativeMarketReserved\n"
                    b"    integer array WC3PocNativeBookSite\n"
                    b"    unit array WC3PocNativeBookHull\n"
                    b"    integer array WC3PocNativeBookOrder\n"
                    b"    integer array WC3PocNativeBookWindow\n"
                    b"    integer array WC3PocNativeBookPay\n"
                    b"    boolean array WC3PocNativeBookRecurring\n")
    if not wired:
        declarations += GLOBALS
    script = replace_once(script, b"\nendglobals\n", declarations + b"endglobals\n")
    script = replace_once(script, anchor, adapter + b"\n" + anchor)
    script = replace_once(script, old, new)
    if not wired:
        script = wire_hull_source(script, (HERE / "src/world_native_hulls.j").read_bytes())
    verify_hull_wiring(script)
    # Fixture-only: selecting a successfully instrumented shop does not auto
    # open the contextual view. The explicit contextual fallback stays.
    old_select = (b"if site > 0 and WC3PocWorldLive and WC3PocCivicSelectionCount[i] == 1 and "
                  b"WC3PocCivicWoodActor[i] == target and WC3PocUiPage[i] == null then")
    script = replace_once(script, old_select, old_select[:-len(b" then")] + b" and not WC3PocNativeServiceEnabled[site] then")
    # Invalidate an abandoned quote on actual selection, even between ticks.
    selection = (b"function WC3Poc_WorldSelect takes nothing returns nothing\n"
                 b"    local player p = GetTriggerPlayer()\n"
                 b"    local integer i = GetPlayerId(p)\n"
                 b"    local unit target = GetTriggerUnit()\n"
                 b"    local integer site = WC3Poc_WorldSiteAt(target)\n"
                 b"    local unit visitor = null\n"
                 b"    if i >= 0 and i < 12 then\n")
    script = replace_once(script, selection, selection + b"        call WC3Poc_NativeQuoteSelect(i, target)\n")
    # Reuse the existing periodic context maintenance; no extra global scan.
    maintain = (b"function WC3Poc_WorldMaintainContext takes player p, integer i returns nothing\n"
                b"    local integer site = WC3PocWorldContextSite[i]\n"
                b"    local unit actor = WC3PocWorldContextActor[i]\n"
                b"    local unit selected = WC3PocCivicWoodActor[i]\n"
                b"    local integer n = 0\n")
    script = replace_once(script, maintain, maintain + b"    call WC3Poc_NativeBagMaintain(p, i)\n    call WC3Poc_NativeRepairMaintain(p, i)\n    call WC3Poc_NativeStudyMaintain(p, i)\n    call WC3Poc_NativeMusterMaintain(p, i)\n    call WC3Poc_NativeMarketMaintain(p, i)\n    call WC3Poc_NativeBookMaintain(p, i)\n    call WC3Poc_NativeCommissionMaintain(p, i)\n    call WC3Poc_NativeQuestMaintain(p, i)\n    call WC3Poc_NativeCivicMaintain(p, i)\n")
    if market_sites:
        company_globals = (b"    hashtable WC3PocNativeCompanyRegistry = null\n"
                           b"    unit array WC3PocNativeCompanyQuoteActor\n"
                           b"    integer array WC3PocNativeCompanyQuotePort\n"
                           b"    integer array WC3PocNativeCompanyQuotePrice\n"
                           b"    integer array WC3PocNativeCompanyQuoteRations\n"
                           b"    integer array WC3PocNativeCompanyQuoteKind\n"
                           b"    integer array WC3PocNativeCompanyQuoteTarget\n"
                           b"    integer array WC3PocNativeCompanyQuoteEpoch\n"
                           b"    integer array WC3PocNativeCompanyQuoteFaction\n"
                           b"    unit array WC3PocNativeCompanyQuoteFront\n")
        script = replace_once(script, b"\nendglobals\n", b"\n" + company_globals + b"endglobals\n")
        marker = b"function WC3Poc_WorldCompanyOpen takes"
        script = replace_once(script, marker, (HERE/"src/world_native_company.j").read_bytes()+b"\n"+marker)
        marker = b"        call WC3Poc_NativeQuoteSelect(i, target)"
        script = replace_once(script, marker, marker+b"\n        call WC3Poc_NativeCompanyQuoteSelect(i, target)")
        marker = b"        elseif site <= 0 and target != null and GetOwningPlayer(target) == p then"
        script = replace_once(script, marker, marker+b"\n            call WC3Poc_NativeCompanyAttach(p, i, target)")
        marker = b"    call WC3Poc_NativeCommissionMaintain(p, i)"
        script = replace_once(script, marker, marker+b"\n    call WC3Poc_NativeCompanyMaintain(p, i)")
        ship_globals = b"    hashtable WC3PocNativeShipOrderRegistry = null\n    unit array WC3PocNativeShipSurveyActor\n    unit array WC3PocNativeShipEscortMarker\n    integer array WC3PocNativeShipSurveySerial\n    integer array WC3PocNativeShipSurveyCourse\n"
        script = replace_once(script, b"\nendglobals\n", b"\n"+ship_globals+b"endglobals\n")
        marker = b"function WC3Poc_NativeFittingAction takes"
        script = replace_once(script, marker, (HERE/"src/world_native_ship_orders.j").read_bytes()+b"\n"+marker)
        marker = b"        call WC3Poc_NativeCompanyQuoteSelect(i, target)"
        script = replace_once(script, marker, marker+b"\n        call WC3Poc_NativeShipSurveySelect(i, target)")
        marker = b"    call WC3Poc_NativeCompanyMaintain(p, i)"
        script = replace_once(script, marker, marker+b"\n    call WC3Poc_NativeShipSurveyMaintain(p, i)")
        marker = b"                call WC3Poc_NativeHullAttach(p, i, target)"
        script = replace_once(script, marker, marker+b"\n                call WC3Poc_NativeShipOrderAttach(p, i, target)")
        marker = b"    call TriggerAddAction(starterOrders, function WC3Poc_StarterHullCast)"
        script = replace_once(script,marker,marker+b"\n    call TriggerAddAction(starterOrders, function WC3Poc_NativeShipOrderCast)")
        start = script.index(b"function WC3Poc_ShipOwnerChanged takes")
        end = script.index(b"endfunction",start)
        section=script[start:end]
        marker=b"    loop\n        exitwhen i >= 12"
        release=(b"    if WC3PocNativeShipOrderRegistry != null and LoadUnitHandle(WC3PocNativeShipOrderRegistry, GetHandleId(hull), 0) == hull then\n"
                 b"        call UnitRemoveAbility(hull, 'ZQ02')\n"
                 b"        call RemoveSavedHandle(WC3PocNativeShipOrderRegistry, GetHandleId(hull), 0)\n"
                 b"    endif\n"
                 b"    if WC3PocNativeShipOrderRegistry != null and LoadUnitHandle(WC3PocNativeShipOrderRegistry, GetHandleId(hull), 1) == hull then\n"
                 b"        call UnitRemoveAbility(hull, 'ZOS8')\n"
                 b"        call RemoveSavedHandle(WC3PocNativeShipOrderRegistry, GetHandleId(hull), 1)\n"
                 b"    endif\n")
        if section.count(marker)!=1:raise ValueError("ship transfer marker drift")
        script=script[:start]+section.replace(marker,release+marker,1)+script[end:]
        marker = b"    set WC3PocWorldObject = InitHashtable()"
        script = replace_once(script, marker, marker+b"\n    set WC3PocNativeCompanyRegistry = InitHashtable()\n    set WC3PocNativeShipOrderRegistry = InitHashtable()")
        marker = b"    call TriggerAddAction(starterOrders, function WC3Poc_StarterHullCast)"
        script = replace_once(script, marker, marker+b"\n    call TriggerAddAction(starterOrders, function WC3Poc_NativeCompanyCast)")
        marker = b"    set WC3PocCompanyUnit[key] = null"
        # Restrict the hook to CompanyRelease; remove only the exact installed book.
        start = script.index(b"function WC3Poc_CompanyRelease takes")
        end = script.index(b"endfunction",start)
        section = script[start:end]
        release = (b"    if WC3PocNativeCompanyRegistry != null and LoadUnitHandle(WC3PocNativeCompanyRegistry, GetHandleId(exact), 0) == exact then\n"
                   b"        call UnitRemoveAbility(exact, 'ZOCB')\n"
                   b"        call RemoveSavedHandle(WC3PocNativeCompanyRegistry, GetHandleId(exact), 0)\n"
                   b"    endif\n")
        if section.count(marker)!=1:raise ValueError("company release marker drift")
        script=script[:start]+section.replace(marker,release+marker,1)+script[end:]
        script = replace_once(script, b"    set WC3PocWorldExpected = 59", market_placement_calls())
        script = replace_once(script, b"    set WC3PocWorldExpected = 81", warehouse_placement_calls())
        script = replace_once(script, b"    set WC3PocWorldExpected = 103", commission_placement_calls())
        script = replace_once(script, b"    set WC3PocWorldExpected = 113", community_placement_calls())
        script = replace_once(script, b"    set WC3PocWorldExpected = 130", refit_placement_calls())
        script = replace_once(script, b"    set WC3PocWorldExpected = 133", survey_placement_calls())
        script = replace_once(script, b"    set WC3PocWorldExpected = 134", recovery_placement_calls())
        script = replace_once(script, b"role > WC3PocWorldOutfitter or n > 96 then", b"role > WC3PocWorldOutfitter or n > 152 then")
    return script


def _build_native(source, output, expected_sha, *, reviewed_candidate=False):
    expected_suffix = ".native-review.w3x" if reviewed_candidate else SUFFIX
    if reviewed_candidate and expected_sha != "b56bd37e7033dff04c9e8cc29afc5adac850ac513ce5197922969aa844df80ac":
        raise ValueError("native release review requires the exact verified integrated baseline")
    if not output.name.endswith(expected_suffix) or source.resolve() == output.resolve() or output.exists():
        raise ValueError("choose a new private native-talk fixture filename")
    initial = source.read_bytes()
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha) or digest(initial) != expected_sha:
        raise ValueError("unexpected private fixture baseline")
    archive = MpqReader(source)
    if any(any(token in archive.read(n) for token in TOKENS) for n in ("war3map.j", "war3map.w3a", "war3map.w3u", "war3map.w3t")):
        raise ValueError("fixture ID shadows an existing object")
    verify_acquired_hull_witness(archive.read("war3map.w3u"))
    info = archive.read("war3map.w3i")
    if not info[12:].startswith(MAP_NAME + b"\0"):
        raise ValueError("unexpected baseline map name")
    baseline_script = archive.read("war3map.j")
    validate_market_sites(baseline_script, archive.read("war3map.w3e"), archive.read("war3map.wpm"))
    validate_market_sites(baseline_script, archive.read("war3map.w3e"), archive.read("war3map.wpm"), WAREHOUSES, warehouse=True)
    validate_commission_sites(baseline_script, archive.read("war3map.w3e"), archive.read("war3map.wpm"))
    validate_community_sites(baseline_script, archive.read("war3map.w3e"), archive.read("war3map.wpm"))
    validate_refit_sites(baseline_script, archive.read("war3map.w3e"), archive.read("war3map.wpm"))
    validate_survey_sites(baseline_script, archive.read("war3map.w3e"), archive.read("war3map.wpm"))
    validate_recovery_sites(baseline_script, archive.read("war3map.w3e"), archive.read("war3map.wpm"))
    script = fence_legacy_item_triggers(baseline_script)
    verify_original_bank_witness(script, item_guard=GEAR_IDS + SUPPLY_IDS + TOKENS, compact_item_guard=True)
    script = fixture_script(script, market_sites=True)
    from opening_ux import patch_opening_ux
    script = patch_opening_ux(script)
    from inventory_layout import patch_inventory_layout
    script = patch_inventory_layout(script)
    from global_access import patch_global_access
    script = patch_global_access(script)
    from native_service_purpose import patch_native_service_purpose
    script = patch_native_service_purpose(script)
    from harbor_layout import patch_harbor_layout
    from harbor_layout_geometry import verify_geometry
    from native_service_visuals import assets_and_receipt, bind_service_art, append_service_skins
    from regional_services import patch_regional_services
    script = patch_harbor_layout(script)
    verify_geometry(archive, script)
    role_art, role_rows = assets_and_receipt()
    script = bind_service_art(script, role_rows)
    script = patch_regional_services(script)
    from native_shop_runtime import patch_native_shops, extend_shop_selectors
    script = patch_native_shops(script)
    from civic_discovery import patch_civic_discovery
    script = patch_civic_discovery(script)
    from national_allegiance import patch_national_allegiance
    script = patch_national_allegiance(script)
    verify_native_expression_budget(script)
    verify_order(script)
    dispatches = dispatch_catalog()
    expected_goods = {str(r["id"]).encode():str(r["good"]).encode() for r in dispatches}
    packed_goods = dict(re.findall(rb"set WC3PocDispatchGood\[(\d+)\] = (\d+)",baseline_script))
    if packed_goods != expected_goods:
        raise ValueError("native freight icon catalogue drift")
    icons = icon_catalog(SERVICE_LABELS, dispatches)
    private_art = assets_for(dispatches)
    verify_catalog(icons, archive.read(ABILITY_FUNC), private_art)
    if set(private_art) & set(role_art):
        raise ValueError("role art path collision")
    private_art.update(role_art)
    replacements = {
        "war3map.j": script,
        "war3map.w3i": info if reviewed_candidate else info[:12] + TITLE + info[12 + len(MAP_NAME):],
        "war3map.w3u": append_service_skins(archive.read("war3map.w3u"), role_rows, reserved=TOKENS),
        "war3map.w3t": add_service_tokens(archive.read("war3map.w3t"), icons),
    }
    for raw in (BOOK,)+tuple(n[0] for n in ORDERS):
        if any(raw in archive.read(n) for n in ("war3map.j","war3map.w3a","war3map.w3u","war3map.w3t")):
            raise ValueError("company ability ID collision")
    replacements.update(extend_company_controls(*(archive.read(n) for n in NATIVE_MEMBERS),archive.read("war3map.w3u")))
    for raw in tuple(n[0] for n in SHIP_ORDERS):
        if any(raw in archive.read(n) for n in ("war3map.j","war3map.w3a","war3map.w3u","war3map.w3t")):
            raise ValueError("ship command ID collision")
    replacements.update(extend_ship_orders(*(replacements[n] for n in NATIVE_MEMBERS),archive.read("war3map.w3u")))
    replacements.update(extend_shop_selectors(*(replacements[n] for n in NATIVE_MEMBERS), archive.read("war3map.w3u")))
    payload = replace_members(archive, replacements, native_talk_fixture=not reviewed_candidate, native_service_stock=reviewed_candidate)
    # First validate the original narrow replacements, then append only new
    # namespace-scoped artwork using the existing guarded import packer.
    with tempfile.TemporaryDirectory(prefix="harbor-native-icon-stage-") as tmp:
        stage = Path(tmp) / "stage.w3x"
        stage.write_bytes(payload)
        intermediate = MpqReader(stage)
        edited = {_member_index(archive, n) for n in (*MEMBERS, "war3map.w3t", *NATIVE_MEMBERS)}
        changed = {i for i, (a, b) in enumerate(zip(archive.blocks, intermediate.blocks)) if a != b}
        if archive.hashes != intermediate.hashes or len(archive.blocks) != len(intermediate.blocks) or changed != edited:
            raise ValueError("non-fixture archive change")
        payload, _ = append_imports(intermediate, private_art)
    with output.open("xb") as f:
        f.write(payload)
    try:
        after = MpqReader(output)
        if any(after.read(n) != v for n, v in {**replacements, **private_art}.items()) or source.read_bytes() != initial:
            raise ValueError("fixture archive did not round-trip")
        # Every existing active block other than the two import metadata
        # members must be identical to the reviewed intermediate.
        metadata_ids = {_member_index(intermediate,n) for n in (LIST,IMP)}
        if any(row!=after.blocks[i] for i,row in enumerate(intermediate.blocks) if i not in metadata_ids):
            raise ValueError("art import changed inherited archive block")
    except Exception:
        output.unlink()
        raise
    return digest(payload)


def build_fixture(source, output, expected_sha):
    return _build_native(source, output, expected_sha)


def build_review_candidate(source, output, expected_sha):
    """Build a private normal-title candidate for full regression and review, not handoff."""
    return _build_native(source, output, expected_sha, reviewed_candidate=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--baseline-sha", required=True, help="Exact checksum from the private build receipt")
    parser.add_argument("--native-review", action="store_true", help="Private normal-title integration candidate; not a release attestation")
    args = parser.parse_args()
    print((build_review_candidate if args.native_review else build_fixture)(args.source, args.output, args.baseline_sha))
