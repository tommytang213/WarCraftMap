"""Exact regional/port setup parity and native stock gate using mocked natives."""
from pathlib import Path
from collections import defaultdict
import re
import unittest
from jass_subset import run_functions

ROOT=Path(__file__).resolve().parents[1]
class Script:
    def __init__(self,s):self.s=s
    def read_text(self):return self.s
def body(script,name):
    m=re.search(r'(?ms)^function '+name+r' takes .*?^endfunction$',script)
    assert m
    return m[0]

class RegionalPlacementTests(unittest.TestCase):
    source=(ROOT/'src/regional_native.j').read_text()
    port_source=(ROOT/'src/world_native_contacts.j').read_text()
    def test_stationary_native_setup_has_same_pathing_pause_semantics(self):
        place=body(self.source,'WC3Poc_RegionPlace')
        setup=body(self.port_source,'WC3Poc_NativeServiceSetup')
        market=body(self.port_source,'WC3Poc_NativeMarketPlace')
        self.assertIn('call SetUnitPathing(contact, false)',market)
        self.assertIn('call PauseUnit(contact, false)',setup)
        for call in ('SetUnitPathing(contact, false)','PauseUnit(contact, false)'):
            self.assertEqual(place.count('call '+call),1)
            self.assertLess(place.index('call '+call),place.index('call AddItemToStock'))
            self.assertGreater(place.index('call '+call),place.index('TriggerAddAction'))
        self.assertNotIn('PauseUnit(contact, true)',place)
        self.assertNotIn('SetUnitPathing(contact, true)',place)

    def run_place(self,role,kind,fail=None):
        # Scalar interpreter does not parse JASS function refs/trigger type.
        # Adapt only the callback syntax and opaque local handle declaration;
        # preserve every operation, condition and assignment.
        src=body(self.source,'WC3Poc_RegionPlace')
        self.assertEqual(src.count('function WC3Poc_RegionSale'),1)
        self.assertEqual(src.count('local trigger sold'),1)
        src=Script(src.replace('function WC3Poc_RegionSale','WC3Poc_RegionSale').replace('local trigger sold','local unit sold'))
        events=[];state={}
        def log(n,*args):events.append((n,*args))
        def new(*args):log('create',*args);return None if fail=='create' else 'contact'
        def ability(u,a):log('ability',u,a);return fail!=a
        g=dict(WC3PocRegionName={24:'Town'},WC3PocRegionKind={24:kind},WC3PocRegionSite=defaultdict(lambda:None),WC3PocRegionObjects=state,
               WC3PocRegionFailed=0,WC3PocRegionPlaced=0,WC3Poc_RegionOfSite=lambda s:(s-1024)//8,WC3Poc_RegionSiteRole=lambda s:s%8,
               IsTerrainPathable=lambda *a:fail=='blocked',PATHING_TYPE_WALKABILITY=1,Player=int,PLAYER_NEUTRAL_PASSIVE=15,
               BlzCreateUnitWithSkin=new,BlzGetUnitSkin=lambda *a:'bad' if fail=='skin' else 'skin',GetUnitTypeId=lambda *a:'nvil',
               RAbsBJ=abs,GetUnitX=lambda *a:132 if fail=='shift' else 100,GetUnitY=lambda *a:200,
               GetUnitAbilityLevel=lambda *a:1 if fail=='existing' else 0,RemoveUnit=lambda *a:log('remove',*a),
               UnitAddAbility=ability,CreateTrigger=lambda:None if fail=='trigger' else 'trigger',EVENT_UNIT_SELL_ITEM=1,
               TriggerRegisterUnitEvent=lambda *a:None if fail=='event' else 'event',TriggerAddAction=lambda *a:None if fail=='action' else 'action',WC3Poc_RegionSale=lambda:None,DestroyTrigger=lambda *a:log('destroy',*a),
               SetUnitPathing=lambda *a:log('path',*a),SetUnitInvulnerable=lambda *a:log('invul',*a),PauseUnit=lambda *a:log('pause',*a),SetUnitScale=lambda *a:log('scale',*a),
               AddItemToStock=lambda *a:log('stock',*a),BlzSetUnitName=lambda *a:log('name',*a),GetHandleId=lambda u:u,
               SaveInteger=lambda d,u,k,v:d.__setitem__((u,k),v))
        run_functions(g,[(src,'WC3Poc_RegionPlace')])
        call=lambda:g['WC3Poc_RegionPlace'](24,role,'skin',100,200)
        call()
        return g,events,state,call

    def test_exact_stock_pathing_and_stable_registration(self):
        expected={1:['ZQB'+str(n) for n in range(1,7)]+['ZQOF'],
                  2:['ZL'+p+str(n) for p in 'GT' for n in (1,2,3,4,6)]+['ZLST'],
                  3:['ZL'+p+str(n) for p in 'WX' for n in (1,2,3,4,6)]+['ZLST'],
                  4:['ZLCO','ZLHR']}
        for role,stocks in expected.items():
            g,events,state,call=self.run_place(role,2)
            self.assertEqual([a[2] for a in events if a[0]=='stock'],stocks)
            self.assertEqual([a for a in events if a[0]=='path'],[('path','contact',False)])
            self.assertEqual([a for a in events if a[0]=='pause'],[('pause','contact',False)])
            self.assertEqual(g['WC3PocRegionPlaced'],1)
            self.assertEqual(state,{('contact',0):1024+24*8+role})
            before=events[:];call()
            self.assertEqual(events,before)
            self.assertEqual(g['WC3PocRegionFailed'],1)
            self.assertEqual(g['WC3PocRegionPlaced'],1)
        _,events,_,_=self.run_place(4,3)
        self.assertEqual([a[2] for a in events if a[0]=='stock'],['ZLCO'])

    def test_failed_native_contact_never_enables_stock(self):
        for fail in ('blocked','create','skin','shift','existing','Aneu','Apit','trigger','event','action'):
            g,events,state,_=self.run_place(2,2,fail)
            self.assertEqual(g['WC3PocRegionFailed'],1,fail)
            self.assertEqual(g['WC3PocRegionPlaced'],0,fail)
            self.assertFalse(state,fail)
            self.assertFalse([a for a in events if a[0] in ('stock','path','pause')],fail)
