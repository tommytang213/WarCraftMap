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

    def test_fails_closed_on_missing_or_duplicate_research_text(self):
        from legacy_locale_hk import localize_legacy_upgrade_text
        b = self.fixture()
        with self.assertRaises(ValueError):
            localize_legacy_upgrade_text(b.replace(b"Ubertip=", b"Unknown=", 1))
        first_tip = b.splitlines(keepends=True)[2]
        with self.assertRaises(ValueError):
            localize_legacy_upgrade_text(b.replace(first_tip, first_tip * 2, 1))
