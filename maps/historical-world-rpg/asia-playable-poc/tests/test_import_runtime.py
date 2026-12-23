"""Exercise real market-movement logic; Warcraft movement is mocked."""
from pathlib import Path
from collections import defaultdict
import json
import unittest

from jass_subset import run_functions
from port_catalog import compile_imports

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "src" / "imports.j"


class ImportTrafficTests(unittest.TestCase):
    def setUp(self):
        fields = ("ImportSource ImportTarget ImportGood ImportInterval ImportFromFaction ImportToFaction "
                  "ImportExpires ImportLastDispatch ImportDelivered ImportLost ImportShip ImportEscortCaptain ImportEscortKey ImportEscortMiss ImportEscortSamples ImportEscortHull ImportThreat ImportThreatTried EscortAssignment ShipSelected Ship ShipClass PatrolPort PortRespect "
                  "PoliticalOwner PoliticalPressure PiracyRiskUntil CivilianSignalWatch CoastalWar MarketOffer OfferCap PortBerthX PortBerthY PortRoadsteadX PortRoadsteadY")
        self.s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        self.s["WC3PocImportShip"] = defaultdict(lambda: None)
        self.s["WC3PocImportThreat"] = defaultdict(lambda: None)
        for k, value in {
            "ImportSource": {1: 1}, "ImportTarget": {1: 9}, "ImportGood": {1: 1},
            "ImportInterval": {1: 7}, "MarketOffer": {17: 5, 145: 1}, "OfferCap": {145: 2},
            "PoliticalOwner": {1: 1, 9: 2}, "PortBerthX": {1: -1000.0, 9: 500.0},
        }.items():
            self.s["WC3Poc"+k].update(value)
        self.present, self.x, self.order, self.removes = False, -1000.0, True, 0
        self.escort_x=-1000.0
        self.escort_raw = 1
        self.escort_owner = 0
        self.at_berth = True
        self.changed = "escort"
        self.raider_life=330.0
        self.raider_spawns=0
        self.raider_removals=0
        self.raider_orders=[]
        self.s["WC3PocPortRoadsteadX"][1]=-1000.0
        self.paid=[]
        self.service=[]
        self.s["WC3PocShip"][1]="escort"
        self.s["WC3PocShipClass"][1]=2
        self.s["WC3PocShipSelected"][0]=1
        self.s["WC3PocImportCount"]=1
        self.s.update(
            WC3PocCouncilRounds=7, Player=int, PLAYER_NEUTRAL_PASSIVE=15, PLAYER_NEUTRAL_AGGRESSIVE=12, IMaxBJ=max, PATHING_TYPE_FLOATABILITY=0,
            GetUnitTypeId=lambda u: self.escort_raw if u == "escort" else 1 if self.present or u == "raider" else 0, GetOwningPlayer=lambda u: self.escort_owner if u == "escort" else 12 if u == "raider" else 15,
            GetTriggerUnit=lambda: self.changed, WC3Poc_OriginalShipAtBerth=lambda *_: self.at_berth,
            GetWidgetLife=lambda u: self.raider_life if u == "raider" else 100.0, IsUnitHidden=lambda _: False, IsUnitLoaded=lambda _: False,
            IsTerrainPathable=lambda *_: False, I2S=str, CreateUnit=self.create, RemoveUnit=self.remove,
            IssuePointOrder=lambda *_: self.order, SetUnitAcquireRange=lambda *_: None,
            BlzSetUnitName=lambda *_: None, GetUnitX=lambda u: self.escort_x if u == "escort" else self.x,
            GetUnitY=lambda _: 0, GetUnitCurrentOrder=lambda _: 0,
            WC3Poc_StoryCost=lambda *args: self.paid.append(args),
            WC3Poc_ConvoyService=lambda *args:self.service.append(args),
            IsPlayerEnemy=lambda *_: True, BlzSetUnitMaxHP=lambda *_: None,
            SetWidgetLife=lambda *_: None, BlzSetUnitBaseDamage=lambda *_: None,
            IssueTargetOrder=lambda *args: self.raider_orders.append(args) or True,
            WC3Poc_Say=lambda *_: None, WC3Poc_FindPortMatching=lambda p,u,n: n if p==0 else 0,
            WC3Poc_PoliticalTradeOpen=lambda *_: True,
        )
        run_functions(self.s, [(SRC.with_name("ports.j"), "WC3Poc_ConvoyRiskCutoff"), (SRC.with_name("naval.j"), "WC3Poc_OriginalWarship")])
        run_functions(self.s, [(SRC, "WC3Poc_" + n) for n in
                               ("ImportOpen", "ImportLive", "ImportClose", "ImportDelay", "ImportDelayLabel", "ImportSail", "ImportStep", "ImportEscortEnd", "ImportEscortNear", "ImportEscortValid", "ImportEscortJoin", "ImportEscortStep", "ImportEscortSettle", "ImportThreatClear", "ImportThreatStart", "ImportThreatBeaten", "ImportEscortLost")])
        self.step = self.s["WC3Poc_ImportStep"]
        self.sail = self.s["WC3Poc_ImportSail"]

    def create(self, p, *_):
        if p == 12:
            self.raider_spawns += 1
            return "raider"
        self.present = True
        return "convoy"

    def remove(self, u):
        if u == "raider":
            self.raider_removals += 1
            return
        self.present = False
        self.removes += 1

    def test_public_delay_reasons_match_real_launch_checks_without_reserving_stock(self):
        cases = [
            ("WC3PocCouncilRounds", None, 5, "2 rounds away"),
            ("WC3PocPoliticalPressure", 9, 5, "war or blockade"),
            ("WC3PocPiracyRiskUntil", 1, 13, "shipping risk"),
            ("WC3PocMarketOffer", 17, 2, "lacks surplus"),
            ("WC3PocMarketOffer", 145, 2, "market is full"),
            ("IsTerrainPathable", None, lambda *_: True, "berth unavailable"),
        ]
        for field, index, value, message in cases:
            with self.subTest(field=field,index=index):
                self.setUp()
                s = self.s
                if index is None:
                    s[field] = value
                else:
                    s[field][index] = value
                stock = dict(s["WC3PocMarketOffer"])
                self.assertIn(message, s["WC3Poc_ImportDelayLabel"](1))
                self.assertEqual(stock, s["WC3PocMarketOffer"])
                self.assertFalse(self.sail(1))
                self.assertEqual(stock, s["WC3PocMarketOffer"])
                self.assertFalse(self.present)
        self.setUp()
        self.assertIn("awaiting departure", self.s["WC3Poc_ImportDelayLabel"](1))
        self.assertTrue(self.sail(1))

    def test_only_exact_arriving_ship_adds_the_reserved_lot_and_never_twice(self):
        s = self.s
        self.assertTrue(self.sail(1))
        self.assertEqual((s["WC3PocMarketOffer"][17], s["WC3PocMarketOffer"][145]), (4, 1))
        self.step(1)
        self.assertEqual(s["WC3PocMarketOffer"][145], 1)
        self.x = 500.0
        s["WC3PocMarketOffer"][145] = 2
        self.step(1)  # Destination filled before arrival; ship waits.
        self.assertEqual(s["WC3PocImportDelivered"][1], 0)
        s["WC3PocMarketOffer"][145] = 1
        self.step(1)
        self.step(1)
        self.assertEqual(s["WC3PocMarketOffer"][145], 2)
        self.assertEqual((s["WC3PocImportDelivered"][1], self.removes), (1, 1))

    def test_embargo_border_change_or_failed_launch_never_creates_stock(self):
        s = self.s
        self.order = False
        self.assertFalse(self.sail(1))
        self.assertEqual(s["WC3PocMarketOffer"][17], 5)
        self.order = True
        self.assertTrue(self.sail(1))
        s["WC3PocPoliticalOwner"][9] = 3
        self.x = 500.0
        self.step(1)
        self.step(1)
        self.assertEqual(s["WC3PocMarketOffer"][145], 1)
        self.assertEqual((s["WC3PocImportLost"][1], s["WC3PocImportDelivered"][1]), (1, 0))

    def test_severe_risk_delays_departure_without_confiscating_a_lot(self):
        risk = self.s["WC3PocPiracyRiskUntil"]
        risk[9] = 13
        self.assertFalse(self.sail(1))
        self.assertEqual(self.s["WC3PocMarketOffer"][17], 5)
        self.s["WC3PocCouncilRounds"] = 8
        self.assertTrue(self.sail(1))
        risk[9] = 18  # A new raid does not erase cargo already on the water.
        self.x = 500.0
        self.step(1)
        self.assertEqual(self.s["WC3PocImportDelivered"][1], 1)
        self.assertEqual(self.s["WC3PocMarketOffer"][145], 2)

    def test_civil_signal_watch_changes_only_its_local_departure_cutoff(self):
        s=self.s
        risk=s["WC3PocPiracyRiskUntil"]
        risk[1]=s["WC3PocCouncilRounds"]+6
        self.assertFalse(self.sail(1))
        s["WC3PocCivilianSignalWatch"][1]=True
        risk[9]=s["WC3PocCouncilRounds"]+6
        self.assertFalse(self.sail(1))  # The other harbor is unchanged.
        risk[9]-=1
        s["WC3PocPoliticalPressure"][1]=5
        self.assertFalse(self.sail(1))  # Civil signals cannot lift a blockade.
        s["WC3PocPoliticalPressure"][1]=0
        risk[1]+=1
        self.assertFalse(self.sail(1))
        risk[1]-=1
        self.assertTrue(self.sail(1))
        self.assertEqual(s["WC3PocMarketOffer"][17],4)

    def test_a_local_sortie_does_not_touch_open_convoy_assignment(self):
        g = self.s
        self.assertTrue(self.sail(1))
        g["WC3PocPatrolPort"][0] = 1
        self.assertFalse(g["WC3Poc_ImportEscortJoin"](0, 0, 1))
        self.assertEqual(g["WC3PocImportEscortCaptain"][1], 0)
        self.assertEqual(g["WC3PocEscortAssignment"][0], 0)
        self.assertFalse(g["WC3PocImportEscortHull"][1])
        self.assertEqual(g["WC3PocImportShip"][1], "convoy")
        self.assertEqual(self.removes, 0)
        g["WC3PocPatrolPort"][0] = 0
        self.assertTrue(g["WC3Poc_ImportEscortJoin"](0, 0, 1))
        self.assertEqual(g["WC3PocImportEscortHull"][1], "escort")

    def test_expiry_is_single_terminal_event_even_if_arrived_at_full_berth(self):
        s = self.s
        self.assertTrue(self.sail(1))
        self.assertTrue(s["WC3Poc_ImportEscortJoin"](0, 0, 1))
        expires = s["WC3PocImportExpires"][1]
        self.step(1)
        s["WC3PocCouncilRounds"] = expires - 1
        self.x = self.escort_x = 500.0
        s["WC3PocMarketOffer"][145] = 2
        self.step(1)  # A full destination must not erase or pay the pending voyage.
        self.assertIsNotNone(s["WC3PocImportShip"][1])
        self.assertEqual(self.paid, [])
        s["WC3PocCouncilRounds"] = expires
        s["WC3PocMarketOffer"][145] = 1
        self.step(1)
        self.step(1)
        self.assertEqual(s["WC3PocMarketOffer"][145], 1)
        self.assertEqual(s["WC3PocMarketOffer"][17], 4)
        self.assertEqual((s["WC3PocImportLost"][1], s["WC3PocImportDelivered"][1]), (1, 0))
        self.assertEqual(s["WC3PocEscortAssignment"][0], 0)
        self.assertEqual(self.paid, [])
        self.assertEqual(self.removes, 1)

    def test_route_catalog_only_exports_a_real_surplus(self):
        market = json.loads((HERE / "scenario/markets.json").read_text())
        rows = json.loads((HERE / "scenario/imports.json").read_text())
        result = compile_imports(rows, SRC.read_bytes(), market)
        self.assertIn(b"WC3PocImportCount = 8", result)
        self.assertEqual({r[k] for r in rows for k in ("source","target")}, set(range(1,12)))
        for n, source, target, good in ((7,7,11,6),(8,11,7,4)):
            for field, value in (("Source",source),("Target",target),("Good",good)):
                self.assertIn(f"set WC3PocImport{field}[{n}] = {value}\n".encode(),result)
            self.assertIn(good,market["ports"][target-1]["demand"])
        rows[0]["good"] = 2
        with self.assertRaises(ValueError):
            compile_imports(rows, SRC.read_bytes(), market)

    def test_escort_paid_exactly_once_after_real_unload_only(self):
        g=self.s
        join=g["WC3Poc_ImportEscortJoin"]
        self.assertFalse(join(0,0,1))
        self.assertTrue(self.sail(1))
        self.assertTrue(join(0,0,1))
        self.assertFalse(join(0,0,1))
        self.step(1)
        self.assertFalse(self.paid)
        self.x=self.escort_x=500.0
        self.step(1)
        self.step(1)
        self.assertEqual(self.paid,[(0,-36,0)])
        self.assertEqual(self.service,[(0,1,"escort")])
        self.assertEqual(g["WC3PocPortRespect"][9],2)
        self.assertEqual(g["WC3PocMarketOffer"][145],2)
        self.assertEqual(g["WC3PocEscortAssignment"][0],0)

    def test_original_exact_armed_hull_earns_convoy_not_commissioned_xp(self):
        g=self.s
        g["WC3PocShip"][1]=None
        g["WC3PocShip"][7]="escort"
        g["WC3PocShipSelected"][0]=7
        join=g["WC3Poc_ImportEscortJoin"]
        self.assertTrue(self.sail(1))
        self.escort_raw="h003"
        self.assertFalse(join(0,0,1))
        self.escort_raw="h01S"
        self.at_berth=False
        self.assertFalse(join(0,0,1))
        self.at_berth=True
        self.assertTrue(join(0,0,1))
        self.step(1)
        self.x=self.escort_x=500
        self.step(1)
        self.step(1)
        self.assertEqual(self.paid,[(0,-36,0)])
        self.assertEqual(self.service,[])
        self.assertEqual(g["WC3PocPortRespect"][9],2)
        self.assertEqual(g["WC3PocMarketOffer"][145],2)
        self.assertEqual(g["WC3PocEscortAssignment"][0],0)

    def test_original_capture_and_recapture_between_ticks_never_earns_reward(self):
        g=self.s
        g["WC3PocShip"][1]=None
        g["WC3PocShip"][7]="escort"
        g["WC3PocShipSelected"][0]=7
        self.escort_raw="h01S"
        self.assertTrue(self.sail(1))
        self.assertTrue(g["WC3Poc_ImportEscortJoin"](0,0,1))
        self.changed="other"
        g["WC3Poc_ImportEscortLost"]()
        self.assertEqual(g["WC3PocEscortAssignment"][0],1)
        self.changed="escort"
        self.escort_owner=1
        g["WC3Poc_ImportEscortLost"]()
        self.assertEqual(g["WC3PocEscortAssignment"][0],0)
        self.escort_owner=0
        g["WC3Poc_ImportEscortLost"]()
        self.step(1)
        self.x=self.escort_x=500
        self.step(1)
        self.assertEqual(g["WC3PocMarketOffer"][145],2)
        self.assertEqual(self.paid,[])
        self.assertEqual(self.service,[])

    def test_lost_escort_and_missed_route_no_payout_but_valid_cargo_arrives(self):
        for failure in ("distance","replaced"):
            with self.subTest(failure=failure):
                self.setUp()
                g=self.s
                self.assertTrue(self.sail(1))
                self.assertTrue(g["WC3Poc_ImportEscortJoin"](0,0,1))
                if failure == "distance":
                    self.escort_x=-3000.0
                else:
                    g["WC3PocShip"][1]="substitute"
                for _ in range(3):
                    self.step(1)
                self.assertEqual(g["WC3PocEscortAssignment"][0],0)
                self.x=self.escort_x=500
                self.step(1)
                self.assertEqual(g["WC3PocMarketOffer"][145],2)
                self.assertEqual(self.paid,[])
                self.assertEqual(self.service,[])

    def test_elevated_risk_pursues_exact_escort_once_and_never_duplicates_cargo(self):
        for beaten in (False,True):
            with self.subTest(beaten=beaten):
                self.setUp()
                g=self.s
                g["WC3PocPiracyRiskUntil"][1]=11
                self.assertTrue(self.sail(1))
                self.assertTrue(g["WC3Poc_ImportEscortJoin"](0,0,1))
                for _ in range(4):
                    self.step(1)
                self.assertEqual((self.raider_spawns,self.raider_orders),(1,[("raider","attack","escort")]))
                if beaten:
                    self.raider_life=0
                self.x=self.escort_x=500
                self.step(1)
                self.step(1)
                self.assertEqual(g["WC3PocMarketOffer"][145],2)
                self.assertEqual(self.raider_removals,1)
                self.assertEqual(self.paid,[(0,-36,0)] if beaten else [])

    def test_escort_readiness_is_private_read_only_and_matches_settlement_distance(self):
        s = self.s
        lines = []
        s.update(WC3Poc_Say=lambda p,m:lines.append((p,m)), I2S=str, GetUnitName=str)
        run_functions(s, [(SRC, "WC3Poc_EscortReadiness")])
        report = s["WC3Poc_EscortReadiness"]
        self.assertTrue(self.sail(1))
        self.assertTrue(s["WC3Poc_ImportEscortJoin"](0,0,1))
        report(1,1,1)
        self.assertEqual(lines, [])
        self.escort_x = self.x + 600.0
        report(0,0,1)
        self.assertIn("needs to be closer", lines[-1][1])
        self.escort_x = self.x
        report(0,0,1)
        self.assertIn("2 checks", lines[-1][1])
        s["WC3PocImportEscortSamples"][1] = 2
        s["WC3PocImportThreat"][1] = "raider"
        report(0,0,1)
        self.assertIn("pursuer is still active", lines[-1][1])
        self.raider_life = 0.0
        report(0,0,1)
        self.assertIn("conditions met for now", lines[-1][1])
        s["WC3Poc_PoliticalTradeOpen"] = lambda p,port: port != 9
        report(0,0,1)
        self.assertIn("either endpoint is closed", lines[-1][1])
        self.assertEqual(s["WC3PocImportEscortSamples"][1],2)
        self.assertEqual(s["WC3PocEscortAssignment"][0],1)
        self.assertEqual(self.paid, [])

    def test_ryukyu_beacon_choice_opens_its_real_convoy_route_one_round_earlier(self):
        docs = json.loads((HERE/"scenario/ports.json").read_text())
        route = next(r for r in json.loads((HERE/"scenario/imports.json").read_text()) if r["source"]==6)
        story = docs["stories"][246]
        choice = story["routes"][0]
        self.assertEqual((story["id"], story["port"], choice["destination"], choice["impact"]["kind"]), (247,6,6,"pilotWatch"))
        s = self.s
        r, src, dst, good = (route[k] for k in ("id","source","target","good"))
        s["WC3PocImportSource"][r] = src
        s["WC3PocImportTarget"][r] = dst
        s["WC3PocImportGood"][r] = good
        s["WC3PocImportInterval"][r] = route["interval"]
        s["WC3PocCouncilRounds"] = 15
        s["WC3PocPoliticalOwner"].update({src:1,dst:2})
        s["WC3PocMarketOffer"][src*16+good] = 5
        s["WC3PocMarketOffer"][dst*16+good] = 1
        s["WC3PocOfferCap"][dst*16+good] = 2
        s["WC3PocPiracyRiskUntil"][src] = 21
        self.assertFalse(self.sail(r))
        b = story["id"] * 2
        s.update(GetPlayerId=int, IMinBJ=min, WC3PocStoryImpactType={b:6}, WC3PocStoryImpactGood={b:0},
                 WC3PocStoryDestination={b:src}, WC3PocStoryImpactSettled=defaultdict(bool),
                 WC3PocStoryWorldBranch={}, WC3PocStoryWorldPlayer={}, WC3PocGoodName={})
        run_functions(s,[(SRC.with_name("ports.j"),"WC3Poc_"+n) for n in ("StoryImpactText","StoryApplyImpact")])
        s["WC3Poc_StoryApplyImpact"](0, story["id"], b)
        self.assertFalse(s["WC3PocCivilianSignalWatch"][dst])
        s["WC3PocPiracyRiskUntil"][dst] = 21
        self.assertFalse(self.sail(r))
        s["WC3PocPiracyRiskUntil"][dst] = 20
        self.assertTrue(self.sail(r))
        self.assertEqual(s["WC3PocMarketOffer"][src*16+good],4)
