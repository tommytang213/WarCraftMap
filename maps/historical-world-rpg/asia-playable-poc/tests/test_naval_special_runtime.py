from collections import defaultdict
from pathlib import Path
import unittest
from jass_subset import run_functions

SRC=Path(__file__).resolve().parents[1]/"src"/"naval.j"


class FleetSpecialTests(unittest.TestCase):
    def test_provision_and_station_use_real_stock_and_one_port_service_window(self):
        spends=[]
        fields=dict(Ship={1:"junk",2:"guard"}, ShipVariant={1:4,2:6}, Cargo={1:2},
                    CargoUsed={0:2},Carrier={0:"junk"},DispatchActive={0:1},
                    MarketOffer={33:1},OfferCap={33:4},PoliticalPressure={2:0},
                    Steward={2:1},PiracyRiskUntil={2:16},FleetServiceAfter={})
        g={f"WC3Poc{k}":defaultdict(int,v) for k,v in fields.items()}
        g.update(WC3PocPortCount=11,WC3PocCouncilRounds=10,GetOwningPlayer=lambda _:0,
                 GetUnitTypeId=lambda _:1,GetWidgetLife=lambda _:500,IsUnitHidden=lambda _:False,
                 IsUnitLoaded=lambda _:False,IsUnitIllusion=lambda _:False,
                 WC3Poc_FindPortMatching=lambda p,u,port:2,
                 WC3Poc_ShipAssigned=lambda *_:False,WC3Poc_PoliticalTradeOpen=lambda *_:True,
                 WC3Poc_Say=lambda *_:None,WC3Poc_HasIllicitPrefix=lambda *_:False,
                 WC3Poc_LotUse=lambda *a:spends.append(("lots",*a)),
                 WC3Poc_WarehouseRow=lambda i,port:port,WC3Poc_WarehouseAccess=lambda *_:True,
                 WC3Poc_WarehouseKindCount=lambda *_:1,WC3Poc_WarehouseSpend=lambda *a:spends.append(("wood",*a)),
                 WC3Poc_PiracySuppress=lambda *_:True)
        run_functions(g,[(SRC,"WC3Poc_ShipSpecial")])
        act=g["WC3Poc_ShipSpecial"]
        self.assertFalse(act(0,0,1,2))
        g["WC3PocDispatchActive"][0]=0
        self.assertFalse(act(0,0,1,3))
        self.assertTrue(act(0,0,1,2))
        self.assertEqual((g["WC3PocCargo"][1],g["WC3PocCargoUsed"][0],g["WC3PocCarrier"][0]),(0,0,None))
        self.assertEqual(g["WC3PocMarketOffer"][33],3)
        self.assertEqual(spends,[("lots",0,0,1,2,0,0)])
        self.assertFalse(act(0,0,2,2))
        g["WC3PocCouncilRounds"]=13
        g["WC3Poc_PiracySuppress"]=lambda *_:False
        self.assertFalse(act(0,0,2,2))
        g["WC3Poc_PiracySuppress"]=lambda *_:True
        self.assertTrue(act(0,0,2,2))
        self.assertEqual(spends[-1],("wood",2,6,1))
