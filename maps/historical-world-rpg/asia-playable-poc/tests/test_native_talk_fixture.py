from pathlib import Path
import unittest

from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1]


class NativeTalkFixture(unittest.TestCase):
    def setUp(self):
        self.event = dict(seller="contact", buyer="captain", item="talk")
        self.removed = []
        self.opened = []
        self.env = dict(
            GetSellingUnit=lambda: self.event["seller"],
            GetBuyingUnit=lambda: self.event["buyer"],
            GetSoldItem=lambda: self.event["item"],
            GetItemTypeId=lambda token: "ZQTK" if token == "talk" else "gold",
            RemoveItem=self.removed.append,
            WC3PocWorldLive=True, WC3PocWorldRole={1: 1, 2: 2}, WC3PocWorldQuest=1,
            WC3Poc_WorldSiteAt=lambda u: {"contact": 1, "yard": 2}.get(u, 0),
            UNIT_TYPE_HERO="hero", IsUnitType=lambda u, t: u != "ship" and t == "hero",
            GetOwningPlayer=lambda u: 12 if u == "foreign" else (1 if u == "computer" else 0),
            GetPlayerId=int, GetPlayerController=lambda p: int(p == 0),
            MAP_CONTROL_USER=1, GetPlayerSlotState=lambda p: 1, PLAYER_SLOT_STATE_PLAYING=1,
            WC3Poc_WorldOpen=self.world_open,
        )
        path = ROOT / "src/world_native_contacts.j"
        run_functions(self.env, [(path, "WC3Poc_NativeTalk" + n) for n in ("Command", "Sale")])
        self.sale = self.env["WC3Poc_NativeTalkSale"]

    def world_open(self, p, site, visitor):
        self.opened.append((p, site, visitor))
        return visitor == "captain"

    def test_live_sale_uses_exact_customer_even_if_the_other_captain_would_be_valid(self):
        self.sale()
        self.event["buyer"] = "second captain"
        self.sale()
        self.assertEqual(self.removed, ["talk", "talk"])
        self.assertEqual(self.opened, [(0, 1, "captain"), (0, 1, "second captain")])
        self.assertFalse(self.env["WC3Poc_NativeTalkCommand"]("contact", "second captain", "talk"))

    def test_unrelated_sales_stay_untouched_and_invalid_entries_never_open(self):
        self.event["item"] = "regular commodity"
        self.sale()
        self.assertEqual(self.removed, [])
        command = self.env["WC3Poc_NativeTalkCommand"]
        for site, visitor in (("yard", "captain"), ("gone", "captain"), ("contact", None),
                              ("contact", "ship"), ("contact", "computer"), ("contact", "foreign")):
            self.assertFalse(command(site, visitor, "talk"))
        self.env["WC3PocWorldLive"] = False
        self.assertFalse(command("contact", "captain", "talk"))
        self.assertEqual(len(self.removed), 7)
        self.assertEqual(self.opened, [])

    def test_fixture_is_not_registered_or_stocked_in_current_candidate(self):
        self.assertNotIn("world_native_contacts.j", (ROOT / "build.py").read_text())
        for src in (ROOT / "src").glob("*.j"):
            if src.name != "world_native_contacts.j":
                self.assertNotIn("'ZQTK'", src.read_text())


class NativeTalkStockTests(unittest.TestCase):
    def test_private_object_is_free_and_leaves_existing_definitions_unchanged(self):
        import struct
        from native_talk_fixture import add_talk_token, FIELDS, TOKEN
        original = struct.pack("<III", 2, 0, 1) + b"pheaIxyz" + struct.pack("<I", 0)
        result = add_talk_token(original)
        self.assertEqual(result[:8], original[:8])
        self.assertEqual(result[8:12], struct.pack("<I", 2))
        self.assertEqual(result[12:len(original)], original[12:])
        self.assertEqual(result[len(original):len(original)+8], b"phea" + TOKEN)
        for field in (b"igol", b"ilum", b"ipaw", b"isel", b"idro"):
            self.assertEqual(FIELDS[field], 0)
            self.assertIn(field + struct.pack("<II", 0, 0) + TOKEN, result)
        self.assertEqual(FIELDS[b"iabi"], "")
        self.assertEqual(FIELDS[b"ipow"], 1)
        with self.assertRaisesRegex(ValueError, "collision"):
            add_talk_token(result)

    def test_private_script_instruments_only_first_port_quest_contact(self):
        from native_talk_fixture import fixture_script
        minimal = (b"function WC3Poc_WorldDockVessel takes unit u returns nothing\n"
                   b"                set WC3PocQuestNpcUnit[port] = contact\n")
        patched = fixture_script(minimal)
        self.assertEqual(patched.count(b"call WC3Poc_NativeTalkSetup(contact)"), 1)
        self.assertIn(b"if port == 1 then\n                    call WC3Poc_NativeTalkSetup(contact)", patched)
        self.assertIn(b"TriggerRegisterUnitEvent(sold, contact, EVENT_UNIT_SELL_ITEM)", patched)
        self.assertNotIn(b"TriggerRegisterAnyUnitEvent", patched)

    def test_non_fixture_filename_or_unpinned_source_is_rejected(self):
        import tempfile
        from native_talk_fixture import build_fixture
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            base = folder / "stale.w3x"
            base.write_bytes(b"x")
            with self.assertRaisesRegex(ValueError, "filename"):
                build_fixture(base, folder / "map.w3x", "0" * 64)
            with self.assertRaisesRegex(ValueError, "baseline"):
                build_fixture(base, folder / "map.native-talk-fixture.w3x", "0" * 64)
            self.assertEqual(list(folder.iterdir()), [base])

    def test_legacy_pickup_and_sale_actions_cannot_treat_talk_as_an_item(self):
        from native_talk_fixture import fence_legacy_item_triggers, GEAR_IDS, SUPPLY_IDS, TOKEN
        from satchel_event_audit import fixture_guard
        ids = GEAR_IDS + SUPPLY_IDS
        manipulated = fixture_guard(ids, b"GetManipulatedItem")
        sold = fixture_guard(ids, b"GetSoldItem")
        script = (manipulated + b"original pickup, drop or ledger action\n") * 23
        script += (sold + b"original trade or investment action\n") * 3
        edited = fence_legacy_item_triggers(script)
        self.assertEqual(edited.count(fixture_guard(ids + (TOKEN,), b"GetManipulatedItem")), 23)
        self.assertEqual(edited.count(fixture_guard(ids + (TOKEN,), b"GetSoldItem")), 3)
        self.assertEqual(edited.count(b"original pickup, drop or ledger action"), 23)
        self.assertEqual(edited.count(b"original trade or investment action"), 3)
        with self.assertRaisesRegex(ValueError, "guard count changed"):
            fence_legacy_item_triggers(script + sold)
