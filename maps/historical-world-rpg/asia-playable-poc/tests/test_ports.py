import copy
import json
import unittest
from pathlib import Path

from port_catalog import PORT_MARKER, compile_ports


HERE = Path(__file__).resolve().parents[1]


class PortCatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "scenario/ports.json").read_text())
        self.src = (HERE / "src/ports.j").read_bytes()

    def test_all_authored_branches_are_emitted_with_distinct_indices(self):
        result = compile_ports(self.data, self.src)
        self.assertNotIn(PORT_MARKER, result)
        self.assertIn(b"set WC3PocPortCount = 11", result)
        self.assertIn(b"set WC3PocStoryCount = 27", result)
        for row in self.data["stories"]:
            for side, route in enumerate(row["routes"]):
                b = row["id"] * 2 + side
                for k, val in (("Destination", route["destination"]), ("Respect", route["reputation"])):
                    self.assertEqual(result.count(f"set WC3PocStory{k}[{b}] = {val}\n".encode()), 1)
        self.assertEqual(result.count(b"set WC3PocStoryOutcome["), 54)

    def test_bad_data_rejected(self):
        def mutation(change):
            altered = copy.deepcopy(self.data)
            change(altered)
            with self.assertRaises(ValueError):
                compile_ports(altered, self.src)
        mutation(lambda d: d["ports"][0].update(x=True))
        mutation(lambda d: d["ports"][0].update(berthX=True))
        mutation(lambda d: d["ports"][0].update(roadsteadX=d["ports"][0]["berthX"],
                                               roadsteadY=d["ports"][0]["berthY"]))
        mutation(lambda d: d["stories"][0]["routes"][0].update(destination=12))
        mutation(lambda d: d["stories"][0]["routes"][0].update(rewardGold=-1))
        mutation(lambda d: d["stories"][0].update(brief='injected"'))
        mutation(lambda d: d["stories"][0].update(brief='injected|r'))
        mutation(lambda d: d["stories"][0].update(brief='injected\\'))
        mutation(lambda d: d["stories"][0]["routes"].append({}))
        mutation(lambda d: d["stories"][0]["routes"][1].update(
            {k: v for k, v in d["stories"][0]["routes"][0].items() if type(v) is int}))
        with self.assertRaises(ValueError):
            compile_ports(self.data, self.src + PORT_MARKER)
