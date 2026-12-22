from pathlib import Path
import unittest

from jass_subset import run_functions
from original_captain import ABILITY_DATA, ABILITY_FUNC, BOOK_ABILITIES, ALT_BOOK_ABILITIES, extend_captain_logbook

ROOT = Path(__file__).resolve().parents[1]
CAPTAIN_SCRIPT = ROOT/"src/inventory_view.j"
DATA = (b'ID;PWXL;N;E\nB;X87;Y3;D0\nC;X1;Y1;K"alias"\n'
        b'C;X1;Y2;K"A03Z"\nC;X2;K"Aspb"\nC;X16;K"' + BOOK_ABILITIES +
        b'"\nC;X18;K12\nC;X19;K12\nC;X20;K"spellbook"\n'
        b'C;X1;Y3;K"A07O"\nC;X2;K"Aspb"\nC;X16;K"' + ALT_BOOK_ABILITIES + b'"\nC;X20;K"spellbook"\nE')
PROFILE = ("[A03Z]\nName=Old logbook\nButtonpos=2,1\nTip=航海日志(|cffffcc00C|r)\nUbertip=Old\n"
           "[A07O]\nName=Other original captain\nButtonpos=2,1\nTip=航海日志(|cffffcc00C|r)\nUbertip=Old").encode()


class OriginalCaptainAction(unittest.TestCase):
    def test_captain_logbook_keeps_its_existing_6_actions_and_adds_a_native_action(self):
        members = extend_captain_logbook(DATA, PROFILE)
        slk, profiles = members[ABILITY_DATA], members[ABILITY_FUNC]
        self.assertIn(BOOK_ABILITIES + b',ZQ01"', slk)
        self.assertIn(ALT_BOOK_ABILITIES + b',ZQ01"', slk)
        self.assertIn(b'C;X1;Y4;K"ZQ01"\nC;X2;K"ANcl"', slk)
        self.assertEqual(profiles.count("Tip=航海日誌與行裝".encode()), 2)
        self.assertEqual(profiles.count(b"Buttonpos=2,1"), 2)
        self.assertIn(b"\n[ZQ01]\n", profiles)
        self.assertEqual(slk.count(b'C;X20;K"spellbook"'), 2)
        with self.assertRaisesRegex(ValueError, "already exists"):
            extend_captain_logbook(slk, profiles)
        with self.assertRaisesRegex(ValueError, "book witness"):
            extend_captain_logbook(DATA.replace(b"A03F", b"AAAA"), PROFILE)

    def test_native_cast_opens_only_selected_original_captains_existing_inventory(self):
        state = {"player": 0, "actor": "own captain", "selected": "own captain", "id": "ZQ01", "type": "H00U", "ability": 0}
        views = []
        env = {
            "GetTriggerPlayer":lambda:state["player"], "GetTriggerUnit":lambda:state["actor"],
            "GetSpellAbilityId":lambda:state["id"], "GetUnitTypeId":lambda u:state["type"] if u in ("own captain", "other captain") else "hbot",
            "GetUnitAbilityLevel":lambda u, a: state["ability"] if a == "ZQ01" and u == state["actor"] else 0,
            "WC3Poc_InvSelectedHero":lambda p:state["selected"] if p==0 else None,
            "WC3Poc_InvViewOpen":views.append,
        }
        run_functions(env, [(CAPTAIN_SCRIPT, "WC3Poc_OriginalCaptainAction")])
        press = env["WC3Poc_OriginalCaptainAction"]
        press()
        state["type"] = "H001"
        press()
        for invalid in ({"actor":"other captain"}, {"actor":"own captain","id":"A03F"}, {"id":"ZQ01","selected":None},
                        {"actor":"ship","selected":"ship"}, {"player":1,"actor":"own captain","selected":"own captain"}):
            state.update(invalid)
            press()
        self.assertEqual(views, [0, 0])
        if getattr(self, "packed_candidate", False):
            state.update(player=0, actor="hired captain", selected="hired captain", ability=1, id="ZQ01")
            press()
            state["selected"] = "own captain"
            press()
            state.update(selected="hired captain", ability=0)
            press()
            self.assertEqual(views, [0, 0, 0])

    def test_packed_command_witness_rejects_shadowing_and_wrong_order_modes(self):
        import struct
        from original_captain import verify_starter_actions
        existing = b"o005 h003".split()
        fields = b"uabi" + struct.pack("<I", 3) + b"A029,A008,S000,Slo3,Sdro\0"
        units = struct.pack("<III", 2, 0, len(existing)) + b"".join(
            b"odes" + raw + struct.pack("<I", 1) + fields + raw for raw in existing)
        old_command_ids = sorted(set(BOOK_ABILITIES.split(b",") + ALT_BOOK_ABILITIES.split(b",")) |
                                 {b"A029", b"A008", b"S000", b"Slo3", b"Sdro"})
        profile = PROFILE + b"\n" + b"".join(b"[" + a + b"]\nButtonpos=0,0\n" for a in old_command_ids)
        members = extend_captain_logbook(DATA, profile)
        slk, profile = members[ABILITY_DATA], members[ABILITY_FUNC]
        self.assertEqual(verify_starter_actions(slk, profile, units)["checkedNativeActionDefinitions"], 2)
        with self.assertRaisesRegex(ValueError, "no-target order"):
            verify_starter_actions(slk.replace(b'C;X21;K"channel"', b'C;X21;K"unload"', 1), profile, units)
        with self.assertRaisesRegex(ValueError, "cover an inherited logbook"):
            verify_starter_actions(slk, profile.replace(b"[A03L]\nButtonpos=0,0", b"[A03L]\nButtonpos=3,1"), units)
        with self.assertRaisesRegex(ValueError, "cover an inherited ship"):
            verify_starter_actions(slk, profile.replace(b"[Sdro]\nButtonpos=0,0", b"[Sdro]\nButtonpos=3,2"), units)
