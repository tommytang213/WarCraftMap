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


class LocalServiceVisitor(unittest.TestCase):
    def test_ashore_fallback_prefers_nearest_contact_not_town_center(self):
        source = SRC.with_name("world_services.j")
        pos = {"far": 660, "near": 798, "contact": 800, "ship": 0, "tie": 802}
        keys = {"far": 1, "near": 4, "tie": 3, "ship": 6}
        order = ["far", "near", "tie", "ship"]
        allowed = set(order)
        s = dict(WC3PocWorldPort={1: 1}, WC3PocWorldSite={1: "contact"},
                 CreateGroup=list, GroupEnumUnitsOfPlayer=lambda g, _p, _f: g.extend(order),
                 FirstOfGroup=lambda g: g[0] if g else None,
                 GroupRemoveUnit=lambda g, u: g.remove(u), DestroyGroup=lambda _g: None,
                 WC3Poc_WorldActorAllowed=lambda _p, _site, u: u in allowed,
                 IsUnitType=lambda u, _kind: u != "ship", UNIT_TYPE_HERO=1,
                 WC3Poc_UsesBerth=lambda u: u == "ship",
                 GetUnitX=pos.__getitem__, GetUnitY=lambda _u: 0, GetHandleId=keys.__getitem__,
                 WC3Poc_PortDistance=lambda u, _port, _ship: 50 if u == "ship" else pos[u] ** 2)
        run_functions(s, [(source, "WC3Poc_WorldBestActor")])
        pick = s["WC3Poc_WorldBestActor"]
        self.assertEqual(pick(0, 1, False, True), "tie")  # exact tie: smaller handle
        order.reverse()
        self.assertEqual(pick(0, 1, False, True), "tie")
        allowed.remove("tie")
        self.assertEqual(pick(0, 1, False, True), "near")
        self.assertEqual(pick(0, 1, True, False), "ship")  # Wharf still favors a berthed hull.
