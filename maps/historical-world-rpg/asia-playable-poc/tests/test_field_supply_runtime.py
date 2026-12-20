from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

HERE = Path(__file__).resolve().parents[1]

class FieldSupplyTests(unittest.TestCase):
    def setUp(self):
        fields = ("Allegiance CoastalWar FactionSeat PoliticalOwner WarEpisode FactionCampaignGoal FrontStage "
                  "FrontAssault CompanyUnit CompanyRations FactionSupplyReserve CompanyFieldWork "
                  "FieldSupplySource FieldSupplyTarget FieldSupplyFaction FieldSupplyRival FieldSupplyEpoch "
                  "FieldSupplyKey FieldSupplyCourier FieldSupplyFront")
        s = {f"WC3Poc{k}":defaultdict(int) for k in fields.split()}
        self.stock = {1:2,17:1}
        self.where = {"courier":1,"second":1,"replacement":1}
        self.hidden, self.loaded, self.illusory = set(), set(), set()
        self.front = "front"
        self.open = True
        s["WC3PocAllegiance"][0] = 1
        s["WC3PocCoastalWar"].update({1:2,2:1})
        s["WC3PocFactionSeat"][1] = 1
        s["WC3PocPoliticalOwner"].update({1:1,3:2})
        s["WC3PocWarEpisode"][1] = 9
        s["WC3PocFactionCampaignGoal"][1] = 3
        s["WC3PocFrontStage"][1] = 2
        s["WC3PocFrontAssault"][1] = "front"
        s["WC3PocCompanyUnit"].update({1:"courier",2:"second"})
        s["WC3PocCompanyRations"].update({1:2,2:4})
        s.update(Player=int, WC3Poc_WarehouseRow=lambda i,p:i*16+p,
                 WC3Poc_WarehouseKindCount=lambda row,g:self.stock.get(row,0),
                 WC3Poc_WarehouseSpend=lambda row,g,lot:self.stock.update({row:self.stock[row]-lot}),
                 WC3Poc_WarehouseAccess=lambda p,i,port: self.open,
                 WC3Poc_CrewAlive=lambda u,p:u in self.where and p == 0,
                 WC3Poc_FindPort=lambda p,u:self.where[u],
                 WC3Poc_FrontAlive=lambda u: bool(u) and u == self.front,
                 WC3Poc_OperatingCompany=lambda key,u,f,port:(s["WC3PocCompanyUnit"][key] == u
                     and self.where[u] == port and u not in self.loaded and u not in self.hidden
                     and s["WC3PocCompanyRations"][key] > 0),
                 IsUnitHidden=lambda u:u in self.hidden, IsUnitLoaded=lambda u:u in self.loaded,
                 IsUnitIllusion=lambda u:u in self.illusory)
        run_functions(s, [(HERE/"src/company.j",f"WC3Poc_FieldSupply{f}")
                          for f in ("Campaign","Pickup","Clear","Deliver")])
        self.s = s
        self.load = s["WC3Poc_FieldSupplyPickup"]
        self.deliver = s["WC3Poc_FieldSupplyDeliver"]
        self.clear = s["WC3Poc_FieldSupplyClear"]

    def test_real_warehouse_debit_and_exact_movement_credit_once(self):
        self.assertFalse(self.load(1,0,1,1,3,9,"front"))
        self.assertFalse(self.load(0,0,1,1,3,8,"front"))
        self.assertTrue(self.load(0,0,1,1,3,9,"front"))
        self.assertEqual(self.stock,{1:1,17:1})
        self.assertFalse(self.load(0,0,2,1,3,9,"front"))
        self.assertFalse(self.deliver(0,0,1))
        self.where["courier"] = 3
        self.assertFalse(self.deliver(0,0,2))
        self.s["WC3PocCompanyUnit"][1] = "replacement"
        self.assertFalse(self.deliver(0,0,1))
        self.s["WC3PocCompanyUnit"][1] = "courier"
        self.loaded.add("courier")
        self.assertFalse(self.deliver(0,0,1))
        self.loaded.clear()
        self.s["WC3PocFactionSupplyReserve"][1] = 3
        self.assertFalse(self.deliver(0,0,1))
        self.s["WC3PocFactionSupplyReserve"][1] = 1
        self.assertTrue(self.deliver(0,0,1))
        self.assertFalse(self.deliver(0,0,1))
        self.assertEqual(self.s["WC3PocFactionSupplyReserve"][1],2)
        self.assertEqual(self.s["WC3PocCompanyRations"][1],2)
        self.assertTrue(self.s["WC3PocCompanyFieldWork"][1])
        self.assertEqual(self.stock,{1:1,17:1})

    def test_target_source_and_war_changes_void_delivery_without_refund(self):
        self.assertTrue(self.load(0,0,1,1,3,9,"front"))
        self.where["courier"] = 3
        for field,key,new in [
            ("Allegiance",0,2),("WarEpisode",1,10),("PoliticalOwner",1,2),
            ("PoliticalOwner",3,1),("CoastalWar",2,0),("FactionCampaignGoal",1,4),
            ("FrontStage",1,1),("FrontAssault",1,"replaced front"),
        ]:
            slot = self.s[f"WC3Poc{field}"]
            prior = slot[key]
            slot[key] = new
            self.assertFalse(self.deliver(0,0,1),field)
            slot[key] = prior
        self.clear(0)
        self.assertFalse(self.deliver(0,0,1))
        self.assertEqual(self.stock[1],1)
        self.assertEqual(self.s["WC3PocFactionSupplyReserve"][1],0)
