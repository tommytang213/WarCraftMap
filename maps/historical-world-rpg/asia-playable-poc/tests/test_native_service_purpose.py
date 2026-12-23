import unittest
from collections import defaultdict
from pathlib import Path
from jass_subset import run_functions

class NativeServicePurpose(unittest.TestCase):
    def test_exact_selected_service_shows_once_without_mutating_work(self):
        notes=[];selection={0:"wharf"};site_map={1:"wharf",2:"school"}
        g=dict(GetPlayerId=int,WC3PocWorldCount=2,WC3PocLastPurposeSite=defaultdict(int),
               WC3PocWorldSite=site_map,WC3Poc_WorldSiteAt=lambda u:next((n for n,v in site_map.items() if v==u),0),
               WC3PocCivicSelectionCount={0:1},WC3PocCivicWoodActor=selection,
               WC3PocWorldRole={1:2,2:5},WC3PocNativeMarketMode=defaultdict(int),
               WC3PocWorldQuest=1,WC3PocWorldWharf=2,WC3PocWorldYard=3,WC3PocWorldCouncil=4,
               WC3PocWorldSchool=5,WC3PocWorldMuster=6,WC3PocWorldOutfitter=7,
               WC3PocPortName={1:"港"},WC3PocWorldPort={1:1,2:1},
               WC3PocWorldName={1:"碼頭",2:"學堂"},WC3PocNativeServiceEnabled={1:True,2:False},
               WC3Poc_Say=lambda p,s:notes.append((p,s)))
        path=Path(__file__).resolve().parents[1]/"src"/"native_service_purpose.j"
        run_functions(g,[(path,"WC3Poc_NativeServicePurpose")])
        fn=g["WC3Poc_NativeServicePurpose"]
        fn(0,0,1);fn(0,0,1);fn(0,0,2)
        self.assertEqual(len(notes),1)
        self.assertIn("貨運與關務",notes[0][1])
        selection[0]="school";fn(0,0,2)
        self.assertEqual(len(notes),3);self.assertIn("學堂",notes[1][1]);self.assertIn("未顯示",notes[2][1])
        fn(0,0,0);selection[0]="wharf";fn(0,0,1)
        self.assertEqual(len(notes),4)
