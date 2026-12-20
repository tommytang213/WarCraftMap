from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SOURCE=Path(__file__).resolve().parents[1]/"src/satchel_custody.j"


class PhysicalSatchelCustody(unittest.TestCase):
    def setUp(self):
        self.items={('handle-a',0):1,('handle-b',0):2,('handle-a',3):1,('handle-b',3):1}
        self.selected={0:'hero',1:'other'}
        self.held={'hero':['handle-a','handle-b','native-quest',None],'other':[None]*4}
        self.visible=defaultdict(lambda:True)
        self.charges={"handle-a":2,"handle-b":7}
        self.hook=None
        self.refuse=False
        def owner(it): return next((u for u,bag in self.held.items() if it in bag),None)
        def remove(u,it):
            self.held[u][self.held[u].index(it)]=None
            if self.hook:self.hook()
        def add(u,it):
            if self.refuse:return False
            self.held[u][self.held[u].index(None)]=it
            return True
        env=dict(GetPlayerId=int, GetHandleId=lambda it:it,
            WC3Poc_InvSelectedHero=self.selected.get,
            WC3Poc_InvBagSize=lambda _,u:len(self.held.get(u,[])),
            WC3Poc_InvBagItem=lambda _,u,n:self.held[u][n] if u in self.held and 0<=n<len(self.held[u]) else None,
            WC3PocSatchelItems=self.items,WC3PocSatchelHero=defaultdict(lambda:None),
            WC3PocSatchelCell=defaultdict(lambda:None),WC3PocSatchelCellBusy=defaultdict(bool),
            GetItemTypeId=lambda it:{"handle-a":1,"handle-b":self.items.get(("handle-b",0),2),"native-quest":99}.get(it,0),
            IsItemOwned=lambda it:owner(it) is not None, IsItemVisible=self.visible.__getitem__,
            UnitHasItem=lambda u,it:owner(it)==u, UnitRemoveItem=remove, UnitAddItem=add,
            SetItemVisible=lambda it,b:self.visible.__setitem__(it,b),
            LoadInteger=lambda t,k,n:t.get((k,n),0),LoadBoolean=lambda t,k,n:t.get((k,n),False),
            SaveInteger=lambda t,k,n,v:t.__setitem__((k,n),v),
            SaveBoolean=lambda t,k,n,v:t.__setitem__((k,n),v))
        run_functions(env,[(SOURCE,"WC3Poc_Satchel"+f) for f in ("IndexForHero","Index","AtCell","Item","CanStore","Stow","Retrieve")])
        self.env=env
        self.get=env["WC3Poc_SatchelItem"];self.stow=env["WC3Poc_SatchelStow"];self.retrieve=env["WC3Poc_SatchelRetrieve"]

    def test_handle_not_item_kind_survives_full_extra_slot_range(self):
        self.assertFalse(self.stow(0,"hero",2,0,"native-quest"))
        self.assertFalse(self.stow(0,"hero",0,24,"handle-a"))
        self.assertFalse(self.stow(0,"hero",0,23,"handle-b"))
        self.assertTrue(self.stow(0,"hero",0,23,"handle-a"))
        self.assertFalse(self.stow(0,"hero",1,23,"handle-b"))
        self.assertIsNone(self.get(1,"other",23))
        self.assertFalse(self.retrieve(0,"hero",23,"handle-b"))
        self.assertEqual(self.get(0,"hero",23),"handle-a")
        self.assertFalse(self.visible["handle-a"])
        self.assertTrue(self.retrieve(0,"hero",23,"handle-a"))
        self.assertIsNone(self.get(0,"hero",23))
        self.assertIn("handle-a",self.held["hero"])
        self.assertIn("native-quest",self.held["hero"])

    def test_full_refused_or_changed_owner_preserves_custody(self):
        self.assertTrue(self.stow(0,"hero",0,0,"handle-a"))
        self.held["hero"][0]="new-item"
        self.held["hero"][3]="another"
        self.assertFalse(self.retrieve(0,"hero",0,"handle-a"))
        self.selected[0]=None
        self.assertFalse(self.retrieve(0,"hero",0,"handle-a"))
        self.selected[0]="hero"
        self.held["hero"][3]=None
        self.refuse=True
        self.assertFalse(self.retrieve(0,"hero",0,"handle-a"))
        self.assertEqual(self.get(0,"hero",0),"handle-a")
        self.assertFalse(self.visible["handle-a"])
        self.refuse=False
        self.assertTrue(self.retrieve(0,"hero",0,"handle-a"))

    def test_same_appearance_two_heroes_preserve_item_identity_and_charges(self):
        self.held["hero"][1]=None
        self.held["other"][0]="handle-b"
        self.items["handle-b",0]=1
        self.items["handle-b",3]=2
        # Both appear as the same object type, not the same handle.
        self.assertTrue(self.stow(0,"hero",0,0,"handle-a"))
        self.assertFalse(self.retrieve(1,"other",0,"handle-a"))
        self.assertEqual(self.held["other"][0],"handle-b")
        self.assertTrue(self.retrieve(0,"hero",0,"handle-a"))
        self.assertEqual(self.charges,{"handle-a":2,"handle-b":7})
        self.assertEqual(self.held["other"][0],"handle-b")

    def test_fixture_mint_requires_owned_hero_guangzhou_and_one_time_stock(self):
        ctx=self.env
        self.held["hero"]=[None]*4
        types={}
        minted=[]
        def create(raw,*_):
            item=f"issued-{len(minted)}"
            minted.append(item)
            types[item]=raw
            return item
        def remove(it):
            del types[it]
        ctx.update(WC3PocSatchelIssued=defaultdict(int), WC3PocSatchelIssuing=defaultdict(bool),
                   WC3Poc_FindPort=lambda *_:1, GetUnitX=lambda _:0, GetUnitY=lambda _:0,
                   CreateItem=create, RemoveItem=remove, GetItemTypeId=lambda it:types.get(it,0),
                   FlushChildHashtable=lambda table,id:[table.pop(k) for k in list(table) if k[0]==id])
        run_functions(ctx,[(SOURCE,"WC3Poc_Satchel"+f) for f in ("HasQuickRoom","Issue")])
        issue=ctx["WC3Poc_SatchelIssue"]
        self.assertFalse(issue(1,"hero"))
        self.refuse=True
        self.assertFalse(issue(0,"hero"))
        self.assertEqual(len(types),0)
        self.assertEqual(ctx["WC3PocSatchelIssued"][0],0)
        self.refuse=False
        self.assertTrue(issue(0,"hero"))
        self.assertTrue(issue(0,"hero"))
        self.assertTrue(issue(0,"hero"))
        self.assertFalse(issue(0,"hero"))
        self.assertEqual(len(types),3)
        self.assertEqual(len(minted),4)
        self.assertFalse(ctx["WC3PocSatchelIssuing"][0])

    def test_character_screen_routes_exact_handle_without_changing_other_hero(self):
        ctx=self.env
        ctx.update(WC3PocInvViewVisible={0:True},WC3PocInvViewHeroToken={0:"hero"},
                   WC3PocSatchelUiQuick=defaultdict(lambda:None),
                   WC3PocSatchelUiQuickSlot=defaultdict(lambda:-1),
                   WC3PocSatchelUiShown=defaultdict(lambda:None))
        run_functions(ctx,[(SOURCE.with_name("satchel_ui.j"),"WC3Poc_SatchelUi"+f) for f in ("Clear","Prime","Act")])
        prime,act=(ctx["WC3Poc_SatchelUi"+f] for f in ("Prime","Act"))
        prime(0,0,"hero",2)
        self.assertFalse(act(0,0,"hero",23))
        prime(0,0,"hero",0)
        self.assertTrue(act(0,0,"hero",23))
        self.assertFalse(act(0,0,"hero",23))  # Render has not witnessed moved handle.
        ctx["WC3PocSatchelUiShown"][23]="handle-a"
        self.selected[0]="other"
        self.assertFalse(act(0,0,"hero",23))
        self.selected[0]="hero"
        self.assertTrue(act(0,0,"hero",23))
        self.assertIn("handle-a",self.held["hero"])
        self.assertEqual(self.held["other"],[None]*4)

    def test_loss_of_original_actor_does_not_clone_or_strand_the_piece(self):
        ctx=self.env
        self.assertTrue(self.stow(0,"hero",0,23,"handle-a"))
        holder={"hero":0,"replacement":0}
        present={"hero":True,"replacement":True}
        self.held["replacement"]=[None]*4
        port={0:1}
        trade={0:True}
        ctx.update(GetOwningPlayer=holder.get, GetUnitTypeId=lambda u:int(present.get(u,False)),
                   WC3Poc_FindPort=lambda p,u:port[p], WC3Poc_PoliticalTradeOpen=lambda p,n:trade[p])
        run_functions(ctx,[(SOURCE,"WC3Poc_Satchel"+f) for f in ("Abandoned","RecoverySource","Recover")])
        recover=ctx["WC3Poc_SatchelRecover"]
        self.selected[0]="replacement"
        self.assertFalse(recover(0,"replacement"))  # Former hero alive or revivable.
        holder["hero"]=1
        port[0]=2
        self.assertFalse(recover(0,"replacement"))
        port[0]=1
        trade[0]=False
        self.assertFalse(recover(0,"replacement"))
        trade[0]=True
        self.assertTrue(recover(0,"replacement"))
        self.assertFalse(recover(0,"replacement"))  # No second transfer or recreated item.
        self.assertEqual(self.get(0,"replacement",0),"handle-a")
        self.assertFalse(self.visible["handle-a"])
        self.assertTrue(self.retrieve(0,"replacement",0,"handle-a"))
        self.assertEqual(self.held["replacement"].count("handle-a"),1)
        self.assertNotIn("handle-a",self.held["hero"])

    def test_typed_gear_moves_or_swaps_exact_physical_handles_only_in_port(self):
        ctx=self.env
        self.items["handle-a",0]="ZE01"
        self.items["handle-b",0]="ZE01"
        ctx["GetItemTypeId"]=lambda it:self.items.get((it,0),0)
        current_port=[1]
        open_port=[True]
        ctx.update(WC3Poc_FindPort=lambda *_:current_port[0],
                   WC3Poc_PoliticalTradeOpen=lambda *_:open_port[0])
        run_functions(ctx,[(SOURCE.with_name("satchel_equipment.j"),"WC3Poc_Satchel"+f)
                           for f in ("GearSlot","GearItem","ChangeGear")])
        equip,gear=ctx["WC3Poc_SatchelChangeGear"],ctx["WC3Poc_SatchelGearItem"]
        self.assertTrue(self.stow(0,"hero",0,0,"handle-a"))
        self.assertTrue(self.stow(0,"hero",1,1,"handle-b"))
        self.assertFalse(equip(0,"hero",1,0,1,"handle-a",None))  # A hat cannot be equipped as gloves.
        current_port[0]=2
        self.assertFalse(equip(0,"hero",1,0,0,"handle-a",None))
        current_port[0]=1
        open_port[0]=False
        self.assertFalse(equip(0,"hero",1,0,0,"handle-a",None))
        open_port[0]=True
        self.assertTrue(equip(0,"hero",1,0,0,"handle-a",None))
        self.assertEqual(gear(0,"hero",0),"handle-a")
        self.assertIsNone(self.get(0,"hero",0))
        self.assertIsNone(gear(1,"other",0))
        self.assertFalse(equip(0,"hero",1,1,0,"handle-b",None))  # Exact stale empty quote.
        self.assertTrue(equip(0,"hero",1,1,0,"handle-b","handle-a"))
        self.assertEqual(gear(0,"hero",0),"handle-b")
        self.assertEqual(self.get(0,"hero",1),"handle-a")
        self.assertFalse(self.retrieve(0,"hero",24,"handle-b"))
        self.assertFalse(equip(0,"hero",1,1,0,None,"handle-b")) # Occupied, not an unequip.
        self.assertTrue(equip(0,"hero",1,0,0,None,"handle-b"))
        self.assertEqual(self.get(0,"hero",0),"handle-b")
        self.assertIsNone(gear(0,"hero",0))
        self.assertEqual(self.charges,{"handle-a":2,"handle-b":7})
        self.assertIn("native-quest",self.held["hero"])
        self.assertFalse(self.visible["handle-a"])
        self.assertFalse(self.visible["handle-b"])

    def test_equipped_piece_can_be_recovered_but_not_by_foreign_owner(self):
        ctx=self.env
        self.items["handle-a",0]="ZE03"
        self.held["replacement"]=[None]*4
        owner={"hero":0,"replacement":0,"other":1}
        ctx.update(WC3Poc_FindPort=lambda *_:1, WC3Poc_PoliticalTradeOpen=lambda *_:True,
                   GetOwningPlayer=owner.get, GetUnitTypeId=lambda _:1,
                   GetItemTypeId=lambda it:self.items.get((it,0),0))
        run_functions(ctx,[(SOURCE.with_name("satchel_equipment.j"),"WC3Poc_Satchel"+f)
                           for f in ("GearSlot","GearItem","ChangeGear")])
        run_functions(ctx,[(SOURCE,"WC3Poc_Satchel"+f) for f in ("Abandoned","RecoverySource","Recover")])
        self.assertTrue(self.stow(0,"hero",0,0,"handle-a"))
        self.assertTrue(ctx["WC3Poc_SatchelChangeGear"](0,"hero",1,0,2,"handle-a",None))
        self.selected[0]="replacement"
        self.assertFalse(ctx["WC3Poc_SatchelRecover"](0,"replacement"))
        owner["hero"]=1
        self.assertFalse(ctx["WC3Poc_SatchelRecover"](1,"other"))
        self.assertTrue(ctx["WC3Poc_SatchelRecover"](0,"replacement"))
        self.assertEqual(self.get(0,"replacement",0),"handle-a")
        self.assertTrue(self.retrieve(0,"replacement",0,"handle-a"))
        self.assertFalse(ctx["WC3Poc_SatchelRecover"](0,"replacement"))

    def test_during_native_callback_another_item_cannot_enter_same_cell(self):
        outcomes=[]
        self.hook=lambda:outcomes.append(self.stow(0,"hero",1,23,"handle-b"))
        self.assertTrue(self.stow(0,"hero",0,23,"handle-a"))
        self.assertEqual(outcomes,[False])
        self.assertEqual(self.get(0,"hero",23),"handle-a")
        self.assertEqual(self.held["hero"][1],"handle-b")
