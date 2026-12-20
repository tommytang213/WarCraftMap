from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class WarehouseRuntimeTests(unittest.TestCase):
    def setUp(self):
        keys = ("WarehouseCount WarehouseGood WarehouseBasis WarehouseOrigin Cargo CargoUsed Carrier "
                "MerchantScore ResearchStage PortRespect StoryResult PortVisitor DispatchActive DispatchGood "
                "DispatchLots LotIllicit LotBasis LotOrigin Steward PoliticalPressure MarketOffer OfferCap")
        self.s = {f"WC3Poc{k}": defaultdict(int) for k in keys.split()}
        for key, value in {
            "Cargo": {1: 2}, "CargoUsed": {0: 2}, "Carrier": {0: "original"},
            "MerchantScore": {0: 6, 1: 6}, "PortVisitor": {0: "replacement", 1: "other"},
            "DispatchActive": {0: 1}, "DispatchGood": {1: 1}, "DispatchLots": {1: 1},
            "LotBasis": {32: 7, 33: 10}, "LotOrigin": {32: 4, 33: 5},
        }.items():
            self.s[f"WC3Poc{key}"].update(value)
        self.locations = {"original": (0, 1), "replacement": (0, 1), "other": (1, 1)}
        self.access = True
        self.s.update(GetPlayerId=int, WC3Poc_HoldCapacity=lambda *_: 12, WC3PocPortCount=11, WC3PocMarketGoods=6,
                      IMinBJ=min, IMaxBJ=max, I2S=str, WC3Poc_Say=lambda *_: None,
                      WC3Poc_PoliticalTradeOpen=lambda *_: self.access,
                      WC3Poc_FindPortMatching=lambda p, u, port: port if self.locations.get(u) == (p, port) else 0)
        routines = {"warehouse": ("WarehouseRow", "WarehouseAccess", "WarehouseRemove", "WarehouseKindCount", "WarehouseSpend", "WarehouseDeposit", "WarehouseWithdraw", "WarehouseDonate"),
                    "merchant": ("LotBase", "LotAdd", "LotUseRange")}
        self.s["WC3PocMerchantRoutes"] = {}
        self.s["LoadInteger"] = lambda db, owner, route: db.get((owner, route), 0)
        self.s["SaveInteger"] = lambda db, owner, route, n: db.update({(owner, route):n})
        run_functions(self.s, [(SRC / (file + ".j"), "WC3Poc_" + n)
                               for file, names in routines.items() for n in names])
        self.deposit = self.s["WC3Poc_WarehouseDeposit"]
        self.withdraw = self.s["WC3Poc_WarehouseWithdraw"]

    def test_rice_receipt_unlocks_only_earned_captain_warehouse_and_respects_closed_ports(self):
        s = self.s
        s["WC3PocMerchantScore"].clear()
        access = s["WC3Poc_WarehouseAccess"]
        self.assertFalse(access(0, 0, 2))
        s["WC3PocStoryResult"][215] = 430
        self.assertTrue(access(0, 0, 2))
        self.assertFalse(access(0, 0, 3))
        self.assertFalse(access(1, 1, 2))
        s["WC3PocStoryResult"][256 + 215] = 431
        self.assertTrue(access(1, 1, 3))
        self.assertFalse(access(1, 1, 2))
        self.access = False
        self.assertFalse(access(1, 1, 3))

    def test_reserved_original_is_untouched_and_deposited_lot_preserves_basis(self):
        s = self.s
        self.assertTrue(self.deposit(0, 1, 1))
        self.assertFalse(self.deposit(0, 1, 1))
        self.assertEqual((s["WC3PocLotBasis"][32], s["WC3PocLotOrigin"][32]), (7, 4))
        self.assertEqual((s["WC3PocWarehouseBasis"][8], s["WC3PocWarehouseOrigin"][8]), (10, 5))
        self.assertFalse(self.withdraw(1, 1, 1))
        self.assertFalse(self.withdraw(0, 2, 1))
        self.assertTrue(self.withdraw(0, 1, 1))
        self.assertEqual(s["WC3PocCargoUsed"][0], 2)
        self.assertEqual(s["WC3PocCarrier"][0], "original")
        self.assertEqual((s["WC3PocLotBasis"][33], s["WC3PocLotOrigin"][33]), (10, 5))

    def test_cannot_move_contraband_or_trade_through_wrong_or_blocked_port(self):
        s = self.s
        s["WC3PocLotIllicit"][33] = True
        self.assertFalse(self.deposit(0, 1, 1))
        s["WC3PocLotIllicit"][33] = False
        self.locations["original"] = (0, 2)
        self.assertFalse(self.deposit(0, 1, 1))
        self.locations["original"] = (0, 1)
        self.assertTrue(self.deposit(0, 1, 1))
        self.access = False
        self.assertFalse(self.withdraw(0, 1, 1))
        self.assertEqual(s["WC3PocWarehouseCount"][1], 1)

    def test_new_exact_carrier_can_retrieve_after_old_cargo_is_lost(self):
        s = self.s
        self.assertTrue(self.deposit(0, 1, 1))
        s["WC3PocCargoUsed"][0] = s["WC3PocCargo"][1] = 0
        s["WC3PocCarrier"][0] = None
        s["WC3PocDispatchActive"][0] = 0
        self.assertTrue(self.withdraw(0, 1, 1))
        self.assertFalse(self.withdraw(0, 1, 1))
        self.assertEqual(s["WC3PocCarrier"][0], "replacement")
        self.assertEqual((s["WC3PocLotBasis"][32], s["WC3PocLotOrigin"][32]), (10, 5))

    def test_warehouse_and_carrier_caps_do_not_move_a_lot(self):
        s = self.s
        s["WC3PocWarehouseCount"][1] = 8
        self.assertFalse(self.deposit(0, 1, 1))
        s["WC3PocWarehouseCount"][1] = 0
        self.assertTrue(self.deposit(0, 1, 1))
        s["WC3PocCargoUsed"][0] = 12
        self.assertFalse(self.withdraw(0, 1, 1))
        self.assertEqual(s["WC3PocWarehouseCount"][1], 1)

    def test_granary_uses_one_local_bill_and_only_increases_reserve_capacity_after_construction(self):
        s=self.s
        paid=[]
        s.update(WC3PocCivicGood={1:1,2:2}, WC3PocCivicLevel={1:1,2:1}, WC3PocSteward={1:1,2:1},
                 WC3PocGranaryReady=defaultdict(int), WC3PocGranaryStorage=defaultdict(int), WC3PocPoliticalDefense={1:4}, WC3PocCouncilRounds=4,
                 WC3PocPoliticalPressure=defaultdict(int), WC3PocPortRepairUntil=defaultdict(int),
                 WC3Poc_StoryCost=lambda p,g,l:paid.append((p,g,l)) or True)
        s["WC3PocResearchStage"][0]=1
        s["WC3PocWarehouseCount"].update({1:4,2:2})
        s["WC3PocWarehouseGood"].update({8:6,9:1,10:6,11:4,16:6,17:6})
        s["WC3PocWarehouseBasis"].update({8:15,9:4,10:16,11:9})
        s["WC3PocWarehouseOrigin"].update({8:2,9:5,10:2,11:7})
        run_functions(s, [(SRC / "civic.j","WC3Poc_CivicGranary"),
                          (SRC / "civic.j","WC3Poc_CivicGranaryOpen"), (SRC / "garrison.j","WC3Poc_ReserveCap")])
        build=s["WC3Poc_CivicGranary"]
        cap=s["WC3Poc_ReserveCap"]
        build(0,0,2)
        self.access=False
        build(0,0,1)
        self.assertEqual(paid, [])
        self.access=True
        self.assertEqual(cap(1),3)
        build(0,0,1)
        build(0,0,1)
        self.assertEqual(paid,[(0,50,0)])
        self.assertEqual(s["WC3PocWarehouseCount"][1],2)
        self.assertEqual(s["WC3PocWarehouseCount"][2],2)
        self.assertEqual([(s["WC3PocWarehouseGood"][x],s["WC3PocWarehouseBasis"][x],s["WC3PocWarehouseOrigin"][x]) for x in (8,9)],[(1,4,5),(4,9,7)])
        self.assertEqual(cap(1),3)
        open_granary = s["WC3Poc_CivicGranaryOpen"]
        s["WC3PocOfferCap"][17] = 10
        s["WC3PocMarketOffer"][17] = 7
        open_granary(1)
        self.assertEqual(s["WC3PocOfferCap"][17], 10)
        s["WC3PocCouncilRounds"]=6
        s["WC3PocSteward"][1]=2  # Infrastructure remains with the port.
        s["WC3PocPortRepairUntil"][1]=8
        self.assertEqual(cap(1),4)
        open_granary(1)
        self.assertEqual(s["WC3PocOfferCap"][17], 10)
        s["WC3PocCouncilRounds"]=8
        s["WC3PocPoliticalPressure"][1]=5
        open_granary(1)
        self.assertEqual(s["WC3PocOfferCap"][17], 10)
        s["WC3PocPoliticalPressure"][1]=0
        open_granary(1)
        open_granary(1)
        self.assertEqual(s["WC3PocGranaryStorage"][1], 2)
        self.assertEqual(s["WC3PocOfferCap"][17], 12)
        self.assertEqual(s["WC3PocMarketOffer"][17], 7)
        self.assertEqual(paid,[(0,50,0)])

    def test_public_rice_donation_uses_private_stock_and_no_bond_or_reward(self):
        s = self.s
        s["WC3PocMarketOffer"][17] = 2
        s["WC3PocOfferCap"][17] = 3
        self.assertTrue(self.deposit(0, 1, 1))
        donate = s["WC3Poc_WarehouseDonate"]
        self.assertFalse(donate(0, 1))
        s["WC3PocSteward"][1] = 1
        s["WC3PocPoliticalPressure"][1] = 5
        self.assertFalse(donate(0, 1))
        s["WC3PocPoliticalPressure"][1] = 0
        self.access = False
        self.assertFalse(donate(0, 1))
        self.access = True
        self.assertFalse(donate(1, 1))
        s["WC3PocMarketOffer"][17] = 3
        self.assertFalse(donate(0, 1))
        s["WC3PocMarketOffer"][17] = 2
        self.assertEqual(s["WC3PocWarehouseCount"][1], 1)
        self.assertTrue(donate(0, 1))
        self.assertFalse(donate(0, 1))
        self.assertEqual(s["WC3PocMarketOffer"][17], 3)
        self.assertEqual(s["WC3PocWarehouseCount"][1], 0)
        self.assertEqual(s["WC3PocMerchantScore"][0], 6)
        self.assertEqual(s["WC3PocPortRespect"][1], 0)
        self.assertEqual((s["WC3PocCargo"][1],s["WC3PocLotBasis"][32]), (1,7))

    def test_batch_commands_preserve_bonded_prefix_and_report_partial_movement(self):
        s = self.s
        messages = []
        command = ["-warehouse store 1 8"]
        s.update(
            GetTriggerPlayer=lambda: 0, GetEventPlayerChatString=lambda: command[0],
            WC3Poc_MarketPort=lambda p: 1, WC3PocPortName={1: "Quay"},
            WC3PocGoodName={1: "Rice"}, StringLength=len,
            S2I=lambda x: int(x) if x.isdecimal() else 0, SubString=lambda x, a, b: x[a:b],
            WC3Poc_Say=lambda p, msg: messages.append(msg),
        )
        s["WC3Poc_ExchangeChat"] = lambda *_: False
        run_functions(s, [(SRC / "warehouse.j", "WC3Poc_WarehouseBatch"), (SRC / "exchange.j", "WC3Poc_WarehouseChat")])
        s["WC3PocCargo"][1] = s["WC3PocCargoUsed"][0] = 4
        s["WC3PocLotBasis"].update({34: 11, 35: 12})
        s["WC3PocLotOrigin"].update({34: 6, 35: 7})
        s["WC3PocLotIllicit"][35] = True
        chat = s["WC3Poc_WarehouseChat"]
        chat()
        self.assertIn("Moved 2/8 lots of Rice", messages[-1])
        self.assertEqual(s["WC3PocCargoUsed"][0], 2)
        self.assertEqual(s["WC3PocCarrier"][0], "original")
        self.assertEqual([s["WC3PocLotBasis"][n] for n in (32, 33)], [7, 12])
        self.assertTrue(s["WC3PocLotIllicit"][33])
        self.assertEqual([s["WC3PocWarehouseOrigin"][n] for n in (8, 9)], [5, 6])

        for invalid in ("-warehouse take 1 9", "-warehouse take 1 0", "-warehouse take 1 88"):
            command[0] = invalid
            chat()
            self.assertEqual(s["WC3PocWarehouseCount"][1], 2)
        command[0] = "-warehouse take 1 2"
        s["WC3Poc_HoldCapacity"] = lambda *args: 3
        chat()
        self.assertIn("Moved 1/2 lots of Rice", messages[-1])
        self.assertEqual(s["WC3PocWarehouseCount"][1], 1)
        self.assertEqual(s["WC3PocLotOrigin"][34], 5)
        s["WC3Poc_HoldCapacity"] = lambda *args: 12
        command[0] = "-warehouse take 1"
        chat()
        self.assertIn("Moved 1/1 lots of Rice", messages[-1])
        self.assertEqual(s["WC3PocLotOrigin"][35], 6)

    def test_exchange_routes_real_quanzhou_stock_and_money_without_carrier(self):
        s = self.s
        port, k, buyer, row = 2, 34, 1, 18
        for field in ("ExchangeSteward", "ExchangeUntil", "PortRepairUntil", "CivicLevel", "CivicCredits", "MarketDemand"):
            s["WC3Poc"+field] = defaultdict(int)
        s["WC3PocSteward"][port], s["WC3PocResearchStage"][0] = 1, 1
        s["WC3PocCivicLevel"][port], s["WC3PocCivicCredits"][port] = 2, 24
        s["WC3PocCouncilRounds"] = 8
        s["WC3PocMarketOffer"][k], s["WC3PocMarketDemand"][k] = 2, 1
        gold, locals_, duty, bid, levies = [20, 20], [2,2], [1], [7], []
        def pay(actor, bill, _):
            if gold[actor] < bill:
                return False
            gold[actor] -= bill
            return True
        s.update(Player=int, WC3Poc_LocalPort=lambda p:locals_[p],
                 WC3Poc_OfficeOnDuty=lambda _:duty[0], WC3Poc_StoryCost=pay,
                 WC3Poc_BuyPrice=lambda *args:10, WC3Poc_Bid=lambda *args:bid[0],
                 WC3Poc_CommonwealthTradeRevenue=lambda *args:levies.append(args),
                 StringLength=len, SubString=lambda val,a,b:val[a:b], S2I=lambda v:int(v) if v.isdecimal() else 0)
        run_functions(s, [(SRC / "exchange.j", "WC3Poc_"+name) for name in
                          ("ExchangeActive","ExchangeCommission","ExchangeDeal","ExchangeChat")])
        open_, deal, chat = (s["WC3Poc_"+n] for n in ("ExchangeCommission","ExchangeDeal","ExchangeChat"))
        self.assertFalse(open_(1,port))
        self.assertFalse(deal(buyer,port,2,True))
        self.assertTrue(chat(0,"-warehouse exchange open"))
        self.assertFalse(open_(0,port))
        self.assertEqual((s["WC3PocCivicCredits"][port], s["WC3PocExchangeUntil"][port]), (0,18))
        self.assertTrue(chat(buyer,"-warehouse exchange buy 2"))
        self.assertEqual((gold[buyer],s["WC3PocMarketOffer"][k],s["WC3PocWarehouseBasis"][row*8],s["WC3PocWarehouseOrigin"][row*8]), (9,1,11,2))
        self.assertEqual(levies, [(buyer,port,10)])
        self.assertFalse(deal(buyer,port,2,True))  # insufficient funds
        self.assertEqual((s["WC3PocWarehouseCount"][row],s["WC3PocMarketOffer"][k]), (1,1))
        self.assertFalse(deal(0,port,2,False))  # another owner's warehouse
        bid[0] = 1
        self.assertFalse(deal(buyer,port,2,False))  # decline the fee-only offer
        bid[0] = 7
        locals_[1] = 8
        self.assertFalse(deal(buyer,port,2,False))
        locals_[1] = 2
        duty[0] = 0
        self.assertFalse(deal(buyer,port,2,False))
        duty[0] = 1
        s["WC3PocPoliticalPressure"][port] = 5
        self.assertFalse(deal(buyer,port,2,False))
        s["WC3PocPoliticalPressure"][port] = 0
        self.assertTrue(chat(buyer,"-warehouse exchange sell 2"))
        self.assertEqual((gold[buyer],s["WC3PocMarketDemand"][k],s["WC3PocWarehouseCount"][row]), (15,0,0))
        self.assertFalse(deal(buyer,port,2,False))
        self.assertEqual((s["WC3PocCargoUsed"][0],s["WC3PocCargoUsed"][1],s["WC3PocMerchantScore"][1]), (2,0,6))
        s["WC3PocCouncilRounds"] = 18
        self.assertFalse(deal(buyer,port,2,True))
        s["WC3PocCivicCredits"][port] = 24
        self.assertTrue(open_(0,port))
        s["WC3PocSteward"][port] = 2
        self.assertFalse(deal(buyer,port,2,True))
