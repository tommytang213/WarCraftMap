from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions
from locale_tc import localize, read_catalog


ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"src"


class InventoryAdapter(unittest.TestCase):
    def setUp(self):
        self.owner={"hero":0,"hero2":0,"original":0,"other":1,"vessel":0}
        self.hero={"hero","hero2","original","other"}
        self.stats=defaultdict(lambda: 20)
        self.bag={"hero":["original-item",None,"same-kind-other-handle"],"original":["old-quest-item"]}
        self.port={u:1 for u in self.owner}
        self.open=True
        self.hidden=set()
        g=dict(GetPlayerId=int, IMinBJ=min, IMaxBJ=max, I2S=str, UNIT_TYPE_HERO="hero", UNIT_TYPE_DEAD="dead",
               GetOwningPlayer=lambda u:self.owner[u], GetWidgetLife=lambda u:10.0,
               IsUnitType=lambda u,t:t=="hero" and u in self.hero, IsUnitHidden=lambda u:u in self.hidden,
               IsUnitIllusion=lambda _:False, IsUnitLoaded=lambda _:False,
               UnitInventorySize=lambda u:len(self.bag.get(u,[])), UnitItemInSlot=lambda u,n:self.bag[u][n],
               BlzGetItemIconPath=lambda it:it+".blp",
               WC3Poc_FindPort=lambda p,u:self.port[u],
               WC3Poc_FindPortMatching=lambda p,u,n:n if self.port.get(u,0)==n else 0,
               WC3Poc_PoliticalTradeOpen=lambda p,n:self.open,
               WC3Poc_MarketClosedMessage=lambda *_:"",
               WC3Poc_StoryCost=lambda *_:self.fail("adapter must not buy gear"),
               WC3Poc_Say=lambda *_:None, GetHeroLevel=lambda u:9,
               WC3PocCrewCount=2, WC3PocRelicCount=3,WC3PocCrewMinLevel=2)
        for a in ("Str","Agi","Int"):
            g["GetHero"+a]=lambda u,b,a=a:self.stats[u,a]
            g["SetHero"+a]=lambda u,n,b,a=a:self.stats.__setitem__((u,a),n)
        for name, data in dict(CivicSelectionCount={0:1},CivicWoodActor={0:"hero"},CrewUnit={1:"hero",2:"hero2"},
             CrewCoat={},CrewKit={},CrewGearOwned={4:True,6:True},CrewPort={1:1,2:1},
             CrewRespect={},PortRespect={},CrewName={1:"hero",2:"hero2"},EquipmentGold={},EquipmentLumber={},
             EquipmentPiece={1:2,2:2},EquipmentPair={1:3,2:3},
             RelicOwned={1:True,2:True},RelicWearer={2:2},RelicAtCrew={2:2},RelicLevel={1:3,2:3},
             RelicName={1:"Token",2:"Gift"},RelicStat={1:1,2:2},RelicValue={1:5,2:4},RelicRefined={}).items():
            g["WC3Poc"+name]=defaultdict(int,data)
        run_functions(g, [(SRC/"crew.j","WC3Poc_"+n) for n in ("CrewAlive","GearStat","GearKey","CrewEquip")]
            +[(SRC/"relics.j","WC3Poc_"+n) for n in ("RelicMasterStat","RelicSlotStat","RelicEffect","RelicApply","RelicEquip","RelicUnequip")]
            +[(SRC/"inventory_adapter.j","WC3Poc_Inv"+n) for n in ("SelectedHero","BagSize","BagItem","BagIcon","CrewId",
               "RelicWearer","GearId","GearName","GearLabel","NextGear","ApplyGear")])
        self.g=g

    def test_native_bag_is_exact_and_never_mirrored_as_gear(self):
        g=self.g
        self.assertEqual(g["WC3Poc_InvSelectedHero"](0),"hero")
        self.assertEqual(g["WC3Poc_InvBagSize"](0,"hero"),3)
        self.assertEqual(g["WC3Poc_InvBagItem"](0,"hero",0),"original-item")
        self.assertEqual(g["WC3Poc_InvBagIcon"](0,"hero",2),"same-kind-other-handle.blp")
        self.assertIsNone(g["WC3Poc_InvBagItem"](0,"hero",3))
        self.assertEqual(g["WC3Poc_InvGearId"](0,"hero",3),0)
        g["WC3PocCivicWoodActor"][0]="original"
        self.assertEqual(g["WC3Poc_InvBagItem"](0,"original",0),"old-quest-item")
        self.assertEqual(g["WC3Poc_InvGearId"](0,"original",1),-1)
        for actor in ("other","vessel"):
            g["WC3PocCivicWoodActor"][0]=actor
            self.assertIsNone(g["WC3Poc_InvSelectedHero"](0))

    def test_existing_owned_slots_and_stored_relic_deltas_never_duplicate_or_bill(self):
        g=self.g
        act=g["WC3Poc_InvApplyGear"]
        bag=list(self.bag["hero"])
        self.assertFalse(act(0,"hero",1,1,0,2)) # not owned
        self.assertTrue(act(0,"hero",1,1,0,1))
        self.assertTrue(act(0,"hero",1,2,0,1))
        self.assertEqual(self.stats["hero","Str"],27)
        self.assertFalse(act(0,"hero",1,2,0,1)) # stale
        self.assertFalse(act(0,"hero",1,3,0,2)) # another wearer owns custody
        self.assertEqual(self.stats["hero","Str"],27) # stored relic gives no bonus
        self.assertTrue(act(0,"hero",1,3,0,1))
        self.assertEqual(self.stats["hero","Str"],32)
        self.assertEqual(g["WC3PocRelicWearer"][1],1)
        self.assertTrue(act(0,"hero",1,3,1,0))
        self.assertEqual(self.stats["hero","Str"],27)
        self.assertEqual(g["WC3PocRelicWearer"][1],0)
        self.assertTrue(g["WC3PocRelicOwned"][1])
        self.assertEqual(self.bag["hero"],bag)

    def test_refuses_wrong_port_stale_selection_closed_harbor_and_conflicting_relic_rows(self):
        g=self.g
        act=g["WC3Poc_InvApplyGear"]
        self.assertFalse(act(0,"hero",2,3,0,1))
        self.open=False
        self.assertFalse(act(0,"hero",1,3,0,1))
        self.open=True
        g["WC3PocCivicSelectionCount"][0]=2
        self.assertFalse(act(0,"hero",1,3,0,1))
        g["WC3PocCivicSelectionCount"][0]=1
        g["WC3PocRelicAtCrew"][2]=1 # pretend stored, but stale duplicate slot record exists
        self.assertFalse(act(0,"hero",1,3,0,1))
        self.assertEqual(self.stats["hero","Str"],20)
        self.hidden.add("hero")
        self.assertIsNone(g["WC3Poc_InvBagItem"](0,"hero",0))

    def test_equipment_panel_checks_exact_quote_and_custody(self):
        g=self.g
        for name in ("Bank","Slot","Port","Before","After"):
            g["WC3PocInvQuote"+name]=defaultdict(int)
        g["WC3PocInvQuoteOn"]=defaultdict(bool)
        g["WC3PocInvQuoteHero"]=defaultdict(lambda:None)
        g["WC3PocInvViewCell"]={0:2}
        g["WC3PocInvViewVisible"]={0:True}
        run_functions(g,[(SRC/"inventory_view.j","WC3Poc_InvQuote"+n) for n in ("Clear","Start","Confirm")])
        start,confirm=(g["WC3Poc_InvQuote"+n] for n in ("Start","Confirm"))
        start(0,0,"hero",3,False)
        self.assertEqual(g["WC3PocInvQuoteAfter"][0],1)
        self.assertFalse(confirm(0,0,0))  # old frame identity
        self.assertTrue(confirm(0,0,1))
        self.assertFalse(confirm(0,0,1))  # already consumed
        self.assertEqual(self.stats["hero","Str"],25)
        start(0,0,"hero",3,False)
        self.assertEqual(g["WC3PocInvQuoteAfter"][0],0)  # put away worn relic
        g["WC3PocCivicWoodActor"][0]="hero2"
        self.assertFalse(confirm(0,0,0))
        self.assertEqual(g["WC3PocRelicWearer"][1],1)
        g["WC3PocCivicWoodActor"][0]="hero"
        start(0,0,"hero",3,False)
        self.open=False
        self.assertFalse(confirm(0,0,1))
        self.open=True
        start(0,0,"hero",3,False)
        self.assertTrue(confirm(0,0,0))
        self.assertEqual(self.stats["hero","Str"],20)
        self.assertEqual(g["WC3PocRelicWearer"][1],0)

    def test_projection_labels_are_translated(self):
        c=read_catalog(ROOT/"scenario/zh-Hant-HK.json")
        localized, missing=localize((SRC/"inventory_adapter.j").read_bytes(), {k:c[k] for k in ("Marine","Pilot")})
        self.assertEqual(missing,[])
        self.assertIn("水師".encode(), localized)
