from pathlib import Path
from collections import defaultdict
import unittest
from jass_subset import run_functions

SRC=Path(__file__).resolve().parents[1]/"src"/"global_diplomacy.j"
class GlobalAccess(unittest.TestCase):
    def setUp(self):
        self.ports=[0]
        self.actions=[];self.buttons=[];self.costs=[]
        g=self.g=dict(
            WC3PocPortVisitor=defaultdict(lambda:None,{0:"prior"}),
            WC3Poc_LocalPort=lambda p:self.ports[0],
            WC3PocWorldSelectedHero=defaultdict(lambda:None),
            WC3PocWorldSelectedShip=defaultdict(lambda:None),
            WC3Poc_ServiceLocation=lambda *_:0,
            WC3PocWorldLive=True,WC3PocWorldCount=0,WC3PocWorldRole=defaultdict(int),
            WC3Poc_WorldSiteAt=lambda _:0,WC3PocWorldSite=defaultdict(lambda:None),
            WC3PocWorldPort=defaultdict(int),WC3PocWorldName=defaultdict(str),WC3PocPortName=defaultdict(str),
            GetOwningPlayer=lambda _:0,WC3Poc_PortVisitorValid=lambda _:True,
            GetUnitX=lambda _:0.,GetUnitY=lambda _:0.,PingMinimapForPlayer=lambda *_:None,
            WC3Poc_Say=lambda *_:None,GetPlayerId=int,GetPlayerController=lambda _:1,MAP_CONTROL_USER=1,
            GetPlayerSlotState=lambda _:1,PLAYER_SLOT_STATE_PLAYING=1,
            WC3PocAllegiance=defaultdict(int),WC3PocFactionName=defaultdict(str),
            WC3PocDiplomacyMenu=defaultdict(int),WC3PocDiplomacyButton=defaultdict(lambda:None),
            WC3PocDiplomacyView=defaultdict(int),WC3PocDiplomacyPendingAction=defaultdict(int),
            WC3Poc_UiDialogClear=lambda _:self.buttons.clear(),
            WC3Poc_DiplomacyAdd=lambda i,n,label:self.buttons.append(n),
            WC3Poc_OriginalAccessionCandidate=lambda _:None,
            WC3PocOriginalAccessionHero=defaultdict(lambda:None),WC3PocOriginalAccessionSeal=defaultdict(lambda:None),
            GetItemOfTypeFromUnitBJ=lambda *_:None,GetHeroProperName=lambda _:None,
            WC3Poc_OriginalRelationTarget=lambda p,n:1<=n<=12 and n!=p+1,
            GetPlayerName=lambda p:str(p),Player=int,
            WC3Poc_UiDialogTitle=lambda *_:None,WC3Poc_UiDisplay=lambda *_:None,
            WC3Poc_AllianceStatus=lambda *_:None,WC3Poc_AccordStatus=lambda *_:None,WC3Poc_WarBrief=lambda *_:None,
            WC3PocWorldCouncil=4,WC3PocWorldBoundSite=defaultdict(int),WC3PocWorldBoundActor=defaultdict(lambda:None),
            WC3PocWorldBoundVessel=defaultdict(lambda:None),WC3PocWorldBoundCompany=defaultdict(lambda:None),
            WC3PocGlobalDiplomacyPortVisit=defaultdict(bool),
            WC3Poc_DiplomacyShow=lambda p,i,v:self.actions.append(("local",p,i,v)),
            WC3Poc_RouteInland=lambda *_:None,WC3Poc_LetterStatus=lambda *_:None,
            WC3Poc_OriginalInvitation=lambda p:self.actions.append(("invite",p)),
            WC3Poc_OriginalAccessionClick=lambda *_:None,
            WC3Poc_OriginalRelationCommit=lambda *a:self.actions.append(("relation",*a)),
        )
        run_functions(g,[(SRC,"WC3Poc_"+n) for n in ("GlobalServicePing","GlobalCurrentPort","GlobalRelationReady","GlobalDiplomacyShow","GlobalDiplomacyAction")])
        self.show=g["WC3Poc_GlobalDiplomacyShow"]
        self.click=lambda a:g["WC3Poc_GlobalDiplomacyAction"](0,0,a)
    def test_original_war_and_alliance_are_global_at_sea_confirmed_and_once_only(self):
        self.show(0,0,66);self.assertIn(3,self.buttons);self.assertEqual(self.ports[0],0)
        self.click(3);self.click(2);self.assertEqual(self.g["WC3PocDiplomacyView"][0],69)
        self.click(2);self.assertEqual(self.g["WC3PocDiplomacyView"][0],73)
        self.assertEqual(self.actions,[])
        self.click(1);self.assertEqual(self.actions,[("relation",0,1,14)])
        self.click(1);self.assertEqual(self.actions,[("relation",0,1,14)])
        self.click(2);self.click(2)  # target selected, confirmation canceled
        self.assertEqual(self.actions,[("relation",0,1,14)])
    def test_local_terms_requires_actual_port_but_not_council_building(self):
        self.show(0,0,66); self.click(2);self.assertEqual(self.actions,[])
        self.ports[0]=3;self.click(2)
        self.assertEqual(self.actions,[("local",0,0,0)])
        self.assertTrue(self.g["WC3PocGlobalDiplomacyPortVisit"][0])
        self.assertEqual(self.g["WC3PocWorldBoundSite"][0],0)
        self.assertEqual(self.g["WC3PocPortVisitor"][0],"prior")
