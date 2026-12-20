from collections import defaultdict
from itertools import product
import json
import unittest
from pathlib import Path

from jass_subset import run_functions
from port_catalog import compile_markets

HERE = Path(__file__).resolve().parents[1]


class MarketCatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "scenario/markets.json").read_text())
        self.src = (HERE / "src/market.j").read_bytes()

    def test_ports_have_price_spreads_and_at_least_one_profitable_outlet(self):
        result = compile_markets(self.data, self.src, 11)
        self.assertEqual(result.count(b"set WC3PocOfferPrice["), 66)
        for here in self.data["ports"]:
            other = [p for p in self.data["ports"] if p is not here]
            self.assertTrue(any(p["bid"][g - 1] > here["offer"][g - 1]
                                for p in other for g in here["surplus"]))
            for ask, bid in zip(here["offer"], here["bid"]):
                self.assertGreater(ask - 2, bid + 1)

    def test_same_port_profit_is_rejected(self):
        self.data["ports"][0]["bid"][0] = self.data["ports"][0]["offer"][0] - 3
        with self.assertRaisesRegex(ValueError, "arbitrage"):
            compile_markets(self.data, self.src, 11)


class ScenarioPriceStressTests(unittest.TestCase):
    def test_composed_bulletins_keep_real_same_port_sale_below_cost(self):
        # Deliberately allow impossible chronology overlaps: pricing should
        # stay safe after adding any authored branch, not only a name list.
        here = HERE / "scenario"
        ports = json.loads((here / "markets.json").read_text())["ports"]
        ordinary = json.loads((here / "gazette.json").read_text())
        dated = json.loads((here / "chronicle.json").read_text())
        state = {f"WC3Poc{k}": defaultdict(int) for k in (
            "OfferCap DemandCap MarketDemand MarketOffer PoliticalPressure OfferPrice BidPrice "
            "GazetteAskNow GazetteBidNow PortRespect PiracyRiskUntil").split()}
        tariff = [0, 0]
        state.update(IMinBJ=min, IMaxBJ=max, WC3PocCouncilRounds=10,
                     WC3Poc_AccordTariff=lambda *_:tariff[0],
                     WC3Poc_RecognitionTariff=lambda *_:tariff[1])
        run_functions(state, [(HERE / "src/market.j", "WC3Poc_"+n) for n in
                              ("MarketPressureAtLevels", "MarketPressureAtStock", "MarketPressure",
                               "BuyPriceAtLevels", "BuyPriceAtStock", "BuyPrice", "BidAtDemand", "Bid")])
        buy, bid = state["WC3Poc_BuyPrice"], state["WC3Poc_Bid"]
        for harbor in ports:
            port = harbor["port"]
            for good, (ask, offer_bid) in enumerate(zip(harbor["offer"], harbor["bid"], strict=True), 1):
                key = port * 16 + good
                variants = []
                for row in ordinary:
                    if (row["port"], row["good"]) == (port, good):
                        variants.append([(0, 0), (row["askDelta"], row["bidDelta"])])
                for row in dated:
                    if (row["port"], row["good"]) == (port, good):
                        effects = [(0, 0), (row["normalAsk"], row["normalBid"]),
                                   (row["divertedAsk"], row["divertedBid"])]
                        if "legacy" in row:
                            effects.append((row["legacy"]["ask"], row["legacy"]["bid"]))
                        variants.append(effects)
                totals = {(0, 0)}
                for effects in variants:
                    totals = {(a + x, b + y) for a,b in totals for x,y in effects}
                state["WC3PocOfferPrice"][key] = ask
                state["WC3PocBidPrice"][key] = offer_bid
                state["WC3PocOfferCap"][key] = state["WC3PocDemandCap"][key] = 8
                for (delta_ask, delta_bid), stock, demand, respect, condition in product(
                    totals, (1, 3, 5, 8), (1, 8), (-4, 0, 8), (0, 1, 2, 3),
                ):
                    state["WC3PocMarketOffer"][key] = stock
                    state["WC3PocMarketDemand"][key] = demand
                    state["WC3PocPortRespect"][port] = respect
                    state["WC3PocGazetteAskNow"][key] = delta_ask
                    state["WC3PocGazetteBidNow"][key] = delta_bid
                    tariff[:] = ((0,0),(1,0),(0,1),(1,1))[condition]
                    state["WC3PocPoliticalPressure"][port] = 5 if condition == 2 else 0
                    state["WC3PocPiracyRiskUntil"][port] = 11 if condition == 3 else 0
                    cost = buy(0, port, key)
                    state["WC3PocMarketOffer"][key] -= 1
                    paid = bid(0, port, key)
                    self.assertGreater(cost, paid, (port, good, stock, respect, delta_ask, delta_bid))
