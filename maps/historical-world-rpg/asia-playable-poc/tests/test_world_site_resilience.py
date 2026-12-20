"""Model registration and identity checks, not native skin rendering."""
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC=Path(__file__).resolve().parents[1]/"src/world_services.j"


class WorldSiteResilience(unittest.TestCase):
    def test_local_service_survives_skin_failure_without_substituting_a_port_or_role(self):
        spawned=[]
        removed=[]
        registrations=[]
        state={"custom":"ok","attendant":"ok","register":True}
        types={"custom":"nvil","attendant":"nvil", "wrong-type":"hfoo"}
        skins={"custom":21, "attendant":0, "wrong-type":21}
        def spawn_custom(p,base,x,y,facing,skin):
            spawned.append((p,base,x,y,facing,skin))
            return {"ok":"custom","bad_skin":"custom","wrong":"wrong-type","null":None}[state["custom"]]
        def spawn_default(p,base,x,y,facing):
            spawned.append((p,base,x,y,facing))
            return "attendant" if state["attendant"]=="ok" else None
        def register(u,port,role,label):
            registrations.append((u,port,role,label))
            return len(registrations) if state["register"] else 0
        g=dict(WC3PocWorldSkin={1:0,2:21,3:0}, WC3PocWorldQuest=1, WC3PocWorldNpcSkin={6:21},
               WC3PocWorldFallbackSites=0, WC3PocQuestNpcUnit={}, PLAYER_NEUTRAL_PASSIVE=15, Player=int,
               BlzCreateUnitWithSkin=spawn_custom, CreateUnit=spawn_default, RemoveUnit=removed.append,
               GetUnitTypeId=types.get, BlzGetUnitSkin=skins.get, SetUnitPathing=lambda *_:None,
               SetUnitInvulnerable=lambda *_:None, PauseUnit=lambda *_:None, BlzSetUnitName=lambda *_:None,
               WC3Poc_WorldRegister=register)
        run_functions(g,[(SRC,"WC3Poc_WorldPlace"),(SRC,"WC3Poc_WorldHasSites")])
        place,active=(g["WC3Poc_World"+n] for n in ("Place","HasSites"))
        place(6,1,45.,68.,270.,"island witness")
        self.assertEqual(g["WC3PocQuestNpcUnit"],{6:"custom"})
        self.assertEqual(registrations[-1],("custom",6,1,"island witness"))
        self.assertEqual(g["WC3PocWorldFallbackSites"],0)
        skins["custom"]=20
        state["custom"]="bad_skin"
        place(7,2,44.,69.,90.,"river wharf")
        self.assertEqual(removed,["custom"])
        self.assertEqual(spawned[-1],(15,"nvil",44.,69.,90.))
        self.assertEqual(registrations[-1],("attendant",7,2,"river wharf"))
        self.assertEqual(g["WC3PocWorldFallbackSites"],1)
        self.assertEqual(g["WC3PocQuestNpcUnit"],{6:"custom"})
        state.update(custom="wrong",register=False)
        place(2,2,44.,69.,90.,"porcelain wharf")
        self.assertEqual(removed,["custom","wrong-type","attendant"])
        self.assertEqual(g["WC3PocWorldFallbackSites"],1)
        state.update(custom="null",attendant="null")
        place(1,2,44.,69.,90.,"customs")
        self.assertEqual(len(registrations),3)
        before=len(spawned)
        place(3,3,11.,21.,90.,"unused yard")
        self.assertEqual(len(spawned),before)
        self.assertTrue(active(54,53))
        self.assertTrue(active(54,1))
        self.assertFalse(active(54,0))
        self.assertFalse(active(54,55))
