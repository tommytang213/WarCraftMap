from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src" / "panel.j"


class ExchangeMenuTests(unittest.TestCase):
    def test_stale_exchange_term_price_and_works_never_commit(self):
        calls = []
        live = {"price":7, "deputy":2}
        g=dict(WC3PocWarehouseMenuMode={0:10}, WC3PocWarehouseMenuAt={0:2},
               WC3PocCarrier={0:None}, WC3PocCargoUsed={0:0}, WC3PocPortVisitor={0:"home"},
               WC3PocWarehouseMenuShip={0:"home"}, WC3PocHarborPanel={0:"ledger"},
               WC3PocMarketGoods=6, WC3Poc_LocalPort=lambda _:2,
               DialogDisplay=lambda *a:None, WC3Poc_WarehouseAccess=lambda *_:True,
               WC3Poc_Say=lambda *_:None, WC3Poc_WarehouseMenuShow=lambda *a:None,
               WC3Poc_RelicWorkshopReady=lambda *_:False, WC3Poc_AccessoryShow=lambda *_:None,
                 WC3Poc_WarehouseDeposit=lambda *a:False,
               WC3Poc_WarehouseWithdraw=lambda *a:False, WC3Poc_WarehouseDonate=lambda *a:False,
               WC3PocWarehouseBulkGood={}, WC3PocWarehouseBulkLimit={}, I2S=str,
               WC3Poc_WarehouseBatch=lambda *a:0, WC3Poc_WarehouseBulkQuote=lambda *a:0,
               WC3PocExchangeUntil={2:10}, WC3PocSteward={2:1}, WC3Poc_OfficeOnDuty=lambda p:live["deputy"],
               WC3PocCivicCredits={2:30}, WC3PocExchangeMenuTerm={0:10},
               WC3PocExchangeMenuSteward={0:1}, WC3PocExchangeMenuDeputy={0:2},
               WC3PocExchangeMenuWorks={0:30}, WC3PocExchangeMenuQuote={4:6},
               WC3Poc_ExchangeCommission=lambda *a:calls.append(("commission",*a)),
               WC3Poc_ExchangeActive=lambda *a:True,
               WC3Poc_ExchangeDeal=lambda *a:calls.append(("trade",*a)),
               WC3Poc_Bid=lambda *a:live["price"], WC3Poc_BuyPrice=lambda *a:live["price"])
        run_functions(g, [(SRC,"WC3Poc_WarehouseMenuAction")])
        action=g["WC3Poc_WarehouseMenuAction"]
        live["price"]=6
        action(0,0,4)
        live["price"]=7
        live["deputy"]=3
        action(0,0,4)
        g["WC3PocExchangeUntil"][2]=11
        live["deputy"]=2
        action(0,0,4)
        self.assertEqual(calls,[])
        g["WC3PocExchangeUntil"][2]=10
        action(0,0,4)
        self.assertEqual(calls,[("trade",0,2,4,False)])
        g["WC3PocWarehouseMenuMode"][0]=11
        g["WC3PocCivicCredits"][2]=29
        action(0,0,12)
        self.assertEqual(len(calls),1)
        g["WC3PocCivicCredits"][2]=30
        action(0,0,12)
        self.assertEqual(calls[-1],("commission",0,2))
