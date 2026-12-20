"""Connected JASS handler scenario; game engine movement and frames are modeled."""
from collections import defaultdict
import json
import unittest

from jass_subset import run_functions
import test_story_integration as stories
import test_satchel_custody as inventory

SRC=stories.SRC


class GuangzhouInWorldLoop(unittest.TestCase):
    def test_real_local_handlers_connect_hero_bag_contact_ship_and_return(self):
        items=inventory.PhysicalSatchelCustody()
        items.setUp()
        # This is the experimental item-flow lane, not proof of a playable build.
        g=items.env
        g.update(WC3PocInvViewVisible={0:True}, WC3PocInvViewHeroToken={0:"hero"},
                 WC3PocSatchelUiQuick=defaultdict(lambda:None), WC3PocSatchelUiQuickSlot=defaultdict(lambda:-1),
                 WC3PocSatchelUiShown=defaultdict(lambda:None))
        run_functions(g,[(SRC/"satchel_ui.j","WC3Poc_SatchelUi"+f) for f in ("Clear","Prime","Act")])
        g["WC3Poc_SatchelUiPrime"](0,0,"hero",0)
        self.assertTrue(g["WC3Poc_SatchelUiAct"](0,0,"hero",12))
        g["WC3PocSatchelUiShown"][12]="handle-a"
        self.assertTrue(g["WC3Poc_SatchelUiAct"](0,0,"hero",12))
        g["WC3PocInvViewVisible"][0]=False

        scene=stories.StoryIntegrationTests()
        scene.setUp()
        row=json.loads((stories.HERE/"scenario/ports.json").read_text())["stories"][0]
        self.assertEqual((row["port"],row["id"],row["routes"][0]["destination"]),(1,1,1))
        env=scene.s
        scene.positions={"hero":1,"other":1,"ship":1,"clerk":1,"wharf":1}
        scene.owners={"hero":0,"other":0,"ship":0,"clerk":15,"wharf":15}
        xy={"hero":(8,1),"other":(700,0),"ship":(700,0),"clerk":(0,0),"wharf":(644,0)}
        visits=[]
        env["WC3PocStoryTitle"][1]=row["title"]
        env["WC3PocStoryPort"][1]=1
        rout=row["routes"][0]
        for field,key in dict(CostGold="costGold",CostLumber="costLumber",RewardGold="rewardGold",
                              RewardLumber="rewardLumber",Respect="reputation",Outcome="outcome",
                              Label="label",Destination="destination").items():
            env["WC3PocStory"+field][2]=rout[key]
        env.update(GetOwningPlayer=scene.owners.get, WC3PocQuestNpcReady=True, WC3PocQuestNpcUnit=defaultdict(lambda:None,{1:"clerk"}),
                   WC3PocQuestNpcPort=defaultdict(int), WC3PocPortCount=11, IsUnitHidden=lambda _:False,
                   WC3Poc_PortVisitorValid=lambda u:u in ("hero","other","ship"),
                   WC3Poc_UsesBerth=lambda u:u=="ship", GetUnitX=lambda u:xy[u][0], GetUnitY=lambda u:xy[u][1],
                   WC3Poc_PortDistance=lambda u,port,naval:(xy[u][0]-(700 if naval else 0))**2+xy[u][1]**2,
                   WC3PocWorldLive=True, WC3PocWorldPort=defaultdict(int,{1:1,2:1}),
                   WC3PocWorldRole={1:1,2:2}, WC3PocWorldQuest=1, WC3PocWorldWharf=2,
                   WC3PocWorldYard=3, WC3PocWorldCouncil=4, WC3PocWorldSchool=5, WC3PocWorldMuster=6,
                   WC3PocWorldSite={1:"clerk",2:"wharf"}, WC3PocWorldName={1:"clerk",2:"wharf"},
                   WC3PocWorldBoundSite=defaultdict(int), WC3PocWorldBoundActor=defaultdict(lambda:None),
                   WC3PocWorldBoundCompany=defaultdict(lambda:None), WC3PocWorldBoundVessel=defaultdict(lambda:None),
                   WC3PocWorldLastLocation={}, WC3PocWorldLastRole={}, WC3PocWorldLastContact={},
                   WC3PocWorldContextSite={}, WC3PocWorldContextActor={},
                   WC3PocCarrier={0:None}, WC3PocCargoUsed={0:0}, WC3PocPreferredCarrier={0:None},
                   WC3Poc_WorldSiteAt=lambda u:{"clerk":1,"wharf":2}.get(u,0),
                   WC3Poc_WorldSiteView=lambda p,i,site,actor:(env["WC3PocWorldContextSite"].update({i:site}),env["WC3PocWorldContextActor"].update({i:actor})),
                   WC3Poc_StoryMenuBoard=lambda *a:visits.append(("offers",*a)),
                   WC3Poc_StoryMenuDetail=lambda *a:visits.append(("return",*a)),
                   WC3Poc_MarketMenuShow=lambda *a:visits.append(("market",*a)),
                   WC3Poc_LocalPort=lambda _:1, WC3Poc_CountryCommendationPort=lambda *_:0,
                   WC3Poc_OriginalSponsor=lambda *_:0, WC3Poc_WorldHasSchool=lambda *_:False,
                   WC3Poc_WorldDockVessel=lambda *_:False)
        for name in ("FreightMenuShow","WarehouseMenuShow","AccessoryShow","LedgerShow","ChartMenuShow",
                     "DockShow","CrewMenuShow","RecordsShow","CouncilMenuShow","CompanyMenuShow",
                     "DiplomacyShow","ResearchMenuShow","FaithMenuShow"):
            env["WC3Poc_"+name]=lambda *_:None
        run_functions(env,[(SRC/"ports.j","WC3Poc_QuestNpc"+f) for f in ("Near","SessionPort")]+
                      [(SRC/"panel.j","WC3Poc_QuestNpcInteract")]+
                      [(SRC/"world_services.j","WC3Poc_World"+f) for f in ("ActorAllowed","Open","Action")])
        for fld in ("MarketMenuVisitor","MarketMenuButton","MarketMenuBack","MarketBulkBasis",
                    "MarketBulkPrice","MarketBulkOrigin","MerchantLastPrice","MerchantLastRound",
                    "LotBasis","LotOrigin","LotIllicit","MarketMenuPort","MarketBulkChoice",
                    "MarketMenuBuying","MarketWorldSite","MarketBulkLimit","Cargo","MarketDemand",
                    "DispatchGood","DispatchLots","DispatchActive"):
            env["WC3Poc"+fld]=defaultdict(lambda:None) if fld.endswith(("Visitor","Button","Back")) else defaultdict(int)
        prices={17:8}
        env.update(WC3PocMarketGoods=6, WC3PocMarketOffer=defaultdict(int,{17:5}),
                   WC3PocMarketMenu={0:"market"}, GetPlayerState=lambda *_:100, PLAYER_STATE_RESOURCE_GOLD=0,
                   DialogClear=lambda *_:None, DialogSetMessage=lambda *_:None,
                   DialogAddButton=lambda *args:object(), DialogDisplay=lambda *args:visits.append(("market frame",*args)),
                   ModuloInteger=lambda a,b:a%b, WC3Poc_BuyPrice=lambda i,p,k:prices[k],
                   WC3Poc_BuyPriceAtStock=lambda i,p,k,stock:prices[k], WC3Poc_Bid=lambda *_:4,
                   WC3Poc_BidAtDemand=lambda *_:4, WC3Poc_HoldCapacity=lambda *_:12,
                   WC3Poc_CommonwealthTradeRevenue=lambda *_:None, WC3Poc_LotUseRange=lambda *_:None,
                   WC3Poc_MarketClosedMessage=lambda *_:"closed")
        env["WC3Poc_FindPort"]=lambda p,actor:scene.find(p,actor,scene.positions.get(actor,0))
        env["WC3Poc_LocalPort"]=lambda p:1 if env["WC3PocWorldBoundSite"][p]>0 and (
            env["WC3PocWorldBoundActor"][p] != "ship" or (xy["ship"][0]-700)**2 <= 32400) else 0
        run_functions(env,[(SRC/"merchant.j","WC3Poc_"+f) for f in ("LotBase","LotAdd","QuoteKey")]+
                      [(SRC/"market.j","WC3Poc_"+f) for f in ("Trade","MarketPeekPort")]+
                      [(SRC/"panel.j","WC3Poc_"+f) for f in ("MarketMenuShow","MarketWorldCurrent","MarketBulkQuote","MarketBulkShow","MarketBulkCommit")])
        world=env["WC3Poc_WorldOpen"]
        self.assertTrue(world(0,1,"hero"))
        self.assertEqual(visits[-1],("offers",0,0,1))
        env["WC3PocCurrentStory"][0]=1  # Chosen visible offer.
        env["WC3Poc_StoryPick"](0,0,0)
        self.assertEqual(env["WC3PocStoryTraveler"][0],"hero")
        self.assertTrue(world(0,2,"ship"))
        self.assertTrue(env["WC3Poc_WorldAction"](0,0,1))
        self.assertEqual(visits[-1],("market frame",0,"market",True))
        env["WC3Poc_MarketBulkShow"](0,0,0)
        xy["ship"]=(881,0)
        self.assertFalse(env["WC3Poc_MarketBulkCommit"](0,0,1))
        self.assertEqual(len(scene.costs),1)
        xy["ship"]=(700,0)
        self.assertTrue(env["WC3Poc_MarketBulkCommit"](0,0,1))
        self.assertEqual(env["WC3PocCargo"][1],1)
        self.assertEqual(env["WC3PocMarketOffer"][17],4)
        self.assertEqual(env["WC3PocCarrier"][0],"ship")
        self.assertEqual(env["WC3PocLotOrigin"][32],1)
        self.assertEqual(env["WC3PocPreferredCarrier"][0],"ship")
        env["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(len(scene.costs),2)  # Wharf cannot close the land story.
        self.assertFalse(world(0,1,"other"))
        self.assertTrue(world(0,1,"hero"))
        self.assertEqual(visits[-1],("return",0,0,False))
        env["WC3Poc_StoryClose"](0,0,True)
        env["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(scene.costs,[(0,rout["costGold"],rout["costLumber"]), (0,8,0),
                                      (0,-rout["rewardGold"],-rout["rewardLumber"])])
        self.assertEqual(env["WC3PocStoryResult"][1],2)
        self.assertNotIn("journal",[v[0] for v in visits])
