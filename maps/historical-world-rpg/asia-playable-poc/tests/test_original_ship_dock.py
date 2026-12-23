from pathlib import Path
from collections import defaultdict
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src" / "naval.j"

class OriginalShipDockTests(unittest.TestCase):
    def setUp(self):
        fields = ("Ship ShipSelected ShipClass ShipXP ShipBraced ShipRigged ShipDrilled ShipMerchantFit "
                  "PreferredCarrier Carrier CargoUsed DispatchActive DispatchCarrier BranchStudyDone PatrolPort PatrolShip EscortAssignment ImportEscortKey")
        s = {f"WC3Poc{k}":defaultdict(int) for k in fields.split()}
        self.owner={"original":0,"fleet":0,"other":1,"shore":0}
        self.life=94
        self.closed,self.fake_water,self.in_combat,self.moving=False,False,False,False
        self.distance=900
        self.affected,self.previous="original",0
        self.costs=[]
        s["WC3PocShip"][1]="fleet"
        s.update(WC3PocPortCount=11, WC3PocOriginalHullCustody={}, WC3PocRecentCombat={}, WC3PocRecoveryClock=8,
                 GetPlayerId=int, Player=int, WC3Poc_Say=lambda *_:None,
                 GetOwningPlayer=self.owner.get, GetHandleId=str, GetTriggerUnit=lambda:self.affected,
                 GetChangingUnitPrevOwner=lambda:self.previous,
                 GetWidgetLife=lambda _:self.life, GetUnitTypeId=lambda _:1,
                 IsUnitHidden=lambda _:False, IsUnitLoaded=lambda _:False,
                 WC3Poc_PortVisitorValid=lambda u:self.life>0.405,
                 WC3Poc_UsesBerth=lambda u:u!="shore", GetUnitX=lambda _:0,GetUnitY=lambda _:0,
                 WC3Poc_PoliticalTradeOpen=lambda *_:not self.closed,
                 IsTerrainPathable=lambda *_:self.fake_water, PATHING_TYPE_FLOATABILITY=1,
                 WC3Poc_PortDistance=lambda u,port,naval:self.distance if port==1 else 20000,
                 WC3Poc_FindPort=lambda *_:1,WC3Poc_FindPortMatching=lambda p,u,port:1,
                 LoadBoolean=lambda h,k,s:h.get((k,s),False),
                 SaveBoolean=lambda h,k,s,b:h.update({(k,s):b}),
                 LoadInteger=lambda *_:23 if self.in_combat else 0,
                 GetUnitCurrentOrder=lambda _:1 if self.moving else 0,
                 WC3Poc_DropCargo=lambda p:(s["WC3PocCarrier"].update({p:None}),s["WC3PocCargoUsed"].update({p:0})),
                 WC3Poc_ShipAssigned=lambda *_:False, WC3Poc_CoastalHonor=lambda *_:False,
                 WC3Poc_StoryCost=lambda *a:not self.costs.append(a),
                 BlzGetUnitMaxHP=lambda _:150, SetWidgetLife=lambda u,n:setattr(self,"life",n),
                 R2I=int,I2R=float,I2S=str,
                 WC3Poc_SponsorRefitCost=lambda *a:self.fail("legacy hull must never gain commissioned stats"),
                 WC3Poc_InstallBracing=lambda *_:None,WC3Poc_InstallRig=lambda *_:None,
                 WC3Poc_InstallDeepHold=lambda *_:None,WC3Poc_VeteranUpdate=lambda *_:None,
                 RMaxBJ=max,BlzSetUnitAttackCooldown=lambda *_:None,BlzGetUnitAttackCooldown=lambda *_:0,
                 WC3Poc_ShipTransfer=lambda *_:True,GetUnitName=str)
        s["WC3Poc_OriginalYardRepairDiscount"] = lambda *_: 0
        run_functions(s,[(SRC,"WC3Poc_"+n) for n in ("Shipyard","OriginalShipAtBerth","OriginalShipDock",
                          "OriginalShipChanged","DockWorkGold","Refit","ShipSelect","ShipCargoOrder")])
        self.s=s
        self.dock=s["WC3Poc_OriginalShipDock"]
        self.repair=lambda: s["WC3Poc_Refit"](0,4)

    def test_owned_verified_berth_only_never_moves_life_or_expansion_registry(self):
        for bad in ("fleet","shore","other"):
            self.assertFalse(self.dock(0,bad,1))
        self.fake_water=True
        self.assertFalse(self.dock(0,"original",1))
        self.fake_water=False
        self.distance=14401
        self.assertFalse(self.dock(0,"original",1))
        self.distance=14400
        self.assertFalse(self.dock(0,"original",2))
        self.assertTrue(self.dock(0,"original",1))
        self.assertTrue(self.dock(0,"original",1))
        self.assertEqual((self.s["WC3PocShip"][1],self.s["WC3PocShip"][7],self.life),("fleet","original",94))
        self.assertEqual(self.costs,[])

    def test_dock_does_not_rebind_a_slot_during_patrol_cleanup(self):
        self.assertTrue(self.dock(0,"original",1))
        self.s["WC3PocPatrolPort"][0]=1
        self.s["WC3PocPatrolShip"][0]=7
        self.owner["spare"]=0
        self.assertFalse(self.dock(0,"spare",1))
        self.s["WC3PocShip"][7]=None
        self.assertFalse(self.dock(0,"spare",1))
        self.s["WC3PocPatrolPort"][0]=0
        self.assertTrue(self.dock(0,"spare",1))
        self.s["WC3PocEscortAssignment"][0]=1
        self.s["WC3PocImportEscortKey"][1]=7
        self.assertFalse(self.dock(0,"original",1))
        self.s["WC3PocShip"][7]=None
        self.assertFalse(self.dock(0,"original",1))
        self.s["WC3PocEscortAssignment"][0]=0
        self.assertTrue(self.dock(0,"original",1))

    def test_paid_repair_respects_same_owner_berth_combat_and_bonded_freight(self):
        self.assertTrue(self.dock(0,"original",1))
        self.s["WC3Poc_Refit"](0,1)
        self.in_combat=True; self.repair(); self.in_combat=False
        self.moving=True; self.repair(); self.moving=False
        self.s["WC3PocDispatchActive"][0]=1
        self.s["WC3PocDispatchCarrier"][0]="original"; self.repair()
        self.assertEqual(self.costs,[])
        self.s["WC3PocDispatchActive"][0]=0
        self.repair(); self.repair()
        self.assertEqual((self.life,self.costs),(150,[(0,11,2)]))

    def test_capture_disarms_quote_cargo_and_dispatch_even_after_recapture(self):
        s=self.s
        self.assertTrue(self.dock(0,"original",1))
        s["WC3Poc_ShipCargoOrder"](0,0,1)
        self.assertEqual(s["WC3PocPreferredCarrier"][0],"original")
        s["WC3PocCarrier"][0]="original"
        s["WC3PocCargoUsed"][0]=4
        s["WC3PocDispatchCarrier"][0]="original"
        self.owner["original"]=1
        s["WC3Poc_OriginalShipChanged"]()
        self.assertEqual(s["WC3PocShipSelected"][0],0)
        self.assertEqual(s["WC3PocCargoUsed"][0],0)
        self.assertIsNone(s["WC3PocDispatchCarrier"][0])
        self.assertIsNone(s["WC3PocPreferredCarrier"][0])
        self.assertFalse(self.dock(1,"original",1))
        self.owner["original"]=0
        self.assertFalse(self.dock(0,"original",1))
        self.repair()
        self.assertEqual(self.costs,[])
