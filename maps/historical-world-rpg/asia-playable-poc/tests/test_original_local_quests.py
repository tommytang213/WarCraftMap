from collections import defaultdict
from pathlib import Path
from unittest import TestCase
from jass_subset import run_functions
from original_local_quests import record_original_local_quests

ROOT=Path(__file__).resolve().parents[1]

class LocalQuestTrust(TestCase):
    def test_only_original_owner_gets_local_trust_once_per_exact_quest(self):
        s=dict(GetPlayerId=int,I2S=str,WC3PocOriginalQuestReceipt=defaultdict(bool),
               WC3PocPortRespect=defaultdict(int),WC3PocPortName={1:"Guangzhou",2:"Quanzhou",11:"Nagasaki"},
               DisplayTextToPlayer=lambda *a:None)
        run_functions(s,[(ROOT/"src/legacy_local_quests.j","WC3Poc_ObserveLocalQuest")])
        record=s["WC3Poc_ObserveLocalQuest"]
        for i,slot in ((-1,1),(6,1),(0,0),(0,6)):
            record(i,slot)
        self.assertFalse(any(s["WC3PocPortRespect"].values()))
        for slot in range(1,6):
            record(0,slot);record(0,slot)
        self.assertEqual(dict(s["WC3PocPortRespect"]),{1:2,2:4,11:6})
        record(1,2);record(1,2)
        self.assertEqual(s["WC3PocPortRespect"][34],2)
        self.assertEqual(s["WC3PocPortRespect"][2],4)

    def test_original_local_work_opens_same_researched_warehouse_without_bypassing_access(self):
        s=dict(GetPlayerId=int,I2S=str,WC3PocOriginalQuestReceipt=defaultdict(bool),
               WC3PocPortRespect=defaultdict(int),WC3PocPortName={1:"Guangzhou",2:"Quanzhou",11:"Nagasaki"},
               DisplayTextToPlayer=lambda *a:None, WC3PocMerchantScore=defaultdict(int),
               WC3PocResearchStage=defaultdict(int,{0:1,1:1}),WC3PocStoryResult=defaultdict(int),WC3PocPortCount=11)
        blocked=set()
        s["WC3Poc_PoliticalTradeOpen"]=lambda p,port:(p,port) not in blocked
        packed=getattr(self,"packed_script",None)
        src=ROOT/"src"
        run_functions(s,[(packed or src/"legacy_local_quests.j","WC3Poc_ObserveLocalQuest"),
                         (packed or src/"warehouse.j","WC3Poc_WarehouseAccess")])
        record=s["WC3Poc_ObserveLocalQuest"]
        access=s["WC3Poc_WarehouseAccess"]
        self.assertFalse(access(0,0,2))
        record(0,2);record(0,2)
        self.assertFalse(access(0,0,2))
        record(0,3)
        self.assertTrue(access(0,0,2))
        self.assertFalse(access(0,0,1))
        self.assertFalse(access(1,1,2))
        blocked.add((0,2))
        self.assertFalse(access(0,0,2))
        blocked.clear();s["WC3PocResearchStage"][0]=0
        self.assertFalse(access(0,0,2))

    def test_unverified_base_fails_closed(self):
        with self.assertRaisesRegex(ValueError,"witness"):
            record_original_local_quests(b"function Trig_RENWU25JIESHUActions takes nothing returns nothing\nendfunction")
