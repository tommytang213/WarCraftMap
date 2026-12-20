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
