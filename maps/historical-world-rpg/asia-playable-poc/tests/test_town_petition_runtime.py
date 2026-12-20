from collections import defaultdict
from pathlib import Path
import unittest
import json

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/ports.j"


class TownPetitionTests(unittest.TestCase):
    def test_authored_offers_follow_actual_port_state_and_personal_completion(self):
        closed = set()
        g = dict(WC3PocTownPetitionFirst=217, WC3PocTownPetitionLast=222,
                 WC3PocStoryPort={217:1,218:1,219:1,220:2,221:2,222:2},
                 WC3PocStoryGateKind={n:18 for n in range(217,223)},
                 WC3PocStoryGateValue={217:2,218:1,219:1,220:4,221:1,222:3},
                 WC3PocStoryResult=defaultdict(int), WC3PocStorySeed=8,
                 WC3PocCouncilRounds=28, WC3PocPortCount=11,
                 WC3Poc_PoliticalTradeOpen=lambda p,port:(p,port) not in closed,
                 WC3PocPortRepairUntil=defaultdict(int,{1:30}),
                 WC3PocPiracyRiskUntil=defaultdict(int),
                 WC3PocMarketOffer=defaultdict(int,{17:9,33:1}),
                 Player=int, ModuloInteger=lambda a,b:a%b)
        run_functions(g,[(SRC,"WC3Poc_"+f) for f in ("TownPriority","TownPetitionChoice")])
        select=g["WC3Poc_TownPetitionChoice"]
        self.assertEqual(select(1,0),217)
        self.assertEqual(select(2,0),220)
        self.assertTrue(all(v == 0 for v in g["WC3PocStoryResult"].values()))
        g["WC3PocStoryResult"][217]=434
        self.assertIn(select(1,0),(218,219))
        self.assertEqual(select(1,1),217)
        g["WC3PocCouncilRounds"]=31
        self.assertIn(select(1,1),(218,219))
        self.assertNotEqual(select(1,1),217)
        g["WC3PocPiracyRiskUntil"][2]=52
        self.assertEqual(select(2,0),222)
        g["WC3PocPortRepairUntil"][2] = 55
        self.assertEqual(select(2,0),222)  # No reconstruction story, so raid appeal is next.
        g["WC3PocStoryResult"][222] = 444
        self.assertEqual(select(2,0),220)  # Completed raid appeal cannot hide active rice scarcity.
        closed.add((0,2))
        self.assertEqual(select(2,0),0)
        self.assertEqual(select(2,1),222)
        self.assertEqual(select(0,1),0)

    def test_live_catalog_has_quiet_and_urgent_offers_at_every_port(self):
        d=json.loads((SRC.parent.parent/"scenario/ports.json").read_text())
        petitions=[s for s in d["stories"] if s.get("gate",{}).get("kind")=="townPetition"]
        r, raid, stock = defaultdict(int), defaultdict(int), defaultdict(lambda:9)
        g=dict(WC3PocTownPetitionFirst=petitions[0]["id"], WC3PocTownPetitionLast=petitions[-1]["id"],
               WC3PocStoryPort={s["id"]:s["port"] for s in petitions},
               WC3PocStoryGateKind={s["id"]:18 for s in petitions},
               WC3PocStoryGateValue={s["id"]:s["gate"]["value"] for s in petitions},
               WC3PocStoryResult=defaultdict(int), WC3PocStorySeed=37, WC3PocCouncilRounds=91,
               WC3PocPortCount=len(d["ports"]), WC3Poc_PoliticalTradeOpen=lambda *_:True,
               WC3PocPortRepairUntil=r, WC3PocPiracyRiskUntil=raid, WC3PocMarketOffer=stock,
               Player=int, ModuloInteger=lambda a,b:a%b)
        run_functions(g,[(SRC,"WC3Poc_"+f) for f in ("TownPriority","TownPetitionChoice")])
        for port in d["ports"]:
            n=port["id"]
            select=g["WC3Poc_TownPetitionChoice"]
            with self.subTest(port=n):
                self.assertEqual(g["WC3PocStoryGateValue"][select(n,0)],1)
                urgent={s["gate"]["value"] for s in petitions if s["port"]==n}-{1}
                self.assertTrue(urgent)
                kind=min(urgent)
                if kind==2: r[n]=93
                if kind==3: raid[n]=93
                if kind==4: stock[n*16+1]=2
                self.assertEqual(g["WC3PocStoryGateValue"][select(n,0)],kind)
