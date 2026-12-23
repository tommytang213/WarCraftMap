import unittest
from legacy_locale_hk import localize_legacy_unit_text


class UnitLocaleTests(unittest.TestCase):
    def test_exact_tooltip_field_only(self):
        # Intentionally synthetic object data and unrelated use of the same text.
        untouched = "可以治愈".encode()
        lead = b"h001utub\x03\0\0\0"
        old = untouched + lead + untouched + b" tail\0x"
        new = untouched + lead + "可以治癒".encode() + b" tail\0x"
        self.assertEqual(localize_legacy_unit_text(old), new)
        self.assertEqual(len(new), len(old))

    def test_missing_and_ambiguous_witness_fail_closed(self):
        single = b"utub\x03\0\0\0" + "可以治愈".encode()
        for value in (b"nothing", single + single):
            with self.assertRaises(ValueError):
                localize_legacy_unit_text(value)


class OriginalUpgradeLocaleTests(unittest.TestCase):
    @staticmethod
    def fixture():
        from legacy_locale_hk import _UPGRADE_HK
        lines = []
        for code in _UPGRADE_HK:
            lines.extend((f"[{code}]", "Name=" + ",".join(["旧名"] * 8),
                          "Tip=" + ",".join(["旧提示"] * 8),
                          "Ubertip=" + ",".join(["旧说明"] * 8),
                          "Buttonpos=3,1", "Requires=h123"))
        lines.extend(("[Anei]", "Name=选择使用者", "Hotkey=U"))
        return ("\r\n".join(lines) + "\r\n").encode()

    def test_localizes_every_research_tier_without_mutating_other_fields(self):
        from legacy_locale_hk import localize_legacy_upgrade_text
        b = self.fixture()
        rebuilt = localize_legacy_upgrade_text(b).decode()
        self.assertIn("研究建築工藝（第 8 級）", rebuilt)
        self.assertIn("精銳戰艦（第 1 級）", rebuilt)
        self.assertIn("縮短適用戰艦的攻擊間隔。", rebuilt)
        self.assertEqual(rebuilt.count("Buttonpos=3,1\r\nRequires=h123"), 14)
        self.assertTrue(rebuilt.endswith("[Anei]\r\nName=选择使用者\r\nHotkey=U\r\n"))
        self.assertEqual(rebuilt.count("\r\n"), b.count(b"\r\n"))

    def test_native_upgrade_effect_witness_rejects_inconsistent_stats(self):
        from legacy_locale_hk import verify_legacy_upgrade_effects
        lines=['ID;PWXL;N;E','C;X1;Y1;K"upgradeid"','C;X13;K"effect1"',
               'C;X17;K"effect2"','C;X21;K"effect3"']
        for y,code in enumerate(("R000","R001","R002","R003","R004","R007","R008","R009","R00A","R00B",
                                 "R00C","R00D","R00E","R00F"),2):
            lines.append(f'C;X1;Y{y};K"{code}"')
            first,second,third="ratx","_","_"
            if code=="R002":first="rarm"
            if code in ("R004","R007"):first,second,third="rarm",None,"rhpo"
            if code=="R008":first,second="rhpo","rarm"
            if code=="R00B":first="ratt"
            if code in ("R00C","R00D","R00E","R00F"):first,second="rhpo","ratx"
            lines.append(f'C;X13;K"{first}"')
            if second is not None:lines.append(f'C;X17;K"{second}"')
            lines.append(f'C;X21;K"{third}"')
        raw=("\n".join(lines+["E"])+"\n").encode()
        verify_legacy_upgrade_effects(raw)
        for other in (raw.replace(b'K"ratt"',b'K"ratx"'),raw.replace(b'K"R00C"',b'K"R00G"')):
            with self.assertRaises(ValueError):verify_legacy_upgrade_effects(other)

    def test_research_describes_actual_linked_mechanisms(self):
        from legacy_locale_hk import _UPGRADE_HK
        self.assertIn("珠江工兵",_UPGRADE_HK["R007"][1])
        self.assertIn("2 回合而非 1 回合",_UPGRADE_HK["R007"][1])
        self.assertIn("炮塔及箭塔",_UPGRADE_HK["R00A"][1])
        self.assertIn("減免 12 金",_UPGRADE_HK["R00F"][1])
        for track in ("R00C","R00D","R00E","R00F"):
            self.assertIn("生命值及攻擊力",_UPGRADE_HK[track][1])
            self.assertIn("新編",_UPGRADE_HK[track][1])

    def test_fails_closed_on_missing_or_duplicate_research_text(self):
        from legacy_locale_hk import localize_legacy_upgrade_text
        b = self.fixture()
        with self.assertRaises(ValueError):
            localize_legacy_upgrade_text(b.replace(b"Ubertip=", b"Unknown=", 1))
        first_tip = b.splitlines(keepends=True)[2]
        with self.assertRaises(ValueError):
            localize_legacy_upgrade_text(b.replace(first_tip, first_tip * 2, 1))

class OriginalAbilityLocaleTests(unittest.TestCase):
    def test_visible_ability_text_only_preserves_markup_and_data(self):
        from legacy_locale_hk import localize_legacy_ability_text
        original = ("[A009]\r\nName=攻击速度+130%（青铜炮）\r\n"
                    "Ubertip=给予10%的几率造成2倍的伤害。|n恢复3点属性。\r\n"
                    "Researchtip=选择英雄(|cffffcc00B|r)\r\n"
                    "Order=攻击\r\nButtonpos=3,1\r\nHotkey=B\r\n"
                    "Art=战舰.blp\r\n[AAxx]\r\nTip=王后与防御部队，船只可移动。\r\n").encode()
        expected = ("[A009]\r\nName=攻擊速度+130%（青銅炮）\r\n"
                    "Ubertip=給予10%的機率造成2倍的傷害。|n恢復3點屬性。\r\n"
                    "Researchtip=選擇英雄(|cffffcc00B|r)\r\n"
                    "Order=攻击\r\nButtonpos=3,1\r\nHotkey=B\r\n"
                    "Art=战舰.blp\r\n[AAxx]\r\nTip=王后與防禦部隊，船隻可移動。\r\n").encode()
        self.assertEqual(localize_legacy_ability_text(original), expected)
        self.assertEqual(localize_legacy_ability_text(expected), expected)


    def test_preserves_non_utf8_legacy_bytes_verbatim(self):
        from legacy_locale_hk import localize_legacy_ability_text
        raw=b"[A001]\r\nName=\xad" + "攻击".encode() + b"\r\nArt=\xff.blp\r\n"
        expected=b"[A001]\r\nName=\xad" + "攻擊".encode() + b"\r\nArt=\xff.blp\r\n"
        self.assertEqual(localize_legacy_ability_text(raw),expected)

    def test_ambiguous_names_and_meanings_remain_scoped(self):
        from legacy_locale_hk import localize_legacy_ability_text
        raw="Name=于將軍、王后、钟姓；锐利單位处于范围内持续10分钟。\r\n".encode()
        expected="Name=于將軍、王后、钟姓；銳利單位處於範圍內持續10分鐘。\r\n".encode()
        self.assertEqual(localize_legacy_ability_text(raw),expected)
        self.assertEqual(localize_legacy_ability_text(expected),expected)

    def test_beard_idiom_and_witnessed_name_use_natural_traditional_text(self):
        from legacy_locale_hk import localize_legacy_ability_text
        raw="Ubertip=巾帼不让须眉！李华梅必须攻击。|n胡须。\r\n".encode()
        expected="Ubertip=巾幗不讓鬚眉！李華梅必須攻擊。|n鬍鬚。\r\n".encode()
        self.assertEqual(localize_legacy_ability_text(raw),expected)
        self.assertEqual(localize_legacy_ability_text(expected),expected)

class OriginalItemLocaleTests(unittest.TestCase):
    def test_item_visible_fields_numeric_trade_code_and_native_metadata(self):
        from legacy_locale_hk import localize_legacy_item_text
        raw = ("[I001]\r\nName=12法国红酒\r\nTip=购买红酒\r\n"
               "Ubertip=葡萄酒，产自法国。\r\nDescription=藏寶圖里的商店。\r\n"
               "Art=战舰.blp\r\nHotkey=R\r\nButtonpos=3,1\r\n").encode()
        expected = ("[I001]\r\nName=12法國紅酒\r\nTip=購買紅酒\r\n"
                    "Ubertip=葡萄酒，產自法國。\r\nDescription=藏寶圖里的商店。\r\n"
                    "Art=战舰.blp\r\nHotkey=R\r\nButtonpos=3,1\r\n").encode()
        # Unwitnessed ambiguous 里 remains unchanged; trade number untouched.
        self.assertEqual(localize_legacy_item_text(raw),expected)
        self.assertEqual(localize_legacy_item_text(expected),expected)

    def test_item_ambiguous_names_and_description_fields(self):
        from legacy_locale_hk import localize_legacy_item_text
        raw = ("Name=干戚、于慎行、占卦師\n"
               "Description=云南府的锦衣卫、商店里、战斗、雇佣兵、制作、铜制、后装、十万余里。\n").encode()
        expected = ("Name=干戚、于慎行、占卦師\n"
                    "Description=雲南府的錦衣衛、商店裏、戰鬥、僱傭兵、製作、銅製、後裝、十萬余里。\n").encode()
        self.assertEqual(localize_legacy_item_text(raw),expected)

    def test_item_description_preserves_markup_and_invalid_bytes(self):
        from legacy_locale_hk import localize_legacy_item_text
        raw=b"Description=|cffffcc00" + "增加9点装甲、50%几率格挡20点伤害".encode() + b"|r|n\xad\r\nArt=\xff.blp\r\n"
        want=b"Description=|cffffcc00" + "增加9點裝甲、50%機率格擋20點傷害".encode() + b"|r|n\xad\r\nArt=\xff.blp\r\n"
        self.assertEqual(localize_legacy_item_text(raw),want)

    def test_scope_verifier_rejects_native_trade_id_and_non_display_changes(self):
        from legacy_locale_hk import localize_legacy_item_text, verify_item_profile_scope
        original = "Name=12红酒\nArt=红酒.blp\nDescription=恢复10点。|n".encode()
        translated = localize_legacy_item_text(original)
        self.assertEqual(verify_item_profile_scope(original, translated),2)
        for edited in (translated.replace(b"12",b"13"), translated.replace("红酒.blp".encode(),"紅酒.blp".encode()),
                       translated.replace(b"|n",b"|r")):
            with self.assertRaises(ValueError):
                verify_item_profile_scope(original,edited)


class ExtendedAbilityLocaleTests(unittest.TestCase):
    def test_second_witnessed_vocabulary_in_ability_display_fields_only(self):
        from legacy_locale_hk import localize_legacy_extended_ability_text, verify_item_profile_scope
        raw=("Name=萨满剑术　\r\nTip=攻击造成眩晕3秒，闪电链|n|cffffcc00X|r\r\n"
             "Researchubertip=铁锤和火枪，巾帼不让须眉。\r\n"
             "Description=萨满剑术\r\nOrder=剑\r\nArt=剑.blp\r\n").encode()
        expected=("Name=薩滿劍術　\r\nTip=攻擊造成眩暈3秒，閃電鏈|n|cffffcc00X|r\r\n"
                  "Researchubertip=鐵錘和火槍，巾幗不讓鬚眉。\r\n"
                  "Description=萨满剑术\r\nOrder=剑\r\nArt=剑.blp\r\n").encode()
        actual=localize_legacy_extended_ability_text(raw)
        self.assertEqual(actual,expected)
        self.assertEqual(localize_legacy_extended_ability_text(actual),actual)
        self.assertEqual(verify_item_profile_scope(raw,actual),3)

    def test_residual_witnessed_native_ability_names_and_item_balance(self):
        from legacy_locale_hk import (localize_legacy_extended_ability_text, localize_legacy_item_text,
                                      verify_item_profile_scope)
        raw = ("Name=英雄物品栏（2）\r\nTip=海啸、震慑、水手舱、震荡波、霜冻新星\r\n"
               "Ubertip=筚路蓝缕、力敌千钧、梯云纵、卧龙、火绳枪。\r\n"
               "Name=干戚、于慎行、王后、子曰云。\r\nOrder=海啸\r\nArt=嘲讽.blp\r\n").encode()
        expected = ("Name=英雄物品欄（2）\r\nTip=海嘯、震懾、水手艙、震蕩波、霜凍新星\r\n"
                    "Ubertip=篳路藍縷、力敵千鈞、梯雲縱、臥龍、火繩槍。\r\n"
                    "Name=干戚、于慎行、王后、子曰云。\r\nOrder=海啸\r\nArt=嘲讽.blp\r\n").encode()
        got = localize_legacy_extended_ability_text(raw)
        self.assertEqual(got, expected)
        self.assertEqual(localize_legacy_extended_ability_text(got), got)
        self.assertEqual(verify_item_profile_scope(raw, got), 3)
        self.assertEqual(localize_legacy_item_text("Name=查询余额\n".encode()), "Name=查詢餘額\n".encode())
