from pathlib import Path
from collections import defaultdict
import unittest

from jass_subset import run_functions

CIVIC = Path(__file__).resolve().parents[1] / "src/civic.j"


class TimberRebuildTests(unittest.TestCase):
    def test_only_exact_native_item_with_committed_repair(self):
        position, owner, funds, permit = [5], [0], [False], [True]
        selected_unit = ["carrier"]
        items = ["wine", "quest", "stack", "timber", "other-timber"]
        removed, debits = [], []
        ledger = {6: 4}

        def charge(p, gold, lumber):
            debits.append((p, gold, lumber))
            return funds[0]

        def remove(item):
            removed.append(item)
            items[items.index(item)] = None

        g = dict(WC3PocPortCount=11, WC3PocSteward={5:1}, WC3PocPortRepairUntil={5:14},
                 WC3PocCouncilRounds=10, WC3PocCivicLevel={5:1}, WC3PocPoliticalPressure={5:0},
                 WC3PocCivicSelectionCount={0:0}, WC3PocCivicWoodActor={0:None}, WC3PocCargo=ledger,
                 WC3PocWorldBoundSite={0:0}, WC3PocWorldBoundActor={0:"carrier"},
                 WC3PocWorldBoundVessel={0:None}, WC3PocWorldBoundCompany={0:None},
                 WC3PocWorldRole={0:0,1:4}, WC3PocWorldCouncil=4,
                 WC3PocWorldPort={0:0,1:5}, WC3PocWorldSite={0:None,1:"council"},
                 WC3PocOriginalYard={5:None}, PLAYER_NEUTRAL_PASSIVE=15,
                 Player=int, WC3Poc_UsesBerth=lambda *_:False, WC3Poc_PortDistance=lambda *_:0,
                 WC3Poc_OriginalYardAccess=lambda *_:False, WC3Poc_ExactVesselPort=lambda *_:0,
                 WC3Poc_FindPort=lambda *_:0, IsUnitHidden=lambda *_:False,
                 GetUnitX=lambda u: 0., GetUnitY=lambda u: 0.,
                 GetPlayerId=int, GetTriggerPlayer=lambda:0, GetTriggerUnit=lambda:selected_unit[0], IMaxBJ=max,
                 WC3PocCivicSelected={0:set()}, BlzGroupGetSize=len, FirstOfGroup=lambda g:next(iter(g),None),
                 GroupAddUnit=lambda g,u:g.add(u), GroupRemoveUnit=lambda g,u:g.discard(u),
                 GetOwningPlayer=lambda u:15 if u=="council" else owner[0], GetUnitTypeId=lambda _:1,
                 GetWidgetLife=lambda _:100., WC3Poc_FindPortMatching=lambda *_:position[0],
                 UnitInventorySize=lambda _:len(items), UnitItemInSlot=lambda _,s:items[s],
                 GetItemTypeId=lambda item:"I014" if item=="wine" else "I0QQ" if item=="quest" else "I00H",
                 GetItemCharges=lambda item:4 if item=="stack" else 1,
                 WC3Poc_StoryCost=charge, RemoveItem=remove,
                 WC3Poc_PoliticalTradeOpen=lambda *_:permit[0], WC3Poc_Say=lambda *_:None)
        run_functions(g, [(CIVIC.with_name("ports.j"),"WC3Poc_LocalPort")]+[(CIVIC,"WC3Poc_"+name) for name in
                          ("CivicCanRebuild","CivicTimberActor","CivicSelectedTimber","CivicRebuildWoodExact","CivicRebuildWood","CivicSelectionRefresh","CivicWoodSelect","CivicWoodDeselect")])
        repair = g["WC3Poc_CivicRebuildWood"]
        g["WC3Poc_CivicWoodSelect"]()
        selected_unit[0] = "second"
        g["WC3Poc_CivicWoodSelect"]()
        repair(0,5)
        self.assertEqual(debits,[])
        g["WC3Poc_CivicWoodDeselect"]()
        self.assertEqual(g["WC3Poc_CivicSelectedTimber"](0,0,5),"timber")
        selected_unit[0] = "carrier"
        g["WC3Poc_CivicWoodDeselect"]()
        repair(0,5)
        self.assertEqual(debits,[])
        selected_unit[0] = "carrier"
        g["WC3Poc_CivicWoodSelect"]()
        owner[0] = 1
        repair(0,5)
        owner[0] = 0
        position[0] = 1
        repair(0,5)
        position[0] = 5
        permit[0] = False
        repair(0,5)
        self.assertEqual(debits,[])
        self.assertEqual(removed,[])
        permit[0] = True
        exact = g["WC3Poc_CivicSelectedTimber"](0,0,5)
        items[3] = "substitute"
        g["WC3Poc_CivicRebuildWoodExact"](0,5,"carrier",exact)
        self.assertEqual(debits,[])
        self.assertEqual(removed,[])
        items[3] = "timber"
        repair(0,5)
        self.assertEqual(debits,[(0,35,6)])
        self.assertEqual(removed,[])
        self.assertEqual(g["WC3PocPortRepairUntil"][5],14)
        funds[0] = True
        repair(0,5)
        repair(0,5)
        self.assertEqual(debits,[(0,35,6),(0,35,6)])
        self.assertEqual(removed,["timber"])
        self.assertEqual(items,["wine","quest","stack",None,"other-timber"])
        self.assertEqual(g["WC3PocPortRepairUntil"][5],10)
        self.assertEqual(ledger,{6:4})
        # The normal player opens the actual council by selecting the neutral
        # building. The exact previously bound visitor's timber is available.
        g["WC3PocPortRepairUntil"][5]=14
        g["WC3PocWorldBoundSite"][0]=1
        g["WC3PocCivicWoodActor"][0]="council"
        g["WC3PocCivicSelectionCount"][0]=1
        items[3]="timber"
        self.assertEqual(g["WC3Poc_LocalPort"](0),5)
        self.assertEqual(g["WC3Poc_CivicTimberActor"](0,0,5),"carrier")
        self.assertEqual(g["WC3Poc_CivicSelectedTimber"](0,0,5),"timber")
        g["WC3PocCivicWoodActor"][0]="unrelated"
        repair(0,5)
        self.assertEqual(removed,["timber"])
        g["WC3PocCivicWoodActor"][0]="council"
        g["WC3PocCivicSelectionCount"][0]=2
        repair(0,5)
        self.assertEqual(removed,["timber"])
        g["WC3PocCivicSelectionCount"][0]=1
        g["GetUnitX"]=lambda u: 200. if u=="carrier" else 0.
        repair(0,5)
        self.assertEqual(removed,["timber"])
        g["GetUnitX"]=lambda u:0.
        g["WC3PocWorldBoundActor"][0]="second"
        g["WC3Poc_CivicRebuildWoodExact"](0,5,"carrier","timber")
        self.assertEqual(removed,["timber"])
        g["WC3PocWorldBoundActor"][0]="carrier"
        repair(0,5)
        self.assertEqual(removed,["timber","timber"])
        self.assertEqual(debits,[(0,35,6),(0,35,6),(0,35,6)])
        self.assertEqual(items[0],"wine")
        self.assertEqual(ledger,{6:4})


    def test_warehouse_alternative_does_not_consume_base_timber_or_bonded_cargo(self):
        from collections import defaultdict
        fields = dict(Steward={5:1},PortRepairUntil={5:14},CivicLevel={5:2},
                      PoliticalPressure={5:0},WarehouseCount={5:2,6:1,21:1},
                      WarehouseGood={40:4,41:6,48:6,168:6},
                      WarehouseBasis={40:12,41:9},WarehouseOrigin={40:4,41:6},
                      MerchantScore={0:6},ResearchStage={},PortRespect={},
                      Cargo={6:1}, DispatchActive={0:3})
        g = {"WC3Poc"+k:defaultdict(int,v) for k,v in fields.items()}
        charged = []
        funds = [False]
        allowed = [True]
        def charge(*args):
            charged.append(args)
            return funds[0]
        g.update(WC3PocPortCount=11,WC3PocCouncilRounds=10,
                 GetPlayerId=int,WC3Poc_StoryCost=charge,
                 WC3Poc_PoliticalTradeOpen=lambda *_:allowed[0],WC3Poc_Say=lambda *_:None)
        wh = CIVIC.with_name("warehouse.j")
        run_functions(g,[(wh,"WC3Poc_Warehouse"+name) for name in ("Row","Access","Remove","Spend","KindCount")]+
                      [(CIVIC,"WC3Poc_"+name) for name in ("CivicCanRebuild","CivicRebuildStore","CivicRebuild")])
        repair = g["WC3Poc_CivicRebuildStore"]
        repair(1,5)
        repair(0,6)
        allowed[0] = False
        repair(0,5)
        allowed[0] = True
        g["WC3PocPoliticalPressure"][5] = 5
        repair(0,5)
        g["WC3PocPoliticalPressure"][5] = 0
        g["WC3PocMerchantScore"][0] = 0
        repair(0,5)
        self.assertEqual(charged,[])
        g["WC3PocMerchantScore"][0] = 6
        repair(0,5)
        self.assertEqual(g["WC3PocWarehouseCount"][5],2)
        self.assertEqual(g["WC3PocPortRepairUntil"][5],14)
        funds[0] = True
        repair(0,5)
        repair(0,5)
        g["WC3Poc_CivicRebuild"](0,5)  # Cannot also settle under the cash-only option.
        self.assertEqual(charged,[(0,35,6),(0,35,6)])
        self.assertEqual(g["WC3PocPortRepairUntil"][5],10)
        self.assertEqual(g["WC3PocWarehouseCount"][5],1)
        self.assertEqual(g["WC3PocWarehouseGood"][40],4)
        self.assertEqual(g["WC3PocWarehouseBasis"][40],12)
        self.assertEqual(g["WC3PocWarehouseOrigin"][40],4)
        self.assertEqual(g["WC3PocWarehouseGood"][41],0)
        self.assertEqual([g["WC3PocWarehouseCount"][n] for n in (6,21)],[1,1])
        self.assertEqual(g["WC3PocCargo"][6],1)
        self.assertEqual(g["WC3PocDispatchActive"][0],3)
