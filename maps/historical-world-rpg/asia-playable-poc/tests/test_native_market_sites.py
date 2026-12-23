from collections import defaultdict
from pathlib import Path
import unittest
from jass_subset import run_functions
from native_commission_sites import SHIPWRIGHTS, commission_placement_calls
from native_market_sites import MARKETS,WAREHOUSES,market_placement_calls,warehouse_placement_calls
ROOT=Path(__file__).resolve().parents[1]

class MarketPlaceTests(unittest.TestCase):
    def setUp(self):
        self.events=[];self.units={};self.blocked=False;self.shift=0;self.failed=False
        self.g=dict(WC3PocPortCount=11,WC3PocWorldWharf=2,WC3PocWorldSkin={2:1},
                    WC3PocWorldObject={},WC3PocWorldCount=0,WC3PocWorldQuest=1,WC3PocWorldOutfitter=7,WC3PocWorldYard=3,WC3PocWorldCouncil=4,
                    WC3PocWorldPort=defaultdict(int),WC3PocWorldRole=defaultdict(int),WC3PocWorldName=defaultdict(str),
                    WC3PocWorldSite=defaultdict(lambda:None),WC3PocNativeMarketMode=defaultdict(int),
                    WC3PocOriginalYard=defaultdict(lambda:None),PLAYER_NEUTRAL_PASSIVE=15,PATHING_TYPE_WALKABILITY=1,
                    IsTerrainPathable=lambda *_:self.blocked,Player=int,CreateUnit=self.create,
                    GetUnitTypeId=lambda u:"nvil",GetOwningPlayer=lambda u:15,GetHandleId=lambda u:u,
                    LoadInteger=lambda db,u,k:db.get((u,k),0),SaveInteger=lambda db,u,k,n:db.update({(u,k):n}),
                    GetUnitX=lambda u:self.units[u][0],GetUnitY=lambda u:self.units[u][1],RAbsBJ=abs,
                    SetUnitPathing=lambda *a:self.events.append(("path",*a)),SetUnitInvulnerable=lambda *a:self.events.append(("invul",*a)),
                    PauseUnit=lambda *a:self.events.append(("pause",*a)),BlzSetUnitName=lambda *a:self.events.append(("name",*a)),
                    SetUnitVertexColor=lambda *a:self.events.append(("color",*a)),RemoveUnit=lambda u:self.units.pop(u,None),
                    WC3Poc_NativeServiceSetup=self.setup_shop)
        run_functions(self.g,[(ROOT/"src/world_services.j","WC3Poc_WorldRegister"),
                              (ROOT/"src/world_native_contacts.j","WC3Poc_NativeMarketPlace")])
        self.place=self.g["WC3Poc_NativeMarketPlace"]
    def create(self,p,raw,x,y,facing):
        if self.failed:return None
        u="merchant"+str(len(self.units));self.units[u]=(x+self.shift,y);return u
    def setup_shop(self,u):
        n=self.g["WC3PocWorldObject"][(u,0)]
        self.events.append(("stock",u,self.g["WC3PocNativeMarketMode"][n]))
    def test_all_22_are_exact_actual_registered_shops_before_stock(self):
        for p,x1,y1,x2,y2 in MARKETS:
            self.place(p,1,x1,y1);self.place(p,-1,x2,y2)
        self.assertEqual(self.g["WC3PocWorldCount"],22)
        self.assertEqual(len(self.units),22)
        self.assertEqual([e[2] for e in self.events if e[0]=="stock"],[1,-1]*11)
        self.assertEqual(set(self.g["WC3PocWorldRole"].values()),{2})
        self.assertEqual(set(self.g["WC3PocWorldPort"].values()),set(range(1,12)))
        self.place(1,1,0,0)
        self.assertEqual(self.g["WC3PocWorldCount"],22)
    def test_failed_creation_walkability_or_shift_does_not_register_or_stock(self):
        for field,value in (("blocked",True),("failed",True),("shift",32)):
            setattr(self,field,value);self.place(1,1,10,20)
            self.assertEqual(self.g["WC3PocWorldCount"],0)
            self.assertEqual(self.units,{})
            setattr(self,field,False if field!="shift" else 0)
        self.place(1,9,10,20);self.assertEqual(self.units,{})
        self.place(1,1,10,20);self.assertEqual(self.g["WC3PocWorldCount"],1)
    def test_all_22_warehouse_attendants_register_independent_modes(self):
        for p,x1,y1,x2,y2 in WAREHOUSES:
            self.place(p,2,x1,y1);self.place(p,-2,x2,y2)
        self.assertEqual(self.g["WC3PocWorldCount"],22)
        self.assertEqual([e[2] for e in self.events if e[0]=="stock"],[2,-2]*11)
        self.assertTrue(warehouse_placement_calls().endswith(b"set WC3PocWorldExpected = 103"))
    def test_all_10_shipwrights_are_registered_yards_before_stock(self):
        for port,x,y in SHIPWRIGHTS:
            self.place(port,3,x,y)
        self.assertEqual(self.g["WC3PocWorldCount"],10)
        self.assertEqual(set(self.g["WC3PocWorldRole"].values()),{3})
        self.assertEqual([e[2] for e in self.events if e[0]=="stock"],[3]*10)
        self.assertTrue(commission_placement_calls().endswith(b"set WC3PocWorldExpected = 113"))
        self.place(1,3,10,20)
        self.assertEqual(self.g["WC3PocWorldCount"],10)

    def test_packed_placement_count_tracks_actual_baseline(self):
        calls=market_placement_calls()
        self.assertEqual(calls.count(b"call WC3Poc_NativeMarketPlace("),22)
        self.assertTrue(calls.endswith(b"set WC3PocWorldExpected = 81"))
    def test_community_sites_register_native_council_roles(self):
        from native_community_sites import CONTACTS,community_placement_calls
        for port,mode,x,y in CONTACTS:
            self.place(port,mode,x,y)
        self.assertEqual(self.g["WC3PocWorldCount"],17)
        self.assertEqual(set(self.g["WC3PocWorldRole"].values()),{4})
        self.assertEqual([e[2] for e in self.events if e[0]=="stock"],[4]*6+[5]*11)
        self.assertTrue(community_placement_calls().endswith(b"set WC3PocWorldExpected = 130"))

    def test_refit_shipwrights_are_actual_yards_at_remaining_original_ports(self):
        from native_community_sites import REFIT_CONTACTS,refit_placement_calls
        for port,mode,x,y in REFIT_CONTACTS:self.place(port,mode,x,y)
        self.assertEqual(self.g["WC3PocWorldCount"],3)
        self.assertEqual(set(self.g["WC3PocWorldRole"].values()),{3})
        self.assertEqual([e[2] for e in self.events if e[0]=="stock"],[6]*3)
        self.assertTrue(refit_placement_calls().endswith(b"set WC3PocWorldExpected = 133"))

    def test_survey_chart_office_is_real_registered_yard(self):
        from native_community_sites import SURVEY_CONTACTS,survey_placement_calls
        for port,mode,x,y in SURVEY_CONTACTS:self.place(port,mode,x,y)
        self.assertEqual(self.g["WC3PocWorldCount"],1)
        self.assertEqual(self.g["WC3PocWorldRole"][1],3)
        self.assertEqual(self.g["WC3PocNativeMarketMode"][1],7)
        self.assertEqual(self.g["WC3PocWorldPort"][1],6)
        self.assertTrue(survey_placement_calls().endswith(b"set WC3PocWorldExpected = 134"))

    def test_all_recovery_offices_are_real_local_councils(self):
        from native_community_sites import RECOVERY_CONTACTS,recovery_placement_calls
        for port,mode,x,y in RECOVERY_CONTACTS:self.place(port,mode,x,y)
        self.assertEqual(self.g["WC3PocWorldCount"],11)
        self.assertEqual(set(self.g["WC3PocWorldRole"].values()),{4})
        self.assertEqual([e[2] for e in self.events if e[0]=="stock"],[8]*11)
        self.assertTrue(recovery_placement_calls().endswith(b"set WC3PocWorldExpected = 145"))
