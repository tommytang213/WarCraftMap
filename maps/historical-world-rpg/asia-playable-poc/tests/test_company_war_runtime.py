from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "company.j"


class CompanyWarRuntimeTests(unittest.TestCase):
    def test_only_local_commissioned_companies_can_spend_rations_on_war_orders(self):
        fields = (
            "Allegiance CoastalWar CompanyUnit CompanyRations CompanyFieldWork FactionCampaignGoal "
            "PoliticalOwner PoliticalSortieRound PoliticalReliefRound PoliticalPressure FrontSupportRound"
        )
        s = {f"WC3Poc{field}": defaultdict(int) for field in fields.split()}
        for field, values in {
            "Allegiance": {0: 1, 1: 2, 2: 0}, "CoastalWar": {1: 2, 2: 1},
            "CompanyUnit": {1: "attacker", 2: "sameSide", 9: "defender", 17: "neutral"},
            "CompanyRations": {1: 7, 2: 7, 9: 7, 17: 7},
            "FactionCampaignGoal": {1: 3}, "PoliticalOwner": {3: 2, 4: 2},
            "PoliticalPressure": {3: 7},
        }.items():
            s[f"WC3Poc{field}"].update(values)
        location = {"attacker": 4, "sameSide": 3, "defender": 3, "neutral": 3}
        owner = {"attacker": 0, "sameSide": 0, "defender": 1, "neutral": 2}
        s.update(GetPlayerId=lambda p: p, WC3Poc_CrewAlive=lambda u, p: owner.get(u) == p,
                 WC3Poc_FindPort=lambda p, u: location[u], WC3PocCouncilRounds=4,
                 IMinBJ=min, IMaxBJ=max, WC3Poc_Say=lambda *_: None)
        run_functions(s, [(SRC, "WC3Poc_CompanyWarOrder")])
        order = s["WC3Poc_CompanyWarOrder"]
        pressure, rations = s["WC3PocPoliticalPressure"], s["WC3PocCompanyRations"]
        order(2, 17, False)
        order(0, 1, True)
        self.assertEqual(pressure[3], 7)
        self.assertEqual([rations[17], rations[1]], [7, 7])
        location["attacker"] = 3
        order(0, 1, True)
        self.assertEqual(pressure[3], 8)
        self.assertTrue(s["WC3PocCompanyFieldWork"][1])
        self.assertFalse(s["WC3PocCompanyFieldWork"][2])
        self.assertEqual(s["WC3PocPoliticalOwner"][3], 2)
        self.assertEqual(rations[1], 5)
        order(1, 9, False)
        self.assertEqual(pressure[3], 5)
        order(0, 2, True)
        order(1, 9, False)
        self.assertEqual(pressure[3], 5)
        self.assertEqual([rations[2], rations[9]], [7, 5])
        s["WC3PocCouncilRounds"] += 1
        order(0, 2, True)
        self.assertEqual(pressure[3], 7)
        self.assertEqual(rations[2], 5)

    def test_convoy_requires_exact_carrier_and_unreserved_rice(self):
        fields = (
            "Allegiance FactionSeat DispatchActive DispatchGood DispatchLots Carrier "
            "PoliticalOwner CoastalWar FactionCampaignGoal FactionSupplyReserve Cargo CargoUsed PortName"
        )
        s = {f"WC3Poc{field}": defaultdict(int) for field in fields.split()}
        for field, values in {
            "Allegiance": {0: 1}, "FactionSeat": {1: 1},
            "DispatchActive": {0: 4}, "DispatchGood": {4: 1}, "DispatchLots": {4: 1},
            "Carrier": {0: "packet"}, "PoliticalOwner": {1: 1, 3: 2},
            "CoastalWar": {1: 2}, "FactionCampaignGoal": {1: 3},
            "Cargo": {1: 2}, "CargoUsed": {0: 2}, "PortName": {1: "Seat"},
        }.items():
            s[f"WC3Poc{field}"].update(values)
        spent, local, opened = [], {"packet": 0, "bystander": 1}, [True]
        s["WC3PocLotIllicit"] = defaultdict(bool)
        s.update(WC3Poc_FindPortMatching=lambda p, u, n: local[u],
                 WC3Poc_PoliticalTradeOpen=lambda p,port:opened[0], WC3Poc_MarketClosedMessage=lambda *_:"closed",
                 WC3Poc_LotUseRange=lambda *args: spent.append(args), WC3Poc_Say=lambda *_: None,
                 WC3Poc_WarObjective=lambda _: 3, WC3PocWorldLive=False, WC3Poc_CompanySupplyLocal=lambda *_:True)
        run_functions(s, [(SRC.with_name("merchant.j"), "WC3Poc_"+n) for n in ("LotBase","LawfulCargoAt")])
        run_functions(s, [(SRC, "WC3Poc_CompanySupplySeat"), (SRC, "WC3Poc_CompanyConvoy")])
        deliver = s["WC3Poc_CompanyConvoy"]
        deliver(0, 0)
        self.assertFalse(spent)
        local["packet"] = 1
        opened[0]=False
        deliver(0,0)
        opened[0]=True
        s["WC3PocLotIllicit"][33]=True
        deliver(0,0)
        self.assertEqual(spent,[])
        self.assertEqual(s["WC3PocCargo"][1],2)
        s["WC3PocLotIllicit"][33]=False
        s.update(WC3PocWorldLive=True, GetPlayerId=int,
                 WC3PocWorldBoundSite={0:2}, WC3PocWorldPort={1:1,2:2},
                 WC3PocWorldRole={1:5,2:5}, WC3PocWorldCouncil=5, WC3PocWorldMuster=6,
                 WC3PocWorldBoundActor={0:"captain"}, WC3PocWorldBoundVessel={0:None},
                 WC3PocWorldBoundCompany={0:None}, WC3PocPortVisitor={0:"captain"},
                 WC3Poc_LocalPort=lambda _:s["WC3PocWorldPort"][s["WC3PocWorldBoundSite"][0]])
        run_functions(s,[(SRC,"WC3Poc_CompanySupplyLocal")])
        deliver(0,0)
        self.assertEqual(spent,[])  # Cargo ship waits at seat, but council A is selected.
        s["WC3PocWorldBoundSite"][0]=1
        s["WC3PocPortVisitor"][0]="bystander"
        deliver(0,0)
        self.assertEqual(spent,[])
        s["WC3PocPortVisitor"][0]="captain"
        deliver(0, 0)
        deliver(0, 0)
        self.assertEqual(spent, [(0, 0, 1, 1, 1, 0, 0)])
        self.assertEqual(s["WC3PocCargo"][1], 1)
        self.assertEqual(s["WC3PocFactionSupplyReserve"][1], 1)
        self.assertEqual(s["WC3PocCarrier"][0], "packet")

    def test_local_warehouse_donation_stocks_real_campaign_and_preserves_bonded_lots(self):
        data = {
            "Allegiance": {0: 1, 1: 1}, "FactionSeat": {1: 1}, "PoliticalOwner": {1: 1},
            "CoastalWar": {1: 2, 2: 1}, "FactionCampaignGoal": {1: 3}, "FactionSupplyReserve": {1: 0},
            "WarehouseCount": {1: 2, 17: 1}, "WarehouseGood": {8: 1, 9: 2, 136: 1},
            "WarehouseBasis": {8: 19, 9: 26, 136: 20}, "WarehouseOrigin": {8: 2, 9: 5, 136: 3},
            "MerchantScore": {0: 6}, "ResearchStage": {}, "PortRespect": {},
            "Cargo": {1: 2}, "DispatchActive": {0: 4}, "MarketOffer": {17: 8},
        }
        s = {f"WC3Poc{k}": defaultdict(int, v) for k,v in data.items()}
        position, opened = [0], [True]
        s.update(WC3PocPortCount=11, WC3Poc_PoliticalTradeOpen=lambda *_:opened[0],
                 WC3Poc_FindPortMatching=lambda *_:position[0],
                 WC3Poc_WarObjective=lambda _:3, WC3Poc_Say=lambda *_:None, WC3PocWorldLive=False, WC3Poc_CompanySupplyLocal=lambda *_:True)
        run_functions(s, [(SRC, "WC3Poc_"+n) for n in ("CompanySupplySeat", "CompanyConvoyStore")] +
                      [(SRC.with_name("warehouse.j"), "WC3Poc_Warehouse"+n) for n in
                       ("Remove", "KindCount", "Spend", "Row", "Access")] +
                      [(SRC.with_name("politics.j"), "WC3Poc_CampaignSupply")])
        donate, spend = s["WC3Poc_CompanyConvoyStore"], s["WC3Poc_CampaignSupply"]
        def counts():
            return s["WC3PocWarehouseCount"][1], s["WC3PocWarehouseCount"][17], s["WC3PocFactionSupplyReserve"][1]
        donate(0, 0)
        position[0] = 1
        opened[0] = False
        donate(0, 0)
        opened[0] = True
        donate(1, 1)
        s["WC3PocPoliticalOwner"][1] = 2
        donate(0, 0)
        s["WC3PocPoliticalOwner"][1] = 1
        s["WC3PocFactionSupplyReserve"][1] = 3
        donate(0, 0)
        self.assertEqual(counts(), (2, 1, 3))
        s["WC3PocFactionSupplyReserve"][1] = 0
        s.update(WC3PocWorldLive=True, GetPlayerId=int,
                 WC3PocWorldBoundSite={0:2}, WC3PocWorldPort={1:1,2:2},
                 WC3PocWorldRole={1:6,2:5}, WC3PocWorldCouncil=5, WC3PocWorldMuster=6,
                 WC3PocWorldBoundActor={0:"captain"}, WC3PocWorldBoundVessel={0:None},
                 WC3PocWorldBoundCompany={0:None}, WC3PocPortVisitor={0:"captain"},
                 WC3Poc_LocalPort=lambda _:s["WC3PocWorldPort"][s["WC3PocWorldBoundSite"][0]])
        run_functions(s,[(SRC,"WC3Poc_CompanySupplyLocal")])
        donate(0,0)
        self.assertEqual(counts(),(2,1,0))
        s["WC3PocWorldBoundSite"][0]=1
        s["WC3PocPortVisitor"][0]="bystander"
        donate(0,0)
        self.assertEqual(counts(),(2,1,0))
        s["WC3PocPortVisitor"][0]="captain"
        donate(0, 0)
        donate(0, 0)
        self.assertEqual(counts(), (1, 1, 1))
        self.assertEqual((s["WC3PocWarehouseGood"][8], s["WC3PocWarehouseBasis"][8],
                          s["WC3PocWarehouseOrigin"][8]), (2, 26, 5))
        self.assertEqual((s["WC3PocCargo"][1], s["WC3PocDispatchActive"][0]), (2, 4))
        self.assertTrue(spend(1))
        self.assertEqual((s["WC3PocFactionSupplyReserve"][1], s["WC3PocMarketOffer"][17]), (0, 8))
        self.assertTrue(spend(1))
        self.assertEqual(s["WC3PocMarketOffer"][17], 7)

    def test_reinforce_requires_original_supplied_company_still_at_inland_post(self):
        fields = (
            "Allegiance CoastalWar CompanyUnit CompanyRations FactionCampaignGoal "
            "PoliticalOwner PoliticalSortieRound FrontSupportRound FrontSupportKey FrontSupportUnit "
            "FrontPostX FrontPostY FrontStage CompanyRole CompanyVariant CompanyOfferSupport CompanyOfferSupportCost"
        )
        s = {f"WC3Poc{field}": defaultdict(int) for field in fields.split()}
        for field, values in {
            "Allegiance": {0: 1, 1: 1}, "CoastalWar": {1: 2, 2: 1},
            "CompanyUnit": {1: "attacker", 9: "sameSide"},
            "CompanyRations": {1: 4, 9: 6}, "FactionCampaignGoal": {1: 3},
            "PoliticalOwner": {3: 2}, "FrontPostX": {3: 1000}, "FrontStage": {1: 2},
        }.items():
            s[f"WC3Poc{field}"].update(values)
        pos = {"attacker": 700, "sameSide": 1000}
        owners = {"attacker": 0, "sameSide": 1}
        s.update(GetPlayerId=int, Player=int, GetUnitTypeId=lambda u: 1 if u in pos else 0,
                 GetUnitX=pos.get, GetUnitY=lambda _: 0, GetOwningPlayer=owners.get,
                 GetWidgetLife=lambda _: 75.0, IsUnitHidden=lambda _: False,
                 IsUnitLoaded=lambda _: False, WC3PocCouncilRounds=4, I2R=float)
        garrison = SRC.parent / "garrison.j"
        run_functions(s, [(SRC, "WC3Poc_RationBurn"), (SRC, "WC3Poc_CompanyFrontSupport"),
                          (garrison, "WC3Poc_OperatingCompany"), (garrison, "WC3Poc_FrontSupportBonus")])
        order, bonus = s["WC3Poc_CompanyFrontSupport"], s["WC3Poc_FrontSupportBonus"]
        self.assertFalse(order(0, 9))  # Another captain's company.
        self.assertFalse(order(0, 1))  # Near the coast, not at the post.
        pos["attacker"] = 1000
        s["WC3PocFrontStage"][1] = 1
        self.assertFalse(order(0, 1))
        s["WC3PocFrontStage"][1] = 2
        s["WC3PocPoliticalSortieRound"][3] = 5
        self.assertFalse(order(0, 1))
        s["WC3PocPoliticalSortieRound"][3] = 0
        self.assertTrue(order(0, 1))
        self.assertFalse(order(1, 9))
        self.assertEqual((s["WC3PocCompanyRations"][1], s["WC3PocCompanyRations"][9]), (2, 6))
        self.assertEqual(bonus(1, 3), 0.0)
        s["WC3PocCouncilRounds"] = 5
        self.assertEqual(bonus(1, 3), 1.25)
        s["WC3PocCompanyRole"][1] = 2
        self.assertEqual(bonus(1, 3), 1.5)  # Qualified bows trade higher muster cost for stronger support.
        s["WC3PocCompanyUnit"][1] = "sameSide"
        self.assertEqual(bonus(1, 3), 0.0)
        s["WC3PocCompanyUnit"][1] = "attacker"
        s["WC3PocCouncilRounds"] = 6
        self.assertEqual(bonus(1, 3), 0.0)

    def test_mounted_reinforcement_burns_three_rations_and_adds_two_resistance_damage(self):
        fields = ("Allegiance CoastalWar CompanyUnit CompanyRations FactionCampaignGoal PoliticalOwner "
                  "PoliticalSortieRound FrontSupportRound FrontSupportKey FrontSupportUnit "
                  "FrontPostX FrontPostY FrontStage CompanyRole CompanyVariant CompanyOfferSupport CompanyOfferSupportCost")
        s = {f"WC3Poc{field}": defaultdict(int) for field in fields.split()}
        for field, values in {
            "Allegiance": {0: 1}, "CoastalWar": {1: 2, 2: 1}, "CompanyUnit": {1: "horse"},
            "CompanyRations": {1: 5}, "FactionCampaignGoal": {1: 3}, "PoliticalOwner": {3: 2},
            "FrontPostX": {3: 500}, "FrontStage": {1: 2}, "CompanyRole": {1: 3},
        }.items():
            s[f"WC3Poc{field}"].update(values)
        s.update(GetPlayerId=int, Player=int, GetUnitTypeId=lambda _: 1,
                 GetUnitX=lambda _: 500, GetUnitY=lambda _: 0, GetOwningPlayer=lambda _: 0,
                 GetWidgetLife=lambda _: 100.0, IsUnitHidden=lambda _: False,
                 IsUnitLoaded=lambda _: False, WC3PocCouncilRounds=4, I2R=float)
        garrison = SRC.parent / "garrison.j"
        run_functions(s, [(SRC, "WC3Poc_RationBurn"), (SRC, "WC3Poc_CompanyFrontSupport"),
                          (garrison, "WC3Poc_OperatingCompany"), (garrison, "WC3Poc_FrontSupportBonus")])
        order, bonus = s["WC3Poc_CompanyFrontSupport"], s["WC3Poc_FrontSupportBonus"]
        self.assertFalse(order(0, 1))
        s["WC3PocCompanyRations"][1] = 6
        self.assertTrue(order(0, 1))
        self.assertEqual(s["WC3PocCompanyRations"][1], 3)
        self.assertEqual(s["WC3Poc_RationBurn"](3), 2)
        self.assertEqual(s["WC3Poc_RationBurn"](2), 1)
        s["WC3PocCouncilRounds"] = 5
        self.assertEqual(bonus(1, 3), 2.0)

        for variant, survival, cost, contribution in ((7,6,3,2.25),(8,2,1,1.25),(9,8,4,2.5)):
            with self.subTest(variant=variant):
                import json
                roster = json.loads((SRC.parent.parent/"scenario/company-roster.json").read_text())
                row = next(row for row in roster["companies"] if row["id"] == variant)
                s["WC3PocCompanyVariant"][1] = variant
                s["WC3PocCompanyRole"][1] = row["role"]
                s["WC3PocCompanyOfferSupport"][variant] = row["support"]
                s["WC3PocCompanyOfferSupportCost"][variant] = row["supportCost"]
                s["WC3PocCompanyRations"][1] = survival-1
                self.assertFalse(order(0,1))
                self.assertEqual(s["WC3PocCompanyRations"][1],survival-1)
                s["WC3PocCompanyRations"][1] = survival
                self.assertTrue(order(0,1))
                self.assertEqual(s["WC3PocCompanyRations"][1],survival-cost)
                self.assertFalse(order(0,1))
                s["WC3PocCouncilRounds"] += 1
                self.assertEqual(bonus(1,3),contribution)

    def test_company_can_use_brought_rice_but_only_at_matching_open_port_and_outside_bond(self):
        fields=dict(CompanyUnit={1:"guard"}, Carrier={0:"ship"}, CompanyRations={1:0},
                    CompanySpeed={1:250}, DispatchActive={0:3}, DispatchGood={3:1},
                    DispatchLots={3:1}, Cargo={1:2}, CargoUsed={0:2})
        s={"WC3Poc"+k:defaultdict(int,v) for k,v in fields.items()}
        spent,speeds=[],[]
        loc={"ship":2,"guard":1}
        state={"open":True,"lawful":True}
        s.update(WC3Poc_CrewAlive=lambda u,p:u in loc and p==0,
                 WC3Poc_FindPort=lambda p,u:loc[u],
                 WC3Poc_FindPortMatching=lambda p,u,port:port if loc[u]==port else 0,
                 WC3Poc_PoliticalTradeOpen=lambda p,port:state["open"],
                 WC3Poc_LawfulCargoAt=lambda i,g,slot:s["WC3PocCargo"][g]>slot and state["lawful"],
                 WC3Poc_LotUseRange=lambda *args:spent.append(args),
                 SetUnitMoveSpeed=lambda *args:speeds.append(args),
                 WC3Poc_DoctrineLandApply=lambda *_:None,I2S=str,WC3Poc_Say=lambda *_:None)
        s["GetPlayerTechCount"] = lambda p,raw,research: 1 if (p,raw,research) == (0,"R008",True) else 0
        run_functions(s,[(SRC,"WC3Poc_CompanyResupplyGain"),(SRC,"WC3Poc_CompanyFeed"),(SRC,"WC3Poc_CompanyCargoSupply")])
        supply=s["WC3Poc_CompanyCargoSupply"]
        supply(0,0,1)
        loc["ship"]=1
        state["open"]=False
        supply(0,0,1)
        state.update(open=True,lawful=False)
        supply(0,0,1)
        self.assertEqual(spent,[])
        state["lawful"]=True
        supply(0,0,1)
        supply(0,0,1)
        self.assertEqual(spent,[(0,0,1,1,1,0,0)])
        self.assertEqual(s["WC3PocCompanyRations"][1],6)
        self.assertEqual(s["WC3PocCargo"][1],1)
        self.assertEqual(s["WC3PocCarrier"][0],"ship")
        self.assertEqual(speeds,[("guard",250)])

    def test_company_resupplies_an_exact_private_store_without_a_ship(self):
        fields = dict(CompanyUnit={1:"guard"}, CompanyRations={1:0}, CompanySpeed={1:250},
                      WarehouseCount={1:3, 2:1, 17:1},
                      WarehouseGood={8:3, 9:1, 10:1, 16:1, 136:1},
                      WarehouseBasis={8:11, 9:5, 10:7}, WarehouseOrigin={8:3, 9:4, 10:5},
                      MerchantScore={0:6}, ResearchStage={}, PortRespect={})
        s = {"WC3Poc"+k:defaultdict(int,v) for k,v in fields.items()}
        open_ports = set()
        loc = [1]
        owner = [0]
        loaded = [True]
        speeds = []
        s.update(GetPlayerId=int, WC3PocPortCount=11,
                 WC3Poc_CrewAlive=lambda u,p:u=="guard" and owner[0]==p,
                 IsUnitLoaded=lambda u:loaded[0], IsUnitHidden=lambda u:False,
                 WC3Poc_FindPort=lambda p,u:loc[0],
                 WC3Poc_PoliticalTradeOpen=lambda p,port:port in open_ports,
                 SetUnitMoveSpeed=lambda *args:speeds.append(args),
                 WC3Poc_DoctrineLandApply=lambda *_:None,I2S=str,WC3Poc_Say=lambda *_:None)
        s["GetPlayerTechCount"] = lambda *_: 0
        wh = SRC.with_name("warehouse.j")
        run_functions(s,[(wh,"WC3Poc_Warehouse"+name) for name in ("Row","Access","KindCount","Spend","Remove")]+
                      [(SRC,"WC3Poc_CompanyResupplyGain"),(SRC,"WC3Poc_CompanyFeed"),(SRC,"WC3Poc_CompanyStoreSupply")])
        supply = s["WC3Poc_CompanyStoreSupply"]
        supply(0,1)  # Closed, and still aboard.
        open_ports.add(1)
        supply(0,1)  # Loaded on a ship, even though the harbor is open.
        loaded[0] = False
        owner[0] = 1
        supply(0,1)  # Transferred company is not the old captain's.
        owner[0] = 0
        s["WC3PocMerchantScore"][0] = 0
        supply(0,1)  # Warehouse service is not unlocked.
        self.assertEqual(s["WC3PocWarehouseCount"][1],3)
        s["WC3PocMerchantScore"][0] = 6
        supply(0,1)
        self.assertEqual(s["WC3PocCompanyRations"][1],5)
        self.assertEqual(speeds,[("guard",250)])
        self.assertEqual(s["WC3PocWarehouseCount"][1],2)
        self.assertEqual([s["WC3PocWarehouseGood"][k] for k in (8,9,10)],[3,1,0])
        self.assertEqual([s["WC3PocWarehouseBasis"][k] for k in (8,9,10)],[11,7,0])
        self.assertEqual([s["WC3PocWarehouseOrigin"][k] for k in (8,9,10)],[3,5,0])
        supply(0,1)
        supply(0,1)
        self.assertEqual(s["WC3PocCompanyRations"][1],10)
        self.assertEqual(s["WC3PocWarehouseCount"][1],1)
        s["WC3PocCompanyRations"][1] = 5
        supply(0,1)  # No rice at this private warehouse; leave other stores alone.
        self.assertEqual(s["WC3PocCompanyRations"][1],5)
        self.assertEqual([s["WC3PocWarehouseCount"][k] for k in (1, 2, 17)],[1,1,1])

    def test_peaceful_harbor_watch_binds_exact_company_and_restores_shipping(self):
        g = {f"WC3Poc{k}":defaultdict(int,v) for k,v in dict(
            HarborWatchCompany={},HarborWatchKey={},HarborWatchPort={},HarborWatchReview={},HarborWatchAfter={},
            CompanyUnit={1:"guard",2:"other"},CompanyRations={1:4,2:7},CompanyFieldWork={},Steward={2:1},
            PoliticalPressure={2:0},PiracyRiskUntil={2:18}).items()}
        location = [2]
        access = [True]
        g.update(WC3PocCouncilRounds=10,WC3Poc_CrewAlive=lambda u,p:p==0 and u in ("guard","other"),
                 WC3Poc_FindPort=lambda p,u:location[0],
                 WC3Poc_FindPortMatching=lambda p,u,port:port if location[0]==port else 0,
                 WC3Poc_PoliticalTradeOpen=lambda p,port:access[0],
                 IMaxBJ=max,WC3Poc_Say=lambda *_:None)
        run_functions(g,[(SRC,"WC3Poc_HarborWatch"+n) for n in ("Order","Review")]+
                      [(SRC.with_name("politics.j"),"WC3Poc_PiracySuppress")])
        order,review = g["WC3Poc_HarborWatchOrder"],g["WC3Poc_HarborWatchReview"]
        access[0] = False
        self.assertFalse(order(0,0,1))
        access[0] = True
        self.assertTrue(order(0,0,1))
        self.assertFalse(order(0,0,2))
        self.assertEqual(g["WC3PocCompanyRations"][1],2)
        review(0,0)
        self.assertEqual(g["WC3PocPiracyRiskUntil"][2],18)
        g["WC3PocCouncilRounds"] = 11
        g["WC3PocCompanyUnit"][1] = "other"
        review(0,0)
        self.assertEqual(g["WC3PocPiracyRiskUntil"][2],18)
        self.assertFalse(order(0,0,2))
        g["WC3PocCouncilRounds"] = 13
        g["WC3PocPiracyRiskUntil"][2] = 20
        self.assertTrue(order(0,0,2))
        g["WC3PocCouncilRounds"] = 14
        review(0,0)
        review(0,0)
        self.assertEqual(g["WC3PocPiracyRiskUntil"][2],17)
        self.assertEqual(g["WC3PocCompanyRations"][2],5)
        self.assertEqual(g["WC3PocHarborWatchPort"][0],0)

    def test_field_supply_transfer_conserves_rations_and_restores_starved_receiver(self):
        units = {1: "lancer", 2: "guard", 3: "ally", 4: "guard"}
        stock = {1: 7, 2: 0, 3: 6, 4: 0}
        loaded, hidden = set(), set()
        speed = []
        doctrine = []
        proximity = [False]
        s = dict(GetPlayerId=lambda p: p, WC3PocCompanyUnit=units,
                 WC3PocCompanyRations=stock, WC3PocCompanyRole={1: 3, 2: 1},
                 WC3PocCompanySpeed={2: 270.0},
                 WC3Poc_CrewAlive=lambda u, p: p == 0 and u in {"guard", "lancer"},
                 IsUnitLoaded=lambda u: u in loaded, IsUnitHidden=lambda u: u in hidden,
                 IsUnitInRange=lambda a, b, n: n == 300.0 and proximity[0],
                 IMinBJ=min, I2S=str, WC3Poc_Say=lambda *_: None,
                 SetUnitMoveSpeed=lambda *args: speed.append(args),
                 WC3Poc_DoctrineLandApply=lambda *args: doctrine.append(args))
        run_functions(s, [(SRC, "WC3Poc_RationBurn"), (SRC, "WC3Poc_CompanyShare")])
        share = s["WC3Poc_CompanyShare"]
        self.assertFalse(share(0, 1, 2))
        proximity[0] = True
        loaded.add("lancer")
        self.assertFalse(share(0, 1, 2))
        loaded.clear()
        for unit in ("lancer", "guard"):
            hidden.add(unit)
            self.assertFalse(share(0, 1, 2))
            hidden.clear()
        self.assertFalse(share(0, 1, 3))
        self.assertFalse(share(0, 2, 4))
        self.assertFalse(share(0, 1, 1))
        self.assertFalse(share(0, 0, 2))
        self.assertEqual(stock, {1: 7, 2: 0, 3: 6, 4: 0})
        self.assertTrue(share(0, 1, 2))
        self.assertTrue(share(0, 1, 2))
        self.assertFalse(share(0, 1, 2))
        self.assertEqual((stock[1], stock[2]), (2, 5))
        self.assertEqual(speed, [("guard", 270.0)])
        self.assertEqual(doctrine, [(0, 1), (0, 2)] * 2)
        stock.update({1: 8, 2: 9})
        self.assertTrue(share(0, 1, 2))
        self.assertFalse(share(0, 1, 2))
        self.assertEqual((stock[1], stock[2]), (7, 10))


    def test_ration_notice_matches_shared_tick_for_mounted_and_foot_companies(self):
        messages = []
        rations = {1: 5, 2: 5}
        state = dict(WC3PocCompanyUnit={1: "Lancers", 2: "Guards"},
                     WC3PocCompanyRole={1: 3, 2: 1}, WC3PocCompanyRations=rations,
                     I2S=str, GetUnitName=str, WC3Poc_Say=lambda *args: messages.append(args))
        run_functions(state, [(SRC, "WC3Poc_" + n) for n in ("RationBurn", "CompanyRationNotice")])
        notice = state["WC3Poc_CompanyRationNotice"]
        notice(0, 1, 1)
        notice(0, 2, 2)
        self.assertIn("2 per upkeep check. Runs out in 3 checks", messages[0][1])
        self.assertIn("1 per upkeep check. Runs out in 5 checks", messages[1][1])
        self.assertEqual(rations, {1: 5, 2: 5})
        rations[1] = 0
        notice(0, 1, 1)
        self.assertIn("out of rice; movement -20%", messages[-1][1])


class CompanyHireTransactionTests(unittest.TestCase):
    def test_failed_muster_preserves_transferred_unit_and_refunds_then_retry_replaces(self):
        g = {f"WC3Poc{k}": defaultdict(int) for k in (
            "PortRespect CrewPort CrewLandX CrewLandY CompanyRole CompanySpeed CompanyLaunchArmor "
            "CompanyLaunchDamage CompanyRations CompanyFieldWork CompanyKit ScoutReportAfter ResearchStage CompanyVariant CompanyOfferPort OriginalRank CompanyOfferYear "
            "CompanyOfferRank CompanyOfferStudy CompanyOfferTrust CompanyOfferSponsor CompanyOfferRole CompanyOfferGold "
            "CompanyOfferLumber CompanyOfferRations CompanyOfferSpeed CompanyOfferArmor CompanyOfferDamage CompanyOfferName"
        ).split()}
        g["WC3PocCompanyUnit"] = defaultdict(lambda: None, {1: "transferred"})
        g["WC3PocCompanySpeed"][1] = 230
        g["WC3PocCompanyLaunchArmor"][1] = 3
        g["WC3PocCompanyLaunchDamage"][1] = 24
        g["WC3PocCompanyRations"][1] = 4
        g["WC3PocCompanyFieldWork"][1] = True
        g["WC3PocCompanyKit"][1] = 1
        g["WC3PocPortRespect"][1] = 2
        g["WC3PocCrewPort"][1] = 1
        wallet, spawned, writes, charges = [60, 20], [None], [], []

        def pay(_, gold, lumber):
            charges.append((gold,lumber))
            if wallet[0] < gold or wallet[1] < lumber:
                return False
            wallet[0] -= gold
            wallet[1] -= lumber
            return True

        def apply(_, key):
            writes.append(("stats", g["WC3PocCompanyUnit"][key], g["WC3PocCompanyRations"][key]))

        g.update(WC3PocWorldLive=False, WC3Poc_CrewRecruitVisitor=lambda *_:None, GetPlayerId=int, WC3Poc_LocalPort=lambda _: 1, WC3PocCrewCount=1,
                 WC3Poc_PoliticalTradeOpen=lambda *_: True, WC3Poc_CrewAlive=lambda *_: False,
                 I2S=str, GetUnitName=str, WC3Poc_Say=lambda *_: None,
                 PATHING_TYPE_WALKABILITY=1, IsTerrainPathable=lambda *_: False,
                 WC3Poc_StoryCost=pay, GetUnitTypeId=lambda u: 1, GetWidgetLife=lambda _: 100,
                 SetUnitMoveSpeed=lambda u, v: writes.append(("speed", u, v)),
                 WC3PocCompanyOfferLast=6, udg_Date=[1591], I2R=float,
                 WC3Poc_SponsorPetition=lambda *_: False, WC3Poc_BranchStudyReady=lambda *_: False, BlzSetUnitArmor=lambda u, v: writes.append(("armor", u, v)),
                 BlzSetUnitBaseDamage=lambda u, v, _: writes.append(("damage", u, v)),
                 WC3Poc_DoctrineLandApply=apply, CreateUnit=lambda *_: spawned[0], WC3Poc_SkinSpawn=lambda *_: spawned[0],
                 GetUnitMoveSpeed=lambda _: 270, BlzGetUnitArmor=lambda _: 2,
                 BlzGetUnitBaseDamage=lambda *_: 20, BlzSetUnitName=lambda *_: None)
        # Exercise the actual shared home-muster check, not an idle bystander.
        g.update(WC3PocWorldLive=True, WC3PocWorldMuster=6, WC3PocWorldRole={1:5,2:6,3:6},
                 WC3PocWorldPort={1:1,2:1,3:2},WC3PocWorldBoundSite={0:0},
                 WC3PocWorldBoundActor={0:"muster visitor"}, WC3PocWorldBoundCompany=defaultdict(lambda:None),
                 WC3PocWorldBoundVessel=defaultdict(lambda:None),WC3PocPortVisitor={0:"saved scratch"},
                 WC3Poc_FindPortMatching=lambda *_:1)
        visitor=["bystander"]
        def local(p):
            g["WC3PocPortVisitor"][p]=visitor[0]
            return 1
        g["WC3Poc_LocalPort"]=local
        g.update(GetTriggerPlayer=lambda:0,GetEventPlayerChatString=lambda:"-company guard",
                 StringLength=len,SubString=lambda s,a,b:s[a:b],S2I=int)
        def unexpected(*_):
            raise AssertionError("unrelated command path")
        for n in ("CompanyCargoSupply CompanyConvoy CompanyConvoyStore CompanyFit CompanyFrontSupport "
                  "CompanyOutfitPrice CompanyRationNotice CompanyRoster CompanyShare CompanyStoreSupply "
                  "CompanySupply CompanyWarOrder HarborWatchOrder").split():
            g["WC3Poc_"+n]=unexpected
        run_functions(g, [(SRC.with_name("crew.j"), "WC3Poc_CrewRecruitVisitor"),
                          (SRC, "WC3Poc_CompanyHire"), (SRC, "WC3Poc_CompanyName"),
                          (SRC, "WC3Poc_CompanyRelease"),(SRC,"WC3Poc_CompanyChat")])
        chat=g["WC3Poc_CompanyChat"]
        for site in (0,1,3,2):
            g["WC3PocWorldBoundSite"][0]=site
            chat()
        self.assertEqual(charges,[])
        visitor[0]="muster visitor"
        chat()
        self.assertEqual((wallet, writes), ([60, 20], []))
        self.assertEqual((g["WC3PocCompanyUnit"][1], g["WC3PocCompanyRations"][1]), ("transferred", 4))
        self.assertEqual(charges,[(45,9),(-45,-9)])
        spawned[0] = "guard"
        chat()
        self.assertFalse(g["WC3PocCompanyFieldWork"][1])
        self.assertEqual(g["WC3PocCompanyKit"][1], 0)
        self.assertEqual(wallet, [15, 11])
        self.assertEqual((g["WC3PocCompanyUnit"][1], g["WC3PocCompanyRations"][1]), ("guard", 5))
        self.assertEqual(writes, [("speed", "transferred", 230), ("armor", "transferred", 3), ("damage", "transferred", 24), ("stats", "guard", 5)])

class CompanySpecialRuntimeTests(unittest.TestCase):
    def test_exact_engineers_scouts_and_couriers_use_existing_ledgers(self):
        vals = dict(CompanyUnit={1:"engineer",2:"scout",3:"courier",4:"regular",9:"foreign"},
                    CompanyVariant={1:7,2:8,3:6,4:1,9:7},Allegiance={0:1},CoastalWar={1:2,2:1},
                    FactionCampaignGoal={1:3},PoliticalOwner={2:1,3:2},OccupationOwner={2:1},
                    Steward={2:1},PortRepairUntil={2:12},CompanyRations={1:6,2:4,3:10,4:9,9:10},
                    FrontStage={1:2},FrontResistance={1:3.25},LocalReserve={3:2},PortName={3:"Front"})
        g = {f"WC3Poc{k}":defaultdict(int,v) for k,v in vals.items()}
        for k in ("PoliticalPressure","EngineerWorksAfter","ScoutReportAfter","CourierSupplyAfter",
                  "CompanyFieldWork","FactionSupplyReserve","FrontPostX","FrontPostY"):
            g["WC3Poc"+k]=defaultdict(int)
        wood, pings, output = [0], [], []
        occupied = ["closed"]
        researched = {}
        g.update(WC3PocCouncilRounds=9,WC3Poc_CrewAlive=lambda u,p:bool(u) and u!="foreign",
                 IsUnitHidden=lambda _:False,IsUnitLoaded=lambda _:False,IsUnitIllusion=lambda _:False,
                 WC3Poc_FindPort=lambda *_:2,WC3Poc_WarehouseAccess=lambda *_:occupied[0]=="open",
                 WC3Poc_WarehouseRow=lambda i,p:p,WC3Poc_WarehouseKindCount=lambda *_:wood[0],
                 WC3Poc_WarehouseSpend=lambda *_:wood.__setitem__(0,wood[0]-1),
                 WC3Poc_OperatingCompany=lambda k,u,f,p:u in ("scout","courier") and p==3,
                 PingMinimapForPlayer=lambda *a:pings.append(a), WC3Poc_Say=lambda p,m:output.append(m),
                 I2S=str,R2S=str, GetPlayerTechCount=lambda p, code, specific: researched.get((p, code, specific), 0))
        run_functions(g,[(SRC,"WC3Poc_CompanySpecial"), (SRC,"WC3Poc_EngineerRecovery")])
        act=g["WC3Poc_CompanySpecial"]
        self.assertFalse(act(0,0,9,2))
        self.assertFalse(act(0,0,4,2))
        self.assertFalse(act(0,0,1,2))
        occupied[0]="open"
        self.assertFalse(act(0,0,1,2))
        wood[0]=1
        self.assertFalse(act(0,0,1,3))
        self.assertTrue(act(0,0,1,2))
        self.assertEqual(g["WC3PocPortRepairUntil"][2],11)
        self.assertEqual((wood[0],g["WC3PocCompanyRations"][1]),(0,4))
        wood[0]=1
        self.assertFalse(act(0,0,1,2))
        self.assertEqual(wood[0],1)
        # An unrelated or foreign research result cannot improve recovery.
        researched[1, "R007", True] = 8
        researched[0, "R008", True] = 8
        g["WC3PocCouncilRounds"] = 12
        g["WC3PocPortRepairUntil"][2] = 16
        self.assertEqual(g["WC3Poc_EngineerRecovery"](0,2), 1)
        researched[0, "R007", True] = 1
        self.assertTrue(act(0,0,1,2))
        self.assertEqual(g["WC3PocPortRepairUntil"][2],14)
        self.assertEqual(g["WC3Poc_EngineerRecovery"](0,2),1)
        self.assertEqual((wood[0],g["WC3PocCompanyRations"][1]),(0,2))
        self.assertFalse(act(0,0,2,2))
        self.assertTrue(act(0,0,2,3))
        self.assertEqual(len(pings),1)
        self.assertIn("3.25",output[-1])
        self.assertFalse(act(0,0,2,3))
        self.assertEqual(g["WC3PocCompanyRations"][2],3)
        g["WC3PocFactionSupplyReserve"][1]=3
        self.assertFalse(act(0,0,3,3))
        g["WC3PocFactionSupplyReserve"][1]=1
        self.assertTrue(act(0,0,3,3))
        self.assertFalse(act(0,0,3,3))
        self.assertEqual((g["WC3PocFactionSupplyReserve"][1],g["WC3PocCompanyRations"][3]),(2,6))
