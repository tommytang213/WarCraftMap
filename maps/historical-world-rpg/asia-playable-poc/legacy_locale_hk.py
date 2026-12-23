"""Correct witnessed local terminology in a private derivative, never the base archive."""
from __future__ import annotations


def localize_legacy_unit_text(units: bytes) -> bytes:
    # Anchor the unit extended tooltip string field. Both renderings
    # occupy the same byte width; metadata, rawcodes, terminators all stay put.
    old = b"utub\x03\0\0\0" + "可以治愈".encode()
    new = old.replace("治愈".encode(), "治癒".encode())
    if len(old) != len(new) or units.count(old) != 1:
        raise ValueError("original unit description boundary/witness changed")
    return units.replace(old, new, 1)


LEGACY_UPGRADE_TEXT = r"Units\HumanUpgradeFunc.txt"

# These catalog IDs are the exact original paid research and military-tradition
# tracks. Do not change data, requirements, stock abilities, or button positions.
_UPGRADE_HK = {
    "R000": ("步卒武器", "提高步卒的攻擊力。"),
    "R001": ("射手武器", "提高適用遠程部隊的攻擊力。"),
    "R002": ("虎賁護甲", "提高適用部隊的護甲。"),
    "R003": ("騎兵武器", "提高近戰騎兵的攻擊力。"),
    "R004": ("戰艦裝甲", "加固適用戰艦並提高其生命值。"),
    "R007": ("建築工藝", "加固適用建築並提高其生命值。已研究此技能的珠江工兵在合資格的港口進行重建時，若尚餘至少 3 回合，每次可縮短 2 回合而非 1 回合。"),
    "R008": ("補給強化", "提高適用士兵的生命值及護甲。另可令不足 5 份口糧的部隊從每批米糧取得 6 份口糧，上限仍為 10 份。"),
    "R009": ("火炮鑄造", "提高佛郎機炮和投石車的攻擊力。"),
    "R00A": ("箭塔火力", "提高適用炮塔及箭塔的攻擊力。"),
    "R00B": ("戰艦炮手", "縮短適用戰艦的攻擊間隔。"),
    "R00C": ("精銳騎兵", "軍事傳統：提高適用原有騎兵的生命值及攻擊力。新編騎兵亦按此傳統的等級獲得攻擊加成。"),
    "R00D": ("精銳射手", "軍事傳統：提高適用原有遠程部隊的生命值及攻擊力。新編射手亦按此傳統的等級獲得攻擊加成。"),
    "R00E": ("精銳步兵", "軍事傳統：提高適用原有步兵的生命值及攻擊力。新編步兵亦按此傳統的等級獲得攻擊加成。"),
    "R00F": ("精銳戰艦", "軍事傳統：提高適用原有戰艦的生命值及攻擊力。新編護航艦亦按此傳統的等級獲得攻擊加成。達第 2 級可在研習沿岸領航時減免 12 金，研究折扣不疊加。"),
}


def verify_legacy_upgrade_effects(data: bytes) -> None:
    """Verify actual lookup values underlying the localized effect descriptions."""
    import re
    # Parse just SYLK C records; Y stays on the current row when omitted.
    rows = {}
    y = 0
    for line in data.decode("ascii").splitlines():
        if not line.startswith("C;"):
            continue
        entry = re.fullmatch(r'C;X(\d+)(?:;Y(\d+))?;K(.*)', line)
        if not entry:
            raise ValueError("unrecognized upgrade data cell")
        x = int(entry[1])
        if entry[2] is not None:
            y = int(entry[2])
        value = entry[3].strip('"')
        rows.setdefault(y, {})[x] = value
    if [rows.get(1, {}).get(x) for x in (1,13,17,21)] != ["upgradeid","effect1","effect2","effect3"]:
        raise ValueError("upgrade data header changed")
    fields = {
        "R000": ("ratx","_","_"), "R001": ("ratx","_","_"),
        "R002": ("rarm","_","_"), "R003": ("ratx","_","_"),
        "R004": ("rarm",None,"rhpo"), "R007": ("rarm",None,"rhpo"),
        "R008": ("rhpo","rarm","_"), "R009": ("ratx","_","_"),
        "R00A": ("ratx","_","_"), "R00B": ("ratt","_","_"),
        **{code: ("rhpo","ratx","_") for code in ("R00C","R00D","R00E","R00F")},
    }
    observed = {row.get(1):tuple(row.get(x) for x in (13,17,21)) for index,row in rows.items() if index!=1}
    if observed != fields:
        raise ValueError("native upgrade effects changed; review tooltip claims")


def localize_legacy_upgrade_text(data: bytes) -> bytes:
    """Localize only the scoped name and tooltip entries in the pinned base."""
    result = []
    section = None
    seen = set()
    for line in data.decode("utf-8").splitlines(keepends=True):
        content = line.rstrip("\r\n")
        if content.startswith("[") and content.endswith("]"):
            section = content[1:-1]
        if "=" in content:
            key, original = content.split("=", 1)
            if section in _UPGRADE_HK and key in {"Name", "Tip", "Ubertip"}:
                pair = section, key
                if pair in seen or len(original.split(",")) != 8 or not all(original.split(",")):
                    raise ValueError("original research text field or level count changed")
                seen.add(pair)
                label, description = _UPGRADE_HK[section]
                if key == "Ubertip":
                    localized = [description] * 8
                else:
                    prefix = "研究" if key == "Tip" and int(section[-1], 16) < 12 else ""
                    localized = [f"{prefix}{label}（第 {level} 級）" for level in range(1, 9)]
                line = key + "=" + ",".join(localized) + line[len(content):]
        result.append(line)
    if seen != {(code, field) for code in _UPGRADE_HK for field in ("Name", "Tip", "Ubertip")}:
        raise ValueError("missing original research text fields")
    return "".join(result).encode("utf-8")


# The native ability profile contains Simplified Chinese stock and custom
# tooltips even when the original map's JASS is Traditional Chinese. Work
# only on visible string fields: no rawcodes, costs, art, order strings,
# hotkeys or numeric data. Ambiguous one-to-many characters are converted
# only in a witnessed phrase, not indiscriminately across proper names.
_ABILITY_TEXT_FIELDS = frozenset(("name", "tip", "ubertip", "untip", "unubertip",
                                 "researchtip", "researchubertip"))
_ABILITY_HK_PHRASES = {
    "几率": "機率", "概率": "機率", "概率值": "機率值",
    "恢复": "恢復", "回复": "回復", "复活": "復活", "重复": "重複",
    "释放": "釋放", "发动": "發動", "发动机": "發動機",
    "发射": "發射", "发生": "發生", "发现": "發現", "发挥": "發揮",
    "使用后": "使用後", "攻击后": "攻擊後", "之后": "之後", "最后": "最後",
    "范围": "範圍", "防御": "防禦", "治愈": "治癒", "治疗": "治療",
    "船只": "船隻", "战舰": "戰艦", "远程": "遠程", "航海日志": "航海日誌",
    "装载": "裝載", "装备": "裝備", "选择": "選擇", "攻击": "攻擊",
    "伤害": "傷害", "移动": "移動", "属性": "屬性", "训练": "訓練",
    "增强": "增強", "强化": "強化", "长炮": "長炮",
    "保护": "保護", "给予": "給予", "消灭": "消滅",
    "药剂": "藥劑", "几个": "幾個", "几次": "幾次",
    "冲击": "衝擊", "冲锋": "衝鋒", "冲撞": "衝撞", "防冲": "防衝",
    "对于": "對於", "對于": "對於", "处于": "處於", "處于": "處於",
    "用于": "用於", "由于": "由於", "等于": "等於", "小于": "小於",
    "大于": "大於", "高于": "高於", "低于": "低於", "来源于": "來源於",
    "原由于": "原由於", "關系": "關係", "关系": "關係", "联系": "聯繫",
    "聯系": "聯繫", "干扰": "干擾", "干燥": "乾燥",
    "秒钟": "秒鐘", "分钟": "分鐘", "时钟": "時鐘", "時钟": "時鐘",
    "身体里": "身體裏", "身體里": "身體裏", "这里": "這裏", "這里": "這裏",
    "里面": "裏面", "方圆": "方圓",
    "巾帼不让须眉": "巾幗不讓鬚眉", "巾幗不讓須眉": "巾幗不讓鬚眉",
    "须眉": "鬚眉", "胡须": "鬍鬚", "必须": "必須", "李华梅": "李華梅",
}
_ABILITY_HK_CHARS = str.maketrans({
    source: target for source, target in zip(
        "击伤敌级点对学闪军给唤护围弹战内续动时状该让减远将态队疗间气线为长风舰无龙属术装药骑额进锥从数转产来体载独应选择备连总条领现类灵实这铜释轮开场杀输与获观变视听话语认图标称闭净圣马锐阵团临资计际权记陆补归飞电隐营统粮仓储卖买货运费钱险时经过结达标压药剂单个会带医烧满边卫举业铁层师双规钢蓝书扫还难银黄拥两网鸟显矿购种传农够说请继们兰",
        "擊傷敵級點對學閃軍給喚護圍彈戰內續動時狀該讓減遠將態隊療間氣線為長風艦無龍屬術裝藥騎額進錐從數轉產來體載獨應選擇備連總條領現類靈實這銅釋輪開場殺輸與獲觀變視聽話語認圖標稱閉淨聖馬銳陣團臨資計際權記陸補歸飛電隱營統糧倉儲賣買貨運費錢險時經過結達標壓藥劑單個會帶醫燒滿邊衛舉業鐵層師雙規鋼藍書掃還難銀黃擁兩網鳥顯礦購種傳農夠說請繼們蘭",
        strict=True,
    )
})


def localize_legacy_ability_text(data: bytes, visible_fields=_ABILITY_TEXT_FIELDS) -> bytes:
    """Convert verified unambiguous wording in native ability display text."""
    import re

    pattern = re.compile("|".join(re.escape(phrase) for phrase in
                                  sorted(_ABILITY_HK_PHRASES, key=len, reverse=True)))
    rebuilt = []
    for line in data.decode("utf-8", errors="surrogateescape").splitlines(keepends=True):
        if "=" in line:
            key, value = line.split("=", 1)
            if key.lower() in visible_fields:
                value = pattern.sub(lambda match: _ABILITY_HK_PHRASES[match.group()], value)
                line = key + "=" + value.translate(_ABILITY_HK_CHARS)
        rebuilt.append(line)
    return "".join(rebuilt).encode("utf-8", errors="surrogateescape")

# Additional witnessed item-profile vocabulary. Avoid one-to-many characters
# (e.g. 于, 干, 里, 制, 征, 占) except in their unambiguous context.
LEGACY_ITEM_TEXT = r"Units\ItemFunc.txt"
LEGACY_NEUTRAL_ABILITY_TEXT = r"Units\NeutralAbilityFunc.txt"
_ITEM_HK_CHARS = str.maketrans(dict(pair.split(":") for pair in (
    "头:頭 国:國 东:東 务:務 宝:寶 剑:劍 员:員 发:發 组:組 据:據 驾:駕 签:簽 议:議 蛮:蠻 剧:劇 枪:槍 饰:飾 诸:諸 陈:陳 尔:爾 锦:錦 贵:貴 蕴:蘊 亲:親 镜:鏡 缇:緹 梦:夢 块:塊 当:當 处:處 玺:璽 挡:擋 欢:歡 温:溫 阳:陽 顺:順 "
    "挥:揮 轩:軒 辕:轅 张:張 环:環 关:關 证:證 饺:餃 贼:賊 盗:盜 吴:吳 万:萬 鱼:魚 质:質 铠:鎧 换:換 广:廣 乱:亂 莲:蓮 赵:趙 罗:羅 湿:濕 壳:殼 丝:絲 绸:綢 纸:紙 轻:輕 区:區 萨:薩 梼:檮 郑:鄭 历:歷 琼:瓊 链:鏈 红:紅 错:錯 财:財 "
    "简:簡 兑:兌 专:專 异:異 岛:島 宁:寧 圆:圓 鸳:鴛 鸯:鴦 袄:襖 兴:興 争:爭 贡:貢 门:門 妇:婦 极:極 纪:紀 旸:暘 绣:繡 龟:龜 汇:匯 树:樹 调:調 艺:藝 写:寫 织:織 绒:絨 适:適 锤:錘 华:華 猪:豬 赌:賭 仪:儀 虫:蟲 别:別 询:詢 乐:樂 "
    "优:優 触:觸 庆:慶 顿:頓 缀:綴 帮:幫 镖:鏢 税:稅 汉:漢 绵:綿 枢:樞 鹅:鵝 废:廢 刚:剛 车:車 试:試 贝:貝 钻:鑽 夺:奪 构:構 紧:緊 细:細 洁:潔 灭:滅 镶:鑲 赠:贈 爱:愛 锻:鍛 礼:禮 锭:錠 鸡:雞 樱:櫻 挂:掛 饮:飲 酿:釀 脚:腳 价:價 夹:夾 软:軟 "
    "劳:勞 验:驗 么:麼 晕:暈 鳖:鱉 骏:駿 禅:禪 侣:侶 号:號 扬:揚 维:維 伟:偉 鹰:鷹 汤:湯 帜:幟 狮:獅 荆:荊 济:濟 较:較 养:養 残:殘 译:譯 谅:諒 诡:詭 杨:楊 栋:棟 渔:漁 诋:詆 毁:毀 败:敗 坏:壞 纲:綱 虏:虜 耻:恥 陕:陝 兹:茲 贩:販 鹤:鶴 辉:輝 "
    "刘:劉 鳞:鱗 兽:獸 猫:貓 勋:勳 浓:濃 锹:鍬 谱:譜 趋:趨 币:幣 筑:築 坚:堅 凑:湊 纶:綸 樯:檣 橹:櫓 烟:煙 爷:爺 凉:涼 欧:歐 巅:巔 丽:麗 虽:雖 鲜:鮮 帅:帥 机:機 测:測 驱:驅 雾:霧 凿:鑿 档:檔 仅:僅 腾:騰 齐:齊 湾:灣 贸:貿 况:況 铸:鑄 绝:絕 训:訓 "
    "叹:嘆 凤:鳳 绷:繃 伦:倫 馆:館 儿:兒 韦:韋 孙:孫 韩:韓 锅:鍋 齿:齒 节:節 贤:賢 诉:訴 缉:緝 庄:莊 赋:賦 鉴:鑑 谓:謂 亚:亞 谁:誰 迁:遷 谋:謀 读:讀 创:創 练:練 恳:懇 胜:勝 浅:淺 滩:灘 户:戶 镌:鐫 凭:憑 脑:腦 弥:彌 责:責 荣:榮 誉:譽 丛:叢 "
    "沧:滄 贫:貧 叶:葉 确:確 启:啟 彻:徹 钥:鑰 觉:覺 斩:斬 盖:蓋 详:詳 参:參 乡:鄉"
    " 报:報 联:聯 芜:蕪 虚:虛 荡:蕩 栏:欄 针:針 讽:諷 绳:繩 纵:縱 践:踐 冻:凍 舱:艙 厨:廚 诗:詩 啸:嘯 慑:懾 奥:奧 义:義 筚:篳 缕:縷 钧:鈞 诅:詛 蓟:薊 辽:遼 恶:惡 鲁:魯 铳:銃 钩:鉤 肠:腸 吕:呂 问:問 鞑:韃 赐:賜 横:橫 册:冊 卧:臥 强:強 携:攜 坠:墜"
).split()))
_ITEM_HK_PHRASES = {
    "屬于":"屬於", "源于":"源於", "次于":"次於", "殺敵于":"殺敵於",
    "出現于":"出現於", "關于":"關於", "吞并":"吞併", "并保證":"並保證",
    "并成為":"並成為", "并火燒":"並火燒", "并推廣":"並推廣",
    "日本后":"日本後", "后世":"後世", "后裝":"後裝", "結束后":"結束後",
    "赌注后":"賭注後", "不久后":"不久後", "開采":"開採", "采茶":"採茶",
    "云南":"雲南", "象征":"象徵", "戰斗":"戰鬥", "雇佣兵":"僱傭兵",
    "干掉":"除掉", "長杆":"長桿", "白杆兵":"白桿兵", "舉人杆":"舉人桿",
    "山谷里":"山谷裏", "泥土里":"泥土裏", "表里":"表裏", "商店里":"商店裏",
    "制作":"製作", "制造":"製造", "制成":"製成", "鐵制":"鐵製",
    "銅制":"銅製", "釀制":"釀製", "划去":"劃去", "頭发":"頭髮",
    "采集":"採集", "游蕩者":"遊蕩者", "强擊":"強擊", "丰臣秀吉":"豐臣秀吉",
    "查詢余額":"查詢餘額", "梯云縱":"梯雲縱", "推荐":"推薦",
    "旅游":"旅遊", "物品欄里":"物品欄內",
}


def _localize_extended_profile_text(data: bytes, fields: frozenset[str] | set[str]) -> bytes:
    """Apply the witnessed second vocabulary only to selected display fields."""
    import re

    baseline = localize_legacy_ability_text(data, fields)
    pairs = {k.translate(_ITEM_HK_CHARS): v for k, v in _ITEM_HK_PHRASES.items()}
    pattern = re.compile("|".join(re.escape(k) for k in sorted(pairs, key=len, reverse=True)))
    result = []
    for line in baseline.decode("utf-8", errors="surrogateescape").splitlines(keepends=True):
        if "=" in line:
            key, value = line.split("=", 1)
            if key.lower() in fields:
                value = value.translate(_ITEM_HK_CHARS)
                line = key + "=" + pattern.sub(lambda m: pairs[m.group()], value)
        result.append(line)
    return "".join(result).encode("utf-8", errors="surrogateescape")

def localize_legacy_item_text(data: bytes) -> bytes:
    """Localize inherited item names/tooltips, preserving two-digit trade IDs."""
    return _localize_extended_profile_text(data, _ABILITY_TEXT_FIELDS | {"description"})


def localize_legacy_extended_ability_text(data: bytes) -> bytes:
    """Ability profile shares witnessed equipment, name and combat vocabulary."""
    # The pinned HumanAbilityFunc contains the same Simplified Chinese
    # vocabulary as ItemFunc (e.g. 眩晕, 剑, 链, 枪, 萨). Keep even a
    # Description field unchanged here; only known ability display fields.
    return _localize_extended_profile_text(data, _ABILITY_TEXT_FIELDS)


def verify_item_profile_scope(original: bytes, localized: bytes) -> int:
    """Assert display-only changes and preserved numeric item-name codes."""
    import re
    fields = {x.encode() for x in _ABILITY_TEXT_FIELDS | {"description"}}
    old, new = original.splitlines(keepends=True), localized.splitlines(keepends=True)
    if len(old) != len(new):
        raise ValueError("item profile line boundaries changed")
    changed = 0
    for left, right in zip(old, new):
        if left == right:
            continue
        key, sep, value = left.partition(b"=")
        new_key, new_sep, new_value = right.partition(b"=")
        if not sep or key.lower() not in fields or key != new_key or new_sep != sep:
            raise ValueError("non-display item profile field changed")
        for pattern in (rb"[0-9]+", rb"\|(?:c[0-9a-fA-F]{8}|n|r)"):
            if re.findall(pattern, value) != re.findall(pattern, new_value):
                raise ValueError("item profile numeric or formatting token changed")
        if key.lower() == b"name" and value[:2].isdigit() and value[:2] != new_value[:2]:
            raise ValueError("native trade prefix changed")
        changed += 1
    return changed
