from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src"


class MerchantRuntimeTests(unittest.TestCase):
    def setUp(self):
        fields = (
            "LotBasis LotOrigin LotIllicit PirateInfamy PiratePrizeProceeds Cargo CargoUsed MerchantProfit MerchantScore MerchantRoutes "
            "PortRespect StoryResult GazetteAskNow GazetteBidNow OfferPrice BidPrice MarketOffer MarketDemand "
            "Carrier PortVisitor DispatchActive CountryBondReady DispatchOpening DispatchStudy DispatchGood DispatchLots DispatchRenewing FujianGuaranteeUsed DispatchRenewAfter DispatchFulfilled ResearchStage GoodName PiracyRiskUntil OfferCap DemandCap PoliticalPressure"
        )
        self.s = {f"WC3Poc{name}": defaultdict(int) for name in fields.split()}
        self.cash = 100
        self.open = True
        self.s.update(
            WC3Poc_HoldCapacity=lambda *_: 12, WC3Poc_CoastalHonor=lambda *_:False, WC3Poc_StampCoastalService=lambda *_:None, WC3Poc_SponsorAudience=lambda *_:False, IMaxBJ=max, IMinBJ=min, I2S=str, GetPlayerId=lambda p: p,
            WC3Poc_Say=lambda p, message: None, WC3Poc_MarketClosedMessage=lambda *_: "closed",
            WC3Poc_AccordTariff=lambda *_: 0, WC3Poc_CommonwealthTradeRevenue=lambda *_: None, WC3Poc_RecognitionTariff=lambda *_: 0, WC3Poc_HavenSite=lambda port: port in (3, 7), WC3Poc_HavenMemberAt=lambda *_: False,
            WC3Poc_StoryCost=self.cost, WC3Poc_FindPortMatching=lambda p, u, n: n,
            WC3PocMarketGoods=6, WC3PocCouncilRounds=0, WC3Poc_PoliticalTradeOpen=lambda p, port: self.open,
        )
        units = ((SRC / "merchant.j", name) for name in ("LotBase", "LotUse", "LotUseRange", "LotAdd", "LotMarkIllicit", "HasIllicitPrefix"))
        market = ((SRC / "market.j", name) for name in ("MarketPressureAtLevels", "MarketPressureAtStock", "MarketPressure", "BuyPriceAtLevels", "BuyPriceAtStock", "BuyPrice", "MarketLotEstimate", "BidAtDemand", "Bid", "Trade", "FencePrice", "FenceSale"))
        self.s["WC3PocMerchantRoutes"] = {}
        self.s["LoadInteger"] = lambda db, owner, route: db.get((owner, route), 0)
        self.s["SaveInteger"] = lambda db, owner, route, n: db.update({(owner, route):n})
        run_functions(self.s, [(file, "WC3Poc_" + name) for file, name in (*units, *market)])

    def cost(self, player, gold, lumber):
        if self.cash < gold:
            return False
        self.cash -= gold
        return True

    def prices(self, port, *, ask, bid):
        key = port * 16 + 4
        self.s["WC3PocOfferPrice"][key] = ask
        self.s["WC3PocBidPrice"][key] = bid
        self.s["WC3PocMarketOffer"][key] = 20
        self.s["WC3PocMarketDemand"][key] = 20
        self.s["WC3PocOfferCap"][key] = 20
        self.s["WC3PocDemandCap"][key] = 20
        self.s["WC3PocPortVisitor"][0] = "carrier"
        self.s["WC3PocGoodName"][4] = "Sailcloth"

    def trade(self, port, buy):
        self.s["WC3Poc_Trade"](0, port, 4, buy)

    def test_real_trades_preserve_fifo_costs_and_realized_profit(self):
        self.prices(1, ask=5, bid=3)
        self.prices(2, ask=11, bid=8)
        self.prices(3, ask=19, bid=16)
        self.trade(1, True)
        self.trade(2, True)
        self.assertEqual(self.cash, 84)
        self.trade(3, False)
        self.assertEqual(self.s["WC3PocMerchantProfit"][0], 11)
        self.trade(3, False)
        self.assertEqual(self.s["WC3PocMerchantProfit"][0], 16)
        self.assertEqual(self.s["WC3PocCargoUsed"][0], 0)
        self.assertEqual(self.cash, 116)

    def test_standing_tapers_and_uncosted_prize_cannot_add_standing(self):
        self.prices(1, ask=5, bid=3)
        self.prices(2, ask=18, bid=15)
        for _ in range(4):
            self.trade(1, True)
            self.trade(2, False)
        self.assertEqual(self.s["WC3PocMerchantScore"][0], 6)
        self.assertEqual(self.s["WC3PocMerchantProfit"][0], 40)
        self.s["WC3Poc_LotAdd"](0, 4, 0, 0)
        self.s["WC3PocCargo"][4] = 1
        self.s["WC3PocCargoUsed"][0] = 1
        self.trade(2, False)
        self.assertEqual(self.s["WC3PocMerchantScore"][0], 6)
        self.assertEqual(self.s["WC3PocMerchantProfit"][0], 40)

    def test_embargo_or_full_hold_keeps_both_stock_and_cash_unchanged(self):
        self.prices(1, ask=5, bid=3)
        self.open = False
        self.trade(1, True)
        self.open = True
        self.s["WC3PocCargoUsed"][0] = 12
        self.trade(1, True)
        self.assertEqual(self.cash, 100)
        self.assertEqual(self.s["WC3PocMarketOffer"][20], 20)
        self.assertEqual(self.s["WC3PocCargo"][4], 0)

    def test_piracy_widens_quotes_at_one_harbor_until_expiry(self):
        for port in (1, 2):
            self.prices(port, ask=8, bid=5)
        self.s["WC3PocPiracyRiskUntil"][1] = 4
        price = self.s["WC3Poc_BuyPrice"]
        bid = self.s["WC3Poc_Bid"]
        self.assertEqual((price(0, 1, 20), bid(0, 1, 20)), (9, 4))
        self.assertEqual((price(0, 2, 36), bid(0, 2, 36)), (8, 5))
        self.s["WC3PocCouncilRounds"] = 4
        self.assertEqual((price(0, 1, 20), bid(0, 1, 20)), (8, 5))

    def test_marked_cargo_stays_marked_until_fenced_and_never_grants_merchant_credit(self):
        self.prices(3, ask=15, bid=11)
        self.s["WC3PocPirateInfamy"][0] = 3
        self.s["WC3PocCarrier"][0] = "carrier"
        self.s["WC3Poc_LotAdd"](0, 4, 0, 0)
        self.s["WC3Poc_LotMarkIllicit"](0, 4)
        self.s["WC3PocCargo"][4] = 1
        self.s["WC3Poc_LotAdd"](0, 4, 3, 1)
        self.s["WC3PocCargo"][4] = 2
        self.s["WC3PocCargoUsed"][0] = 2
        self.trade(3, False)
        self.assertEqual(self.cash, 100)
        self.assertTrue(self.s["WC3Poc_HasIllicitPrefix"](0, 4, 1))
        fence = self.s["WC3Poc_FenceSale"]
        fence(0, 0, 9)
        self.assertEqual(self.cash, 100)
        fence(0, 0, 3)
        fence(0, 0, 3)
        self.assertEqual(self.cash, 105)
        self.assertEqual(self.s["WC3PocMerchantProfit"][0], 0)
        self.assertEqual(self.s["WC3PocMerchantScore"][0], 0)
        self.assertFalse(self.s["WC3Poc_HasIllicitPrefix"](0, 4, 1))
        self.trade(3, False)
        self.assertEqual(self.cash, 116)
        self.assertEqual(self.s["WC3PocMerchantProfit"][0], 8)
        self.assertEqual(self.s["WC3PocMarketDemand"][52], 18)

    def test_sale_preserves_reserved_prefix_and_uses_unreserved_lot_basis(self):
        self.prices(1, ask=5, bid=3)
        self.prices(2, ask=11, bid=8)
        self.prices(3, ask=19, bid=16)
        self.trade(1, True)
        self.trade(2, True)
        self.s["WC3PocDispatchActive"][0] = 1
        self.s["WC3PocDispatchGood"][1] = 4
        self.s["WC3PocDispatchLots"][1] = 1
        self.trade(3, False)
        self.assertEqual(self.cash, 100)
        self.assertEqual(self.s["WC3PocMerchantProfit"][0], 5)
        self.assertEqual(self.s["WC3PocLotBasis"][128], 5)
        self.assertEqual(self.s["WC3PocLotOrigin"][128], 1)
        self.trade(3, False)
        self.assertEqual(self.cash, 100)
        self.assertEqual(self.s["WC3PocCargo"][4], 1)

    def test_haven_premium_never_launders_marked_lots(self):
        self.prices(3, ask=15, bid=11)
        self.s["WC3PocPirateInfamy"][0] = 6
        self.s["WC3Poc_HavenMemberAt"] = lambda p, i, port: port == 3
        self.s["WC3PocCarrier"][0] = "carrier"
        self.s["WC3Poc_LotAdd"](0, 4, 0, 0)
        self.s["WC3Poc_LotMarkIllicit"](0, 4)
        self.s["WC3PocCargo"][4] = 1
        self.s["WC3PocCargoUsed"][0] = 1
        self.s["WC3Poc_FenceSale"](0, 0, 3)
        self.assertEqual(self.cash, 106)
        self.assertEqual(self.s["WC3PocMerchantProfit"][0], 0)
        self.assertEqual(self.s["WC3PocMerchantScore"][0], 0)
        self.assertEqual(self.s["WC3PocCargoUsed"][0], 0)

    def test_thin_supply_moves_next_lot_and_filled_demand_has_tradeoff(self):
        self.prices(1, ask=10, bid=6)
        s = self.s
        k = 20
        s["WC3PocMarketOffer"][k], s["WC3PocOfferCap"][k] = 3, 4
        s["WC3PocMarketDemand"][k], s["WC3PocDemandCap"][k] = 2, 4
        self.trade(1, True)
        self.trade(1, True)
        self.assertEqual(self.cash, 79)  # 10 then 11, real previous buy lowered stock.
        self.assertEqual((s["WC3PocLotBasis"][128], s["WC3PocLotBasis"][129]), (10, 11))
        self.assertEqual(s["WC3Poc_Bid"](0, 1, k), 8)
        self.trade(1, False)
        self.assertEqual(s["WC3Poc_Bid"](0, 1, k), 7)
        s["WC3PocPoliticalPressure"][1] = 5
        self.assertEqual(s["WC3Poc_Bid"](0, 1, k), 8)

    def test_immediate_buy_sell_cannot_profit_at_any_stock_step(self):
        s = self.s
        self.prices(1, ask=8, bid=7)  # Synthetic overlapping gazette case.
        key = 20
        s["WC3PocPortRespect"][1] = 8
        s["WC3PocPoliticalPressure"][1] = 5
        buy, bid = s["WC3Poc_BuyPrice"], s["WC3Poc_Bid"]
        for cap in range(1, 15):
            for stock in range(1, cap + 1):
                for need in range(1, 8):
                    for demand in (1, need):
                        s["WC3PocOfferCap"][key], s["WC3PocDemandCap"][key] = cap, need
                        s["WC3PocMarketOffer"][key], s["WC3PocMarketDemand"][key] = stock, demand
                        paid = buy(0, 1, key)
                        s["WC3PocMarketOffer"][key] -= 1
                        self.assertGreater(paid, bid(0, 1, key), (cap, stock, need, demand))

    def test_commissioned_cargo_shares_physical_space_without_destroying_reserved_goods(self):
        s=self.s
        physical=["crate","crate","crate"]
        s.update(WC3PocShip=defaultdict(lambda:None,{1:"carrier"}),WC3PocShipClass={1:1},
                 WC3PocShipMerchantFit={},WC3PocShipVariant={},Player=int,GetOwningPlayer=lambda _:0,
                 GetUnitTypeId=lambda _:1,GetWidgetLife=lambda _:100.,WC3Poc_UsesBerth=lambda _:True,
                 UnitInventorySize=lambda _:len(physical),UnitItemInSlot=lambda _,n:physical[n],
                 GetItemTypeId=lambda _:100,udg_WuPingLeiXing=defaultdict(int,{0:100}))
        run_functions(s,[(SRC/"market.j","WC3Poc_"+n) for n in ("OriginalShipPhysicalLots","HoldCapacity")])
        self.prices(1,ask=5,bid=3)
        self.cash=1000
        for _ in range(9):
            self.trade(1,True)
        before=(self.cash,s["WC3PocMarketOffer"][20],s["WC3PocCargoUsed"][0],physical[:])
        self.trade(1,True)
        self.assertEqual((self.cash,s["WC3PocMarketOffer"][20],s["WC3PocCargoUsed"][0],physical),before)
        # An original pickup after freight was booked never erases any lot.
        physical.extend(["crate","crate"])
        self.trade(1,True)
        self.assertEqual(s["WC3PocCargoUsed"][0],9)
        self.assertEqual(self.cash,before[0])
        self.assertEqual(physical,["crate"]*5)
        # A legal discharge still works even when temporarily above capacity.
        self.trade(1,False)
        self.assertEqual(s["WC3PocCargoUsed"][0],8)
        self.assertEqual(physical,["crate"]*5)
        physical.pop()
        self.trade(1,True)
        self.assertEqual(s["WC3PocCargoUsed"][0],8)
        physical.pop()
        self.trade(1,True)
        self.assertEqual(s["WC3PocCargoUsed"][0],9)
        self.assertEqual(physical,["crate"]*3)

    def test_max_hold_has_no_per_good_ledger_overlap(self):
        self.prices(1, ask=5, bid=3)
        s = self.s
        s["WC3Poc_HoldCapacity"] = lambda i, unit: 25 if unit == "carrier" else 12
        s["WC3PocMarketOffer"][20] = s["WC3PocOfferCap"][20] = 27
        self.cash = 1000
        base=s["WC3Poc_LotBase"]
        next_good=base(0,5)
        other_player=base(1,1)
        s["WC3PocLotBasis"][next_good] = 44
        s["WC3PocLotOrigin"][other_player] = 9
        for _ in range(26):
            self.trade(1, True)
        self.assertEqual(s["WC3PocCargoUsed"][0], 25)
        self.assertEqual(s["WC3PocCargo"][4], 25)
        self.assertEqual(s["WC3PocLotBasis"][next_good],44)
        self.assertEqual(s["WC3PocLotOrigin"][other_player],9)
        self.assertEqual([s["WC3PocLotOrigin"][base(0,4)+j] for j in range(25)],[1]*25)
        s["WC3PocMarketDemand"][20]=25
        for _ in range(25):
            self.trade(1,False)
        self.assertEqual(s["WC3PocCargoUsed"][0],0)
        self.assertEqual(s["WC3PocLotBasis"][next_good],44)
        self.assertEqual(s["WC3PocLotOrigin"][other_player],9)
        self.assertEqual(len({base(i,g)+n for i in range(12) for g in range(1,7) for n in range(25)}),1800)

    def test_new_destination_has_its_own_standing_even_for_same_source_and_good(self):
        self.prices(1, ask=5, bid=3)
        for port in (2,3):
            self.prices(port, ask=18, bid=15)
        for _ in range(4):
            self.trade(1,True)
            self.trade(2,False)
        self.assertEqual(self.s["WC3PocMerchantScore"][0],6)
        self.trade(1,True)
        self.trade(3,False)
        self.assertEqual(self.s["WC3PocMerchantScore"][0],9)
        self.trade(1,True)
        self.trade(2,False)
        self.assertEqual(self.s["WC3PocMerchantScore"][0],9)
        self.assertEqual(self.s["WC3PocMerchantProfit"][0],60)
        self.assertEqual(self.s["WC3PocMerchantRoutes"],{(0,276):3,(0,284):1})

    def _play_opening_freight_followup(self, story, location):
        s = self.s
        n = story["id"]
        side = int(n == 259)
        branch = 2*n+side
        route = story["routes"][side]
        fields = ("StoryRotation StoryPort StoryTitle StoryOutcome StoryDestination CurrentStory CurrentBranch "
                  "StoryTraveler StoryPreferredTraveler QuestNpcActor StoryCostGold StoryCostLumber "
                  "StoryRewardGold StoryRewardLumber StoryRespect StoryLabel StoryImpactType StoryImpactGood "
                  "StoryRepairDeadline StoryRepairEpisode StoryImpactSettled StoryWorldBranch StoryWorldPlayer")
        s.update({"WC3Poc"+name:defaultdict(int) for name in fields.split()})
        s.update(WC3PocStoryCount=259, WC3PocQuestNpcReady=True,
                 GetUnitTypeId=lambda _:1, WC3Poc_CrewBondCredit=lambda *_:None,
                 WC3Poc_QuestNpcSessionPort=lambda *_:location[0],WC3Poc_StoryDestinationReady=lambda *_:True)
        traveler = "same original captain"
        s["WC3PocQuestNpcActor"][0] = traveler
        s["WC3PocStoryPort"][n] = story["port"]
        s["WC3PocStoryTitle"][n] = story["title"]
        for symbol, field in (("Destination","destination"),("Outcome","outcome"),
                              ("CostGold","costGold"),("CostLumber","costLumber"),("RewardGold","rewardGold"),
                              ("RewardLumber","rewardLumber"),("Respect","reputation"),("Label","label")):
            s["WC3PocStory"+symbol][branch] = route[field]
        impact = route["impact"]["kind"]
        self.assertEqual(impact, "demand" if side else "offer")
        s["WC3PocStoryImpactType"][branch] = 2 if side else 1
        s["WC3PocStoryImpactGood"][branch] = route["impact"]["good"]

        def find(p, unit, destination):
            if unit != traveler or destination != location[0]:
                return 0
            s["WC3PocPortVisitor"][p] = unit
            return destination

        s["WC3Poc_FindPortMatching"] = find
        run_functions(s,[(SRC/"ports.j","WC3Poc_"+name) for name in
                         ("StoryIsOffered","StoryPreview","StoryPick","StoryImpactText","StoryApplyImpact","StoryReceiptText","StoryClose")])
        market = f"WC3Poc{impact.capitalize()}Cap"
        key = route["destination"]*16+route["impact"]["good"]
        cap, paid = s[market][key], self.cash
        self.assertEqual(location[0], story["port"])
        self.assertTrue(s["WC3Poc_StoryPreview"](0,0,n))
        s["WC3Poc_StoryPick"](0,0,side)
        self.assertEqual(s["WC3PocCurrentBranch"][0],branch)
        self.assertEqual(s["WC3PocStoryTraveler"][0],traveler)
        self.assertEqual(self.cash,paid-route["costGold"])
        location[0] = route["destination"]
        s["WC3PocQuestNpcActor"][0] = "another captain"
        s["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(s[market][key],cap)
        self.assertEqual(self.cash,paid-route["costGold"])
        s["WC3PocQuestNpcActor"][0] = traveler
        s["WC3Poc_StoryClose"](0,0,True)
        s["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(s[market][key],cap+1)
        self.assertEqual(s["WC3PocStoryWorldBranch"][n],branch)
        self.assertEqual(s["WC3PocStoryResult"][s["WC3Poc_StoryResultIndex"](0,n)],branch)
        self.assertEqual(self.cash,paid-route["costGold"]+route["rewardGold"])
        location[0] = story["port"]
        self.assertFalse(s["WC3Poc_StoryPreview"](0,0,n))

    def test_all_authored_bonded_routes_close_once_from_real_market_purchases(self):
        import json
        import tempfile
        from port_catalog import compile_dispatches, compile_markets

        scenario=SRC.parent/"scenario"
        market=json.loads((scenario/"markets.json").read_text())
        dispatch=json.loads((scenario/"dispatches.json").read_text())
        study_names={row["id"]:row["name"] for row in json.loads((scenario/"branch-research.json").read_text())["institutions"]}
        stories={row["gate"]["value"]:row for row in json.loads((scenario/"ports.json").read_text())["stories"]
                 if row.get("gate",{}).get("kind") == "openingFreight"}
        def init(name,marker,compiler,asset,context):
            text=f"function {name} takes nothing returns nothing\n    // @{marker}@\nendfunction\n"
            return compiler(asset,text.encode(),context)
        with tempfile.TemporaryDirectory() as tmp:
            seed=Path(tmp)/"seed.j"
            seed.write_bytes(init("SeedMarket","PORT_MARKET_CATALOG",compile_markets,market,11) +
                             init("SeedFreight","DISPATCH_CATALOG",compile_dispatches,dispatch,market))
            for contract in dispatch["dispatches"] + dispatch["licensed"] + dispatch["opening"]:
                with self.subTest(contract=contract["id"]):
                    self.setUp()
                    s=self.s
                    for field in ("DispatchFrom","DispatchTo","DispatchPay","DispatchTitle","DispatchBrief",
                                  "DispatchCarrier","DispatchDeadline","DispatchClosed","PortName"):
                        s["WC3Poc"+field]=defaultdict(int)
                    s["WC3PocBranchStudyDone"] = defaultdict(bool)
                    s["WC3PocBranchStudyName"] = study_names
                    notices=[]
                    s["WC3Poc_Say"]=lambda p,message:notices.append((p,message))
                    self.cash=300
                    s.update(WC3PocDispatchCount=0,WC3PocCouncilRounds=(3 if contract["id"]%2 else 0) if contract in dispatch["opening"] else (0 if contract["id"]%2 else 3),
                             WC3Poc_VeteranFreight=lambda *_:None,WC3Poc_DispatchWindow=lambda *_:12,
                             ModuloInteger=lambda a,b:a%b,GetUnitName=str)
                    location=[contract["origin"]]
                    closed=set()
                    s["WC3Poc_PoliticalTradeOpen"]=lambda p,port:port not in closed
                    s["WC3PocPortName"].update({i:f"port {i}" for i in range(1,12)})
                    s["WC3Poc_MarketPort"]=lambda p:location[0]
                    s["WC3Poc_FindPortMatching"]=lambda p, hull, port: port if hull=="carrier" and location[0]==port else 0
                    s["WC3PocPortVisitor"][0]="carrier"
                    run_functions(s,[(seed,"SeedMarket"),(seed,"SeedFreight")] +
                                  [(SRC/"dispatch.j","WC3Poc_Dispatch"+n) for n in ("Offer","Renewable","Terms","Book","Start","Close")])
                    s["SeedMarket"]()
                    s["SeedFreight"]()
                    start,close=s["WC3Poc_DispatchStart"],s["WC3Poc_DispatchClose"]
                    origin,dest,g=contract["origin"],contract["destination"],contract["good"]
                    opening_story=stories.get(contract["id"])
                    if opening_story:
                        self.assertEqual(opening_story["port"],dest)
                        story_id=opening_story["id"]
                        s.update(WC3PocStoryGateKind={story_id:20},WC3PocStoryGateValue={story_id:contract["id"]})
                        s.update(Player=int, GetOwningPlayer=lambda _:0, GetWidgetLife=lambda _:100,
                                 WC3Poc_StoryGateOpen=lambda *_:self.fail("not a shared story gate"),
                                 WC3Poc_SponsorAudience=lambda *_:False,
                                 WC3Poc_TownPetitionChoice=lambda *_:0,
                                 WC3Poc_SponsorPetition=lambda *_:False)
                        run_functions(s,[(SRC/"ports.j","WC3Poc_StoryPlayerGateOpen")])
                        gate=s["WC3Poc_StoryPlayerGateOpen"]
                        self.assertFalse(gate(story_id,0))
                    key=origin*16+g
                    starting_stock=s["WC3PocMarketOffer"][key]
                    landing=dest*16+g
                    cap=s["WC3PocOfferCap"][landing]
                    # Sample full and partly empty receiving markets.
                    room=min(cap, (contract["id"]-1) % (contract["lots"]+1))
                    s["WC3PocMarketOffer"][landing]=cap-room
                    demand=s["WC3PocMarketDemand"][landing]
                    for _ in range(contract["lots"]):
                        s["WC3Poc_Trade"](0,origin,g,True)
                    purchase=300-self.cash
                    self.assertGreater(purchase,0)
                    self.assertGreater(contract["gold"],purchase)
                    self.assertEqual(s["WC3PocMarketOffer"][key],starting_stock-contract["lots"])
                    closed.add(dest)
                    start(0,0,contract["id"])
                    self.assertEqual(self.cash,300-purchase)
                    closed.clear()
                    if contract.get("study"):
                        start(0,0,contract["id"])
                        self.assertEqual(self.cash,300-purchase)
                        self.assertIn(study_names[contract["study"]],notices[-1][1])
                        self.assertEqual(s["WC3PocDispatchActive"][0],0)
                        s["WC3PocBranchStudyDone"][32+contract["study"]] = True
                        start(0,0,contract["id"])
                        self.assertEqual(self.cash,300-purchase)
                        s["WC3PocBranchStudyDone"][contract["study"]] = True
                    start(0,0,contract["id"])
                    self.assertEqual(self.cash,290-purchase)
                    self.assertEqual(s["WC3PocDispatchActive"][0],contract["id"])
                    close(0,0,True)  # Cannot settle at the wrong port.
                    self.assertEqual(self.cash,290-purchase)
                    location[0]=dest
                    closed.add(dest)
                    close(0,0,True)
                    self.assertEqual(self.cash,290-purchase)
                    self.assertEqual(s["WC3PocCargoUsed"][0],contract["lots"])
                    self.assertEqual(s["WC3PocMarketOffer"][landing],cap-room)
                    if opening_story:
                        self.assertFalse(gate(story_id,0))
                    closed.clear()
                    close(0,0,True)
                    if opening_story:
                        self.assertTrue(gate(story_id,0))
                        self.assertFalse(gate(story_id,1))
                    arrived=cap-room+min(room,contract["lots"])
                    self.assertEqual(s["WC3PocMarketOffer"][landing],arrived)
                    self.assertEqual(s["WC3PocMarketDemand"][landing],demand)
                    self.assertEqual(s["WC3PocMarketOffer"][key],starting_stock-contract["lots"])
                    close(0,0,True)
                    self.assertEqual(s["WC3PocMarketOffer"][landing],arrived)
                    self.assertEqual(self.cash,300-purchase+contract["gold"])
                    self.assertEqual(s["WC3PocCargoUsed"][0],0)
                    self.assertEqual(s["WC3PocPortRespect"][dest],2)
                    self.assertEqual(s["WC3PocMerchantScore"][0],0)
                    self.assertTrue(s["WC3PocDispatchClosed"][contract["id"]])
                    if contract in dispatch["opening"]:
                        s["WC3PocResearchStage"][0]=2
                        s["WC3PocPortRespect"][origin]=8
                        s["WC3PocCouncilRounds"]+=7
                        s["WC3PocMarketOffer"][landing]=0
                        self.assertFalse(s["WC3Poc_DispatchRenewable"](0,contract["id"]))
                        self._play_opening_freight_followup(opening_story, location)
                    if contract.get("study"):
                        renewable=s["WC3Poc_DispatchRenewable"]
                        s["WC3PocResearchStage"][0]=2
                        s["WC3PocPortRespect"][origin]=8
                        s["WC3PocCouncilRounds"]+=6
                        self.assertFalse(renewable(0,contract["id"]))
                        s["WC3PocMarketOffer"][landing]=0
                        self.assertTrue(renewable(0,contract["id"]))
                        s["WC3PocMarketOffer"][landing]=1
                        self.assertFalse(renewable(0,contract["id"]))

    def test_freight_full_order_estimate_matches_each_successive_market_purchase(self):
        self.prices(1, ask=8, bid=5)
        self.s["WC3PocMarketOffer"][20] = 4
        self.s["WC3PocOfferCap"][20] = 8
        self.s["WC3PocPoliticalPressure"][1] = 5
        self.s["WC3PocPortRespect"][1] = 8
        self.s["WC3PocPiracyRiskUntil"][1] = 2
        quote = self.s["WC3Poc_MarketLotEstimate"]
        self.assertEqual(quote(0,1,4,5), -1)
        self.assertEqual(quote(0,1,4,0), -1)
        self.assertEqual(quote(0,1,4,4), 38)
        self.assertEqual(self.s["WC3PocMarketOffer"][20], 4)
        self.assertEqual(self.cash, 100)
        for _ in range(4):
            self.trade(1, True)
        self.assertEqual(self.cash, 62)
        self.assertEqual(self.s["WC3PocMarketOffer"][20], 0)

    def test_closed_destination_allows_partial_bond_return_with_original_lawful_hold(self):
        s = self.s
        for k, initial in {"DispatchFrom":{3:1}, "DispatchTo":{3:2}, "DispatchTitle":{3:"route"},
                           "DispatchBrief":{}, "DispatchClosed":{}, "DispatchDeadline":{},
                           "DispatchCarrier":{}, "PortName":{1:"origin",2:"destination"}}.items():
            s["WC3Poc"+k] = defaultdict(int, initial)
        s["WC3PocDispatchCount"] = 3
        s["WC3PocDispatchGood"][3] = 4
        s["WC3PocDispatchLots"][3] = 2
        s["WC3PocCarrier"][0] = "real-carrier"
        s["WC3Poc_LotAdd"](0,4,6,1)
        s["WC3PocCargo"][4] = 1
        s["WC3Poc_LotAdd"](0,4,8,1)
        s["WC3PocCargo"][4] = s["WC3PocCargoUsed"][0] = 2
        location, closed = [1], set()
        s.update(WC3Poc_DispatchOffer=lambda n:True, WC3Poc_MarketPort=lambda _:location[0],
                 WC3Poc_FindPortMatching=lambda p,u,port: port if u=="real-carrier" and location[0]==port else 0,
                 WC3Poc_PoliticalTradeOpen=lambda p,port:port not in closed,
                 WC3Poc_DispatchWindow=lambda *_:12, GetUnitName=str)
        run_functions(s,[(SRC/"dispatch.j","WC3Poc_Dispatch"+name) for name in ("Renewable","Terms","Book","Start","Return")])
        s["WC3Poc_DispatchStart"](0,0,3)
        cancel = s["WC3Poc_DispatchReturn"]
        pins = []
        s.update(WC3Poc_RoutePing=lambda p,port,label,u:pins.append((p,port,label,u)),
                 GetUnitTypeId=lambda _: 1, GetWidgetLife=lambda _: 100.0, GetOwningPlayer=lambda _: 0)
        run_functions(s,[(SRC/"routes.j","WC3Poc_RouteFreightReturn")])
        pin = s["WC3Poc_RouteFreightReturn"]
        pin(0,0)
        closed.update({1,2})
        pin(0,0)
        self.assertEqual(pins,[])
        closed.remove(1)
        pin(0,0)
        self.assertEqual(pins,[(0,1,"Freight bond return","real-carrier")])
        self.assertEqual(s["WC3PocDispatchActive"][0],3)
        closed.clear()
        self.assertEqual(self.cash,90)
        self.assertFalse(cancel(0,0))
        closed.update({1,2})
        self.assertFalse(cancel(0,0))
        closed.remove(1)
        location[0] = 2
        self.assertFalse(cancel(0,0))
        location[0] = 1
        s["WC3PocCarrier"][0] = "wrong-carrier"
        self.assertFalse(cancel(0,0))
        s["WC3PocCarrier"][0] = "real-carrier"
        s["WC3PocCargo"][4] = 1
        self.assertFalse(cancel(0,0))
        s["WC3PocCargo"][4] = 2
        lot = s["WC3Poc_LotBase"](0,4)
        s["WC3PocLotIllicit"][lot] = True
        self.assertFalse(cancel(0,0))
        s["WC3PocLotIllicit"][lot] = False
        s["WC3PocCouncilRounds"] = 12
        self.assertFalse(cancel(0,0))
        s["WC3PocCouncilRounds"] = 11
        self.assertEqual(self.cash,90)
        self.assertTrue(cancel(0,0))
        self.assertFalse(cancel(0,0))
        s["WC3Poc_DispatchStart"](0,0,3)
        self.assertEqual(self.cash,96)
        self.assertEqual(s["WC3PocDispatchActive"][0],0)
        self.assertTrue(s["WC3PocDispatchClosed"][3])
        self.assertEqual(s["WC3PocCargoUsed"][0],2)
        self.assertEqual(s["WC3PocCarrier"][0],"real-carrier")
        self.assertEqual([s["WC3PocLotBasis"][lot+j] for j in range(2)],[6,8])
        self.assertEqual(s["WC3PocMerchantScore"][0],0)

    def test_standing_freight_needs_actual_first_delivery_and_cannot_farm_trust(self):
        s = self.s
        for k, initial in {"DispatchFrom":{1:1,2:1}, "DispatchTo":{1:2,2:2},
                           "DispatchPay":{1:48,2:48}, "DispatchTitle":{1:"porcelain"},
                           "DispatchClosed":{}, "DispatchDeadline":{}, "DispatchCarrier":{},
                           "PortName":{1:"origin",2:"destination"}}.items():
            s["WC3Poc"+k] = defaultdict(int,initial)
        s["WC3PocDispatchCount"] = 2
        s["WC3PocDispatchGood"].update({1:4,2:4})
        s["WC3PocDispatchLots"].update({1:1,2:1})
        s["WC3PocPortRespect"][1] = 8
        s["WC3PocOfferCap"][36] = 3
        port, closed, visits = [1], set(), []
        s.update(WC3Poc_DispatchOffer=lambda n:True, WC3Poc_MarketPort=lambda p:port[0],
                 WC3Poc_DispatchWindow=lambda *_:12,GetUnitName=str,
                 WC3Poc_VeteranFreight=lambda *a:visits.append(a),
                 WC3Poc_FindPortMatching=lambda p,u,dst:dst if u=="ship" and port[0]==dst else 0,
                 WC3Poc_PoliticalTradeOpen=lambda p,dst:dst not in closed)
        run_functions(s,[(SRC/"dispatch.j","WC3Poc_Dispatch"+n) for n in ("Renewable","Terms","Book","Start","Close")])
        book,close = s["WC3Poc_DispatchBook"],s["WC3Poc_DispatchClose"]
        def cargo():
            self.assertEqual(s["WC3PocCargoUsed"][0],0)
            s["WC3Poc_LotAdd"](0,4,12,1)
            s["WC3PocCargo"][4] = s["WC3PocCargoUsed"][0] = 1
            s["WC3PocCarrier"][0] = "ship"
        cargo()
        s["WC3PocResearchStage"][0] = 1
        book(0,0,2,False)
        close(0,0,False)  # An abandoned initial booking doesn't unlock the line.
        self.assertTrue(s["WC3PocDispatchClosed"][2])
        book(0,0,2,True)
        book(0,0,1,True)
        self.assertEqual(self.cash,90)
        book(0,0,1,False)
        port[0] = 2
        close(0,0,True)
        self.assertEqual(self.cash,138)
        self.assertEqual(s["WC3PocPortRespect"][2],2)
        self.assertTrue(s["WC3PocDispatchFulfilled"][1])
        self.assertEqual(s["WC3PocDispatchRenewAfter"][1],6)
        port[0] = 1
        cargo()
        book(0,0,1,True)
        s["WC3PocCouncilRounds"] = 6
        s["WC3PocResearchStage"][0] = 0
        book(0,0,1,True)
        s["WC3PocResearchStage"][0] = 1
        s["WC3PocMarketOffer"][36] = 3
        book(0,0,1,True)
        s["WC3PocMarketOffer"][36] = 1
        closed.add(2)
        book(0,0,1,True)
        closed.clear()
        self.assertEqual(self.cash,138)
        book(0,0,1,True)
        self.assertEqual(self.cash,128)
        self.assertTrue(s["WC3PocDispatchRenewing"][0])
        self.assertEqual(s["WC3PocDispatchRenewAfter"][1],24)
        port[0] = 2
        close(0,0,True)
        close(0,0,True)
        self.assertEqual(self.cash,178)
        self.assertEqual(s["WC3PocPortRespect"][2],2)
        self.assertEqual(s["WC3PocMarketOffer"][36],2)
        self.assertEqual(visits,[(0,"ship"),(0,"ship")])
        self.assertEqual(s["WC3PocMerchantScore"][0],0)
        self.assertFalse(s["WC3PocDispatchRenewing"][0])
        port[0] = 1
        cargo()
        book(0,0,1,True)
        self.assertEqual(self.cash,178)
        s["WC3PocCouncilRounds"] = 24
        book(0,0,1,True)
        self.assertEqual(self.cash,168)

    def test_early_middle_late_quote_stress_keeps_provenance_and_local_spread(self):
        """Exercise real JASS quotes/trades over every actual port and good."""
        import json

        market=json.loads((SRC.parent/"scenario/markets.json").read_text())
        s=self.s
        state_phases=(
            # Base levels; unfriendly and monopolized markets; late developed
            # works with overlapping historical, accord, piracy and trust terms.
            dict(round=6, expansion=0, trust=0, tariff=0, siege=0, risk=0, ask=0, bid=0),
            dict(round=50, expansion=2, trust=-4, tariff=0, siege=5, risk=2, ask=3, bid=-2),
            dict(round=90, expansion=6, trust=12, tariff=3, siege=0, risk=2, ask=-6, bid=8),
        )
        quote=s["WC3Poc_BuyPrice"]
        bid=s["WC3Poc_Bid"]
        estimate=s["WC3Poc_MarketLotEstimate"]
        trade=s["WC3Poc_Trade"]
        restock=s["WC3Poc_MarketRestock"] if "WC3Poc_MarketRestock" in s else None
        if restock is None:
            s["WC3PocPortCount"]=11
            run_functions(s,[(SRC/"market.j","WC3Poc_MarketRestock")])
            restock=s["WC3Poc_MarketRestock"]
        s["WC3PocPortVisitor"][0]="captain's merchant ship"
        self.cash=1000000
        for phase in state_phases:
            s["WC3PocCouncilRounds"]=phase["round"]
            s["WC3Poc_AccordTariff"]=lambda *args: phase["tariff"]
            s["WC3Poc_RecognitionTariff"]=lambda *args: max(0,phase["tariff"]-1)
            for row in market["ports"]:
                port=row["port"]
                s["WC3PocPortRespect"][port]=phase["trust"]
                s["WC3PocPiracyRiskUntil"][port]=phase["round"]+phase["risk"]
                s["WC3PocPoliticalPressure"][port]=phase["siege"]
                for good,name in enumerate(market["goods"],1):
                    key=port*16+good
                    cap=(5 if good in row["surplus"] else 2)+phase["expansion"]
                    wanted=4 if good in row["demand"] else 1
                    s["WC3PocGoodName"][good]=name
                    s["WC3PocOfferPrice"][key]=row["offer"][good-1]
                    s["WC3PocBidPrice"][key]=row["bid"][good-1]
                    s["WC3PocOfferCap"][key]=cap
                    s["WC3PocDemandCap"][key]=wanted
                    s["WC3PocGazetteAskNow"][key]=phase["ask"]
                    s["WC3PocGazetteBidNow"][key]=phase["bid"]
                    for stock in range(1,cap+1):
                        for demand in {1,wanted}:
                            s["WC3PocMarketOffer"][key]=stock
                            s["WC3PocMarketDemand"][key]=demand
                            before=self.cash
                            price=quote(0,port,key)
                            self.assertEqual(estimate(0,port,good,1),price)
                            self.assertGreaterEqual(price,3)
                            trade(0,port,good,True)
                            self.assertEqual((self.cash,s["WC3PocCargoUsed"][0]),(before-price,1))
                            self.assertEqual(s["WC3PocLotOrigin"][s["WC3Poc_LotBase"](0,good)],port)
                            offered=bid(0,port,key)
                            self.assertLess(offered,price,(phase,port,good,stock,demand))
                            trade(0,port,good,False)
                            self.assertEqual((self.cash,s["WC3PocCargoUsed"][0]),(before-price+offered,0))
                            self.assertEqual(s["WC3PocMarketOffer"][key],stock-1)
                            self.assertEqual(s["WC3PocMarketDemand"][key],demand-1)
                    for _ in range(cap+1):
                        restock()
                    self.assertEqual((s["WC3PocMarketOffer"][key],s["WC3PocMarketDemand"][key]),(cap,wanted))
        self.assertEqual(s["WC3PocMerchantScore"][0],0)
        self.assertEqual(s["WC3PocMerchantProfit"][0],self.cash-1000000)

    def test_full_bond_country_guarantee_only_spends_on_valid_return(self):
        s=self.s
        for k, values in {
            "DispatchActive":{0:3},"DispatchFrom":{3:1},"DispatchTo":{3:2},"DispatchDeadline":{0:20},
            "DispatchGood":{3:4},"DispatchLots":{3:1},"DispatchCarrier":{0:"ship"},"DispatchClosed":{},
            "CountryBondReady":{0:True},"Carrier":{0:"ship"},"Cargo":{4:1},"CargoUsed":{0:1}
        }.items():
            s["WC3Poc"+k].update(values) if "WC3Poc"+k in s else s.setdefault("WC3Poc"+k,defaultdict(int,values))
        destination, allied=[True],[True]
        s.update(WC3Poc_PoliticalTradeOpen=lambda p,port: port==1 or destination[0],
                 WC3Poc_SponsorAudience=lambda i,f: i==0 and f==11 and allied[0])
        run_functions(s, [(SRC/"dispatch.j","WC3Poc_DispatchReturn")])
        again=s["WC3Poc_DispatchReturn"]
        self.cash=90
        self.assertFalse(again(0,0))
        self.assertTrue(s["WC3PocCountryBondReady"][0])
        destination[0]=False
        allied[0]=False
        self.assertTrue(again(0,0))
        self.assertTrue(s["WC3PocCountryBondReady"][0])
        self.assertEqual(self.cash,96)
        # Start a separately bonded order with the same intact load.
        self.cash -= 10
        s["WC3PocDispatchActive"][0]=3
        s["WC3PocDispatchCarrier"][0]="ship"
        allied[0]=True
        self.assertTrue(again(0,0))
        self.assertFalse(s["WC3PocCountryBondReady"][0])
        self.assertEqual((self.cash,s["WC3PocCargoUsed"][0],s["WC3PocCargo"][4]),(96,1,1))
        self.assertFalse(again(0,0))

    def test_licensed_embargo_return_can_be_rebooked_without_double_country_benefits(self):
        s = self.s
        n, p, origin, dst, good = 24, 4, 8, 5, 5
        key, cargo = p * 64 + n, p * 16 + good
        fields = {"DispatchFrom":{n:origin}, "DispatchTo":{n:dst}, "DispatchPay":{n:120},
                  "DispatchTitle":{n:"license"}, "DispatchStudy":{n:5}, "DispatchGood":{n:good},
                  "DispatchLots":{n:5}, "DispatchDeadline":{}, "DispatchCarrier":{}, "DispatchClosed":{},
                  "PortName":{origin:"Manila",dst:"Destination"}, "BranchStudyDone":{p*32+5:True},
                  "OriginalRank":{p:5}, "CountryBondReady":{p:True}, "Carrier":{p:"ship"},
                  "Cargo":{cargo:5}, "CargoUsed":{p:5}, "OfferCap":{dst*16+good:5}}
        for field, values in fields.items():
            s.setdefault("WC3Poc"+field, defaultdict(int)).update(values)
        port, closed, trips = [origin], set(), []
        s.update(WC3PocDispatchCount=n, Player=int, GetUnitName=str,
                 IsPlayerAlly=lambda a,b:(a,b) in {(p,11),(11,p)},
                 WC3Poc_DispatchOffer=lambda n:True, WC3Poc_MarketPort=lambda p:port[0],
                 WC3Poc_VeteranFreight=lambda *pair:trips.append(pair),
                 WC3Poc_FindPortMatching=lambda p,u,d:d if u=="ship" and d==port[0] else 0,
                 WC3Poc_PoliticalTradeOpen=lambda p,d:d not in closed)
        run_functions(s, [(SRC/"country_identity.j", "WC3Poc_"+name) for name in ("OriginalSponsor","SponsorAudience")]
                      + [(SRC/"country.j", "WC3Poc_"+name) for name in ("SponsorDispatchKind","DispatchWindow")]
                      + [(SRC/"dispatch.j","WC3Poc_Dispatch"+name) for name in ("Renewable","Terms","Book","Start","Return","Close")])
        for _ in range(5):
            s["WC3Poc_LotAdd"](p,good,11,origin)
        start, cancel, close = (s["WC3Poc_Dispatch"+name] for name in ("Start","Return","Close"))
        start(p,p,n)
        self.assertEqual((self.cash,s["WC3PocDispatchDeadline"][p]),(90,15))
        closed.add(dst)
        self.assertTrue(cancel(p,p))
        self.assertEqual(self.cash,100)
        self.assertFalse(s["WC3PocCountryBondReady"][p])
        self.assertFalse(s["WC3PocDispatchClosed"][key])
        self.assertFalse(s["WC3PocDispatchFulfilled"][key])
        self.assertFalse(s["WC3Poc_DispatchRenewable"](p,n))
        self.assertFalse(cancel(p,p))
        start(p,p,n)
        self.assertEqual(self.cash,100)  # No rebooking while the closure persists.
        closed.clear()
        start(p,p,n)
        closed.add(dst)
        self.assertTrue(cancel(p,p))
        self.assertEqual(self.cash,96)  # The guarantee was not restored.
        self.assertEqual(s["WC3PocCargoUsed"][p],5)
        self.assertEqual(trips,[])
        closed.clear()
        start(p,p,n)
        port[0] = dst
        close(p,p,True)
        self.assertEqual((self.cash,s["WC3PocPortRespect"][p*32+dst]),(216,2))
        self.assertEqual(trips,[(p,"ship")])
        self.assertTrue(s["WC3PocDispatchClosed"][key])
        self.assertTrue(s["WC3PocDispatchFulfilled"][key])
        self.assertEqual(s["WC3PocCargoUsed"][p],0)
        close(p,p,True)
        self.assertEqual(self.cash,216)

    def test_recognized_foreign_purchase_funds_the_merchant_league_from_the_actual_price(self):
        s = self.s
        port, k, buyer, governor = 2, 36, 0, 1
        self.prices(port, ask=12, bid=6)
        fields = {"Steward":{port:2}, "FreePort":{governor:port},
                  "FreeFormerFaction":{port:3}, "Commonwealth":{governor:True},
                  "CommonwealthForm":{governor:2}, "CommonwealthMember":{},
                  "CommonwealthTreasury":{governor:12},
                  "PoliticalOwner":{8:3}, "Allegiance":{buyer:3},
                  "RecognitionUntil":{governor*16+3:18}, "CoastalWar":{},
                  "FactionSeat":{3:8}, "PolityFormTradeRevenue":{1:0,2:1},
                  "PolityFormCap":{1:18,2:14}}
        for field, data in fields.items():
            s.setdefault("WC3Poc"+field, defaultdict(int)).update(data)
        s.update(Player=int, WC3PocFactionCount=5)
        run_functions(s, [(SRC/"commonwealth.j", "WC3Poc_"+n) for n in
                          ("CommonwealthCapital","CommonwealthGoverns","RecognitionLeft",
                           "RecognitionTariff","CommonwealthTradeRevenue")])
        treasury = s["WC3PocCommonwealthTreasury"]
        quote = s["WC3Poc_MarketLotEstimate"]
        self.assertEqual(quote(buyer,port,4,1),11)
        self.assertEqual(treasury[governor],12)  # Read-only quote, no income.
        self.open = False
        self.trade(port,True)
        self.open = True
        self.cash = 10
        self.trade(port,True)
        self.assertEqual((self.cash,treasury[governor],s["WC3PocMarketOffer"][k]),(10,12,20))
        self.cash = 100
        self.trade(port,True)
        self.assertEqual((self.cash,treasury[governor]),(89,13))
        self.trade(port,False)
        self.assertEqual(treasury[governor],13)
        before=self.cash
        self.trade(port,True)
        self.trade(port,True)
        self.assertEqual((self.cash,treasury[governor]),(before-22,14))
        treasury[governor]=12
        s["WC3PocCoastalWar"][3]=4
        self.trade(port,True)
        self.assertEqual(treasury[governor],12)
        s["WC3PocCoastalWar"][3]=0
        s["WC3PocCouncilRounds"]=18
        self.trade(port,True)
        self.assertEqual(treasury[governor],12)
        s["WC3PocCouncilRounds"]=17
        s["WC3PocCommonwealthForm"][governor]=1
        self.trade(port,True)
        self.assertEqual(treasury[governor],12)
        s["WC3PocCommonwealthForm"][governor]=2
        s["WC3PocPoliticalPressure"][port]=5
        self.trade(port,True)
        self.assertEqual(treasury[governor],12)
        s["WC3PocPoliticalPressure"][port]=0
        s["WC3PocAllegiance"][buyer]=4
        self.trade(port,True)
        self.assertEqual(treasury[governor],12)

    def test_two_trade_careers_reinvest_actual_freight_proceeds_in_specialist_research(self):
        import json
        import tempfile
        from institution_catalog import compile_institutions
        from port_catalog import compile_dispatches, compile_markets

        def catalog(name):
            return json.loads((SRC.parent/"scenario"/(name+".json")).read_text())

        def seed_function(name, marker):
            return f"function {name} takes nothing returns nothing\n    // @{marker}@\nendfunction\n".encode()

        market, routes, studies = (catalog(v) for v in ("markets","dispatches","branch-research"))
        companies = {row["id"]:row for row in catalog("company-roster")["companies"]}
        by_id = {row["id"]:row for row in routes["dispatches"]+routes["licensed"]}
        by_school = {row["id"]:row for row in studies["institutions"]}
        setup = (
            compile_markets(market,seed_function("SeedMarkets","PORT_MARKET_CATALOG"),11) +
            compile_dispatches(routes,seed_function("SeedRoutes","DISPATCH_CATALOG"),market) +
            compile_institutions(studies,seed_function("SeedStudies","BRANCH_RESEARCH"),companies,routes["licensed"])
        )
        cases = (
            ("Manila timber", (2,15,21), (5,), 24, 1611),
            ("Hue rice", (1,11,14,21), (4,9), 25, 1682),
        )
        with tempfile.TemporaryDirectory() as tmp:
            seed = Path(tmp)/"career.j"
            seed.write_bytes(setup)
            for path, voyages, syllabus, license_id, year in cases:
                with self.subTest(path=path):
                    self.setUp()
                    s = self.s
                    for field in ("DispatchFrom DispatchTo DispatchPay DispatchTitle DispatchBrief DispatchCarrier "
                                  "DispatchDeadline DispatchClosed PortName BranchStudyDone BranchStudyYear "
                                  "BranchStudyName BranchStudyPort BranchStudyRequires BranchStudyStudy BranchStudyTrust "
                                  "BranchStudyGold BranchStudyLumber BranchStudyEarlyPremium BranchStudyCompany "
                                  "BranchStudyForCompany BranchStudyTrade OriginalRank Allegiance CoastalWar PoliticalOwner PirateBanUntil OriginalDeclaredWar").split():
                        s["WC3Poc"+field] = defaultdict(int)
                    self.cash = 85
                    timber = [30]
                    reserve = []
                    location, lessons = [1], []
                    def pay(p,g,l):
                        if timber[0] < l or not self.cost(p,g,l):
                            return False
                        timber[0] -= l
                        return True
                    s.update(Player=int, WC3PocDispatchCount=0, WC3PocBranchStudyCount=0, WC3PocPortCount=11,
                             WC3Poc_StoryCost=pay, udg_Date=[1591], ModuloInteger=lambda a,b:a%b,
                             GetUnitName=str, WC3Poc_MarketPort=lambda p:location[0],
                             WC3Poc_OriginalSovereign=lambda _:None, IsPlayerEnemy=lambda *_:False,
                             WC3Poc_FindPortMatching=lambda p,u,k:k if u=="career-hull" and k==location[0] else 0,
                             IsPlayerAlly=lambda a,b:(a,b) in {(0,7),(7,0)},
                             WC3Poc_VeteranFreight=lambda p,u:reserve.append((p,u)))
                    s["WC3PocOriginalRank"][0]=3
                    s["WC3PocAllegiance"][0]=1
                    s["WC3PocCoastalWar"][1]=2
                    s["WC3PocPortVisitor"][0]="career-hull"
                    s["WC3PocPortName"].update({i:f"port {i}" for i in range(1,12)})
                    s["WC3Poc_BranchStudyLocalPrice"] = lambda p,n,y: s["WC3Poc_BranchStudyPrice"](n,y)
                    s["WC3Poc_SchoolVisitReady"] = lambda *_: True  # Economy model; physical visit checked separately.
                    run_functions(s, [(seed,v) for v in ("SeedMarkets","SeedRoutes","SeedStudies")] +
                                  [(SRC/file,"WC3Poc_"+name) for file,names in (
                                      ("country_identity.j","OriginalSponsor"),
                                      ("country.j","SponsorDispatchKind DispatchWindow"),
                                      ("institutions.j","BranchStudyPrice BranchStudyBlock StudyBranch"),
                                      ("dispatch.j","DispatchOffer DispatchRenewable DispatchTerms DispatchBook DispatchStart DispatchClose DispatchReturn"),
                                      ("market.j","MarketRestock"),
                                      ("trade_access.j","OriginalTradeRestricted TradeRestriction PoliticalTradeOpen"),
                                  ) for name in names.split()])
                    for fn in ("SeedMarkets","SeedRoutes","SeedStudies"):
                        s[fn]()

                    def sail(n, obstruct=False):
                        leg=by_id[n]
                        origin, dst, good, lots = (leg[k] for k in ("origin","destination","good","lots"))
                        location[0] = origin
                        # No transition resets cash, hold, local trust, or markets.
                        # A depleted origin must recover via the actual restock
                        # tick (the normal game timer runs it every 150 seconds).
                        for _ in range(5):
                            if s["WC3PocMarketOffer"][origin*16+good] >= lots:
                                break
                            s["WC3Poc_MarketRestock"]()
                            s["WC3PocCouncilRounds"] += 2
                        if not s["WC3Poc_DispatchOffer"](n):
                            s["WC3PocCouncilRounds"] += 3
                        quoted=s["WC3Poc_MarketLotEstimate"](0,origin,good,lots)
                        self.assertGreaterEqual(quoted,0)
                        before=self.cash
                        self.assertGreaterEqual(before,quoted+10)
                        for _ in range(lots):
                            s["WC3Poc_Trade"](0,origin,good,True)
                        self.assertEqual(self.cash,before-quoted)
                        if obstruct:
                            s["WC3PocPoliticalOwner"][dst]=2
                            s["WC3Poc_DispatchStart"](0,0,n)
                            self.assertEqual(self.cash,before-quoted)
                            s["WC3PocPoliticalOwner"][dst]=0
                        s["WC3Poc_DispatchStart"](0,0,n)
                        window=15 if good==1 else 12
                        self.assertEqual(s["WC3PocDispatchDeadline"][0],s["WC3PocCouncilRounds"]+window)
                        self.assertEqual(self.cash,before-quoted-10)
                        fee=0
                        if obstruct:
                            # A closure after departure holds the same cargo and
                            # reduces principal by 4; reopen/rebook must not repurchase it.
                            location[0]=dst
                            s["WC3PocPoliticalOwner"][dst]=2
                            s["WC3PocCouncilRounds"] += 1
                            self.assertFalse(s["WC3Poc_DispatchReturn"](0,0))
                            self.assertEqual(self.cash,before-quoted-10)
                            self.assertEqual(s["WC3Poc_TradeRestriction"](0,dst),3)
                            location[0]=origin
                            self.assertTrue(s["WC3Poc_DispatchReturn"](0,0))
                            self.assertFalse(s["WC3Poc_DispatchReturn"](0,0))
                            fee=4
                            self.assertEqual(self.cash,before-quoted-fee)
                            self.assertEqual(s["WC3PocCargoUsed"][0],lots)
                            self.assertFalse(s["WC3PocDispatchClosed"][n])
                            s["WC3PocPoliticalOwner"][dst]=0
                            if not s["WC3Poc_DispatchOffer"](n):
                                s["WC3PocCouncilRounds"] += 3
                                s["WC3Poc_MarketRestock"]()
                            s["WC3Poc_DispatchStart"](0,0,n)
                            self.assertEqual(self.cash,before-quoted-fee-10)
                        location[0]=dst
                        s["WC3PocCouncilRounds"] += 2
                        s["WC3Poc_DispatchClose"](0,0,True)
                        self.assertEqual(self.cash,before-quoted+leg["gold"]-fee)
                        self.assertEqual(s["WC3PocCargoUsed"][0],0)
                        return leg["gold"]-quoted-fee

                    earned=sum(sail(n) for n in voyages)
                    self.assertEqual(self.cash,85+earned)
                    self.assertGreaterEqual(earned,sum(by_school[n]["gold"] for n in syllabus))
                    s["WC3PocResearchStage"][0]=2
                    # Trust elsewhere is established before this accounting scenario.
                    for n in syllabus:
                        school=by_school[n]
                        loc=school["port"]
                        s["WC3PocPortRespect"][loc] = max(s["WC3PocPortRespect"][loc],school["trust"])
                        s["udg_Date"][0]=school["year"]-11
                        before=self.cash
                        s["WC3Poc_StudyBranch"](0,loc,n)
                        self.assertEqual(self.cash,before)
                        self.assertFalse(s["WC3PocBranchStudyDone"][n])
                        s["udg_Date"][0]=school["year"]
                        s["WC3Poc_StudyBranch"](0,loc,n)
                        s["WC3Poc_StudyBranch"](0,loc,n)
                        self.assertTrue(s["WC3PocBranchStudyDone"][n])
                        self.assertEqual(self.cash,before-school["gold"])
                        lessons.append(school["gold"])
                    self.assertEqual(s["udg_Date"][0],year)
                    earned_license=sail(license_id,obstruct=True)
                    self.assertGreater(earned_license,0)
                    self.assertEqual(self.cash,85+earned-sum(lessons)+earned_license)
                    self.assertEqual(timber[0],30-sum(by_school[n]["lumber"] for n in syllabus))
                    self.assertEqual(len(reserve),len(voyages)+1)
