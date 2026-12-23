"""Connected JASS handler scenario; game engine movement and frames are modeled."""
from collections import defaultdict
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from jass_subset import run_functions
from satchel_reward_ui_codegen import wire
from paid_bag_codegen import paid_custody, paid_equipment, paid_rewards, paid_world, paid_inventory_ui
from satchel_gear_ui_codegen import wire as wire_gear
from satchel_ui_codegen import inject as wire_bag
import test_story_integration as stories
import test_satchel_custody as inventory

SRC=stories.SRC


class GuangzhouInWorldLoop(unittest.TestCase):
    def test_real_local_handlers_connect_hero_bag_contact_ship_and_return(self):
        self.play_first_loop(False)

    def test_paid_world_connects_outfitter_cargo_gear_and_actual_hero_custody(self):
        self.play_first_loop(True)

    def play_first_loop(self, paid):
        sandbox=TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        sandbox=Path(sandbox.name)
        world_script=SRC/"world_services.j"
        if paid:
            world_script=sandbox/"paid-world.j"
            world_script.write_bytes(paid_world((SRC/"world_services.j").read_bytes()))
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
        scene.positions={"hero":1,"other":1,"ship":1,"clerk":1,"wharf":1,"outfitter":1}
        scene.owners={"hero":0,"other":0,"ship":0,"clerk":15,"wharf":15,"outfitter":15}
        xy={"hero":(8,1),"other":(700,0),"ship":(700,0),"clerk":(0,0),"wharf":(644,0),"outfitter":(640,90)}
        visits=[]
        env["WC3PocStoryTitle"][1]=row["title"]
        env["WC3PocStoryPort"][1]=1
        rout=row["routes"][0]
        for field,key in dict(CostGold="costGold",CostLumber="costLumber",RewardGold="rewardGold",
                              RewardLumber="rewardLumber",Respect="reputation",Outcome="outcome",
                              Label="label",Destination="destination").items():
            env["WC3PocStory"+field][2]=rout[key]
        env.update(WC3PocOriginalYard=defaultdict(lambda: None),
                   WC3Poc_OriginalYardAccess=lambda *_: self.fail("No original yard appears in this wharf fixture"),
                   GetOwningPlayer=scene.owners.get, WC3PocQuestNpcReady=True, WC3PocQuestNpcUnit=defaultdict(lambda:None,{1:"clerk"}),
                   WC3PocQuestNpcPort=defaultdict(int), WC3PocPortCount=11, IsUnitHidden=lambda _:False,
                   Player=int, PLAYER_NEUTRAL_PASSIVE=15,
                   WC3Poc_PortVisitorValid=lambda u:u in ("hero","other","ship"),
                   UNIT_TYPE_HERO="hero", IsUnitType=lambda u,t:u in ("hero","other") and t=="hero",
                   WC3Poc_UsesBerth=lambda u:u=="ship", GetUnitX=lambda u:xy[u][0], GetUnitY=lambda u:xy[u][1],
                   WC3Poc_PortDistance=lambda u,port,naval:(xy[u][0]-(700 if naval else 0))**2+xy[u][1]**2,
                   WC3PocWorldLive=True, WC3PocWorldPort=defaultdict(int,{1:1,2:1,3:1}),
                   WC3PocWorldRole={1:1,2:2,3:7}, WC3PocWorldOutfitter=7, WC3PocWorldQuest=1, WC3PocWorldWharf=2,
                   WC3PocWorldYard=3, WC3PocWorldCouncil=4, WC3PocWorldSchool=5, WC3PocWorldMuster=6,
                   WC3PocWorldObject="registry",WC3PocWorldCount=3,LoadInteger=lambda _,h,k:h,GetHandleId=lambda u:{"clerk":1,"wharf":2,"outfitter":3}[u],
                   WC3PocWorldSite={1:"clerk",2:"wharf",3:"outfitter"}, WC3PocWorldName={1:"clerk",2:"wharf",3:"outfitter"},
                   WC3PocWorldBoundSite=defaultdict(int), WC3PocWorldBoundActor=defaultdict(lambda:None),
                   WC3PocCivicSelectionCount={0:1}, WC3PocCivicWoodActor={0:"hero"},
                   WC3PocWorldBoundCompany=defaultdict(lambda:None), WC3PocWorldBoundVessel=defaultdict(lambda:None),
                   WC3PocWorldLastLocation={}, WC3PocWorldLastRole={}, WC3PocWorldLastContact={},
                   WC3PocWorldContextSite={}, WC3PocWorldContextActor={},
                   WC3PocCarrier={0:None}, WC3PocCargoUsed={0:0}, WC3PocPreferredCarrier={0:None},
                   WC3Poc_WorldSiteAt=lambda u:{"clerk":1,"wharf":2,"outfitter":3}.get(u,0),
                   WC3Poc_WorldSiteView=lambda p,i,site,actor:(env["WC3PocWorldContextSite"].update({i:site}),env["WC3PocWorldContextActor"].update({i:actor})),
                   WC3Poc_StoryMenuBoard=lambda *a:visits.append(("offers",*a)),
                   WC3Poc_StoryMenuDetail=lambda *a:visits.append(("return",*a)),
                   WC3Poc_MarketMenuShow=lambda *a:visits.append(("market",*a)),
                   WC3Poc_MarketClosedMessage=lambda *_:"closed",
                   WC3Poc_FindPort=lambda *_:0, WC3Poc_LocalPort=lambda _:1, WC3Poc_ExactVesselPort=lambda *_:0, WC3Poc_CountryCommendationPort=lambda *_:0,
                   WC3Poc_OriginalSponsor=lambda *_:0, WC3Poc_WorldHasSchool=lambda *_:False,
                   WC3Poc_WorldDockVessel=lambda *_:False, WC3Poc_WorldServiceYardSite=lambda *_:0, WC3Poc_WorldOriginReady=lambda *_:False)
        for name in ("FreightMenuShow","WarehouseMenuShow","AccessoryShow","LedgerShow","ChartMenuShow",
                     "DockShow","CrewMenuShow","RecordsShow","CouncilMenuShow","CompanyMenuShow",
                     "DiplomacyShow","ResearchMenuShow","FaithMenuShow","OriginalCameraReset"):
            env["WC3Poc_"+name]=lambda *_:None
        if paid:
            env.update(WC3PocWorldSelectedHero={0:"hero"},UNIT_TYPE_HERO="hero",
                       IsUnitType=lambda u,t:u in ("hero","other") and t=="hero",
                       WC3Poc_BagVendorShow=lambda *_:None,
                       WC3Poc_WorldBestActor=lambda *_:None)
        env["WC3Poc_OpeningOriginStoryLine"]=lambda *_:""
        run_functions(env,[(SRC/"ports.j","WC3Poc_StoryDestinationReady"),(SRC/"ports.j","WC3Poc_LocalPort")]+[(SRC/"ports.j","WC3Poc_QuestNpc"+f) for f in ("Near","SessionPort")]+
                      [(SRC/"panel.j","WC3Poc_QuestNpcInteract")]+
                      [(world_script,"WC3Poc_World"+f) for f in ("ActorAllowed","Open","Action")])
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
        run_functions(env,[(SRC/"merchant.j","WC3Poc_"+f) for f in ("LotBase","LotAdd","QuoteKey")]+
                      [(SRC/"market.j","WC3Poc_"+f) for f in ("Trade","MarketPeekPort")]+
                      [(SRC/"panel.j","WC3Poc_"+f) for f in ("MarketMenuShow","MarketWorldCurrent","MarketBulkQuote","MarketBulkShow","MarketBulkCommit")])
        world=env["WC3Poc_WorldOpen"]
        self.assertTrue(world(0,1,"hero"))
        self.assertEqual(visits[-1],("offers",0,0,1))
        env["WC3PocCurrentStory"][0]=1  # Chosen visible offer.
        env["WC3Poc_StoryPick"](0,0,0)
        self.assertEqual(env["WC3PocStoryTraveler"][0],"hero")
        env["WC3PocCivicWoodActor"][0]="ship"
        self.assertTrue(world(0,2,"ship"))
        political_trade_open = env["WC3Poc_PoliticalTradeOpen"]
        env["WC3Poc_PoliticalTradeOpen"] = lambda *_: False
        self.assertFalse(env["WC3Poc_WorldAction"](0,0,1))
        self.assertIsNone(env["WC3PocPreferredCarrier"][0])
        self.assertEqual(len(scene.costs),1)
        env["WC3Poc_PoliticalTradeOpen"] = political_trade_open
        self.assertTrue(env["WC3Poc_WorldAction"](0,0,1))
        self.assertEqual(visits[-1],("market frame",0,"market",True))
        env["WC3Poc_MarketBulkShow"](0,0,0)
        xy["ship"]=(881,0)
        self.assertFalse(env["WC3Poc_MarketBulkCommit"](0,0,1))
        self.assertEqual(len(scene.costs),1)
        xy["ship"]=(700,0)
        env["WC3PocCivicWoodActor"][0]="other"
        self.assertFalse(env["WC3Poc_MarketBulkCommit"](0,0,1))
        self.assertEqual(len(scene.costs),1)
        env["WC3PocCivicWoodActor"][0]="ship"
        self.assertTrue(env["WC3Poc_MarketBulkCommit"](0,0,1))
        self.assertEqual(env["WC3PocCargo"][1],1)
        self.assertEqual(env["WC3PocMarketOffer"][17],4)
        self.assertEqual(env["WC3PocCarrier"][0],"ship")
        self.assertEqual(env["WC3PocLotOrigin"][32],1)
        self.assertEqual(env["WC3PocPreferredCarrier"][0],"ship")
        env["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(len(scene.costs),2)  # Wharf cannot close the land story.
        self.assertFalse(world(0,1,"other"))
        env["WC3PocCivicWoodActor"][0]="hero"
        self.assertTrue(world(0,1,"hero"))
        self.assertEqual(visits[-1],("return",0,0,False))
        env["WC3PocCivicWoodActor"][0]="other"
        env["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(len(scene.costs),2)
        env["WC3PocCivicWoodActor"][0]="hero"
        env["WC3Poc_StoryClose"](0,0,True)
        env["WC3Poc_StoryClose"](0,0,True)
        self.assertEqual(scene.costs,[(0,rout["costGold"],rout["costLumber"]), (0,8,0),
                                      (0,-rout["rewardGold"],-rout["rewardLumber"])])
        self.assertEqual(env["WC3PocStoryResult"][1],2)
        self.assertNotIn("journal",[v[0] for v in visits])

        # A different voyage remains active and booked to a ship at this port.
        env["WC3PocCurrentStory"][0]=2
        env["WC3PocCurrentBranch"][0]=4
        env["WC3PocStoryDestination"][4]=1
        env["WC3PocStoryTraveler"][0]="ship"
        env["WC3PocCivicWoodActor"][0]="clerk"
        self.assertTrue(world(0,1,"ship"))

        # Exercise the generated candidate's actual StoryMenuClick and action
        # router when returning while the neutral NPC (not the hero) is selected.
        types={}
        minted=[]
        def create(raw, *_):
            it="earned-cap"
            minted.append(it)
            types[it]=raw
            return it
        inv_ctx={k:v for k,v in g.items() if k.startswith(("WC3PocSatchel","WC3PocInvView")) or
                 k in ("GetHandleId","IsItemOwned","IsItemVisible","SetItemVisible","SaveInteger",
                       "LoadInteger","LoadBoolean","SaveBoolean")}
        env.update(inv_ctx)
        env["WC3PocWorldObject"]={("clerk",0):1,("wharf",0):2,("outfitter",0):3}
        env.update(WC3PocGearUiBag=defaultdict(lambda:-1), WC3PocGearUiSlot=defaultdict(lambda:-1),
                   WC3PocGearUiPort=defaultdict(int), WC3PocGearUiWorn=defaultdict(lambda:None),
                   WC3PocGearUiItem=defaultdict(lambda:None), WC3PocGearUiShown=defaultdict(lambda:None),
                   WC3PocSatchelRewardBusy=defaultdict(bool), WC3PocSatchelRewardClaimed=defaultdict(bool),
                   WC3PocSatchelRewardMenuHero={}, WC3PocSatchelRewardMenuKind={0:1}, WC3PocSatchelRewardMenuPort={0:1},
                   WC3PocWorldSelectedHero={0:"hero"}, CreateGroup=list, GroupEnumUnitsOfPlayer=lambda *_:None,
                   FirstOfGroup=lambda _:None, GroupRemoveUnit=lambda *_:None, DestroyGroup=lambda _:None,
                   WC3PocCivicSelectionCount={0:1}, WC3PocCivicWoodActor={0:"clerk"},
                   WC3PocStoryMenuAt={0:1}, WC3PocStoryMenuBranch={0:4}, WC3PocStoryMenuShown={0:2},
                   WC3PocStoryMenuButton=defaultdict(lambda:None), WC3PocStoryMenuId=defaultdict(int),
                   WC3PocStoryMenu={0:"clerk-frame"}, WC3PocHarborPanel={0:"unused-journal"},
                   WC3PocStoryMenuPage={0:1}, WC3Poc_RouteStory=lambda *_:None, WC3Poc_StoryIsOffered=lambda *_:True,
                   WC3Poc_StoryPreview=lambda *a:False, WC3Poc_StoryTravelerChoose=lambda *a:False,
                   UNIT_TYPE_HERO="hero", UNIT_TYPE_RANGED_ATTACKER="ranged", UNIT_TYPE_STRUCTURE="structure",
                   IsUnitType=lambda u,t: (u in ("hero","other") and t=="hero") or (u=="raider" and t=="ranged"),
                   IsUnitEnemy=lambda u,p:scene.owners[u]!=p,
                   WC3Poc_PortVisitorValid=lambda u:u in ("hero","other","ship","raider"),
                   IsUnitIllusion=lambda _:False, GetUnitCurrentOrder=lambda _:0, OrderId=lambda _:123,
                   WC3Poc_InvSelectedHero=lambda p:env["WC3PocCivicWoodActor"][p] if env["WC3PocCivicWoodActor"][p] in ("hero","other") else None,
                   GetItemTypeId=lambda it:types.get(it,0), GetItemName=lambda _: "Pearl River watchman's hat",
                   CreateItem=create, RemoveItem=types.pop, RMinBJ=min, I2R=float, BlzGetUnitMaxHP=lambda _:100, WC3Poc_PoliticalTradeOpen=lambda *_:True)
        scene.owners["raider"]=1
        custody=SRC/"satchel_custody.j"
        rewards=SRC/"satchel_rewards.j"
        equipment=SRC/"satchel_equipment.j"
        equip_ui=SRC/"satchel_gear_ui.j"
        helper=[]
        if paid:
            custody=sandbox/"paid-custody.j"
            rewards=sandbox/"paid-rewards.j"
            equipment=sandbox/"paid-equipment.j"
            equip_ui=sandbox/"paid-equip-ui.j"
            custody.write_bytes(paid_custody(*[(SRC/n).read_bytes() for n in
                ("satchel_custody.j","satchel_bags.j","satchel_paid_cells.j")]))
            rewards.write_bytes(paid_rewards((SRC/"satchel_rewards.j").read_bytes()))
            equipment.write_bytes(paid_equipment((SRC/"satchel_equipment.j").read_bytes()))
            sheet, sat=wire_gear(wire_bag((SRC/"inventory_view.j").read_bytes()), (SRC/"satchel_ui.j").read_bytes())
            _, equip, _=paid_inventory_ui(sat,(SRC/"satchel_gear_ui.j").read_bytes(),sheet)
            equip_ui.write_bytes(equip)
            env.update(WC3PocPaidCells={}, WC3PocBagTier=defaultdict(int), WC3PocBagBusy=defaultdict(bool),
                       WC3PocBagPage={0:0}, WC3PocBagButton=defaultdict(lambda:None), WC3PocBagMenu={0:"outfitter"},
                       WC3PocBagQuoteSite=defaultdict(int),WC3PocBagQuoteHero=defaultdict(lambda:None),
                       WC3PocBagQuoteBag=defaultdict(int),WC3PocBagQuoteTier=defaultdict(int),
                       WC3PocBagQuotePrice=defaultdict(int), GetUnitName=str, GetObjectName=str, Player=int,
                       WC3PocInvInputReady=True, WC3PocInvViewRoot="inventory",
                       PLAYER_NEUTRAL_PASSIVE=15, WC3PocPortName={1:"Guangzhou"},
                       WC3Poc_UiDialogClear=lambda *_:None, WC3Poc_UiDialogTitle=lambda *_:None,
                       WC3Poc_UiDialogButton=lambda *a:object(),
                       WC3PocUiPage=defaultdict(lambda:None),
                       WC3Poc_UiDisplay=lambda p,d,v:(visits.append((p,d,v)),env["WC3PocUiPage"].__setitem__(p,d if v else None)),
                       WC3Poc_SupplyVendorRaw=lambda *_:0,WC3Poc_SupplyGold=lambda *_:0, WC3Poc_SupplyBuy=lambda *_:False,
                       SaveItemHandle=lambda t,k,n,v:t.__setitem__((k,n),v), LoadItemHandle=lambda t,k,n:t.get((k,n)),
                       RemoveSavedHandle=lambda t,k,n:t.pop((k,n),None),RemoveSavedBoolean=lambda t,k,n:t.pop((k,n),None))
            helper += [(custody,"WC3Poc_"+n) for n in (
                "BagTier","BagCapacity","BagSlotUnlocked","BagNextTier","BagPrice","BagDealAllowed","BagCommit",
                "PaidHeroIndex","PaidGearCell","PaidCell","PaidRead","PaidWrite","PaidBusy","PaidSetBusy")]
            helper += [(SRC/"satchel_vendor.j","WC3Poc_BagVendor"+n) for n in ("Add","Clear","Show","Click")]
        run_functions(env,[(custody,"WC3Poc_Satchel"+n) for n in ("IndexForHero","Index","AtCell","Item")]+
                      [(rewards,"WC3Poc_Satchel"+n) for n in
                       ("RewardKind","RewardRaw","RewardContact","RewardNear","RewardHero","RewardReady","FirstFree","RewardClaim")]+helper)
        if paid:
            original_cargo=env["WC3PocCargo"][1]
            xy["hero"]=(650,0)
            # The cargo ship stays on its own wharf. The distinct outfitter
            # takes the captain who physically reaches it, never the ship.
            env["WC3PocCivicWoodActor"][0]="ship"
            self.assertTrue(world(0,2,"ship"))
            self.assertFalse(env["WC3Poc_WorldAction"](0,0,13))
            self.assertFalse(world(0,3,"ship"))
            env["WC3PocCivicWoodActor"][0]="hero"
            self.assertTrue(world(0,3,"hero"))
            self.assertEqual(env["WC3PocBagQuoteHero"][0],"hero")
            self.assertEqual(env["WC3Poc_SatchelFirstFree"](1),0)
            vendor_click=env["WC3Poc_BagVendorClick"]
            vendor_click(0,0,env["WC3PocBagButton"][1])
            quote=env["WC3PocBagButton"][7]
            vendor_click(0,0,quote)
            vendor_click(0,0,quote)
            self.assertEqual(env["WC3Poc_BagTier"](1,1),1)
            vendor_click(0,0,env["WC3PocBagButton"][1])
            vendor_click(0,0,env["WC3PocBagButton"][7])
            self.assertEqual(env["WC3Poc_BagCapacity"](env["WC3Poc_BagTier"](1,1)),12)
            self.assertEqual(env["WC3PocCargo"][1],original_cargo)
            self.assertEqual(env["WC3PocCarrier"][0],"ship")
            xy["hero"]=(8,1)
            env["WC3PocCivicWoodActor"][0]="clerk"
            self.assertTrue(world(0,1,"ship") if env["WC3Poc_WorldActorAllowed"](0,1,"ship") else world(0,1,"hero"))
        env["WC3PocSatchelRewardMenuHero"][0]=env["WC3Poc_SatchelRewardHero"](0,0,1)
        self.assertEqual(env["WC3PocSatchelRewardMenuHero"][0],"hero")
        with TemporaryDirectory() as tmp:
            panel=Path(tmp)/"candidate-panel.j"
            panel.write_bytes(wire((SRC/"panel.j").read_bytes()))
            env["WC3Poc_StoryCompletionCue"] = lambda *_:None  # Branch-linked cue covered by exact story integration fixture.
            run_functions(env,[(panel,"WC3Poc_StoryMenu"+n) for n in ("Click","Action")])
        click=env["WC3Poc_StoryMenuClick"]
        env["WC3PocStoryMenuButton"][18]="claim"
        click(0,0,"claim")
        click(0,0,"claim")
        self.assertEqual(minted,["earned-cap"])
        self.assertTrue(env["WC3PocSatchelRewardClaimed"][1])
        self.assertEqual(env["WC3PocStoryTraveler"][0],"ship")
        self.assertEqual(env["WC3PocCurrentStory"][0],2)
        self.assertEqual(env["WC3PocCurrentBranch"][0],4)
        self.assertNotIn("earned-cap", items.held["hero"])
        self.assertIn("native-quest",items.held["hero"])

        # The hero is selected again to open the personal sheet. No chat alias
        # or global harbor page was used. The gear effect reads exact custody.
        env["WC3PocCivicWoodActor"][0]="hero"
        self.assertEqual(env["WC3Poc_SatchelItem"](0,"hero",0),"earned-cap")
        env["WC3PocInvViewVisible"][0]=True
        env["WC3PocSatchelUiShown"][0]="earned-cap"
        run_functions(env,[(equipment,"WC3Poc_Satchel"+n) for n in ("GearSlot","GearItem","ChangeGear")]+
                      [(equip_ui,"WC3Poc_GearUi"+n) for n in ("Clear","Input")]+
                      [(SRC/"satchel_gear_effects.j","WC3Poc_Gear"+n) for n in ("LiveHero","WornRaw","ApplyDamage")])
        wear=env["WC3Poc_GearUiInput"]
        damage=env["WC3Poc_GearApplyDamage"]
        self.assertEqual(damage("raider","hero",100,True),100)
        self.assertTrue(wear(0,0,"hero",0,-1))
        self.assertTrue(wear(0,0,"hero",-1,0))
        self.assertEqual(env["WC3Poc_SatchelGearItem"](0,"hero",0),"earned-cap")
        self.assertAlmostEqual(damage("raider","hero",100,True),90.)
        self.assertEqual(damage("raider","hero",100,False),100)
        self.assertIn("native-quest",items.held["hero"])
        self.assertTrue(all("unused-journal" not in v for v in visits))
