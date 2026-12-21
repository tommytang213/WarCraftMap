from pathlib import Path
import re
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class StoryResultCapacity(unittest.TestCase):
    def test_old_indices_stay_stable_and_new_indices_do_not_alias_any_player(self):
        env = run_functions({}, [(SRC/"ports.j", "WC3Poc_StoryResultIndex")])
        key = env["WC3Poc_StoryResultIndex"]
        all_indices = set()
        for player in range(12):
            for story in range(1, 512):
                index = key(player, story)
                if story < 256:
                    self.assertEqual(index, player * 256 + story)
                else:
                    self.assertGreaterEqual(index, 3072)
                self.assertLess(index, 8192)
                self.assertNotIn(index, all_indices)
                all_indices.add(index)
        self.assertEqual(len(all_indices), 12 * 511)

    def test_fixed_legacy_witnesses_are_below_the_extension_boundary(self):
        for path in SRC.glob("*.j"):
            for index in re.findall(r"WC3PocStoryResult\[([^\]\n]+)\]", path.read_text()):
                if index.startswith("WC3Poc_StoryResultIndex("):
                    continue
                match = re.fullmatch(r"i \* 256 \+ (\d+)", index)
                self.assertIsNotNone(match, (path.name, index))
                self.assertLess(int(match[1]), 256, (path.name, index))

    def test_catalog_accepts_upper_bound_and_a_sequel_crossing_the_old_boundary(self):
        from copy import deepcopy
        import json
        from port_catalog import compile_ports
        data = json.loads((SRC.parent/"scenario/ports.json").read_text())
        milestones = [r["id"] for r in json.loads((SRC.parent/"scenario/chronicle.json").read_text())]
        template = (SRC/"ports.j").read_bytes()
        for story_id in range(len(data["stories"])+1, 513):
            story = deepcopy(data["stories"][0])
            story.update(id=story_id, title=f"Capacity test {story_id}")
            story.pop("gate", None)
            for side, route in enumerate(story["routes"]):
                route["outcome"] = f"Capacity test outcome {story_id}, side {side}."
                route.pop("impact", None)
            if story_id == 511:
                story["port"] = data["stories"][509]["routes"][1]["destination"]
                story["gate"] = {"kind":"priorStory", "value":{"story":510,"side":1}}
            data["stories"].append(story)
        with self.assertRaisesRegex(ValueError, "invalid story count"):
            compile_ports(data, template, milestones)
        data["stories"].pop()
        result = compile_ports(data, template, milestones)
        self.assertIn(b"set WC3PocStoryCount = 511", result)
        self.assertIn(b"set WC3PocStoryGateValue[511] = 1021", result)
        self.assertIn(b"set WC3PocStoryOutcome[1023]", result)
