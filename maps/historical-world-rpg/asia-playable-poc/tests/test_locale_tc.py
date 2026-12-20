import tempfile
import unittest
from pathlib import Path

from locale_tc import localize, read_catalog


class TitledMapLocaleTests(unittest.TestCase):
    def test_localization_changes_text_but_preserves_game_command_literals(self):
        src = b'''function Example takes nothing returns nothing
    if cmd == "-port" then
        call WC3Poc_Say(p, "Visit Guangzhou with -port.")
        call IssuePointOrder(u, "move", x, y)
    endif
    call TriggerRegisterPlayerChatEvent(t, p, "-port", false)
    // "This comment should be left alone."
endfunction
'''
        out, missing = localize(src, {"Visit Guangzhou with -port.": "到廣州後使用 -port。"})
        self.assertIn("到廣州後使用 -port。".encode(), out)
        self.assertIn(b'if cmd == "-port" then', out)
        self.assertIn(b'IssuePointOrder(u, "move", x, y)', out)
        self.assertEqual(missing, [])
        for key in ("-port", "move", "This comment should be left alone."):
            with self.subTest(key=key), self.assertRaises(ValueError):
                localize(src, {key: "不應替換"})

    def test_catalog_rejects_control_injection_and_untranslated_english(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "zh.json"
            for content in ('{"hello":"中文\\n兩行"}', '{"hello":"en"}',
                            '{"x":"繁體","x":"中文"}', '{"English | title":"中文標題"}'):
                with self.subTest(content=content), self.assertRaises(ValueError):
                    p.write_text(content)
                    read_catalog(p)

    def test_every_harbor_story_setup_choice_and_outcome_has_traditional_text(self):
        import json
        here = Path(__file__).resolve().parents[1]
        scenario = here / "scenario"
        translations = read_catalog(scenario / "zh-Hant-HK.json")
        data = json.loads((scenario / "ports.json").read_text())
        for story in data["stories"]:
            with self.subTest(story=story["id"]):
                self.assertIn(story["title"], translations)
                self.assertIn(story["brief"], translations)
                for route in story["routes"]:
                    self.assertIn(route["label"], translations)
                    self.assertIn(route["outcome"], translations)

    def test_condition_words_inside_player_facing_strings_are_not_code(self):
        source = b'    call WC3Poc_Say(p, "The cargo pays if it arrives.")\n'
        line = "貨物抵達後才可領賞。"
        result, missing = localize(source, {"The cargo pays if it arrives.": line})
        self.assertIn(line.encode(), result)
        self.assertEqual(missing, [])

    def test_freight_and_harbor_catalogs_have_traditional_text(self):
        import json
        scenario = Path(__file__).resolve().parents[1] / "scenario"
        translations = read_catalog(scenario / "zh-Hant-HK.json")
        for name, groups in (
            ("dispatches", {"dispatches": ("title", "brief")}),
            ("civic", {"ports": ("council", "work"), "research": ("title",)}),
            ("crew", {"recruits": ("name",)}),
            ("politics", {"factions": ("name", "title")}),
            ("faith", {"networks": ("name",)}),
        ):
            data = json.loads((scenario / f"{name}.json").read_text())
            for group, keys in groups.items():
                for record in data[group]:
                    for key in keys:
                        with self.subTest(catalog=name, field=key, name=record[key]):
                            self.assertTrue(record[key] in translations, record[key])

    def test_military_menus_and_status_leave_no_untranslated_player_text(self):
        here = Path(__file__).resolve().parents[1]
        translations = read_catalog(here / "scenario/zh-Hant-HK.json")
        from locale_tc import TOKEN
        for name in ("naval", "landwatch", "prize", "captives", "front"):
            source = (here / f"src/{name}.j").read_bytes()
            # Localize under the same rules without requiring keys from other modules.
            keys = set(TOKEN.findall(source.decode("ascii")))
            _, missing = localize(source, {k: v for k, v in translations.items() if k in keys})
            self.assertEqual(missing, [], name)

    def test_signposted_hulls_match_at_shipyard_at_sea_and_in_school(self):
        here = Path(__file__).resolve().parents[1]
        catalog = read_catalog(here / "scenario/zh-Hant-HK.json")
        for marker, canonical in (
            ("Ryukyu Signal Cutter", "琉球信號快艇"),
            ("Manila Provision Junk", "馬尼拉補給帆船"),
            ("Hangzhou Guardship", "杭州重型護航船"),
        ):
            matches = [(k, v) for k, v in catalog.items() if marker in k]
            self.assertGreaterEqual(len(matches), 4, marker)
            for key, value in matches:
                with self.subTest(key=key):
                    self.assertIn(canonical, value)
        self.assertIn("琉球信號快艇", catalog["Survey from the signal cutter"])
        self.assertNotIn(" -ship", catalog[
            "Also required for the Ryukyu Signal Cutter at the Ryukyu shipyard and the fast-sail fitting at merchant shipyards."])
        for sm in ("琉球訊號快艇", "琉球信號快船", "馬尼拉補給船", "杭州巡防艦"):
            self.assertFalse(any(sm in value for value in catalog.values()), sm)
