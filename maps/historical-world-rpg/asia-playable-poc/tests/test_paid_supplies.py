from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC=Path(__file__).resolve().parents[1]/"src"/"satchel_supplies.j"


class PaidSupplies(unittest.TestCase):
    def setUp(self):
        self.wallet=50
        self.mints=0
        self.charges={}
        self.types={}
        self.visible={}
        self.meta={}
        self.quick=[None]*6
        self.bag={}
        self.logged=[]
        self.hp=25
        self.mana=12
        self.open_slots={0,1,30}
        self.position=defaultdict(lambda: (0,0))
        self.do_add=True
        def create(raw,x,y):
            self.mints+=1
            it=f"mint{self.mints}"
            self.types[it]=raw
            self.visible[it]=True
            self.position[it]=(x,y)
            return it
        def remove(it):
            self.types.pop(it,None)
            if it in self.quick:
                self.quick[self.quick.index(it)]=None
        def add(hero,it):
            if not self.do_add:return False
            self.quick[self.quick.index(None)]=it
            return True
        def pay(p,g,w):
            if self.wallet<g:return False
            self.wallet-=g
            self.logged.append((p,g,w))
            return True
        self.g=dict(
            GetPlayerId=int, GetHandleId=lambda it:it, GetOwningPlayer=lambda _:0,
            UNIT_TYPE_HERO=1, PLAYER_STATE_RESOURCE_GOLD=1, UNIT_STATE_MANA=1,
            IsUnitType=lambda u,t:u=="hero", WC3Poc_PortVisitorValid=lambda *_:True,
            WC3PocSatchelItems=self.meta, WC3PocSupplyBusy=defaultdict(bool),
            WC3PocSupplyTradeBusy=defaultdict(bool), GetItemTypeId=lambda it:self.types.get(it,0),
            WC3Poc_SupplyStackLimit=lambda raw:{1:4,2:6}.get(raw,0),
            WC3Poc_SupplyGold=lambda raw:{1:8,2:6}.get(raw,0),
            WC3Poc_SupplyHealth=lambda raw:35 if raw==1 else 0,
            WC3Poc_SupplyMana=lambda raw:20 if raw==2 else 0,
            WC3Poc_SupplyVendorRaw=lambda opt:{8:1,9:2}.get(opt,0),
            WC3Poc_BagDealAllowed=lambda p,i,site,hero:p==i==0 and site==1 and hero=="hero",
            WC3Poc_BagSlotUnlocked=lambda index,n:index==1 and n in self.open_slots,
            WC3Poc_PaidCell=lambda index,n:6000+n if index==1 and 0<=n<180 else 0,
            WC3Poc_PaidRead=self.bag.get,WC3Poc_PaidWrite=self.bag.__setitem__,
            WC3Poc_PaidBusy=lambda *_:False,WC3Poc_SatchelAtCell=lambda p,n:self.bag.get(n) if p==0 else None,
            WC3Poc_SatchelIndexForHero=lambda p,u,alloc:int(p==0 and u=="hero"),
            WC3Poc_SatchelIndex=lambda p,u,alloc:int(p==0 and u=="hero"),
            WC3Poc_InvSelectedHero=lambda p:"hero" if p==0 else None,
            WC3Poc_InvBagItem=lambda p,u,n:self.quick[n] if p==0 and u=="hero" and 0<=n<6 else None,
            IMinBJ=min, RMinBJ=min, I2R=float, GetWidgetLife=lambda *_:self.hp,
            GetUnitState=lambda *_:self.mana,BlzGetUnitMaxHP=lambda *_:100,
            BlzGetUnitMaxMana=lambda *_:30,SetWidgetLife=lambda _,v:setattr(self,"hp",v),
            SetUnitState=lambda _,k,v:setattr(self,"mana",v),GetPlayerState=lambda *_:self.wallet,
            WC3Poc_StoryCost=pay,CreateItem=create,GetItemCharges=lambda it:self.charges[it],
            SetItemCharges=self.charges.__setitem__,
            IsItemOwned=lambda it:it in self.quick,IsItemVisible=lambda it:self.visible.get(it,False),
            UnitHasItem=lambda u,it:u=="hero" and it in self.quick,
            UnitInventorySize=lambda _:len(self.quick),UnitItemInSlot=lambda _,n:self.quick[n],
            UnitAddItem=add,GetUnitX=lambda _:0,GetUnitY=lambda _:0,
            GetItemX=lambda it:self.position[it][0],GetItemY=lambda it:self.position[it][1],
            LoadInteger=lambda t,k,n:t.get((k,n),0),LoadBoolean=lambda t,k,n:t.get((k,n),False),
            SaveInteger=lambda t,k,n,v:t.__setitem__((k,n),v),SaveBoolean=lambda t,k,n,v:t.__setitem__((k,n),v),
            SetItemVisible=self.visible.__setitem__,RemoveItem=remove,
            FlushChildHashtable=lambda t,k:[t.pop(x) for x in list(t) if x[0]==k])
        run_functions(self.g,[(SRC,"WC3Poc_Supply"+n) for n in ("Registered","TopUp","Route","Room","Buy","Use")])

    def add(self,it,n,raw=1,bag=None,quick=None,owner=0):
        self.types[it]=raw
        self.charges[it]=n
        self.meta[it,0]=raw
        self.meta[it,3]=owner+1
        self.visible[it]=bag is None
        if bag is not None:
            self.bag[6000+bag]=it
            self.meta[it,1]=6000+bag
        if quick is not None:self.quick[quick]=it

    def test_quick_then_owned_bags_before_allocating_new_and_overflow_in_place(self):
        self.quick[:]=[f"legacy{i}" for i in range(6)]
        self.add("quick",3,quick=2)
        self.add("first",3,bag=0)
        self.add("other-type",3,raw=2,bag=1)
        self.add("second",3,bag=30)
        self.add("ground",4)
        self.assertTrue(self.g["WC3Poc_SupplyRoute"](0,"hero","ground"))
        self.assertEqual([self.charges[it] for it in ("quick","first","second","other-type","ground")],[4,4,4,3,1])
        self.assertTrue(self.visible["ground"])
        self.assertFalse(self.g["WC3Poc_SupplyRoute"](0,"hero","ground"))
        self.open_slots.add(31)
        self.assertTrue(self.g["WC3Poc_SupplyRoute"](0,"hero","ground"))
        self.assertEqual(self.bag[6031],"ground")
        self.assertFalse(self.visible["ground"])
        self.assertEqual(self.quick[0],"legacy0")

    def test_purchase_no_charge_without_capacity_and_no_charge_for_wrong_quote(self):
        buy=self.g["WC3Poc_SupplyBuy"]
        self.quick[:]=[f"legacy{i}" for i in range(6)]
        self.open_slots.clear()
        self.assertFalse(buy(0,0,1,"hero",8,8))
        self.assertEqual((self.mints,self.wallet),(0,50))
        self.open_slots.add(30)
        self.assertFalse(buy(0,0,1,"hero",8,9))
        self.assertTrue(buy(0,0,1,"hero",8,8))
        self.assertEqual(self.bag[6030],"mint1")
        self.assertTrue(buy(0,0,1,"hero",8,8))
        self.assertEqual(self.charges["mint1"],2)
        self.assertNotIn("mint2",self.types)
        self.assertEqual(self.wallet,34)

    def test_exact_use_caps_stats_and_does_not_consume_a_wrong_stack(self):
        self.add("dressing",2,bag=30)
        self.add("peel",1,raw=2,quick=5)
        self.add("foreign",2,owner=1)
        use=self.g["WC3Poc_SupplyUse"]
        self.assertFalse(use(0,0,"hero",0,"dressing"))
        self.assertFalse(use(0,0,"hero",30,"foreign"))
        self.assertTrue(use(0,0,"hero",30,"dressing"))
        self.assertEqual((self.hp,self.charges["dressing"]),(60,1))
        self.hp=100
        self.assertFalse(use(0,0,"hero",30,"dressing"))
        self.assertEqual(self.charges["dressing"],1)
        self.assertTrue(use(0,0,"hero",-6,"peel"))
        self.assertEqual(self.mana,30)
        self.assertIsNone(self.quick[5])
