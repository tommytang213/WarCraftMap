from collections import defaultdict
from pathlib import Path
import unittest
from jass_subset import run_functions
import test_faith_runtime
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'src'

class NativeFaithTests(unittest.TestCase):
    def setUp(self):
        f=self.f=test_faith_runtime.FaithRuntimeTests();f.setUp();g=self.g=f.s
        f.gold=150
        for k in ("Site","Kind","Gold","Wood","Tier","Episode","End","Form"):g["WC3PocNativeCivic"+k]=defaultdict(int)
        g["WC3PocNativeCivicActor"]=defaultdict(lambda:None)
        g["WC3PocNativeCivicTimber"]=defaultdict(lambda:None)
        g.update(WC3PocWorldPort={1:1,2:2,3:1},WC3PocWorldCouncil=4,WC3PocWorldRole={1:4,2:4,3:4},
                  WC3PocWorldSite={1:"community",2:"other",3:"grant"},WC3PocNativeMarketMode={1:4,2:4,3:5},
                  WC3PocCivicSelectionCount={0:1},WC3PocCivicWoodActor={0:"captain"},WC3PocWorldBoundSite={0:1},WC3PocWorldBoundActor={0:"captain"},
                  WC3Poc_UsesBerth=lambda u:u=="ship",WC3Poc_WorldActorAllowed=lambda p,s,u:u=="captain",
                  WC3PocPortName={1:"port",2:"other"},GetUnitX=lambda _:0,GetUnitY=lambda _:0,
                  PingMinimapForPlayer=lambda *a:None,WC3PocUiPage=defaultdict(lambda:None))
        run_functions(g,[(SRC/'world_native_contacts.j','WC3Poc_Native'+n) for n in ("CivicClear","CivicReady","CivicMaintain","FaithAction")])
    def click(self,n,site=1,actor="captain"):
        self.g["WC3PocWorldBoundSite"][0]=site;self.f.port=self.g["WC3PocWorldPort"][site]
        return self.g["WC3Poc_NativeFaithAction"](0,0,site,actor,n)
    def confirm(self,n,site=1):
        self.assertTrue(self.click(n,site));self.assertTrue(self.click(n,site))
    def test_join_support_leave_cost_and_persistence(self):
        self.assertTrue(self.click(7));self.assertEqual(self.f.gold,150)
        self.assertTrue(self.click(7));self.assertEqual((self.f.gold,self.g["WC3PocFaith"][0]),(140,1))
        self.confirm(10);self.confirm(10);self.assertEqual((self.f.gold,self.g["WC3PocFaithSupport"][0]),(125,2))
        self.assertFalse(self.click(10));self.assertFalse(self.click(9))
        self.g["WC3PocCouncilRounds"]+=3
        self.confirm(9);self.assertEqual((self.f.gold,self.g["WC3PocFaith"][0]),(125,0))
    def test_faction_grants_only_own_seat_no_refund(self):
        self.assertFalse(self.click(11));self.confirm(11,3);self.confirm(13,3)
        self.assertEqual(self.f.gold,60);self.assertTrue(self.g["WC3PocFaithPatron"][5]);self.assertTrue(self.g["WC3PocFaithPatron"][6])
        self.assertFalse(self.click(11,3));self.confirm(12,3);self.assertEqual(self.f.gold,60);self.assertFalse(self.g["WC3PocFaithPatron"][5])
    def test_wrong_contact_and_closed_port_clear_quote(self):
        self.assertFalse(self.click(7,3));self.assertTrue(self.click(7))
        self.f.access=False;self.assertFalse(self.click(7));self.f.access=True
        self.assertTrue(self.click(7));self.assertEqual(self.f.gold,150)
        self.assertFalse(self.click(7,1,"ship"))
    def test_switch_quote_rechecks_cooldown_and_new_host(self):
        self.confirm(7)
        self.assertFalse(self.click(8,2));self.g["WC3PocCouncilRounds"]+=3
        self.confirm(8,2);self.assertEqual((self.f.gold,self.g["WC3PocFaith"][0]),(130,2))
        self.assertEqual(self.g["WC3PocPortRespect"][2],4)
    def test_public_grant_only_public_funds_and_revocation(self):
        g=self.g
        for name,key,value in (("FreePort",0,1),("FreeFormerFaction",1,1),("PoliticalOwner",1,0),("Steward",1,1),("Allegiance",0,0),("Commonwealth",0,True),("CommonwealthTreasury",0,18)):
            g["WC3Poc"+name][key]=value
        self.confirm(15,3);self.assertEqual((self.f.gold,g["WC3PocCommonwealthTreasury"][0]),(150,9))
        self.assertTrue(g["WC3PocFaithCivicGrant"][0])
        self.assertFalse(self.click(15,3));self.confirm(16,3);self.assertFalse(g["WC3PocFaithCivicGrant"][0])
        self.assertEqual(g["WC3PocCommonwealthTreasury"][0],9)
