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
        self.assertIn(b"set WC3PocStoryCount = 38", result)
        for row in self.data["stories"]:
            for side, route in enumerate(row["routes"]):
                b = row["id"] * 2 + side
                for k, val in (("Destination", route["destination"]), ("Respect", route["reputation"])):
                    self.assertEqual(result.count(f"set WC3PocStory{k}[{b}] = {val}\n".encode()), 1)
        self.assertEqual(result.count(b"set WC3PocStoryOutcome["), 76)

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
        mutation(lambda d: d["stories"][0].update(rotation=4))
        mutation(lambda d: d["stories"][27]["routes"][0].update(impact={"kind": "offer", "good": 7}))
        mutation(lambda d: d["stories"][27]["routes"][0].update(impact={"kind": [], "good": 1}))
        mutation(lambda d: d["stories"][0].update(brief='injected"'))
        mutation(lambda d: d["stories"][0].update(brief='injected|r'))
        mutation(lambda d: d["stories"][0].update(brief='injected\\'))
        mutation(lambda d: d["stories"][0]["routes"].append({}))
        mutation(lambda d: d["stories"][0]["routes"][1].update(
            {k: v for k, v in d["stories"][0]["routes"][0].items() if type(v) is int}))
        with self.assertRaises(ValueError):
            compile_ports(self.data, self.src + PORT_MARKER)

    def test_story_notices_rotate_and_standard_stories_never_disappear(self):
        from jass_subset import run_functions
        s = {
            "WC3PocStoryRotation": {1: 0, 28: 2},
            "WC3PocStoryPort": {1: 1, 28: 1},
            "WC3PocStorySeed": 1, "WC3PocCouncilRounds": 0,
            "ModuloInteger": lambda x, n: x % n,
        }
        run_functions(s, [(HERE / "src/ports.j", "WC3Poc_StoryIsOffered")])
        offered = s["WC3Poc_StoryIsOffered"]
        for round_no in range(18):
            s["WC3PocCouncilRounds"] = round_no
            self.assertTrue(offered(1))
            self.assertEqual(offered(28), round_no % 9 < 3)
        s["WC3PocStorySeed"] = 2
        s["WC3PocCouncilRounds"] = 0
        self.assertFalse(offered(28))

    def test_shared_story_impact_applies_at_destination_once_across_players(self):
        from collections import defaultdict
        from jass_subset import run_functions
        fields = ("StoryImpactType StoryImpactGood StoryDestination StoryImpactSettled "
                  "OfferCap DemandCap MarketOffer MarketDemand PoliticalDefense GoodName")
        s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        s.update(IMinBJ=min, WC3Poc_Say=lambda *_: None)
        s["WC3PocStoryImpactType"].update({56: 1, 57: 2, 58: 3})
        s["WC3PocStoryImpactGood"].update({56: 1, 57: 4})
        s["WC3PocStoryDestination"].update({56: 2, 57: 3, 58: 4})
        s["WC3PocGoodName"].update({1: "Rice", 4: "Sailcloth"})
        s["WC3PocOfferCap"][33] = 5
        s["WC3PocMarketOffer"][33] = 5
        s["WC3PocPoliticalDefense"][4] = 6
        run_functions(s, [(HERE / "src/ports.j", "WC3Poc_StoryImpactText"),
                          (HERE / "src/ports.j", "WC3Poc_StoryApplyImpact")])
        apply = s["WC3Poc_StoryApplyImpact"]
        apply(0, 28, 56)
        apply(1, 28, 56)
        apply(1, 28, 57)
        apply(1, 29, 58)
        self.assertEqual(s["WC3PocOfferCap"][33], 6)
        self.assertEqual(s["WC3PocMarketOffer"][33], 6)
        self.assertEqual(s["WC3PocDemandCap"][52], 0)
        self.assertEqual(s["WC3PocPoliticalDefense"][4], 6)
