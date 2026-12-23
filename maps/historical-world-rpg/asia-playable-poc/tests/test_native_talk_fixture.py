from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1]


class NativeTalkFixture(unittest.TestCase):
    def setUp(self):
        self.event = dict(seller="contact", buyer="captain", item="talk")
        self.freight = []
        self.removed = []
        self.opened = []
        self.env = dict(
            GetSellingUnit=lambda: self.event["seller"],
            GetBuyingUnit=lambda: self.event["buyer"],
            GetSoldItem=lambda: self.event["item"],
            GetItemTypeId=lambda token: {"talk":"ZQTK","freight":"ZQFR"}.get(token,token if token.startswith(("ZQ","ZVU","ZYS","ZRR","ZEV")) else "gold"),
            RemoveItem=self.removed.append,
            WC3PocWorldLive=True, WC3PocWorldRole={n:n for n in range(1,8)}, WC3PocWorldQuest=1, WC3PocWorldWharf=2,
            WC3PocWorldYard=3, WC3PocWorldCouncil=4, WC3PocWorldSchool=5, WC3PocWorldMuster=6, WC3PocWorldOutfitter=7,
            WC3PocWorldPort={n:1 for n in range(1,8)}, WC3PocWorldName={n:str(n) for n in range(1,8)},
            WC3PocWorldSite=dict(enumerate(("contact","wharf","new yard","council","school","muster","outfitter"),1)),
            WC3PocNativeServiceEnabled=defaultdict(bool,{n:True for n in range(1,8)}),
            WC3PocCivicSelectionCount=defaultdict(int,{0:1}), WC3PocCivicWoodActor={0:"contact"}, WC3PocUiPage=defaultdict(lambda:None),
            PLAYER_NEUTRAL_PASSIVE=15, Player=int,
            GetUnitTypeId=lambda u:"h00Y" if u=="yard" else "nvil",
            GetUnitAbilityLevel=lambda *_:0,
            WC3PocCargoUsed=defaultdict(int), WC3PocCarrier=defaultdict(lambda:None),
            WC3Poc_WorldSiteAt=lambda u: {v:k for k,v in self.env["WC3PocWorldSite"].items()}.get(u, 0),
            UNIT_TYPE_HERO="hero", IsUnitType=lambda u, t: u != "ship" and t == "hero",
            GetOwningPlayer=lambda u: 15 if u in self.env["WC3PocWorldSite"].values() else (12 if u == "foreign" else (1 if u == "computer" else 0)),
            GetPlayerId=int, GetPlayerController=lambda p: int(p == 0),
            MAP_CONTROL_USER=1, GetPlayerSlotState=lambda p: 1, PLAYER_SLOT_STATE_PLAYING=1,
            WC3Poc_WorldOpen=self.world_open,
            WC3Poc_UsesBerth=lambda u:u in ("ship","other ship"),
            WC3Poc_WorldActorAllowed=lambda p,s,u:u in ("ship","captain","second captain"),
            WC3Poc_WorldServiceYardSite=lambda p,port,u:3 if u=="ship" else 0,
            WC3Poc_WorldAction=lambda *a:self.freight.append(a) or True,
            WC3Poc_OriginalSponsor=lambda _:10, WC3Poc_CountryCommendationPort=lambda *_:1,
            WC3Poc_Say=lambda *_:None,
            WC3Poc_NativeBagClear=lambda *_:None,
            WC3Poc_NativeBagAction=lambda *_:False,
            WC3Poc_NativeRepairAction=lambda *_:False,
            WC3Poc_NativeFittingAction=lambda *_:False,
            WC3Poc_NativeCommissionAction=lambda *_:False, WC3Poc_NativeCommissionClear=lambda *_:None,
            WC3Poc_NativeQuestAction=lambda *_:False,WC3Poc_NativeQuestClear=lambda *_:None,
            WC3Poc_NativeCivicAction=lambda *_:False,WC3Poc_NativeFaithAction=lambda *_:False,WC3Poc_NativeRecoveryAction=lambda *_:False,WC3Poc_NativeSurveyStart=lambda *_:False,WC3Poc_NativeCivicClear=lambda *_:None,
            WC3Poc_NativeRepairClear=lambda *_:None,
            WC3Poc_NativeStudyClear=lambda *_:None,
            WC3Poc_NativeStudyAction=lambda *_:False,
            WC3Poc_NativeMusterClear=lambda *_:None,
            WC3Poc_NativeMusterAction=lambda *_:False,
            WC3Poc_NativeFreightAction=lambda *_:False,
            WC3Poc_NativeEscortAction=lambda *_:False,
            WC3Poc_NativeMarketAction=lambda *_:False,
            WC3Poc_NativeMarketClear=lambda *_:None,
            WC3Poc_NativeBookClear=lambda *_:None,
            WC3Poc_NativeBookAction=lambda *_:False,
            WC3Poc_NativeWarehouseAction=lambda *_:False,
            WC3PocNativeMarketMode=defaultdict(int),
        )
        for field in ("ContextSite ContextYardSite BoundSite LastLocation LastRole").split():
            self.env["WC3PocWorld"+field]=defaultdict(int)
        for field in ("ContextActor ContextYardHull BoundActor BoundVessel BoundCompany LastContact").split():
            self.env["WC3PocWorld"+field]=defaultdict(lambda:None)
        self.env["WC3PocPreferredCarrier"]=defaultdict(lambda:None)
        path = ROOT / "src/world_native_contacts.j"
        run_functions(self.env, [(path,"WC3Poc_NativeEscortNumber"),(path,"WC3Poc_NativeBagNumber"),(path,"WC3Poc_NativeStudyNumber"),(path,"WC3Poc_NativeMusterNumber"),(path,"WC3Poc_NativeMarketNumber"),(path,"WC3Poc_NativeBookNumber"),(path,"WC3Poc_NativeWarehouseNumber"),(path,"WC3Poc_NativeFittingNumber"),(path,"WC3Poc_NativeCommissionNumber"),(path,"WC3Poc_NativeQuestNumber"),(path,"WC3Poc_NativeCivicNumber"),(path,"WC3Poc_NativeSurveyNumber")] + [(path, "WC3Poc_NativeService" + n) for n in ("Role","Action","Command", "Sale")])
        self.sale = self.env["WC3Poc_NativeServiceSale"]

    def world_open(self, p, site, visitor):
        self.opened.append((p, site, visitor))
        return visitor == "captain"

    def test_live_sale_uses_exact_customer_even_if_the_other_captain_would_be_valid(self):
        self.sale()
        self.event["buyer"] = "second captain"
        self.sale()
        self.assertEqual(self.removed, ["talk", "talk"])
        self.assertEqual(self.opened, [(0, 1, "captain"), (0, 1, "second captain")])
        self.assertFalse(self.env["WC3Poc_NativeServiceCommand"]("contact", "second captain", "talk"))

    def test_unrelated_sales_stay_untouched_and_invalid_entries_never_open(self):
        self.event["item"] = "regular commodity"
        self.sale()
        self.assertEqual(self.removed, [])
        command = self.env["WC3Poc_NativeServiceCommand"]
        for site, visitor in (("yard", "captain"), ("gone", "captain"), ("contact", None),
                              ("contact", "computer"), ("contact", "foreign")):
            self.assertFalse(command(site, visitor, "talk"))
        self.env["WC3PocWorldLive"] = False
        self.assertFalse(command("contact", "captain", "talk"))
        self.assertEqual(len(self.removed), 6)
        self.assertEqual(self.opened, [])

    def test_wharf_routes_to_freight_directly_for_exact_docked_carrier(self):
        command = self.env["WC3Poc_NativeServiceCommand"]
        for site, visitor in (("contact","ship"), ("wharf","captain"), ("wharf","other ship")):
            self.assertFalse(command(site,visitor,"freight"))
        self.env["WC3PocCivicWoodActor"][0] = "wharf"
        self.env["WC3PocCargoUsed"][0] = 2
        self.env["WC3PocCarrier"][0] = "other ship"
        self.assertFalse(command("wharf","ship","freight"))
        self.assertEqual(self.freight,[])
        self.assertEqual(self.env["WC3PocWorldBoundActor"],{})
        self.env["WC3PocCarrier"][0] = "ship"
        self.assertTrue(command("wharf","ship","freight"))
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[(0,0,3)])
        self.assertEqual(self.env["WC3PocWorldBoundActor"],{0:"ship"})
        self.assertEqual(self.env["WC3PocWorldContextSite"],{0:2})
        self.assertEqual(self.removed,["freight"]*5)

    def test_fixture_does_not_open_unwired_or_unreviewed_shop(self):
        events = []
        state = {"shop":False, "stock":False, "listener":False, "occupied":False}
        self.env["WC3PocNativeServiceEnabled"].clear()
        self.env.update(
            GetUnitAbilityLevel=lambda u,a:1 if state["occupied"] else 0,
            UnitAddAbility=lambda site,abi:events.append(("add",site,abi)) or state[{"Aneu":"shop","Apit":"stock"}[abi]],
            UnitRemoveAbility=lambda *a:events.append(("remove",*a)),
            WC3Poc_NativeWarehouseStock=lambda contact,mode:events.append(("stock",contact,"ZQW1",1,1)),
            WC3Poc_NativeBookStock=lambda contact,port:events.append(("stock",contact,"ZQK1",1,1)),
            WC3Poc_NativeEscortStock=lambda contact,port:events.append(("stock",contact,"ZEV1",1,1)),
            WC3Poc_NativeMarketStock=lambda contact,mode:events.append(("stock",contact,"ZQG1",1,1)),
            WC3Poc_NativeMusterStock=lambda contact,port:events.append(("stock",contact,"ZQM1",1,1)),
            WC3Poc_NativeCommissionStock=lambda contact,port:events.append(("stock",contact,"ZQN1",1,1)),
            WC3Poc_NativeSchoolStock=lambda contact,port:events.append(("stock",contact,"ZQRS",1,1)),
            WC3Poc_NativeServiceListener=lambda site:events.append(("listener",site)) or state["listener"],
            PauseUnit=lambda *a:events.append(("pause",*a)),
            AddItemToStock=lambda *a:events.append(("stock",*a)),
        )
        run_functions(self.env, [(ROOT/"src/world_native_contacts.j","WC3Poc_NativeServiceSetup")])
        setup = self.env["WC3Poc_NativeServiceSetup"]
        setup(None)
        setup("yard")  # Never an original h00Y shop, even if mapped.
        state["occupied"] = True
        setup("wharf")
        self.assertEqual(events,[])
        state["occupied"] = False
        setup("wharf")
        self.assertEqual(events,[("add","wharf","Aneu")])
        events.clear()
        state["shop"] = True
        setup("wharf")
        self.assertEqual(events[-1],("remove","wharf","Aneu"))
        self.assertEqual(len(events),3)
        events.clear()
        state["stock"] = True
        setup("wharf")
        self.assertEqual(events[-3:],[("listener","wharf"),("remove","wharf","Apit"),("remove","wharf","Aneu")])
        self.assertEqual(len(events),5)
        self.assertFalse(self.env["WC3PocNativeServiceEnabled"][2])
        events.clear()
        state["listener"] = True
        setup("wharf")
        self.assertEqual(events[:4],[("add","wharf","Aneu"),("add","wharf","Apit"),("listener","wharf"),("pause","wharf",False)])
        self.assertEqual([event[2] for event in events[4:]],["ZQK1","ZEV1","ZQFD","ZQFB","ZQCH","ZQHD","ZQIR","ZQST"])
        self.assertTrue(self.env["WC3PocNativeServiceEnabled"][2])
        count=len(events)
        setup("wharf")
        self.assertEqual(len(events),count)
        for name, role in (("contact",1),("new yard",3),("council",4),("school",5),("muster",6),("outfitter",7)):
            events.clear()
            setup(name)
            stock=[event[2] for event in events if event[0]=="stock"]
            self.assertTrue(stock)
            self.assertLessEqual(len(stock),9 if role == 1 else (11 if role == 4 else (7 if role in (2,7) else 6)))
            self.assertTrue(all(self.env["WC3Poc_NativeServiceRole"](token)==role for token in stock))
            self.assertTrue(self.env["WC3PocNativeServiceEnabled"][role])

    def test_role_specific_tokens_share_exact_world_action_without_guessing_buyer(self):
        command=self.env["WC3Poc_NativeServiceCommand"]
        for name, buyer, token, action in (
            ("wharf","ship","ZQBU",1),("wharf","ship","ZQSE",2),("wharf","ship","ZQWH",4),
            ("wharf","captain","ZQCH",5),("wharf","ship","ZQHD",7),("new yard","captain","ZQYD",6),("new yard","ship","ZQSD",7),
            ("council","captain","ZQCO",8),("council","captain","ZQDI",9),("council","captain","ZQRE",10),
            ("council","captain","ZQOR",11),("council","captain","ZQFA",13),("council","captain","ZQCM",14),("school","captain","ZQRS",12),
            ("muster","captain","ZQCP",10),("muster","captain","ZQMU",11)):
            self.env["WC3PocCivicWoodActor"][0]=name
            self.assertTrue(command(name,buyer,token))
            self.assertEqual(self.freight[-1],(0,0,action))
            self.assertEqual(self.env["WC3PocWorldBoundActor"][0],buyer)
            if token=="ZQHD":
                self.assertEqual(self.env["WC3PocWorldContextYardHull"][0],buyer)
                self.assertEqual(self.env["WC3PocWorldContextYardSite"][0],3)
        self.env["WC3PocCivicWoodActor"][0]="council"
        self.env["WC3Poc_CountryCommendationPort"]=lambda *_:2
        prior=len(self.freight),self.env["WC3PocWorldBoundActor"][0]
        self.assertFalse(command("council","captain","ZQCM"))
        self.assertEqual((len(self.freight),self.env["WC3PocWorldBoundActor"][0]),prior)
        self.env["WC3PocCivicWoodActor"][0]="outfitter"
        self.assertTrue(command("outfitter","captain","ZQOF"))
        self.assertEqual(self.opened[-1],(0,7,"captain"))
        self.assertFalse(command("outfitter","ship","ZQOF"))
        self.assertFalse(command("outfitter","captain","ZQBU"))
        self.assertEqual(self.removed[-2:],["ZQOF","ZQBU"])
        self.env["WC3PocCivicWoodActor"][0]="school"
        self.assertFalse(command("council","captain","ZQCO"))
        self.env["WC3PocCivicWoodActor"][0]="council"
        self.env["WC3PocUiPage"][0]="old page"
        self.assertFalse(command("council","captain","ZQCO"))
        self.env["WC3PocUiPage"][0]=None
        self.env["WC3PocNativeServiceEnabled"][4]=False
        self.assertFalse(command("council","captain","ZQCO"))

    def test_native_outfitter_stock_calls_exact_bag_handler_without_panel(self):
        command = self.env["WC3Poc_NativeServiceCommand"]
        quotes = []
        self.env["WC3Poc_NativeBagAction"] = lambda *args: quotes.append(args) or True
        self.env["WC3PocCivicWoodActor"][0] = "outfitter"
        for bag in range(1,7):
            self.assertTrue(command("outfitter","captain","ZQB"+str(bag)))
            self.assertEqual(quotes[-1],(0,0,7,"captain",bag))
        self.assertEqual(self.freight,[])
        self.assertEqual(self.opened,[])
        self.assertFalse(command("contact","captain","ZQB1"))
        self.assertFalse(command("outfitter","ship","ZQB1"))
        self.assertEqual(len(quotes),6)
        self.assertEqual(len(self.removed),8)

    def test_direct_yard_repair_never_opens_panel_or_uses_wharf(self):
        self.env["WC3PocCivicWoodActor"][0] = "new yard"
        actions=[]
        self.env["WC3Poc_NativeRepairAction"] = lambda *a: actions.append(a) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        self.assertTrue(command("new yard","ship","ZQRP"))
        self.assertEqual(actions,[(0,0,3,"ship")])
        self.assertFalse(command("wharf","ship","ZQRP"))
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[])

    def test_direct_council_actions_keep_exact_local_customer(self):
        self.env["WC3PocCivicWoodActor"][0]="council"
        calls=[]
        self.env["WC3Poc_NativeCivicAction"]=lambda p,i,s,actor,n:calls.append((p,i,s,actor,n,self.env["WC3PocWorldBoundActor"][i])) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        for n in range(1,7):
            self.assertTrue(command("council","captain","ZQV"+str(n)))
        self.assertEqual(calls,[(0,0,4,"captain",n,"captain") for n in range(1,7)])
        self.assertFalse(command("wharf","captain","ZQV1"))
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[])

    def test_ship_can_speak_to_actual_npc_from_native_customer_event(self):
        self.env["WC3Poc_WorldOpen"]=lambda p,s,u:self.opened.append((p,s,u)) or True
        self.env["WC3PocCivicWoodActor"][0]="contact"
        self.assertTrue(self.env["WC3Poc_NativeServiceCommand"]("contact","ship","talk"))
        self.assertEqual(self.opened,[(0,1,"ship")])

    def test_quest_commands_bind_actual_boat_and_no_modal_completion(self):
        self.env["WC3PocCivicWoodActor"][0]="contact"
        calls=[]
        self.env["WC3Poc_NativeQuestAction"]=lambda p,i,s,actor,n:calls.append((p,i,s,actor,n,self.env["WC3PocWorldBoundActor"][i])) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        for n in range(1,6):
            self.assertTrue(command("contact","ship","ZQL"+str(n)))
        self.assertEqual(calls,[(0,0,1,"ship",n,"ship") for n in range(1,6)])
        self.assertFalse(command("wharf","ship","ZQL1"))
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[])

    def test_shipwright_requires_fixed_mode_and_exact_bound_customer(self):
        self.env["WC3PocCivicWoodActor"][0]="new yard"
        command=self.env["WC3Poc_NativeServiceCommand"]
        calls=[]
        def purchase(p,i,site,actor,n):
            calls.append((p,i,site,actor,n,self.env["WC3PocWorldBoundActor"][i]))
            return True
        self.env["WC3Poc_NativeCommissionAction"]=purchase
        self.assertFalse(command("new yard","captain","ZQN1"))
        self.env["WC3PocNativeMarketMode"][3]=3
        self.assertFalse(command("new yard","captain","ZQRP"))
        self.assertTrue(command("new yard","captain","ZQN1"))
        self.assertEqual(calls,[(0,0,3,"captain",1,"captain")])
        self.assertFalse(command("wharf","captain","ZQN1"))
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[])

    def test_yard_fitting_dispatches_exact_customer_without_menu(self):
        self.env["WC3PocCivicWoodActor"][0] = "new yard"
        actions=[]
        self.env["WC3Poc_NativeFittingAction"]=lambda *a:actions.append(a) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        for n in (1,2,3,5,6):
            self.assertTrue(command("new yard","ship","ZQF"+str(n)))
        self.assertEqual(actions,[(0,0,3,"ship",n) for n in (1,2,3,5,6)])
        self.assertFalse(command("wharf","ship","ZQF1"))
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[])

    def test_native_school_research_calls_exact_handler_not_panel(self):
        self.env["WC3PocCivicWoodActor"][0] = "school"
        calls=[]
        self.env["WC3Poc_NativeStudyAction"]=lambda *a:calls.append(a) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        for raw,n in (("ZQSC",0),("ZQS1",1),("ZQSA",10)):
            self.assertTrue(command("school","captain",raw))
            self.assertEqual(calls[-1],(0,0,5,"captain",n))
        self.assertFalse(command("wharf","ship","ZQS1"))
        self.assertEqual(len(calls),3)
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[])

    def test_direct_muster_dispatch_uses_exact_visitor_without_panel(self):
        self.env["WC3PocCivicWoodActor"][0] = "muster"
        calls=[]
        self.env["WC3Poc_NativeMusterAction"]=lambda *a:calls.append(a) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        for raw,n in (("ZQM1",1),("ZQM9",9),("ZQC4",-4)):
            self.assertTrue(command("muster","captain",raw))
            self.assertEqual(calls[-1],(0,0,6,"captain",n))
        self.assertFalse(command("wharf","ship","ZQM1"))
        self.assertEqual(len(calls),3)
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[])

    def test_direct_wharf_freight_delivery_and_return_use_exact_hull(self):
        self.env["WC3PocCivicWoodActor"][0] = "wharf"
        calls=[]
        self.env["WC3Poc_NativeFreightAction"]=lambda *a:calls.append(a) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        self.assertTrue(command("wharf","ship","ZQFD"))
        self.assertTrue(command("wharf","ship","ZQFB"))
        self.assertEqual(calls,[(0,0,2,"ship",True),(0,0,2,"ship",False)])
        self.assertFalse(command("contact","ship","ZQFD"))
        self.assertFalse(command("wharf","captain","ZQFD"))
        self.assertEqual(len(calls),2)
        self.assertEqual(self.freight,[])
        self.assertEqual(self.opened,[])

    def test_escort_action_invalidates_pending_book_quote(self):
        e=self.env;e["WC3PocCivicWoodActor"][0]="wharf"
        quote={"pending":False,"commits":0}
        def book(*_):
            if quote["pending"]:quote["commits"]+=1
            quote["pending"]=True
            return True
        e["WC3Poc_NativeBookAction"]=book
        e["WC3Poc_NativeBookClear"]=lambda *_:quote.update(pending=False)
        e["WC3Poc_NativeEscortAction"]=lambda *_:True
        command=e["WC3Poc_NativeServiceCommand"]
        self.assertTrue(command("wharf","ship","ZQK1"))
        self.assertTrue(command("wharf","ship","ZEV1"))
        self.assertFalse(quote["pending"])
        self.assertTrue(command("wharf","ship","ZQK1"))
        self.assertEqual(quote["commits"],0)

    def test_native_market_fixed_mode_and_exact_customer(self):
        self.env["WC3PocCivicWoodActor"][0]="wharf"
        calls=[]
        self.env["WC3Poc_NativeMarketAction"]=lambda *a:calls.append(a) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        self.assertFalse(command("wharf","ship","ZQG4"))
        self.env["WC3PocNativeMarketMode"][2]=1
        self.assertTrue(command("wharf","ship","ZQG4"))
        self.assertFalse(command("wharf","ship","ZQT4"))
        self.assertFalse(command("wharf","ship","ZQFR"))
        self.env["WC3PocNativeMarketMode"][2]=-1
        self.assertTrue(command("wharf","ship","ZQT4"))
        self.assertEqual(calls,[(0,0,2,"ship",4),(0,0,2,"ship",-4)])
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[])

    def test_direct_freight_booking_dispatch_uses_exact_contract_and_hull(self):
        self.env["WC3PocCivicWoodActor"][0]="wharf"
        calls=[]
        self.env["WC3Poc_NativeBookAction"]=lambda *a:calls.append(a) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        self.assertTrue(command("wharf","ship","ZQK1"))
        self.assertTrue(command("wharf","ship","ZQKS"))
        self.assertFalse(command("wharf","captain","ZQK1"))
        self.assertFalse(command("school","ship","ZQKS"))
        self.assertEqual(calls,[(0,0,2,"ship",1),(0,0,2,"ship",28)])
        self.assertEqual(self.opened,[])
        self.assertEqual(self.freight,[])

    def test_shared_handler_rejection_restores_previous_authority_and_preferred_carrier(self):
        e=self.env
        e["WC3PocCivicWoodActor"][0]="wharf"
        for name,value in (("ContextSite",4),("ContextActor","prior hero"),("BoundSite",4),
                           ("BoundActor","prior hero"),("BoundVessel","previous hull"),
                           ("BoundCompany","prior company"),("LastLocation",9),("LastRole",4),("LastContact","Old council")):
            e["WC3PocWorld"+name][0]=value
        e["WC3PocPreferredCarrier"][0]="old carrier"
        before={k:v[0] for k,v in e.items() if k.startswith("WC3PocWorld") and k in (
            "WC3PocWorldContextSite","WC3PocWorldContextActor","WC3PocWorldBoundSite","WC3PocWorldBoundActor",
            "WC3PocWorldBoundVessel","WC3PocWorldBoundCompany","WC3PocWorldLastLocation","WC3PocWorldLastRole","WC3PocWorldLastContact")}
        def closed(*_):
            e["WC3PocPreferredCarrier"][0]="unconfirmed hull"
            return False
        e["WC3Poc_WorldAction"]=closed
        self.assertFalse(e["WC3Poc_NativeServiceCommand"]("wharf","ship","ZQBU"))
        self.assertEqual({k:e[k][0] for k in before},before)
        self.assertEqual(e["WC3PocPreferredCarrier"][0],"old carrier")
        self.assertEqual(self.removed,["ZQBU"])

    def test_fixture_is_not_registered_or_stocked_in_current_candidate(self):
        self.assertNotIn("world_native_contacts.j", (ROOT / "build.py").read_text())
        for src in (ROOT / "src").glob("*.j"):
            if src.name != "world_native_contacts.j":
                self.assertNotIn("'ZQTK'", src.read_text())
                self.assertNotIn("'ZQFR'", src.read_text())


    def test_faith_native_commands_require_exact_contact_mode(self):
        self.env["WC3PocCivicWoodActor"][0]="council"
        calls=[]
        self.env["WC3Poc_NativeFaithAction"]=lambda p,i,s,a,n:calls.append((s,a,n)) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        self.assertFalse(command("council","captain","ZVU1"))
        self.env["WC3PocNativeMarketMode"][4]=4
        self.assertTrue(command("council","captain","ZVU1"))
        self.assertFalse(command("council","captain","ZVU5"))
        self.assertFalse(command("council","captain","ZQV1"))
        self.env["WC3PocNativeMarketMode"][4]=5
        self.assertTrue(command("council","captain","ZVU5"))
        self.assertFalse(command("council","captain","ZVU1"))
        self.assertEqual(calls,[(4,"captain",7),(4,"captain",11)])


    def test_refit_contact_accepts_only_repair_and_fitting_tokens(self):
        self.env["WC3PocCivicWoodActor"][0]="new yard"
        self.env["WC3PocNativeMarketMode"][3]=6
        calls=[]
        self.env["WC3Poc_NativeFittingAction"]=lambda p,i,s,actor,n:calls.append((s,actor,n)) or True
        self.env["WC3Poc_NativeRepairAction"]=lambda p,i,s,actor:calls.append((s,actor,4)) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        for n in (1,2,3,5,6):
            self.assertTrue(command("new yard","ship","ZQF"+str(n)))
        self.assertTrue(command("new yard","ship","ZQRP"))
        self.assertFalse(command("new yard","ship","ZQN1"))
        self.assertFalse(command("new yard","ship","ZQYD"))
        self.assertEqual(calls,[(3,"ship",n) for n in (1,2,3,5,6,4)])


    def test_survey_contacts_require_mode_and_exact_cutter_event(self):
        self.env["WC3PocCivicWoodActor"][0]="new yard"
        calls=[]
        self.env["WC3Poc_NativeSurveyStart"]=lambda p,i,s,h,n:calls.append((s,h,n)) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        self.assertFalse(command("new yard","ship","ZYS1"))
        self.env["WC3PocNativeMarketMode"][3]=7
        for n in (1,2,3):self.assertTrue(command("new yard","ship","ZYS"+str(n)))
        self.assertFalse(command("new yard","ship","ZQRP"))
        self.assertFalse(command("new yard","ship","ZQN1"))
        self.assertEqual(calls,[(3,"ship",n) for n in (1,2,3)])


    def test_recovery_contacts_require_mode_and_actual_visitor(self):
        self.env["WC3PocCivicWoodActor"][0]="council"
        calls=[]
        self.env["WC3Poc_NativeRecoveryAction"]=lambda p,i,s,a,n:calls.append((s,a,n)) or True
        command=self.env["WC3Poc_NativeServiceCommand"]
        self.assertFalse(command("council","captain","ZRR1"))
        self.env["WC3PocNativeMarketMode"][4]=8
        for n in range(1,5):self.assertTrue(command("council","captain","ZRR"+str(n)))
        self.assertFalse(command("council","captain","ZQV1"));self.assertFalse(command("council","captain","ZVU1"))
        self.assertEqual(calls,[(4,"captain",n) for n in range(17,21)])


class NativeTalkStockTests(unittest.TestCase):
    def test_private_object_is_free_and_leaves_existing_definitions_unchanged(self):
        import struct
        from native_talk_fixture import add_service_tokens, FIELDS, TOKEN, TOKENS
        original = struct.pack("<III", 2, 0, 1) + b"pheaIxyz" + struct.pack("<I", 0)
        result = add_service_tokens(original)
        self.assertEqual(result[:8], original[:8])
        self.assertEqual(result[8:12], struct.pack("<I", 1 + len(TOKENS)))
        self.assertEqual(result[12:len(original)], original[12:])
        self.assertEqual(result[len(original):len(original)+8], b"phea" + TOKEN)
        for field in (b"igol", b"ilum", b"ipaw", b"isel", b"idro"):
            self.assertEqual(FIELDS[field], 0)
            self.assertIn(field + struct.pack("<II", 0, 0) + TOKEN, result)
        self.assertEqual(FIELDS[b"iabi"], "")
        self.assertEqual(FIELDS[b"ipow"], 1)
        with self.assertRaisesRegex(ValueError, "collision"):
            add_service_tokens(result)

    def test_private_script_instruments_only_registered_new_contacts(self):
        from native_talk_fixture import fixture_script
        minimal = (b"\nendglobals\nfunction WC3Poc_StarterHullCast takes nothing returns nothing\n"
                   b"        call WC3Poc_StarterHullAction(p, GetPlayerId(p), GetTriggerUnit())\n"
                   b"                call WC3Poc_StarterSelectionLead(p, i, target)\n"
                   b"    set WC3PocWorldObject = InitHashtable()\n"
                   b"function WC3Poc_WorldRoute takes nothing returns nothing\n"
                   b"function WC3Poc_WorldSelect takes nothing returns nothing\n"
                   b"    local player p = GetTriggerPlayer()\n"
                   b"    local integer i = GetPlayerId(p)\n"
                   b"    local unit target = GetTriggerUnit()\n"
                   b"    local integer site = WC3Poc_WorldSiteAt(target)\n"
                   b"    local unit visitor = null\n"
                   b"    if i >= 0 and i < 12 then\n"
                   b"function WC3Poc_WorldMaintainContext takes player p, integer i returns nothing\n"
                   b"    local integer site = WC3PocWorldContextSite[i]\n"
                   b"    local unit actor = WC3PocWorldContextActor[i]\n"
                   b"    local unit selected = WC3PocCivicWoodActor[i]\n"
                   b"    local integer n = 0\n"
                   b"                set WC3PocQuestNpcUnit[port] = contact\n            endif\n"
                   b"if site > 0 and WC3PocWorldLive and WC3PocCivicSelectionCount[i] == 1 and WC3PocCivicWoodActor[i] == target and WC3PocUiPage[i] == null then")
        patched = fixture_script(minimal)
        self.assertEqual(patched.count(b"call WC3Poc_NativeServiceSetup(contact)"), 2)
        self.assertIn(b"and not WC3PocNativeServiceEnabled[site] then", patched)
        self.assertIn(b"TriggerRegisterUnitEvent(sold, contact, EVENT_UNIT_SELL_ITEM)", patched)
        self.assertNotIn(b"TriggerRegisterAnyUnitEvent", patched)
        self.assertNotIn(b"WorldAttachYard",patched)

    def test_non_fixture_filename_or_unpinned_source_is_rejected(self):
        import tempfile
        from native_talk_fixture import build_fixture
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            base = folder / "stale.w3x"
            base.write_bytes(b"x")
            with self.assertRaisesRegex(ValueError, "filename"):
                build_fixture(base, folder / "map.w3x", "0" * 64)
            with self.assertRaisesRegex(ValueError, "baseline"):
                build_fixture(base, folder / "map.native-talk-fixture.w3x", "0" * 64)
            self.assertEqual(list(folder.iterdir()), [base])

    def test_legacy_pickup_and_sale_actions_cannot_treat_talk_as_an_item(self):
        from native_talk_fixture import fence_legacy_item_triggers, GEAR_IDS, SUPPLY_IDS, TOKENS
        from satchel_event_audit import fixture_guard, compact_guard_helper, compact_fixture_guard
        ids = GEAR_IDS + SUPPLY_IDS
        manipulated = fixture_guard(ids, b"GetManipulatedItem")
        sold = fixture_guard(ids, b"GetSoldItem")
        script = b"globals\nendglobals\n" + (manipulated + b"original pickup, drop or ledger action\n") * 23
        script += (sold + b"original trade or investment action\n") * 3
        edited = fence_legacy_item_triggers(script)
        self.assertEqual(edited.count(compact_fixture_guard(b"GetManipulatedItem")), 23)
        self.assertEqual(edited.count(compact_fixture_guard(b"GetSoldItem")), 3)
        self.assertEqual(edited.count(compact_guard_helper(ids + TOKENS)), 1)
        self.assertLess(max(map(len,edited.splitlines())), 200)
        self.assertEqual(edited.count(b"original pickup, drop or ledger action"), 23)
        self.assertEqual(edited.count(b"original trade or investment action"), 3)
        with self.assertRaisesRegex(ValueError, "guard count changed"):
            fence_legacy_item_triggers(script + sold)
