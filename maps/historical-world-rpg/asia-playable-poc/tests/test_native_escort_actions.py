from collections import defaultdict
from pathlib import Path
import json, unittest
from jass_subset import run_functions
from test_import_runtime import ImportTrafficTests
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'src'

class NativeEscortTests(unittest.TestCase):
    def setUp(self):
        self.f=ImportTrafficTests();self.f.setUp();g=self.f.s;self.g=g
        self.pings=[];self.stocks=[]
        g['WC3PocShip']=defaultdict(lambda:None,g['WC3PocShip'])
        g.update(WC3PocWorldPort={1:1,2:2},WC3PocWorldRole={1:2,2:2},WC3PocWorldWharf=2,
            WC3PocNativeMarketMode=defaultdict(int),
            WC3Poc_WorldActorAllowed=lambda p,site,u:p==0 and u=='escort' and self.f.escort_owner==p,
            WC3Poc_UsesBerth=lambda u:u=='escort',
            WC3Poc_OriginalShipDock=self.original_dock,
            WC3Poc_ShipSelect=self.select,GetUnitName=str,
            PingMinimapForPlayer=lambda *a:self.pings.append(a),
            AddItemToStock=lambda *a:self.stocks.append(a))
        run_functions(g,[(SRC/'world_native_contacts.j','WC3Poc_NativeEscort'+n) for n in ('Number','Stock','Action')])
        self.action=g['WC3Poc_NativeEscortAction']
    def select(self,p,i,n):
        self.g['WC3PocShipSelected'][i]=i*8+n;return True
    def original_dock(self,p,u,port):
        if not self.f.at_berth:return False
        self.g['WC3PocShip'][p*8+7]=u;self.g['WC3PocShipSelected'][p]=p*8+7;return True
    def test_live_exact_escort_then_original_settlement_no_extra_payment(self):
        g=self.g
        self.assertFalse(self.action(0,0,1,'escort',1))
        self.assertTrue(self.f.sail(1))
        self.assertFalse(self.action(0,0,2,'escort',1))
        g['WC3PocNativeMarketMode'][1]=1
        self.assertFalse(self.action(0,0,1,'escort',1))
        g['WC3PocNativeMarketMode'][1]=0;g['WC3PocShipClass'][1]=1
        self.assertFalse(self.action(0,0,1,'escort',1))
        g['WC3PocShipClass'][1]=2
        g['WC3PocCargoUsed']={0:5};g['WC3PocCarrier']={0:'different ship'}
        self.assertTrue(self.action(0,0,1,'escort',1));self.assertFalse(self.action(0,0,1,'escort',1))
        self.assertEqual(g['WC3PocImportEscortHull'][1],'escort');self.assertEqual(len(self.pings),1)
        self.f.step(1);self.f.x=self.f.escort_x=500
        self.f.step(1);self.f.step(1);self.f.step(1)
        self.assertEqual(self.f.paid,[(0,-36,0)])
        self.assertEqual(g['WC3PocCargoUsed'],{0:5});self.assertEqual(g['WC3PocCarrier'],{0:'different ship'})
    def test_original_warship_and_foreign_ownership(self):
        g=self.g;g['WC3PocShip'][1]=None
        self.assertTrue(self.f.sail(1));self.f.escort_raw='h003'
        self.assertFalse(self.action(0,0,1,'escort',1))
        self.f.escort_raw='h01S';self.f.escort_owner=1
        self.assertFalse(self.action(0,0,1,'escort',1))
        self.f.escort_owner=0;self.f.at_berth=False
        self.assertFalse(self.action(0,0,1,'escort',1))
        self.f.at_berth=True
        self.assertTrue(self.action(0,0,1,'escort',1));self.assertEqual(g['WC3PocImportEscortKey'][1],7)
    def test_exact_origin_only_one_stock(self):
        routes=json.loads((ROOT/'scenario/imports.json').read_text());g=self.g
        g['WC3PocImportCount']=len(routes);g['WC3PocImportSource'].update({r['id']:r['source'] for r in routes})
        for port in range(1,12):
            self.stocks.clear();g['WC3Poc_NativeEscortStock']('wharf',port)
            self.assertEqual(self.stocks,[('wharf','ZEV'+str(r['id']),1,1) for r in routes if r['source']==port])
