from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src" / "panel.j"


class WarehouseBulkMenuTests(unittest.TestCase):
    def test_quotes_exact_unreserved_lawful_prefix_and_rejects_changed_provenance(self):
        g = {}
        for k in ("BulkBasis BulkOrigin Basis Origin Good Count").split():
            g["WC3PocWarehouse"+k] = defaultdict(int)
        g.update(WC3PocCargo={4:5}, WC3PocCargoUsed={0:5}, WC3PocDispatchActive={0:1},
                 WC3PocDispatchGood={1:4}, WC3PocDispatchLots={1:2},
                 WC3PocLotBasis={12:14,13:16,14:20}, WC3PocLotOrigin={12:2,13:3,14:4},
                 WC3PocLotIllicit={12:False,13:False,14:True}, WC3PocMarketGoods=6,
                 WC3Poc_WarehouseRow=lambda i,p:i*16+p, WC3Poc_WarehouseAccess=lambda *_:True,
                 WC3Poc_FindPortMatching=lambda p,u,at:at if u=="ship" else 0,
                 WC3Poc_LotBase=lambda *_:10, WC3Poc_HoldCapacity=lambda *_:7)
        run_functions(g,[(SRC,"WC3Poc_WarehouseBulkQuote")])
        quote=g["WC3Poc_WarehouseBulkQuote"]
        self.assertEqual(quote(0,0,2,"ship",4,8,True,True),2)
        self.assertEqual(quote(0,0,2,"ship",4,2,True,False),2)
        self.assertEqual(quote(0,0,2,"foreign",4,2,True,False),0)
        g["WC3PocLotOrigin"][13]=6
        self.assertEqual(quote(0,0,2,"ship",4,2,True,False),0)
        g["WC3PocWarehouseCount"][2]=4
        g["WC3PocWarehouseGood"].update({16:4,17:1,18:4,19:4})
        g["WC3PocWarehouseBasis"].update({16:10,17:5,18:12,19:14})
        g["WC3PocWarehouseOrigin"].update({16:1,17:2,18:7,19:8})
        self.assertEqual(quote(0,0,2,"ship",4,8,False,True),2)
        self.assertEqual(quote(0,0,2,"ship",4,2,False,False),2)
        self.assertEqual(g["WC3PocWarehouseCount"][2],4)
        g["WC3PocWarehouseBasis"][18]=13
        self.assertEqual(quote(0,0,2,"ship",4,2,False,False),0)
