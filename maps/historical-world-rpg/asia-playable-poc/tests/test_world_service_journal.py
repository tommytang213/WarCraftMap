from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/world_services.j"


class JournalWorldSeparation(unittest.TestCase):
    def test_physical_location_owns_relocated_actions(self):
        state = {"owner_near": True, "role": 2, "port": 1, "rank_port": 1}
        calls = []
        def capture(name):
            return lambda *args: calls.append((name, *args))
        ports, roles = {1: 1}, {1: 2}
        env = dict(
            WC3PocWorldContextSite={0: 1}, WC3PocWorldContextActor={0: "hero"},
            WC3PocWorldPort=ports, WC3PocWorldRole=roles, WC3PocWorldWharf=2,
            WC3PocWorldYard=3, WC3PocWorldCouncil=4, WC3PocCargoUsed={0: 0},
            WC3PocCarrier={0: None}, WC3PocPreferredCarrier={0: None},
            WC3PocCivicSchool=defaultdict(int), WC3PocBranchStudyCount=1,
            WC3PocBranchStudyPort={1: 3},
            WC3Poc_WorldActorAllowed=lambda p, site, actor: state["owner_near"] and p == 0 and actor == "hero" and site == 1,
            WC3Poc_LocalPort=lambda _p:state["port"], WC3Poc_OriginalSponsor=lambda _i:7,
            WC3Poc_CountryCommendationPort=lambda *_:state["rank_port"],
            WC3Poc_RecordsShow=capture("commendation"), WC3Poc_LedgerShow=capture("starter"),
            WC3Poc_AccessoryShow=capture("relic"), WC3Poc_ResearchMenuShow=capture("school"),
            WC3Poc_MarketMenuShow=capture("market"), WC3Poc_FreightMenuShow=capture("freight"),
            WC3Poc_WarehouseMenuShow=capture("storage"), WC3Poc_ChartMenuShow=capture("chart"),
            WC3Poc_DockShow=capture("dock"), WC3Poc_WorldDockVessel=lambda *_:False,
            WC3Poc_UsesBerth=lambda _:False, WC3Poc_CouncilMenuShow=capture("council"),
            WC3Poc_DiplomacyShow=capture("diplomacy"), WC3Poc_CrewMenuShow=capture("crew"),
            WC3Poc_CompanyMenuShow=capture("companies"), WC3Poc_FaithMenuShow=capture("faith"),
        )
        run_functions(env, [(SRC, "WC3Poc_WorldHasSchool"), (SRC, "WC3Poc_WorldAction")])
        act = env["WC3Poc_WorldAction"]
        self.assertTrue(act(0, 0, 14))
        self.assertTrue(act(0, 0, 15))
        self.assertEqual([call[0] for call in calls], ["relic", "starter"])
        state["owner_near"] = False
        self.assertFalse(act(0, 0, 15))
        state["owner_near"] = True
        self.assertFalse(act(1, 0, 15))
        roles[1] = 4
        self.assertFalse(act(0, 0, 12))
        self.assertTrue(act(0, 0, 14))
        ports[1] = state["port"] = 3
        self.assertFalse(act(0, 0, 14))
        self.assertTrue(act(0, 0, 12))
        self.assertEqual([call[0] for call in calls], ["relic", "starter", "commendation", "school"])
