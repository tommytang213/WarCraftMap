from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from jass_subset import run_functions
from paid_bag_codegen import paid_custody, paid_rewards
import test_satchel_custody as physical

SRC = Path(__file__).resolve().parents[1] / "src"


class PaidBagCellRuntime(unittest.TestCase):
    def setUp(self):
        # Same mock native inventory as the fixture; exercise the generated WC3
        # routines rather than a second Python implementation of custody.
        f = physical.PhysicalSatchelCustody()
        f.setUp()
        self.fixture = f
        g = f.env
        g.update(WC3PocPaidCells={}, WC3PocBagTier=defaultdict(int),
                 LoadItemHandle=lambda t,k,n:t.get((k,n)),
                 SaveItemHandle=lambda t,k,n,v:t.__setitem__((k,n),v),
                 RemoveSavedHandle=lambda t,k,n:t.pop((k,n),None),
                 RemoveSavedBoolean=lambda t,k,n:t.pop((k,n),None),
                 ModuloInteger=lambda a,b:a%b)
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder=Path(tmp.name)
        c=folder/"custody.j"
        self.custody=c
        c.write_bytes(paid_custody(*[(SRC/n).read_bytes() for n in
            ("satchel_custody.j","satchel_bags.j","satchel_paid_cells.j")]))
        rw=folder/"rewards.j"
        rw.write_bytes(paid_rewards((SRC/"satchel_rewards.j").read_bytes()))
        run_functions(g,[(c,"WC3Poc_"+n) for n in (
            "BagTier","BagCapacity","BagSlotUnlocked","PaidHeroIndex","PaidGearCell","PaidCell","PaidRead","PaidWrite",
            "PaidBusy","PaidSetBusy","SatchelIndexForHero","SatchelIndex","SatchelAtCell",
            "SatchelItem","SatchelCanStore","SatchelStow","SatchelRetrieve")]+[
            (rw,"WC3Poc_SatchelFirstFree")])
        self.g=g
        self.stow=g["WC3Poc_SatchelStow"]
        self.retrieve=g["WC3Poc_SatchelRetrieve"]
        self.first=g["WC3Poc_SatchelFirstFree"]

    def test_paid_unlock_before_store_and_sixth_bag_final_cell_does_not_touch_gear(self):
        self.assertEqual(self.first(1),0)
        self.assertFalse(self.stow(0,"hero",0,179,"handle-a"))
        self.assertEqual(self.fixture.held["hero"][0],"handle-a")
        self.g["WC3PocBagTier"][1*8+6]=5
        first=self.first(1)
        self.assertEqual(first,self.g["WC3Poc_PaidCell"](1,150))
        self.assertTrue(self.stow(0,"hero",0,179,"handle-a"))
        packed=self.g["WC3Poc_PaidCell"](1,179)
        self.assertEqual(self.g["WC3Poc_PaidRead"](packed),"handle-a")
        self.assertFalse(self.g["WC3PocSatchelCell"])
        self.assertNotEqual(packed,self.g["WC3Poc_PaidCell"](2,0))
        self.assertEqual(self.g["WC3Poc_PaidCell"](192,179),40703)
        self.fixture.refuse=True
        self.assertFalse(self.retrieve(0,"hero",179,"handle-a"))
        self.assertEqual(self.g["WC3Poc_PaidRead"](packed),"handle-a")
        self.fixture.refuse=False
        self.assertTrue(self.retrieve(0,"hero",179,"handle-a"))
        self.assertIsNone(self.g["WC3Poc_PaidRead"](packed))
        self.assertEqual(self.fixture.held["hero"][2],"native-quest")

    def test_full_owned_bag_is_not_confused_with_empty_locked_bag(self):
        self.g["WC3PocBagTier"][1*8+1]=1
        key=self.g["WC3Poc_PaidCell"]
        for slot in range(6):
            self.g["WC3Poc_PaidWrite"](key(1,slot),"occupied")
        self.assertEqual(self.first(1),0)
        self.g["WC3PocBagTier"][1*8+2]=1
        self.assertEqual(self.first(1),key(1,30))
        self.g["WC3PocBagTier"][1*8+1]=2
        self.assertEqual(self.first(1),key(1,6))

    def test_selected_page_has_its_own_click_targets_and_handles(self):
        from paid_bag_codegen import paid_inventory_ui
        from satchel_ui_codegen import inject
        from satchel_gear_ui_codegen import wire
        fixture_sheet, fixture_satchel = wire(inject((SRC/"inventory_view.j").read_bytes()),
                                             (SRC/"satchel_ui.j").read_bytes())
        satchel, _, _ = paid_inventory_ui(fixture_satchel,
            (SRC/"satchel_gear_ui.j").read_bytes(), fixture_sheet)
        with TemporaryDirectory() as folder:
            path=Path(folder)/"pages.j"
            path.write_bytes(satchel)
            self.g.update(WC3PocSatchelUiQuick={0:"handle-a"},WC3PocSatchelUiQuickSlot={0:0},
                         WC3PocBagPage={0:5},WC3PocInvViewVisible={0:True},
                         WC3PocInvViewHeroToken={0:"hero"},
                         WC3PocSatchelUiShown=defaultdict(lambda:None))
            self.g["WC3PocBagTier"][1*8+6]=5
            self.g["WC3Poc_SatchelIndexForHero"](0,"hero",True)
            run_functions(self.g, [(path,"WC3Poc_SatchelUi"+n) for n in ("Act","Clear")])
        click=self.g["WC3Poc_SatchelUiAct"]
        self.assertFalse(click(0,0,"hero",29))  # Delayed click from a different page.
        self.assertTrue(click(0,0,"hero",179))
        self.g["WC3PocSatchelUiShown"][179]="handle-a"
        self.g["WC3PocBagPage"][0]=0
        self.assertFalse(click(0,0,"hero",179))
        self.g["WC3PocBagPage"][0]=5
        self.assertTrue(click(0,0,"hero",179))

    def test_all_original_and_expansion_heroes_have_distinct_paid_bags_and_gear(self):
        g=self.g
        index=g["WC3Poc_SatchelIndexForHero"]
        record=g["WC3Poc_PaidHeroIndex"]
        bag=g["WC3Poc_PaidCell"]
        gear=g["WC3Poc_PaidGearCell"]
        records=set()
        bags=set()
        worn=set()
        for player in range(12):
            for ordinal in range(24):
                hero=f"hero-{player}-{ordinal}"
                key=index(player,hero,True)
                self.assertEqual(key,record(player,ordinal))
                if ordinal<12:
                    self.assertEqual(key,player*16+ordinal+1)
                self.assertNotIn(key,records)
                records.add(key)
                for slot in range(180):
                    cell=bag(key,slot)
                    self.assertNotIn(cell,bags)
                    bags.add(cell)
                for slot in range(6):
                    cell=gear(key,slot)
                    self.assertNotIn(cell,worn)
                    worn.add(cell)
                g["WC3PocBagTier"][key*8+6]=5
                self.assertTrue(g["WC3Poc_BagSlotUnlocked"](key,179))
            self.assertEqual(index(player,f"hero-{player}-25",True),0)
            self.assertEqual(index(player,f"hero-{player}-0",False),player*16+1)
        self.assertEqual(len(records),288)
        self.assertEqual(len(bags),288*180)
        self.assertEqual(len(worn),288*6)
        self.assertFalse(bags & worn)
        self.assertEqual(bag(336,179),66623)
        self.assertEqual(gear(336,5),67487)
        # Later players' extra records stay above the old arrays, including
        # their worn gear. Every physical handle stays under one authority.
        g["WC3Poc_PaidWrite"](gear(336,5),"extra-player-gear")
        g["WC3Poc_PaidWrite"](bag(336,179),"extra-player-bag")
        self.assertEqual(g["WC3Poc_PaidRead"](gear(336,5)),"extra-player-gear")
        self.assertEqual(g["WC3Poc_PaidRead"](bag(336,179)),"extra-player-bag")
        self.assertFalse(g["WC3PocSatchelCell"])

    def test_extra_hero_can_wear_recover_and_receive_periodic_equipment_service(self):
        from paid_bag_codegen import paid_equipment, paid_gear_effects
        g=self.g
        for ordinal in range(12):
            g["WC3Poc_SatchelIndexForHero"](0,f"old{ordinal}",True)
        self.assertEqual(g["WC3Poc_SatchelIndexForHero"](0,"hero",True),193)
        g["WC3PocBagTier"][193*8+1]=1
        self.fixture.items[("handle-a",0)]="ZE01"
        g["GetItemTypeId"]=lambda it:"ZE01" if it=="handle-a" else 0
        self.assertTrue(self.stow(0,"hero",0,0,"handle-a"))
        g.update(WC3Poc_FindPort=lambda *_:1,WC3Poc_PoliticalTradeOpen=lambda *_:True,
                 GetOwningPlayer=lambda u:0 if u!="hero" else owners["hero"],
                 GetUnitTypeId=lambda _:1)
        owners={"hero":0}
        c=self.custody
        eq=c.with_name("equipment.j")
        effects=c.with_name("effects.j")
        if getattr(self,"packed_runtime",False):
            eq.write_bytes(c.read_bytes())
            effects.write_bytes(c.read_bytes())
        else:
            eq.write_bytes(paid_equipment((SRC/"satchel_equipment.j").read_bytes()))
            effects.write_bytes(paid_gear_effects((SRC/"satchel_gear_effects.j").read_bytes()))
        run_functions(g,[(eq,"WC3Poc_"+n) for n in ("SatchelGearSlot","SatchelGearItem","SatchelChangeGear")]+
                      [(c,"WC3Poc_"+n) for n in ("SatchelAbandoned","SatchelRecoverySource","SatchelRecover")])
        self.assertTrue(g["WC3Poc_SatchelChangeGear"](0,"hero",1,0,0,"handle-a",None))
        self.assertEqual(g["WC3Poc_SatchelGearItem"](0,"hero",0),"handle-a")
        observed=[]
        g.update(Player=int,GetPlayerController=lambda p:1 if p==0 else 0,
                 GetPlayerSlotState=lambda _:1,MAP_CONTROL_USER=1,PLAYER_SLOT_STATE_PLAYING=1,
                 WC3Poc_GearRestOne=lambda p,i,u:observed.append((p,i,u)),
                 WC3PocBootComplete=True)
        run_functions(g,[(effects,"WC3Poc_GearRestTick")])
        g["WC3Poc_GearRestTick"]()
        self.assertIn((0,193,"hero"),observed)
        # Captured/abandoned hero's physical hidden gear can be recovered
        # into an unlocked slot of a different hero of the original owner.
        owners["hero"]=1
        self.fixture.selected[0]="replacement"
        dest=g["WC3Poc_SatchelIndexForHero"](0,"replacement",True)
        g["WC3PocBagTier"][dest*8+1]=1
        self.assertTrue(g["WC3Poc_SatchelRecover"](0,"replacement"))
        self.assertFalse(g["WC3Poc_SatchelRecover"](0,"replacement"))
        self.assertIsNone(g["WC3Poc_PaidRead"](g["WC3Poc_PaidGearCell"](193,0)))
        self.assertEqual(g["WC3Poc_SatchelItem"](0,"replacement",0),"handle-a")
