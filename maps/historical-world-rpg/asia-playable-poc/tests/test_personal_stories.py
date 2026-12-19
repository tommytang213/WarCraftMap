import json
import unittest
from pathlib import Path

from port_catalog import compile_personal_stories


HERE = Path(__file__).resolve().parents[1]


class PersonalStoryTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((HERE / "scenario/crew-stories.json").read_text())
        self.crews = json.loads((HERE / "scenario/crew.json").read_text())["recruits"]
        self.ports = json.loads((HERE / "scenario/ports.json").read_text())["ports"]
        self.src = (HERE / "src/crew_stories.j").read_bytes()

    def test_each_recruit_has_one_initialized_itinerary(self):
        output = compile_personal_stories(self.rows, self.src, self.crews, self.ports)
        self.assertEqual(output.count(b"    set WC3PocCrewPersonalTo["), len(self.crews))
        self.assertEqual(output.count(b"    set WC3PocCrewPersonalEnd["), len(self.crews))
        self.assertIn(b'WC3PocCrewPersonalTitle[4] = "Lanterns Over the Shoal"', output)

    def test_reject_duplicate_companion_and_same_or_unknown_destination(self):
        for change in ({"crew": 2}, {"destination": 1}, {"destination": 31}):
            with self.subTest(change=change):
                rows = [dict(self.rows[0], **change), *self.rows[1:]]
                with self.assertRaises(ValueError):
                    compile_personal_stories(rows, self.src, self.crews, self.ports)
