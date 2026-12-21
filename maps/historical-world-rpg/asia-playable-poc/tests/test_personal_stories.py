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


class PersonalVoyageExperience(unittest.TestCase):
    def test_one_settlement_awards_native_xp_to_the_exact_companion(self):
        from collections import defaultdict
        from jass_subset import run_functions
        locations = {"pilot": 1, "witness": 2}
        awards, coins, notices = [], [], []
        native_xp = {"pilot": 900, "witness": 300}
        phase = defaultdict(int)

        def award(hero, value, show):
            awards.append((hero, value, show))
            self.assertEqual(phase[1], 2)
            native_xp[hero] += min(value, 200)  # Engine may apply less near the cap.

        g = dict(WC3PocCrewCount=4, WC3PocCrewPort={1:1}, WC3PocCrewPersonalTo={1:2},
                 WC3PocCrewUnit={1:"pilot",9:"witness"}, WC3PocCrewPersonal=phase,
                 WC3PocCrewPersonalTitle={1:"title"}, WC3PocCrewPersonalBrief={1:"brief"},
                 WC3PocCrewPersonalEnd={1:"voyage complete"}, WC3PocPortName={1:"home",2:"destination"},
                 WC3PocCrewTrust=defaultdict(int), WC3PocCrewOath=defaultdict(bool),
                 WC3Poc_CrewAlive=lambda *_:True, IsUnitType=lambda *_:True, UNIT_TYPE_HERO=1,
                 WC3Poc_CrewBondCredit=lambda *_:None, WC3Poc_CrewBondApply=lambda *_:None,
                 WC3Poc_FindPortMatching=lambda p,u,port:port if locations[u]==port else 0,
                 WC3Poc_StoryCost=lambda p,g,w:coins.append((p,g,w)), WC3Poc_Say=lambda p,msg:notices.append((p,msg)),
                 GetPlayerId=int, GetHeroXP=native_xp.__getitem__, AddHeroXP=award,
                 GetHeroProperName=str, I2S=str)
        run_functions(g, [(HERE/"src"/"crew_stories.j","WC3Poc_CrewPersonalAction")])
        action=g["WC3Poc_CrewPersonalAction"]
        action(0,1,1,1)
        action(0,1,1,2)
        action(1,1,1,2)
        self.assertEqual((awards,coins,phase[1]),([],[],1))
        locations["pilot"]=2
        action(0,1,1,2)
        action(0,1,1,2)
        self.assertEqual(awards,[("pilot",400,False)])
        self.assertEqual(coins,[(0,-45,0)])
        self.assertEqual(native_xp,{"pilot":1100,"witness":300})
        self.assertIn((0,"pilot | Voyage experience earned: 200"),notices)
