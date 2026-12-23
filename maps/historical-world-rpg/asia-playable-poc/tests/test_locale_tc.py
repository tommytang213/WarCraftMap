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

    def test_in_world_guidance_does_not_require_typed_commands(self):
        scenario = Path(__file__).resolve().parents[1]/"scenario"
        translations = read_catalog(scenario/"zh-Hant-HK.json")
        examples={
            "No harbor market in range. Use -market cargo for totals or -market manifest for lot records.":"船隻",
            "Use -market notes N to compare your recorded bids for good N.":"碼頭",
            "This harbor isn't charted yet. Visit it and use -chart visit followed by its number.":"海圖",
            "Move a unit close to a harbor landing to see local stories. -port journal records closed stories.":"聯絡人",
            "-ship use <number> selects a commissioned ship. Refit at its yard: -ship hull / rig / drill / repair. -ship patrol starts an escort fight.":"船廠",
        }
        for source, location in examples.items():
            self.assertIn(location, translations[source])
            self.assertNotRegex(translations[source], r"(?<![A-Za-z0-9])-[a-z]{2,20}\b")

    def test_only_explicit_solo_diagnostic_help_keeps_command_text(self):
        scenario = Path(__file__).resolve().parents[1]/"scenario"
        import re
        for name in ("zh-Hant-HK.json", "satchel-world-zh-Hant-HK.json",
                     "harbor-gear-zh-Hant-HK.json", "legacy-market-zh-Hant-HK.json"):
            translations = read_catalog(scenario/name)
            remaining = {key for key,value in translations.items()
                         if re.search(r"(?<![A-Za-z0-9])-[a-z]{2,20}\b",value)}
            expected = {"Solo recovery: -god on or -god off. It affects damage only and resets on load."} if name=="zh-Hant-HK.json" else set()
            self.assertEqual(remaining,expected,name)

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

    def test_cutter_circuit_controls_are_localized_and_do_not_teach_commands(self):
        from locale_tc import TOKEN

        here = Path(__file__).resolve().parents[1]
        catalog = read_catalog(here / "scenario/zh-Hant-HK.json")
        expected = {
            "Survey from the signal cutter": ("琉球信號快艇", "沿岸測繪"),
            "Mark the next survey berth": ("標記", "泊位"),
            "Record arrival at the survey berth": ("記錄抵達", "泊位"),
            "Survey Tayouan (gold / lumber): ": ("大員", "金／木"),
            "Survey Manila (gold / lumber): ": ("馬尼拉", "金／木"),
            "Survey Nagasaki and Quanzhou (gold / lumber): ": ("長崎", "泉州", "金／木"),
            "Close an unfinished coastal survey": ("未完成", "沿岸測繪"),
            "Confirm abandonment without refund": ("放棄", "不設退款"),
        }
        sources = [(here / f"src/{name}.j").read_bytes()
                   for name in ("panel", "world_services")]
        for english, labels in expected.items():
            with self.subTest(english=english):
                starts = [source for source in sources if b'"' + english.encode() + b'"' in source]
                self.assertTrue(starts, "catalog entry is no longer wired to a player control")
                for source in starts:
                    keys = set(TOKEN.findall(source.decode("ascii")))
                    result, _ = localize(source, {k: v for k, v in catalog.items() if k in keys})
                    self.assertIn(b'"' + catalog[english].encode() + b'"', result)
                    self.assertNotIn(b'"' + english.encode() + b'"', result)
                for label in labels:
                    self.assertIn(label, catalog[english])
                self.assertNotRegex(catalog[english], r"-(?:chart|route|ship)\b")


class PackedOpeningLocaleTests(unittest.TestCase):
    def test_starting_controls_require_translation_in_their_own_handlers(self):
        from verify_private_candidate import verify_opening_locale
        locale = {
            "Moor at the marked berth, then select the wharf to inspect local freight.":"泊位",
            "Bring your captain to the marked contact for local work.":"聯絡人",
            "Hull condition ":"船身狀況 ",
            "This ship has no freight on its manifest.":"沒有登記貨物",
            "Guangzhou's ship berth is marked. Open Local stories once you arrive.":"靠泊後找聯絡人",
            "Take a land unit to the marked approach, then open Local stories.":"登岸後找聯絡人",
            ". Open Local stories to track or finish it.":"找聯絡人交差",
            ". Open Freight offers to mark or deliver it.":"到碼頭交貨",
        }
        def handler(name, *labels):
            return (f"function WC3Poc_{name} takes nothing returns nothing\n" +
                    "".join(f'    call Show("{label}")\n' for label in labels) +
                    "endfunction\n").encode()
        a,b,c,d,e,f,g,h = locale.values()
        guides = handler("RouteStartingHarbor",e,f)+handler("NextAction",g,h)
        script = (handler("StarterSailingLead",a) + handler("StarterCaptainLead",b)
                  + handler("WorldHullReport",c,d) + guides)
        self.assertEqual(verify_opening_locale(script,locale),8)
        wrong = (handler("StarterSailingLead",a,b) + handler("StarterCaptainLead",a)
                 + handler("WorldHullReport",c,d) + guides)
        with self.assertRaisesRegex(ValueError, "StarterCaptainLead"):
            verify_opening_locale(wrong,locale)
        untranslated = handler("WorldHullReport",c,d,"Hull condition ")
        with self.assertRaisesRegex(ValueError, "WorldHullReport"):
            verify_opening_locale(script.replace(handler("WorldHullReport",c,d),untranslated),locale)
        with self.assertRaisesRegex(ValueError, "NextAction"):
            verify_opening_locale(script.replace(handler("NextAction",g,h),
                handler("NextAction",g,"請開啟主選單交貨。")),locale)

    def test_starting_guidance_points_to_real_people_and_owned_ship_controls(self):
        import json
        from pathlib import Path
        data = json.loads((Path(__file__).resolve().parents[1]/"scenario/zh-Hant-HK.json").read_text())
        for source, expected in (
            ("Guangzhou's ship berth is marked. Open Local stories once you arrive.", ("靠泊","選取港口聯絡人")),
            (". Open Local stories to track or finish it.", ("當初接下委託的人","聯絡人交差")),
            (". Open Ship registry, then Naval orders to mark it.", ("選取接下護航的船隻","該船的海上任務")),
            (". Open Freight offers to mark or deliver it.", ("原有貨船到碼頭","辦理交貨")),
        ):
            with self.subTest(source=source):
                self.assertTrue(all(fragment in data[source] for fragment in expected))
