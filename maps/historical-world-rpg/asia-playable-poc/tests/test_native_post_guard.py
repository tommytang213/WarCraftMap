from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC=Path(__file__).resolve().parents[1]/"src"/"garrison.j"


class NativePostGuard(unittest.TestCase):
    def test_both_original_foot_units_must_be_present_and_rice_is_spent_once(self):
        owners={"bow":0,"guard":1,"animal":1,"summon":1,"new company":1}
        kinds=dict(zip(owners,("e008","h007","h03N","h007","hfoo")))
        alive=set(owners)
        live={"rows":list(owners)}
        active=[0,1]
        messages=[]
        env = dict(WC3PocPortCount=11,WC3PocPoliticalOwner={5:2},WC3PocLocalReserve={5:1},
                   WC3PocMarketOffer={81:3},WC3PocOriginalPostProvisioned=defaultdict(int),
                   WC3PocCouncilRounds=11,WC3PocFrontPostX={5:120},WC3PocFrontPostY={5:230},
                   WC3PocAllegiance={0:2,1:2},WC3PocPortName={5:"Tainan"},
                   CreateGroup=list,GroupEnumUnitsInRange=lambda g,x,y,r,_:g.extend(live["rows"]),
                   FirstOfGroup=lambda g:g[0] if g else None,GroupRemoveUnit=lambda g,u:g.remove(u),
                   DestroyGroup=lambda g:g.clear(),GetUnitTypeId=kinds.get,WC3Poc_PortVisitorValid=lambda u:u in alive,
                   IsUnitType=lambda u,_:u=="summon",UNIT_TYPE_SUMMONED=1,GetOwningPlayer=owners.get,GetPlayerId=int,
                   GetPlayerController=lambda p:1 if p in active else 2,MAP_CONTROL_USER=1,
                   GetPlayerSlotState=lambda _:1,PLAYER_SLOT_STATE_PLAYING=1,WC3Poc_Say=lambda *a:messages.append(a))
        run_functions(env, [(SRC,"WC3Poc_"+n) for n in ("OriginalPostSoldier","OriginalPostParticipant","ProvisionOriginalPost")])
        guard=env["WC3Poc_ProvisionOriginalPost"]
        self.assertEqual(guard(5,2,2),2)
        self.assertEqual(guard(5,1,0),0)
        active.remove(1)
        self.assertEqual(guard(5,2,0),0)
        active.append(1)
        alive.remove("guard")
        self.assertEqual(guard(5,2,0),0)
        alive.add("guard")
        live["rows"].remove("guard")
        self.assertEqual(guard(5,2,0),0)
        live["rows"].append("guard")
        self.assertEqual(env["WC3PocMarketOffer"][81],3)
        self.assertEqual(guard(5,2,1),2)
        self.assertEqual((env["WC3PocMarketOffer"][81],env["WC3PocLocalReserve"][5]),(2,1))
        self.assertEqual(guard(5,2,1),1)
        env["WC3PocCouncilRounds"]=12
        self.assertEqual(guard(5,2,0),1)
        env["WC3PocCouncilRounds"]=13
        self.assertEqual(guard(5,2,0),0)
        self.assertEqual((env["WC3PocMarketOffer"][81],len(messages)),(1,2))
