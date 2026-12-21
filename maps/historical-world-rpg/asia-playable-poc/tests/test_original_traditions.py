from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from jass_subset import run_functions
from original_traditions import original_tradition_hook

ROOT = Path(__file__).resolve().parents[1]


class OriginalTraditions(TestCase):
    def test_only_exact_registered_hull_and_company_handles_enter_native_roles(self):
        units={1:"infantry",2:"bow",3:"rider",4:"foreign",9:"foreign"}
        ships={1:"escort",2:"merchant",7:"original"}
        owners={k:0 for k in ("infantry","bow","rider","escort","merchant","original","same rawcode","dead")}
        owners["foreign"]=1
        env=dict(GetOwningPlayer=owners.get, Player=int, GetUnitTypeId=lambda _:1,
            GetWidgetLife=lambda u:0. if u=="dead" else 100., IsUnitIllusion=lambda _:False,
            WC3PocCompanyUnit=defaultdict(lambda:None,units),
            WC3PocCompanyRole=defaultdict(int,{1:1,2:2,3:3,4:1,9:1}),
            WC3PocShip=defaultdict(lambda:None,ships), WC3PocShipClass=defaultdict(int,{1:2,2:1}))
        run_functions(env, [(ROOT/"src/original_tradition_lane.j","WC3Poc_TraditionLane")])
        lane=env["WC3Poc_TraditionLane"]
        for u,r in (("infantry",1),("bow",3),("rider",2),("escort",0),("merchant",0),
                    ("original",-1),("same rawcode",-1),("foreign",-1),("dead",-1)):
            self.assertEqual(lane(u,0),r)
        self.assertEqual(lane("foreign",1),1)
        env["IsUnitIllusion"]=lambda u:u=="escort"
        self.assertEqual(lane("escort",0),-1)

    def test_hook_keeps_exact_original_record_conditions_and_one_writer(self):
        init=b"globals\nendglobals\n"
        action=(b"function Trig_GetChuangTongActions takes nothing returns nothing\n"
            b"set udg_i=0\nset udg_j=(udg_i*5)\nset udg_k=GetUnitLevel(GetTriggerUnit())\n"
            b"if true then\nset udg_j=(udg_j+1)\nendif\n"
            b"if((udg_j>=0))then\nset udg_JunShiChuangTong5_12[udg_j]=(udg_JunShiChuangTong5_12[udg_j]+udg_k)\n"
            b"call TriggerExecute(gg_trg_ShuaXingChuangTong)\nendif\nendfunction")
        condition=(b"function Trig_GetChuangTongConditions takes nothing returns boolean\n"
                   b"return IsPlayerEnemy(GetOwningPlayer(GetTriggerUnit()),GetOwningPlayer(GetKillingUnitBJ()))\nendfunction")
        helper=(ROOT/"src/original_tradition_lane.j").read_bytes()
        source=init+action+b"\n"+condition+b"\n"
        with patch("original_traditions.ACTION_SHA",sha256(action).hexdigest()), patch("original_traditions.CONDITION_SHA",sha256(condition).hexdigest()):
            output=original_tradition_hook(source,helper)
            self.assertIn(condition,output)
            self.assertEqual(output.count(b"set udg_JunShiChuangTong5_12[udg_j]="),1)
            self.assertIn(b"set wc3pocLane=WC3Poc_TraditionLane(udg_danwei,udg_i)",output)
            self.assertIn(b"else\nif true then\nset udg_j=(udg_j+1)",output)
            with self.assertRaisesRegex(ValueError,"witness"):
                original_tradition_hook(source.replace(b"IsPlayerEnemy",b"IsPlayerAlly"),helper)
