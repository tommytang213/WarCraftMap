from pathlib import Path
from collections import defaultdict
import json, unittest
from jass_subset import run_functions

ROOT=Path(__file__).resolve().parents[1]
class QuestNpc(unittest.TestCase):
    def setUp(self):
        self.pos={'npc1':(0,0),'npc2':(1800,0),'actor':(30,30),'boat':(580,0),'other':(30,31)}
        self.events=[]
        self.s=dict(WC3PocPortCount=11, WC3PocQuestNpcUnit=defaultdict(lambda:None,{1:'npc1',2:'npc2'}),
            WC3PocWorldLive=False, WC3PocWorldBoundSite=defaultdict(int), WC3PocQuestNpcReady=True, WC3PocQuestNpcActor=defaultdict(lambda:None),
            WC3PocQuestNpcPort=defaultdict(int), WC3PocCurrentBranch=defaultdict(int),
            WC3PocStoryTraveler=defaultdict(lambda:None), WC3PocStoryDestination=defaultdict(int),
            GetPlayerId=int, GetUnitTypeId=lambda u:int(u in self.pos), GetWidgetLife=lambda u:10,
            IsUnitHidden=lambda u:False, Player=int, PLAYER_NEUTRAL_PASSIVE=15,
            GetOwningPlayer=lambda u:15 if u.startswith("npc") else (1 if u=="other" else 0),
            WC3Poc_PortVisitorValid=lambda u:u in ('actor','boat','other'), WC3Poc_UsesBerth=lambda u:u=='boat',
            GetUnitX=lambda u:self.pos[u][0],GetUnitY=lambda u:self.pos[u][1],
            WC3Poc_PortDistance=self.distance, WC3Poc_StoryMenuDetail=lambda *a:self.events.append(('detail',*a)),
            WC3Poc_OpeningOriginStoryLine=lambda *_:"", WC3Poc_Say=lambda *_:None, WC3Poc_StoryMenuBoard=lambda *a:self.events.append(('board',*a)))
        run_functions(self.s, [(ROOT/'src/ports.j','WC3Poc_QuestNpc'+n) for n in ('Near','SessionPort')]+
            [(ROOT/'src/panel.j','WC3Poc_QuestNpcInteract')])
        self.talk=self.s['WC3Poc_QuestNpcInteract']

    def distance(self,u,p,naval):
        x,y=self.pos[u]
        return (x-(600 if naval else 0)-(p-1)*1800)**2+y*y

    def test_exact_npc_selected_owned_nearby_traveler(self):
        self.assertFalse(self.talk(0,'npc2','actor',1))
        self.assertFalse(self.talk(0,'npc1','other',1))
        self.assertFalse(self.talk(0,'npc1','actor',0))
        self.assertTrue(self.talk(0,'npc1','actor',1))
        self.assertEqual(self.events,[('board',0,0,1)])
        self.pos['actor']=(321,0)
        self.assertEqual(self.s['WC3Poc_QuestNpcSessionPort'](0,0),0)

    def test_bound_ship_can_report_from_berth_not_land(self):
        self.s['WC3PocCurrentBranch'][0]=5
        self.s['WC3PocStoryTraveler'][0]='boat'
        self.s['WC3PocStoryDestination'][5]=1
        self.assertTrue(self.talk(0,'npc1','boat',1))
        self.assertEqual(self.events,[('detail',0,0,False)])
        self.pos['boat']=(200,0)
        self.assertFalse(self.talk(0,'npc1','boat',1))

    def test_manifest_uses_all_exact_port_ids_and_unique_names(self):
        ports=json.loads((ROOT/'scenario/ports.json').read_text())['ports']
        npcs=json.loads((ROOT/'scenario/quest-npcs.json').read_text())['npcs']
        self.assertEqual([(p['id'],p['name']) for p in ports], [(p['port'],p['portName']) for p in npcs])
        self.assertEqual(len({p['name'] for p in npcs}),11)
        self.assertEqual(len({p['zhHantHK'] for p in npcs}),11)
