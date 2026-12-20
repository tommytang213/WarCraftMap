from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions
import test_satchel_custody as custody

SRC=Path(__file__).resolve().parents[1]/"src"


class ExactWornGearEffects(unittest.TestCase):
    def setUp(self):
        self.inv=custody.PhysicalSatchelCustody()
        self.inv.setUp()
        self.g=self.inv.env
        self.owners={"hero":0,"other":1,"raider":1,"tower":1,"boat":1,"dummy":2}
        self.hp=defaultdict(lambda:100.)
        self.orders=defaultdict(int)
        self.ports={"hero":1,"other":1}
        self.raw={}
        self.types={"hero":{"hero"},"other":{"hero"},"tower":{"structure"}}
        table=self.inv.items
        self.g.update(
            GetItemTypeId=lambda it:self.raw.get(it,0),
            GetOwningPlayer=self.owners.get, GetUnitTypeId=lambda _:1,
            WC3Poc_PortVisitorValid=lambda u:u not in ("dummy","tower") and self.hp[u]>.405,
            WC3Poc_UsesBerth=lambda u:u=="boat", IsUnitIllusion=lambda u:u=="dummy",
            UNIT_TYPE_HERO="hero", UNIT_TYPE_RANGED_ATTACKER="ranged", UNIT_TYPE_STRUCTURE="structure",
            IsUnitEnemy=lambda u,p:self.owners[u]!=p, IsUnitType=lambda u,t:t in self.types.get(u,set()),
            GetUnitCurrentOrder=self.orders.__getitem__, OrderId=lambda _:1, RMinBJ=min,
            WC3PocRecentCombat=defaultdict(int), WC3PocRecoveryClock=17,
            WC3Poc_FindPort=lambda p,u:self.ports.get(u,0), WC3Poc_PoliticalTradeOpen=lambda p,n:n==1,
            GetWidgetLife=self.hp.__getitem__, BlzGetUnitMaxHP=lambda _:100,
            SetWidgetLife=lambda u,v:self.hp.__setitem__(u,v), I2R=float,
            UNIT_STATE_MANA="mana", UNIT_STATE_MAX_MANA="max",
            GetUnitState=lambda *_:100, SetUnitState=lambda *a:None,
        )
        run_functions(self.g,[(SRC/"satchel_equipment.j","WC3Poc_SatchelGearSlot")])
        run_functions(self.g,[(SRC/"satchel_gear_effects.j","WC3Poc_Gear"+n) for n in
                               ("LiveHero","WornRaw","ApplyDamage","RestOne")])
        self.g["WC3PocSatchelHero"].update({1:"hero",17:"other"})
        for unit, idx, number, slots in (("hero",1,1,range(6)), ("other",17,2,[0,2,3])):
            for slot in slots:
                h=f"{unit}-{slot}"
                cell=idx*32+24+slot
                raw=f"ZE0{slot+1}"
                self.raw[h]=raw
                self.inv.visible[h]=False
                table[h,0]=raw
                table[h,1]=cell
                table[h,3]=number
                self.g["WC3PocSatchelCell"][cell]=h

    def test_attack_effects_are_bounded_and_ignore_ships_spells_structure_and_transferred_heroes(self):
        g=self.g
        calc=g["WC3Poc_GearApplyDamage"]
        # Gloves and blade give +8 maximum; offhand absorbs 12% of melee.
        self.assertAlmostEqual(calc("hero","other",100,True),95.04)
        self.orders["other"]=1
        self.assertAlmostEqual(calc("hero","other",100,True),88.56)
        self.assertEqual(calc("hero","other",100,False),100)
        self.assertEqual(calc("hero","tower",100,True),100)
        self.assertEqual(calc("hero","boat",100,True),100)
        self.assertEqual(calc("hero","other",0,True),0)
        self.types["hero"].add("ranged")
        self.assertAlmostEqual(calc("hero","other",100,True),84.)
        g["WC3PocSatchelCell"][17*32+24]=None  # Stowing a hat removes its benefit.
        self.assertAlmostEqual(calc("hero","other",100,True),94.)
        self.owners["other"]=2
        self.assertEqual(calc("hero","other",100,True),100.)

    def test_belt_stops_when_moving_in_combat_away_or_with_stale_custody(self):
        g=self.g
        rest=g["WC3Poc_GearRestOne"]
        self.hp["hero"]=99.
        self.assertTrue(rest(0,1,"hero"))
        self.assertEqual(self.hp["hero"],100.)
        self.assertFalse(rest(0,1,"hero"))
        self.hp["hero"]=50.
        self.orders["hero"]=1
        self.assertFalse(rest(0,1,"hero"))
        self.orders["hero"]=0
        self.ports["hero"]=2
        self.assertFalse(rest(0,1,"hero"))
        self.ports["hero"]=1
        g["WC3PocRecentCombat"]["hero",0]=18
        self.assertFalse(rest(0,1,"hero"))
        g["WC3PocRecentCombat"]["hero",0]=17
        self.inv.items["hero-5",1]=32 # Exact item no longer in the belt cell.
        self.assertFalse(rest(0,1,"hero"))
        self.assertEqual(self.hp["hero"],50.)
        self.assertFalse(rest(1,1,"hero"))

    def test_sidegrades_switch_effects_instead_of_stacking_with_the_replaced_piece(self):
        g=self.g
        damage=g["WC3Poc_GearApplyDamage"]
        def change(unit,slot,raw):
            h=f"{unit}-{slot}"
            self.raw[h]=raw
            self.inv.items[h,0]=raw
        change("other",0,"ZE07")
        self.hp["other"]=39.
        self.assertAlmostEqual(damage("hero","other",100,True),84.24)
        self.orders["other"]=1
        self.assertAlmostEqual(damage("hero","other",100,True),84.24) # incoming reduction capped at 22%
        self.hp["other"]=100.
        self.orders["other"]=0
        self.assertAlmostEqual(damage("hero","other",100,True),95.04)
        change("other",2,"ZE09")
        change("other",3,"ZE0A")
        self.types["hero"].add("ranged")
        change("hero",1,"ZE08")
        self.assertAlmostEqual(damage("hero","other",100,True),85.68)
        self.orders["other"]=1
        self.assertAlmostEqual(damage("hero","other",100,True),91.8)
        self.types["hero"].remove("ranged")
        change("hero",4,"ZE0B")
        self.assertAlmostEqual(damage("hero","other",100,True),101.)
        self.hp["other"]=39.
        self.assertAlmostEqual(damage("hero","other",100,True),95.4)
        mana=[87.]
        g.update(GetUnitState=lambda u,field:mana[0] if field=="mana" else 100.,
                 SetUnitState=lambda u,field,value:mana.__setitem__(0,value))
        change("hero",5,"ZE0C")
        self.hp["hero"]=50.
        self.assertTrue(g["WC3Poc_GearRestOne"](0,1,"hero"))
        self.assertEqual((self.hp["hero"],mana[0]),(50.,90.))
