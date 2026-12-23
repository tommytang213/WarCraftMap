from pathlib import Path
import struct
import unittest
from collections import defaultdict

from jass_subset import run_functions
from native_talk_fixture import HULLS_WITH_INVENTORY, HULLS_WITHOUT_INVENTORY, verify_acquired_hull_witness

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "src/world_native_hulls.j"


class AcquiredHullWitnessTests(unittest.TestCase):
    @staticmethod
    def unit_table(changed=False):
        raw = bytearray(struct.pack("<III", 2, 0, len(HULLS_WITH_INVENTORY | HULLS_WITHOUT_INVENTORY)))
        for ship in sorted(HULLS_WITH_INVENTORY | HULLS_WITHOUT_INVENTORY):
            abilities = (b"A029,A008,S000,Slo3,Sdro" if ship in HULLS_WITH_INVENTORY
                         else b"A029,S000,Slo3,Sdro")
            if changed and ship == b"o004":
                abilities += b",A09U"
            raw += struct.pack("<4s4sI4sI", b"odes", ship, 1, b"uabi", 3) + abilities + b"\0" + ship
        return bytes(raw)

    def test_exact_six_types_and_no_changed_ability_lists(self):
        verify_acquired_hull_witness(self.unit_table())
        with self.assertRaisesRegex(ValueError, "ability list drift"):
            verify_acquired_hull_witness(self.unit_table(changed=True))


class AcquiredHullFixtureTests(unittest.TestCase):
    def setUp(self):
        self.ships = {"a": "o001", "b": "o004", "old": "h01B", "starter": "o005", "new owner": "o002"}
        self.owned = {key: 0 for key in self.ships}
        self.owned["new owner"] = 1
        self.alive = set(self.ships)
        self.selected = ["a"]
        self.calls=[]
        self.registry={}
        self.abilities={s:{"A029","S000","Slo3","Sdro"} | ({"A008"} if r in ("o001","o002") else set()) for s,r in self.ships.items()}
        self.abilities["old"].add("A09V")
        self.abilities["starter"].add("ZQ02")
        self.docked=[]
        self.persist=[True]
        def add(ship, ability):
            self.calls.append(("add",ship,ability))
            self.abilities[ship].add(ability)
            return True
        def rem(ship,ability):
            self.calls.append(("remove",ship,ability))
            self.abilities[ship].discard(ability)
            return True
        def save(table,key,child,ship):
            if not self.persist[0]:return False
            table[key,child]=ship
            return True
        self.g=dict(WC3PocWorldLive=True, WC3PocNativeHullRegistry=self.registry,
                    WC3Poc_WorldHullReadReady=lambda p,i,s:s in self.alive and self.owned.get(s)==p==i and self.selected[0]==s,
                    GetUnitTypeId=self.ships.get, GetUnitAbilityLevel=lambda s,a:int(a in self.abilities.get(s,set())),
                    GetHandleId=lambda s:s, LoadUnitHandle=lambda table,k,c:table.get((k,c)),
                    SaveUnitHandle=save, RemoveSavedHandle=lambda table,k,c:table.pop((k,c),None),
                    UnitAddAbility=add, UnitRemoveAbility=rem,
                    WC3Poc_WorldHelmSlot=lambda p,i,s:7 if s in self.docked else 0,
                    WC3Poc_WorldHelmOpen=lambda p,i,s:self.calls.append(("dock",p,i,s)) or True,
                    WC3Poc_WorldHullReport=lambda p,i,s:self.calls.append(("report",p,i,s)) or True)
        run_functions(self.g,[(SRC,"WC3Poc_NativeHull"+name) for name in ("Compatible","Attach","Action")])
        self.attach=self.g["WC3Poc_NativeHullAttach"]
        self.action=self.g["WC3Poc_NativeHullAction"]

    def test_attach_once_to_exact_selected_acquired_hull_and_reuse_service(self):
        self.assertFalse(self.attach(0,0,"b"))
        self.assertFalse(self.action(0,0,"a"))
        self.assertTrue(self.attach(0,0,"a"))
        self.assertTrue(self.attach(0,0,"a"))
        self.assertEqual(self.calls,[("add","a","ZQ02")])
        self.assertTrue(self.action(0,0,"a"))
        self.assertEqual(self.calls[-1],("report",0,0,"a"))
        self.docked.append("a")
        self.assertTrue(self.action(0,0,"a"))
        self.assertEqual(self.calls[-1],("dock",0,0,"a"))
        self.selected[0]="b"
        self.assertFalse(self.action(0,0,"a"))
        self.assertTrue(self.attach(0,0,"b"))
        self.assertTrue(self.action(0,0,"b"))
        self.assertEqual(self.calls[-1],("report",0,0,"b"))

    def test_preserve_original_conflict_and_reject_unregistered_or_changed_owner(self):
        self.selected[0]="old"
        self.assertFalse(self.attach(0,0,"old"))
        self.assertIn("A09V",self.abilities["old"])
        self.selected[0]="starter"
        self.assertFalse(self.attach(0,0,"starter"))
        self.assertIn("ZQ02",self.abilities["starter"])
        self.assertFalse(self.action(0,0,"starter"))
        self.selected[0]="a"
        self.assertTrue(self.attach(0,0,"a"))
        self.owned["a"]=1
        self.assertFalse(self.action(0,0,"a"))
        self.assertTrue(self.action(1,1,"a"))
        self.abilities["a"].add("A09U")
        self.assertFalse(self.action(1,1,"a"))
        self.assertFalse(self.attach(1,1,"a"))
        self.assertNotIn("ZQ02",self.abilities["a"])
        self.assertIn("A09U",self.abilities["a"])
        self.assertEqual(self.registry,{})

    def test_failed_registry_does_not_leave_unowned_ability_and_dead_hull_cannot_dispatch(self):
        self.persist[0]=False
        self.assertFalse(self.attach(0,0,"a"))
        self.assertEqual(self.calls,[("add","a","ZQ02"),("remove","a","ZQ02")])
        self.assertNotIn("ZQ02",self.abilities["a"])
        self.persist[0]=True
        self.assertTrue(self.attach(0,0,"a"))
        self.alive.remove("a")
        self.assertFalse(self.action(0,0,"a"))
        self.assertFalse(self.attach(0,0,"a"))


    def test_native_cast_preserves_original_starter_and_exact_acquired_owner(self):
        import tempfile
        from native_hull_controls import wire_hull_source
        active = [0,"a","ZQ02"]
        self.g.update(GetTriggerPlayer=lambda:active[0], GetTriggerUnit=lambda:active[1],
                      GetSpellAbilityId=lambda:active[2], GetPlayerId=int,
                      WC3PocStarterHull={0:"starter"}, GetOwningPlayer=self.owned.get,
                      WC3Poc_PortVisitorValid=lambda u:u in self.alive,
                      WC3Poc_UsesBerth=lambda u:u in self.ships,
                      IsUnitType=lambda *_:False, UNIT_TYPE_HERO="hero")
        with tempfile.TemporaryDirectory() as folder:
            if SRC.name == "world_native_hulls.j":
                script = Path(folder)/"world.j"
                script.write_bytes(wire_hull_source((HERE/"src/world_services.j").read_bytes(),SRC.read_bytes()))
            else:
                script = SRC
            run_functions(self.g,[(script,"WC3Poc_StarterHullAction"),(script,"WC3Poc_StarterHullCast")])
        cast = self.g["WC3Poc_StarterHullCast"]
        self.assertTrue(self.attach(0,0,"a"))
        cast()
        self.assertEqual(self.calls[-1],("report",0,0,"a"))
        self.owned["a"]=1
        before=list(self.calls)
        cast()
        self.assertEqual(self.calls,before)
        active[1]="starter"
        cast()
        self.assertEqual(self.calls[-1],("report",0,0,"starter"))
        active[2]="wrong"
        before=list(self.calls)
        cast()
        self.assertEqual(self.calls,before)
