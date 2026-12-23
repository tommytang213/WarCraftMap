"""Original troops share the active local rice ledger without receiving company credit."""
from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src" / "garrison.j"


class LegacyPostProvision(unittest.TestCase):
    def test_post_rice_follows_current_enlisted_soldiers_not_stale_unit_ownership(self):
        units = {
            "original rifle": ["h007", 0],
            "original bow": ["e008", 1],
            "company": ["hfoo", 0],
            "third original": ["e005", 2],
        }
        summoned = {"third original"}
        hidden = set()
        active = {0, 1, 2}
        notes = []
        g = dict(
            WC3PocPortCount=3, WC3PocPoliticalOwner={3:2}, WC3PocLocalReserve={3:1},
            WC3PocMarketOffer={49:4}, WC3PocOriginalPostProvisioned=defaultdict(int),
            WC3PocCouncilRounds=10, WC3PocFrontPostX={3:384.}, WC3PocFrontPostY={3:64.},
            WC3PocPortName={3:"Post"}, WC3PocAllegiance={0:2,1:1,2:2},
            GetUnitTypeId=lambda u:units[u][0], GetOwningPlayer=lambda u:units[u][1],
            GetPlayerId=int, GetPlayerController=lambda p:int(p in active),
            GetPlayerSlotState=lambda p:int(p in active),
            MAP_CONTROL_USER=1, PLAYER_SLOT_STATE_PLAYING=1, UNIT_TYPE_SUMMONED=1,
            WC3Poc_PortVisitorValid=lambda u:u not in hidden,
            IsUnitType=lambda u,t:u in summoned, CreateGroup=list,
            FirstOfGroup=lambda group:group[0] if group else None,
            GroupRemoveUnit=lambda group,u:group.remove(u), DestroyGroup=list.clear,
            WC3Poc_Say=lambda p,*_:notes.append(p),
        )
        def scan(group,x,y,radius,filter_):
            self.assertEqual((x,y,radius,filter_),(384.,64.,240.,None))
            group.extend(units)
        g["GroupEnumUnitsInRange"]=scan
        run_functions(g,[(SRC,"WC3Poc_"+n) for n in ("OriginalPostSoldier","OriginalPostParticipant","ProvisionOriginalPost")])
        act=g["WC3Poc_ProvisionOriginalPost"]
        self.assertEqual(act(3,2,1),1) # Wrong faction; company and summoned are not replacements.
        units["original bow"][1]=2
        hidden.add("original bow")
        self.assertEqual(act(3,2,1),1)
        hidden.clear()
        active.remove(2)
        self.assertEqual(act(3,2,1),1)
        active.add(2)
        self.assertEqual(act(3,2,2),2) # Combined two-defender cap.
        self.assertEqual((g["WC3PocMarketOffer"][49],notes),(4,[]))
        self.assertEqual(act(3,2,1),2)
        self.assertEqual(act(3,2,1),1) # No second issue of rice in the same round.
        self.assertEqual((g["WC3PocMarketOffer"][49],notes),(3,[2]))
        g["WC3PocCouncilRounds"]=11
        g["WC3PocPoliticalOwner"][3]=1
        self.assertEqual(act(3,2,1),1) # Occupation revoked the old authority.
        self.assertEqual(act(3,1,1),1) # No usable original garrison for the new authorities yet.
        self.assertEqual(g["WC3PocMarketOffer"][49],3)
