from pathlib import Path
import unittest

from jass_subset import run_functions
from original_yards import YARDS, bind_original_yard_sites, capture_original_yards

ROOT = Path(__file__).resolve().parents[1]


class OriginalYardRuntime(unittest.TestCase):
    def test_only_3_exact_original_placements_are_captured_without_duplicate_spawns(self):
        src = (b"function CreateBuildingsForPlayer7 takes nothing returns nothing\n"
               b"set u=CreateUnit(p,'h00Y',-6208.,-7680.,270.)\n"
               b"set u=CreateUnit(p,'h00Y',1216.,-8832.,270.)\nendfunction\n"
               b"function CreateNeutralPassiveBuildings takes nothing returns nothing\n"
               b"set gg_unit_h00Y_0660=CreateUnit(p,'h00Y',-320.,-7680.,270.)\nendfunction\n")
        captured = capture_original_yards(src)
        self.assertEqual(captured.count(b"CreateUnit"), 3)
        self.assertIn(b"270.)\nset WC3PocOriginalYard[1]=u", captured)
        with self.assertRaisesRegex(ValueError, "placement changed"):
            capture_original_yards(src.replace(b"-6208.", b"-6209."))
        generated = b"".join(b'    call WC3Poc_WorldPlace(%d, 3, 1.0, 2.0, 3.0, "Local shipyard")\n' % p
                             for p in (*YARDS, 4))
        bound = bind_original_yard_sites(generated)
        for port in YARDS:
            self.assertIn(b"    call WC3Poc_WorldAttachYard(%d)" % port, bound)
        self.assertIn(b"WC3Poc_WorldPlace(4, 3,", bound)
        self.assertEqual(bound.count(b"WC3Poc_WorldPlace("), 1)

    def test_open_from_actual_order_only_and_preserve_exact_actor(self):
        event = {"order": 1, "actor": "old hull", "target": "Ming yard", "in_service_range": True}
        opens, bank, markets = [], [], []
        registered = {"Ming yard":1,"outfitter":2,"quest contact":3,"wharf":4,"school":5,"muster":6,"council":7}
        def world_open(*args):
            if event["in_service_range"]:
                opens.append(args)
        g = {
            "GetPlayerId":int, "WC3PocCivicSelectionCount":{7:1}, "WC3PocCivicWoodActor":{7:"old hull"},
            "GetTriggerPlayer": lambda: 7, "GetTriggerUnit": lambda: event["actor"],
            "GetOrderTargetUnit": lambda: event["target"], "GetIssuedOrderId": lambda: event["order"],
            "OrderId": lambda _: 1, "WC3Poc_WorldSiteAt": lambda u: registered.get(u,0),
            "WC3Poc_WorldOpen": world_open,
            "WC3Poc_InspectOriginalBank": lambda *args: bank.append(args), "WC3PocWorldLive": True,
            "WC3Poc_InspectLegacyMarket": lambda *args: bool(args[-1] == "legacy market" and not markets.append(args)),
        }
        run_functions(g, [(ROOT / "src/world_services.j", "WC3Poc_WorldServiceOrder")])
        use=g["WC3Poc_WorldServiceOrder"]
        for target,index in registered.items():
            event["target"]=target
            use()
            self.assertEqual(opens[-1],(7,index,"old hull"))
        self.assertEqual(bank,[])
        for invalid in ({"order":2}, {"order":1,"actor":"new ship"}, {"actor":"old hull","target":None},
                        {"target":"quest contact","in_service_range":False}):
            event.update(invalid)
            use()
        self.assertEqual(len(opens),len(registered))
        event["in_service_range"]=True
        g["WC3PocCivicSelectionCount"][7]=2
        use()
        self.assertEqual(len(opens),len(registered))
        g["WC3PocCivicSelectionCount"][7]=1
        event["target"]="native bank"
        use()
        self.assertEqual(bank,[(7,"old hull","native bank")])
        if getattr(self, "packed_candidate", False):
            event["target"]="legacy market"
            use()
            self.assertEqual(markets,[(7,"old hull","legacy market")])
            self.assertEqual(bank,[(7,"old hull","native bank")])
        g["WC3PocWorldLive"]=False
        use()
        self.assertEqual(len(bank),1)

    def test_original_alliance_is_checked_at_use_and_yard_type_and_handle_are_exact(self):
        status = {"owner": 7, "life": 100, "ally": True, "type": "h00Y"}
        g = {
            "WC3PocOriginalYard": {1: "yard"}, "GetUnitTypeId": lambda _: status["type"],
            "GetWidgetLife": lambda _: status["life"], "GetOwningPlayer": lambda _: status["owner"],
            "IsUnitAlly": lambda *_: status["ally"], "Player": int, "PLAYER_NEUTRAL_PASSIVE": 27,
        }
        run_functions(g, [(ROOT / "src/ports.j", "WC3Poc_OriginalYardAccess")])
        use = g["WC3Poc_OriginalYardAccess"]
        self.assertTrue(use(0, 1, "yard"))
        self.assertFalse(use(0, 1, "other yard"))
        status["ally"] = False
        self.assertFalse(use(0, 1, "yard"))
        status["owner"] = 27
        self.assertTrue(use(0, 1, "yard"))
        status["type"] = "hfoo"
        self.assertFalse(use(0, 1, "yard"))
