from pathlib import Path
import unittest

from jass_subset import run_functions

CIVIC = Path(__file__).resolve().parents[1] / "src/civic.j"


class TimberRebuildTests(unittest.TestCase):
    def test_only_exact_native_item_with_committed_repair(self):
        position, owner, funds, permit = [5], [0], [False], [True]
        selected_unit = ["carrier"]
        items = ["quest", "stack", "timber", "other-timber"]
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
                 GetPlayerId=int, GetTriggerPlayer=lambda:0, GetTriggerUnit=lambda:selected_unit[0], IMaxBJ=max,
                 GetOwningPlayer=lambda _:owner[0], GetUnitTypeId=lambda _:1,
                 GetWidgetLife=lambda _:100., WC3Poc_FindPortMatching=lambda *_:position[0],
                 UnitInventorySize=lambda _:len(items), UnitItemInSlot=lambda _,s:items[s],
                 GetItemTypeId=lambda item:"I0QQ" if item=="quest" else "I014",
                 GetItemCharges=lambda item:4 if item=="stack" else 1,
                 WC3Poc_StoryCost=charge, RemoveItem=remove,
                 WC3Poc_PoliticalTradeOpen=lambda *_:permit[0], WC3Poc_Say=lambda *_:None)
        run_functions(g, [(CIVIC,"WC3Poc_"+name) for name in
                          ("CivicCanRebuild","CivicRebuildWood","CivicWoodSelect","CivicWoodDeselect")])
        repair = g["WC3Poc_CivicRebuildWood"]
        g["WC3Poc_CivicWoodSelect"]()
        selected_unit[0] = "second"
        g["WC3Poc_CivicWoodSelect"]()
        repair(0,5)
        self.assertEqual(debits,[])
        g["WC3Poc_CivicWoodDeselect"]()
        repair(0,5)
        g["WC3Poc_CivicWoodDeselect"]()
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
        repair(0,5)
        self.assertEqual(debits,[(0,35,6)])
        self.assertEqual(removed,[])
        self.assertEqual(g["WC3PocPortRepairUntil"][5],14)
        funds[0] = True
        repair(0,5)
        repair(0,5)
        self.assertEqual(debits,[(0,35,6),(0,35,6)])
        self.assertEqual(removed,["timber"])
        self.assertEqual(items,["quest","stack",None,"other-timber"])
        self.assertEqual(g["WC3PocPortRepairUntil"][5],10)
        self.assertEqual(ledger,{6:4})
