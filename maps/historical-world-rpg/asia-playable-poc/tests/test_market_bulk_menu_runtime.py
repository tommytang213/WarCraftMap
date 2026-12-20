from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src" / "panel.j"


class MarketBulkMenuTests(unittest.TestCase):
    def test_quote_and_checkout_reject_stale_port_carrier_price_and_sell_prefix(self):
        live = {"port":2, "open":True, "gold":20, "bump":0}
        calls=[]
        g=dict(WC3PocMarketMenuPort={0:2}, WC3PocMarketMenuVisitor={0:"ship"},
               WC3PocCargoUsed={0:5}, WC3PocCarrier={0:"ship"}, WC3PocPortVisitor={0:"ship"},
               WC3PocCargo={1:5}, WC3PocDispatchActive={0:1},
               WC3PocDispatchGood={1:1}, WC3PocDispatchLots={1:2},
               WC3PocMarketOffer={33:8}, WC3PocMarketDemand={33:5},
               WC3PocLotIllicit={12:False,13:False,14:True},
               WC3PocLotBasis={12:3,13:4}, WC3PocLotOrigin={12:1,13:3},
               WC3PocMarketBulkChoice={0:0}, WC3PocMarketBulkLimit={0:2},
               WC3PocMarketBulkBasis=defaultdict(int),WC3PocMarketBulkPrice=defaultdict(int),
               WC3PocMarketBulkOrigin=defaultdict(int), PLAYER_STATE_RESOURCE_GOLD=0,
               ModuloInteger=lambda a,b:a%b, GetPlayerId=int, IMinBJ=min,
               WC3Poc_MarketPeekPort=lambda _:live["port"],
               WC3Poc_PoliticalTradeOpen=lambda *a:live["open"],
               WC3Poc_HoldCapacity=lambda *a:10, WC3Poc_LotBase=lambda *a:10,
               WC3Poc_BuyPriceAtStock=lambda i,p,k,stock:13-stock+live["bump"],
               WC3Poc_BidAtDemand=lambda i,p,k,demand:demand+live["bump"],
               GetPlayerState=lambda *a:live["gold"],WC3Poc_Say=lambda *a:None,
               WC3Poc_Trade=lambda *a:calls.append(a))
        g.update(WC3PocMarketWorldSite={0:5}, WC3PocWorldBoundSite={0:5},
                 WC3PocWorldRole={5:2}, WC3PocWorldWharf=2, WC3PocWorldLive=True,
                 WC3PocWorldBoundActor={0:"ship"}, WC3Poc_LocalPort=lambda _:live["port"])
        run_functions(g,[(SRC,"WC3Poc_MarketWorldCurrent"),(SRC,"WC3Poc_MarketBulkQuote"),(SRC,"WC3Poc_MarketBulkCommit")])
        quote, commit = g["WC3Poc_MarketBulkQuote"], g["WC3Poc_MarketBulkCommit"]
        self.assertEqual(quote(0,0,0,2,True),11)
        live["gold"]=10
        self.assertFalse(commit(0,0,2))
        live["gold"]=11
        for field,bad,ok in (("open",False,True),("port",3,2),("bump",1,0)):
            live[field]=bad
            self.assertFalse(commit(0,0,2))
            live[field]=ok
        g["WC3PocWorldBoundSite"][0]=0
        self.assertFalse(commit(0,0,2))
        g["WC3PocWorldBoundSite"][0]=5
        g["WC3PocCarrier"][0]="changed"
        self.assertFalse(commit(0,0,2))
        g["WC3PocCarrier"][0]="ship"
        self.assertFalse(commit(1,0,2))
        self.assertEqual(calls,[])
        self.assertTrue(commit(0,0,2))
        self.assertEqual(calls,[(0,2,1,True)]*2)
        self.assertEqual(quote(0,0,6,2,True),9)
        self.assertEqual(quote(0,0,6,3,True),-1)
        g["WC3PocMarketBulkChoice"][0]=6
        g["WC3PocLotBasis"][13]=7
        self.assertFalse(commit(0,0,2))
        self.assertEqual(len(calls),2)
        g["WC3PocLotBasis"][13]=4
        self.assertTrue(commit(0,0,2))
        self.assertEqual(calls[-2:],[(0,2,1,False)]*2)
