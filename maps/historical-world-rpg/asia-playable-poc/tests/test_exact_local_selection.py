from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC=Path(__file__).resolve().parents[1]/"src"/"civic.j"


class ExactLocalSelection(unittest.TestCase):
    def test_duplicates_other_players_and_death_do_not_erase_the_remaining_visitors(self):
        event={"player":0,"unit":"captain"}
        groups=defaultdict(lambda:None,{0:set(),1:set()})
        count,exact=defaultdict(int),defaultdict(lambda:None)
        env=dict(WC3PocCivicSelected=groups,WC3PocCivicSelectionCount=count,WC3PocCivicWoodActor=exact,
                 GetPlayerId=int,GetTriggerPlayer=lambda:event["player"],GetTriggerUnit=lambda:event["unit"],
                 GetUnitTypeId=lambda u:0 if u=="removed" else 1,GetWidgetLife=lambda u:0 if u=="dead" else 100,
                 GroupAddUnit=lambda g,u:g.add(u),GroupRemoveUnit=lambda g,u:g.discard(u),BlzGroupGetSize=len,
                 FirstOfGroup=lambda g:next(iter(g),None),IsUnitInGroup=lambda u,g:u in g)
        run_functions(env,[(SRC,"WC3Poc_"+n) for n in ("CivicSelectionRefresh","CivicWoodSelect","CivicWoodDeselect","CivicSelectionDeath")])
        select,deselect,death=(env["WC3Poc_"+n] for n in ("CivicWoodSelect","CivicWoodDeselect","CivicSelectionDeath"))
        for player,u in ((0,"captain"),(0,"captain"),(0,"removed"),(0,"dead"),(2,"ignored"),(12,"ignored")):
            event.update(player=player,unit=u)
            select()
        self.assertEqual((count[0],exact[0],count[2]),(1,"captain",0))
        event.update(player=0,unit="clerk")
        select()
        select()
        self.assertEqual((count[0],exact[0]),(2,None))
        event.update(player=1,unit="clerk")
        select()
        self.assertEqual((count[1],exact[1]),(1,"clerk"))
        event.update(player=0,unit="foreign")
        deselect()
        self.assertEqual(count[0],2)
        event.update(player=0,unit="captain")
        deselect()
        self.assertEqual((count[0],exact[0]),(1,"clerk"))
        event["unit"]="clerk"
        death()
        deselect()
        self.assertEqual((count[0],exact[0],count[1],exact[1]),(0,None,0,None))
