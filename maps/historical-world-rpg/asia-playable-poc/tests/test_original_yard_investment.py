from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class OriginalYardInvestment(unittest.TestCase):
    def test_existing_yard_investment_prices_the_same_repair_without_stacking(self):
        yard = {"tier": 0, "owner": 7, "life": 100, "type": "h00Y"}
        honors = set()
        env = dict(WC3PocPortCount=11, WC3PocOriginalYard={1: "native", 2: None},
                   Player=int, PLAYER_NEUTRAL_PASSIVE=15, GetUnitTypeId=lambda _: yard["type"],
                   GetWidgetLife=lambda _: yard["life"], GetOwningPlayer=lambda _: yard["owner"],
                   GetUnitAbilityLevel=lambda u, raw: yard["tier"] if raw == "A07N" else 0,
                   IsUnitAlly=lambda u, p: p == yard["owner"],
                   WC3Poc_CoastalHonor=lambda p, award, port: award in honors)
        run_functions(env, [(SRC/"ports.j", "WC3Poc_OriginalYardAccess"),
                            (SRC/"naval.j", "WC3Poc_OriginalYardRepairDiscount"),
                            (SRC/"naval.j", "WC3Poc_DockWorkGold")])
        price = env["WC3Poc_DockWorkGold"]
        for tier, expected in [(0, 11), (2, 11), (3, 10), (5, 10), (6, 9), (99, 9)]:
            yard["tier"] = tier
            self.assertEqual(price(7, 1, 4, 56), expected)
        self.assertEqual(price(7, 2, 4, 56), 11)
        self.assertEqual(price(7, 0, 4, 56), 11)
        self.assertEqual(price(8, 1, 4, 56), 11)
        yard["owner"] = 15
        self.assertEqual(price(8, 1, 4, 56), 9)
        yard["life"] = 0
        self.assertEqual(price(7, 1, 4, 56), 11)
        yard["life"] = 100
        yard["type"] = "h010"
        self.assertEqual(price(7, 1, 4, 56), 11)
        yard["type"] = "h00Y"
        self.assertEqual(price(7, 1, 5, 56), 105)
        honors.add(5)
        self.assertEqual(price(7, 1, 4, 56), 7)

    def test_repair_button_explains_only_the_savings_in_the_charged_price(self):
        tier = [0]
        honor = [False]
        env = dict(I2S=str, WC3Poc_OriginalYardRepairDiscount=lambda *_: tier[0],
                   WC3Poc_CoastalHonor=lambda *_: honor[0])
        run_functions(env, [(SRC/"naval.j", "WC3Poc_DockWorkGold"),
                            (SRC/"panel.j", "WC3Poc_DockRefitLabel")])
        label = env["WC3Poc_DockRefitLabel"]
        self.assertEqual(label(0,1,4,56),"Repair (gold / lumber): 11/2")
        tier[0] = 2
        self.assertEqual(label(0,1,4,56),"Repair (gold / lumber): 9/2 (yard investment saves 2 gold)")
        honor[0] = True
        self.assertEqual(label(0,1,4,56),"Repair (gold / lumber): 7/2 (commission saves 4 gold)")
