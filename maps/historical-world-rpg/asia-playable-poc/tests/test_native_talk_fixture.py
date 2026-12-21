from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1]


class NativeTalkFixture(unittest.TestCase):
    def setUp(self):
        self.event = dict(seller="contact", buyer="captain", item="talk")
        self.freight = []
        self.removed = []
        self.opened = []
        self.env = dict(
            GetSellingUnit=lambda: self.event["seller"],
            GetBuyingUnit=lambda: self.event["buyer"],
            GetSoldItem=lambda: self.event["item"],
            GetItemTypeId=lambda token: {"talk":"ZQTK","freight":"ZQFR"}.get(token,"gold"),
            RemoveItem=self.removed.append,
            WC3PocWorldLive=True, WC3PocWorldRole={1: 1, 2: 2}, WC3PocWorldQuest=1, WC3PocWorldWharf=2,
            WC3PocWorldPort={2:1}, WC3PocWorldName={2:"Wharf"},
            WC3PocCargoUsed=defaultdict(int), WC3PocCarrier=defaultdict(lambda:None),
            WC3Poc_WorldSiteAt=lambda u: {"contact": 1, "wharf": 2}.get(u, 0),
            UNIT_TYPE_HERO="hero", IsUnitType=lambda u, t: u != "ship" and t == "hero",
            GetOwningPlayer=lambda u: 12 if u == "foreign" else (1 if u == "computer" else 0),
            GetPlayerId=int, GetPlayerController=lambda p: int(p == 0),
            MAP_CONTROL_USER=1, GetPlayerSlotState=lambda p: 1, PLAYER_SLOT_STATE_PLAYING=1,
            WC3Poc_WorldOpen=self.world_open,
            WC3Poc_UsesBerth=lambda u:u in ("ship","other ship"),
            WC3Poc_WorldActorAllowed=lambda p,s,u:u=="ship",
            WC3Poc_WorldAction=lambda *a:self.freight.append(a) or True,
        )
        for field in ("ContextSite ContextActor BoundSite BoundActor BoundVessel BoundCompany LastLocation LastRole LastContact").split():
            self.env["WC3PocWorld"+field]={}
        path = ROOT / "src/world_native_contacts.j"
        run_functions(self.env, [(path, "WC3Poc_NativeService" + n) for n in ("Command", "Sale")])
        self.sale = self.env["WC3Poc_NativeServiceSale"]

    def world_open(self, p, site, visitor):
        self.opened.append((p, site, visitor))
        return visitor == "captain"

    def test_live_sale_uses_exact_customer_even_if_the_other_captain_would_be_valid(self):
        self.sale()
        self.event["buyer"] = "second captain"
        self.sale()
        self.assertEqual(self.removed, ["talk", "talk"])
        self.assertEqual(self.opened, [(0, 1, "captain"), (0, 1, "second captain")])
        self.assertFalse(self.env["WC3Poc_NativeServiceCommand"]("contact", "second captain", "talk"))

    def test_unrelated_sales_stay_untouched_and_invalid_entries_never_open(self):
        self.event["item"] = "regular commodity"
        self.sale()
        self.assertEqual(self.removed, [])
        command = self.env["WC3Poc_NativeServiceCommand"]
        for site, visitor in (("yard", "captain"), ("gone", "captain"), ("contact", None),
                              ("contact", "ship"), ("contact", "computer"), ("contact", "foreign")):
            self.assertFalse(command(site, visitor, "talk"))
        self.env["WC3PocWorldLive"] = False
        self.assertFalse(command("contact", "captain", "talk"))
        self.assertEqual(len(self.removed), 7)
        self.assertEqual(self.opened, [])

    def test_wharf_routes_to_freight_directly_for_exact_docked_carrier(self):
        command = self.env["WC3Poc_NativeServiceCommand"]
        for site, visitor in (("contact","ship"), ("wharf","captain"), ("wharf","other ship")):
            self.assertFalse(command(site,visitor,"freight"))
        self.env["WC3PocCargoUsed"][0] = 2
        self.env["WC3PocCarrier"][0] = "other ship"
        self.assertFalse(command("wharf","ship","freight"))
        self.assertEqual(self.freight,[])
        self.assertEqual(self.env["WC3PocWorldBoundActor"],{})
        self.env["WC3PocCarrier"][0] = "ship"
        self.assertTrue(command("wharf","ship","freight"))
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[(0,0,3)])
        self.assertEqual(self.env["WC3PocWorldBoundActor"],{0:"ship"})
        self.assertEqual(self.env["WC3PocWorldContextSite"],{0:2})
        self.assertEqual(self.removed,["freight"]*5)

    def test_fixture_does_not_open_unwired_or_nonmatching_shop(self):
        events = []
        state = {"shop":False, "stock":False, "listener":False}
        self.env["WC3PocWorldPort"] = {1:1, 2:1}
        self.env.update(
            UnitAddAbility=lambda site,abi:events.append(("add",site,abi)) or state[{"Aneu":"shop","Apit":"stock"}[abi]],
            UnitRemoveAbility=lambda *a:events.append(("remove",*a)),
            WC3Poc_NativeServiceListener=lambda site:events.append(("listener",site)) or state["listener"],
            PauseUnit=lambda *a:events.append(("pause",*a)),
            AddItemToStock=lambda *a:events.append(("stock",*a)),
        )
        run_functions(self.env, [(ROOT/"src/world_native_contacts.j","WC3Poc_NativeServiceSetup")])
        setup = self.env["WC3Poc_NativeServiceSetup"]
        setup(None,"ZQTK")
        setup("wharf","ZQTK")
        self.env["WC3PocWorldPort"][2] = 6
        setup("wharf","ZQFR")
        self.assertEqual(events,[])
        self.env["WC3PocWorldPort"][2] = 1
        setup("wharf","ZQFR")
        self.assertEqual(events,[("add","wharf","Aneu")])
        events.clear()
        state["shop"] = True
        setup("wharf","ZQFR")
        self.assertEqual(events[-1],("remove","wharf","Aneu"))
        self.assertEqual(len(events),3)
        events.clear()
        state["stock"] = True
        setup("wharf","ZQFR")
        self.assertEqual(events[-3:],[("listener","wharf"),("remove","wharf","Apit"),("remove","wharf","Aneu")])
        self.assertEqual(len(events),5)
        events.clear()
        state["listener"] = True
        setup("wharf","ZQFR")
        self.assertEqual(events[-3:],[("listener","wharf"),("pause","wharf",False),("stock","wharf","ZQFR",1,1)])

    def test_fixture_is_not_registered_or_stocked_in_current_candidate(self):
        self.assertNotIn("world_native_contacts.j", (ROOT / "build.py").read_text())
        for src in (ROOT / "src").glob("*.j"):
            if src.name != "world_native_contacts.j":
                self.assertNotIn("'ZQTK'", src.read_text())
                self.assertNotIn("'ZQFR'", src.read_text())


class NativeTalkStockTests(unittest.TestCase):
    def test_private_object_is_free_and_leaves_existing_definitions_unchanged(self):
        import struct
        from native_talk_fixture import add_service_tokens, FIELDS, TOKEN
        original = struct.pack("<III", 2, 0, 1) + b"pheaIxyz" + struct.pack("<I", 0)
        result = add_service_tokens(original)
        self.assertEqual(result[:8], original[:8])
        self.assertEqual(result[8:12], struct.pack("<I", 3))
        self.assertEqual(result[12:len(original)], original[12:])
        self.assertEqual(result[len(original):len(original)+8], b"phea" + TOKEN)
        for field in (b"igol", b"ilum", b"ipaw", b"isel", b"idro"):
            self.assertEqual(FIELDS[field], 0)
            self.assertIn(field + struct.pack("<II", 0, 0) + TOKEN, result)
        self.assertEqual(FIELDS[b"iabi"], "")
        self.assertEqual(FIELDS[b"ipow"], 1)
        with self.assertRaisesRegex(ValueError, "collision"):
            add_service_tokens(result)

    def test_private_script_instruments_only_first_port_quest_contact(self):
        from native_talk_fixture import fixture_script
        minimal = (b"function WC3Poc_WorldRoute takes nothing returns nothing\n"
                   b"                set WC3PocQuestNpcUnit[port] = contact\n            endif")
        patched = fixture_script(minimal)
        self.assertEqual(patched.count(b"call WC3Poc_NativeServiceSetup(contact, 'ZQTK')"), 1)
        self.assertIn(b"if port == 1 then\n                    call WC3Poc_NativeServiceSetup(contact, 'ZQTK')", patched)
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
        from native_talk_fixture import fence_legacy_item_triggers, GEAR_IDS, SUPPLY_IDS, TOKENS
        from satchel_event_audit import fixture_guard
        ids = GEAR_IDS + SUPPLY_IDS
        manipulated = fixture_guard(ids, b"GetManipulatedItem")
        sold = fixture_guard(ids, b"GetSoldItem")
        script = (manipulated + b"original pickup, drop or ledger action\n") * 23
        script += (sold + b"original trade or investment action\n") * 3
        edited = fence_legacy_item_triggers(script)
        self.assertEqual(edited.count(fixture_guard(ids + TOKENS, b"GetManipulatedItem")), 23)
        self.assertEqual(edited.count(fixture_guard(ids + TOKENS, b"GetSoldItem")), 3)
        self.assertEqual(edited.count(b"original pickup, drop or ledger action"), 23)
        self.assertEqual(edited.count(b"original trade or investment action"), 3)
        with self.assertRaisesRegex(ValueError, "guard count changed"):
            fence_legacy_item_triggers(script + sold)
