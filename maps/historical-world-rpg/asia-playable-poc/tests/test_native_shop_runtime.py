import re, unittest
from pathlib import Path
from collections import defaultdict
from native_shop_runtime import patch_native_shops
from test_regional_native_placement import body,Script
from jass_subset import run_functions

ROOT=Path(__file__).resolve().parents[1]
class ShopRuntimeTests(unittest.TestCase):
    def test_selector_repair_exact_packed(self):
        # Run using exact packed script when invoked by review harness, not
        # conflating source modules and an already patched candidate.
        source=getattr(self,'packed',None)
        if source is None:
            # Exercise the same transform against source routines. Exact
            # compiled localized archive readback is performed separately.
            source="\n".join(body((ROOT/p).read_text(),n) for p,n in (
                ('src/world_native_contacts.j','WC3Poc_NativeServiceSetup'),
                ('src/regional_native.j','WC3Poc_RegionPlace'),
                ('src/world_services.j','WC3Poc_WorldSelect')))
            source=patch_native_shops(source.encode()).decode()
        for name,selector in [('WC3Poc_NativeServiceSetup','ZPNU'),('WC3Poc_RegionPlace','ZPNE')]:
            f=body(source,name)
            for token in (selector,'Apit','Asid'):
                self.assertIn("UnitAddAbility(contact, '"+token+"')",f)
            self.assertLess(f.index("UnitAddAbility(contact, 'Asid')"),f.index('SetItemTypeSlots(contact, 11)'))
            self.assertLess(f.index('SetItemTypeSlots(contact, 11)'),f.index('AddItemToStock'))
            self.assertNotIn("UnitAddAbility(contact, 'Aneu')",f)
        self.assertIn("call WC3Poc_NativeShopPatron(p, i, target, site)",body(source,'WC3Poc_WorldSelect'))

    def run_patron(self,regional,actors,last_ship=None,last_hero=None,multi=False,failed_order=False):
        source=getattr(self,'packed',(ROOT/'src/native_shop_patron.j').read_text())
        calls=[];owned=set(actors)
        g=dict(WC3PocBootComplete=True,WC3PocWorldLive=True,WC3PocNativeServiceEnabled={1:True},WC3PocWorldSite={1:'shop'},
            WC3PocCivicSelectionCount={0:2 if multi else 1},WC3PocCivicWoodActor={0:'shop'},WC3PocUiPage={0:None},
            WC3PocWorldSelectedShip={0:last_ship},WC3PocWorldSelectedHero={0:last_hero},GetPlayerId=int,
            GetOwningPlayer=lambda a:0 if a in owned else 1,UnitInventorySize=lambda a:6,WC3Poc_RegionActorReady=lambda p,i,s,a,r:a in owned,
            WC3Poc_RegionSiteRole=lambda s:2,WC3Poc_RegionSiteAt=lambda a:1218 if regional else 0,
            WC3Poc_WorldActorAllowed=lambda p,s,a:a in owned,GetUnitAbilityLevel=lambda *a:1,
            CreateGroup=lambda:[],GroupEnumUnitsOfPlayer=lambda grp,p,f:grp.extend(actors),
            FirstOfGroup=lambda grp:grp[0] if grp else None,GroupRemoveUnit=lambda grp,a:grp.remove(a),DestroyGroup=lambda grp:None,
            IssueNeutralTargetOrderById=lambda p,c,raw,a:calls.append((p,c,raw,a)) or not failed_order,
            WC3Poc_Say=lambda *a:None,GetUnitName=str)
        run_functions(g,[(Script(source),'WC3Poc_NativeShopPatronAllowed'),(Script(source),'WC3Poc_NativeShopPatron')])
        g['WC3Poc_NativeShopPatron'](0,0,'shop',0 if regional else 1)
        return calls
    def test_native_patron_unique_or_deliberate_previous_only(self):
        for regional in (False,True):
            self.assertEqual(self.run_patron(regional,['hero']),[(0,'shop',852566,'hero')])
            self.assertEqual(self.run_patron(regional,['hero1','hero2']),[])
            self.assertEqual(self.run_patron(regional,['hero1','hero2'],last_hero='hero2'),[(0,'shop',852566,'hero2')])
            self.assertEqual(self.run_patron(regional,['hero'],last_hero='foreign'),[(0,'shop',852566,'hero')])
            self.assertEqual(self.run_patron(regional,['hero'],multi=True),[])
            self.assertEqual(self.run_patron(regional,[]),[])
