from collections import defaultdict
from pathlib import Path
import unittest
from test_native_repair_actions import NativeRepairTests
from jass_subset import run_functions

ROOT=Path(__file__).resolve().parents[1]

class NativeFittingTests(unittest.TestCase):
    def setUp(self):
        self.repair=NativeRepairTests()
        self.repair.setUp()
        self.f=self.repair.f
        self.g=self.repair.g
        self.writ=1
        self.max_hp=150
        self.armor=0
        self.cooldown=2
        self.updates=[]
        self.g.update(WC3Poc_SponsorWritKind=lambda _:self.writ,
            WC3PocSponsorWritSpent=defaultdict(bool),
            WC3PocShipFreight=defaultdict(int),
            BlzGetUnitMaxHP=lambda _:self.max_hp,
            BlzSetUnitMaxHP=lambda _,n:setattr(self,"max_hp",n),
            BlzGetUnitArmor=lambda _:self.armor,
            BlzSetUnitArmor=lambda _,n:setattr(self,"armor",n),
            BlzGetUnitAttackCooldown=lambda *_:self.cooldown,
            BlzSetUnitAttackCooldown=lambda _,v,k:setattr(self,"cooldown",v),
            WC3Poc_VeteranUpdate=lambda key:self.updates.append(key))
        run_functions(self.g,[(ROOT/"src/country.j","WC3Poc_SponsorRefitCost"),
            (ROOT/"src/naval.j","WC3Poc_InstallBracing"),
            (ROOT/"src/naval.j","WC3Poc_InstallRig"),
            (ROOT/"src/naval.j","WC3Poc_InstallDeepHold"),
            (ROOT/"src/world_native_contacts.j","WC3Poc_NativeFittingAction")])
        self.click=lambda n,ship="fleet",site=1:self.g["WC3Poc_NativeFittingAction"](0,0,site,ship,n)

    def test_bracing_real_maxhp_armor_and_writ_only_at_commit(self):
        self.assertTrue(self.click(1))
        self.assertEqual((self.max_hp,self.armor,self.f.costs),(150,0,[]))
        self.assertTrue(self.click(1))
        self.assertEqual((self.max_hp,self.armor,self.f.costs),(300,1.5,[(0,80,18)]))
        self.assertTrue(self.g["WC3PocSponsorWritSpent"][0])
        self.assertFalse(self.click(1))
        self.assertEqual(len(self.f.costs),1)

    def test_writ_price_changed_requotes_no_debit(self):
        self.click(1)
        self.writ=0
        self.assertTrue(self.click(1))
        self.assertEqual(self.f.costs,[])
        self.assertTrue(self.click(1))
        self.assertEqual(self.f.costs,[(0,95,18)])

    def test_switch_fitting_cannot_use_prior_quote_and_original_rejects(self):
        self.click(1)
        self.click(2)
        self.assertEqual(self.f.costs,[])
        self.assertTrue(self.click(2))
        self.assertEqual(self.f.costs,[(0,65,9)])
        self.assertEqual(self.updates,[1])
        self.assertFalse(self.click(1,"original"))
        self.assertEqual(len(self.f.costs),1)

    def test_broadside_class_experience_and_real_cooldown(self):
        self.assertFalse(self.click(3))
        self.g["WC3PocShipClass"][1]=2
        self.assertFalse(self.click(3))
        self.g["WC3PocShipXP"][1]=1
        self.assertTrue(self.click(3))
        self.assertTrue(self.click(3))
        self.assertEqual(self.cooldown,1.7)
        self.assertEqual(self.f.costs,[(0,110,12)])
        self.assertTrue(self.g["WC3PocShipDrilled"][1])

    def test_merchant_exclusive_fitting_and_required_delivery(self):
        self.g["WC3PocShipClass"][1]=3
        self.g["WC3Poc_Shipyard"]=lambda *_:True
        self.assertFalse(self.click(6))
        self.g["WC3PocBranchStudyDone"][2]=True
        self.g["WC3PocShipFreight"][1]=1
        self.click(6)
        self.assertTrue(self.click(6))
        self.assertEqual(self.g["WC3PocShipMerchantFit"][1],2)
        self.assertFalse(self.click(5))
        self.assertEqual(self.f.costs,[(0,92,14)])

    def test_deep_hold_local_study_and_active_freight_reject(self):
        self.g["WC3PocShipClass"][1]=3
        self.g["WC3Poc_Shipyard"]=lambda *_:True
        self.g["WC3PocBranchStudyDone"][5]=True
        self.assertFalse(self.click(5))
        self.g["WC3PocWorldPort"][1]=8
        self.g["WC3Poc_FindPort"]=lambda *_:8
        self.g["WC3Poc_FindPortMatching"]=lambda *_:8
        self.click(5)
        self.g["WC3PocDispatchActive"][0]=1
        self.g["WC3PocDispatchCarrier"][0]="fleet"
        self.assertFalse(self.click(5))
        self.assertEqual(self.f.costs,[])
        self.g["WC3PocDispatchActive"][0]=0
        self.assertTrue(self.click(5))
        self.assertTrue(self.click(5))
        self.assertEqual(self.g["WC3PocShipMerchantFit"][1],1)
        self.assertEqual(self.f.costs,[(0,105,17)])

    def test_closed_yard_and_insufficient_funds_do_not_mutate(self):
        self.click(1)
        self.f.closed=True
        self.assertFalse(self.click(1))
        self.f.closed=False
        self.click(1)
        self.g["WC3Poc_StoryCost"]=lambda *_:False
        self.assertFalse(self.click(1))
        self.assertEqual((self.max_hp,self.armor),(150,0))
        self.assertFalse(self.g["WC3PocSponsorWritSpent"][0])
