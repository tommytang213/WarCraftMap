"""Couple the actual council and ground-front JASS with fake unit natives."""
from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src"


class SiegeIntegrationTests(unittest.TestCase):
    def setUp(self):
        fields = (
            "FactionWarChest FactionCampaignGoal FactionExhaustion FactionSeat FactionPower FactionRival FactionName "
            "FactionTributeUntil FactionTributeTo FactionSupplyReserve CoastalWar CoastalTruce CoastalBulletin "
            "PoliticalOwner PoliticalDefense PoliticalPressure PiracyRiskUntil PortRepairUntil PortRepairEpisode OccupationOwner OccupationChoice PoliticalSortieRound PortName MarketOffer OfferCap Privateer Allegiance GranaryReady "
            "FrontAssault FrontGuard FrontStage FrontStrength FrontResistance FrontLandingX FrontLandingY FrontPostX FrontPostY "
            "FrontMarchStep FrontMarchObserved FrontStalled FrontMarchDistance MarchCount MarchX MarchY FactionLandService FactionSeaWinRecorded LocalReserve ReserveLastWave FrontReserveWaves ReserveLosses FrontSupportKey FrontSupportRound FrontSupportUnit"
        )
        s = {f"WC3Poc{field}": defaultdict(int) for field in fields.split()}
        self.units, self.orders, self.removed = {}, {}, []
        self.landed, self.guards = 0, 0
        s.update(
            WC3PocBootComplete=True, WC3PocCouncilRounds=3, WC3PocPortCount=3, WC3PocFactionCount=2,
            WC3Poc_AccordLeft=lambda *_: 0, WC3Poc_AccordTradeEnd=lambda *_: None,
            WC3Poc_WorldAnnounce=lambda *_: None, WC3Poc_AlliedRelief=lambda *_: 0,
            WC3Poc_GarrisonStrength=lambda p, f: self.guards, WC3Poc_ProvisionOriginalPost=lambda p,rival,n:n, WC3Poc_FrontGarrison=lambda p, f: self.guards,
            WC3Poc_FlotillaBonus=lambda *_: self.landed, WC3Poc_FlotillaClear=lambda *_: None,
            WC3Poc_FlotillaDispatch=lambda *_: None, WC3Poc_ApplyFrontSupport=lambda *_: 0.0, WC3Poc_ProvisionOriginalAssault=lambda *_:0.0,
            Player=lambda f: f, PLAYER_NEUTRAL_PASSIVE=15, PATHING_TYPE_WALKABILITY=0,
            IsTerrainPathable=lambda *_: False, IMaxBJ=max, IMinBJ=min, RMaxBJ=max, I2R=float, I2S=str,
            WC3PocFactionAttackPerService=0.15, WC3PocFactionDefensePerService=0.25, ModuloInteger=lambda a,b: a%b,
            CreateUnit=self.create, RemoveUnit=self.remove, GetOwningPlayer=lambda u: 15,
            GetUnitTypeId=lambda u: int(u in self.units), GetWidgetLife=lambda u: 100.0 if u in self.units else 0.0,
            IsUnitLoaded=lambda u: False, IsUnitHidden=lambda u: False, GetUnitX=lambda u: self.units[u][0],
            GetUnitY=lambda u: self.units[u][1], BlzSetUnitName=lambda *_: None, SetUnitAcquireRange=lambda *_: None,
            SetUnitInvulnerable=lambda *_: None, IssuePointOrder=self.order,
        )
        for key, value in {
            "FactionWarChest": {1: 16, 2: 12}, "FactionSeat": {1: 1, 2: 2},
            "FactionPower": {1: 4, 2: 4}, "FactionRival": {1: 2, 2: 1},
            "FactionName": {1: "East", 2: "West"}, "PortName": {1: "East Seat", 2: "West Seat", 3: "Trade Port"},
            "PoliticalOwner": {1: 1, 2: 2, 3: 2}, "PoliticalDefense": {1: 4, 2: 4, 3: 1},
            "MarketOffer": {17: 20}, "FrontLandingX": {3: 64.0}, "FrontPostX": {3: 384.0},
        }.items():
            s[f"WC3Poc{key}"].update(value)
        routines = {
            "politics": ("ChooseWarGoal", "FactionWar", "DemobilizeRice", "FactionPeace", "CampaignSupply", "TreatyPaymentRound", "PoliticalMinute"),
            "garrison": ("ReserveCap", "ReserveWave", "ReserveRecruit", "ReserveMinute"),
            "front": ("MarchKey", "FrontAlive", "FrontRemove", "FrontClear", "FrontDeploy", "FrontAtPost", "FrontMarchSustain", "FrontRound"),
        }
        s["WC3Poc_CommonwealthRiceRound"] = lambda: None
        s["WC3Poc_OfficeVacate"] = lambda *_: None
        run_functions(s, [(SRC / "service_curve.j", "WC3Poc_EffectiveService")])
        s["WC3PocWarSequence"] = 0
        s["WC3PocWarEpisode"] = defaultdict(int)
        run_functions(s, [(SRC / (file+".j"), f"WC3Poc_{name}") for file, names in routines.items() for name in names])
        self.s = s
        self.tick = s["WC3Poc_PoliticalMinute"]

    def create(self, player, code, x, y, facing):
        unit = f"campaign unit {len(self.units) + len(self.removed)}"
        self.units[unit] = (x, y)
        return unit

    def order(self, unit, order, x, y):
        self.orders[unit] = (x, y)
        return True

    def remove(self, unit):
        del self.units[unit]
        self.removed.append(unit)

    def test_blockade_can_max_pressure_without_transferring_until_occupied(self):
        # Use the same policy that player-facing warehouses call. The mapped
        # original sovereign remains independent of the new trade authority.
        s = self.s
        s["WC3PocAllegiance"][0] = 1
        s.update(
            GetPlayerId=int, IsPlayerEnemy=lambda p, q: (p, q) == (0, 5),
            WC3Poc_OriginalSovereign=lambda port: 5 if port == 3 else None,
            WC3PocOriginalDeclaredWar=defaultdict(bool),
            WC3PocPirateBanUntil=defaultdict(int),
            WC3PocMerchantScore={0: 6},
        )
        run_functions(s, [(SRC / "trade_access.j", "WC3Poc_" + name) for name in
                          ("OriginalTradeRestricted", "TradeRestriction", "PoliticalTradeOpen")] +
                      [(SRC / "warehouse.j", "WC3Poc_WarehouseAccess")])
        warehouse = s["WC3Poc_WarehouseAccess"]
        self.assertTrue(warehouse(0, 0, 3))
        # Simulate an earlier defender's occupation policy, which remains until
        # control genuinely changes.
        self.s["WC3PocOccupationOwner"][3] = 2
        self.s["WC3PocOccupationChoice"][3] = 2
        self.tick()  # Start the war against weakest eligible territory.
        self.assertEqual(self.s["WC3PocFactionCampaignGoal"][1], 3)
        self.assertFalse(warehouse(0, 0, 3))
        self.assertTrue(warehouse(0, 0, 1))
        for _ in range(3):
            self.tick()
        self.assertEqual(self.s["WC3PocPoliticalPressure"][3], 9)
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 2)
        self.assertEqual(self.s["WC3PocOccupationChoice"][3], 2)
        self.assertEqual(self.units, {})
        self.landed = 1
        self.tick()  # Creates exactly the attacking and defending handles.
        infantry = self.s["WC3PocFrontAssault"][1]
        self.assertEqual(self.units[infantry], (64.0, 0))
        self.assertEqual(self.orders[infantry], (384.0, 0))
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 2)
        self.units[infantry] = self.orders[infantry]  # Native movement witness is simulated.
        self.tick()  # Supplied skirmish clears the garrison.
        self.assertEqual(self.s["WC3PocFrontStage"][1], 3)
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 2)
        self.assertFalse(warehouse(0, 0, 3))
        s["WC3PocOriginalDeclaredWar"][5] = True
        self.tick()  # Hold through a second supplied review.
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 1)
        self.assertEqual(self.s["WC3PocOccupationOwner"][3], 1)
        self.assertEqual(self.s["WC3PocOccupationChoice"][3], 0)
        self.assertEqual(self.s["WC3PocPoliticalOwner"][2], 2)
        self.assertEqual(self.s["WC3PocPortRepairUntil"][3], self.s["WC3PocCouncilRounds"] + 4)
        self.assertEqual(self.s["WC3PocPortRepairEpisode"][3],1)
        self.assertEqual(self.s["WC3PocCoastalWar"][1], 0)
        self.assertEqual(s["WC3Poc_TradeRestriction"](0, 3), 2)
        self.assertFalse(warehouse(0, 0, 3))
        s["WC3PocOriginalDeclaredWar"][5] = False
        self.assertTrue(warehouse(0, 0, 3))
        self.assertEqual(self.units, {})
        self.assertEqual(len(self.removed), 2)
        self.assertEqual(dict(self.s["WC3PocFactionLandService"]), {1: 1, 2: 0})

    def test_controller_experience_changes_subsequent_front_only(self):
        self.s["WC3PocFactionLandService"].update({1: 4, 2: 3})
        self.tick()
        self.landed = 1
        self.tick()
        attacker = self.s["WC3PocFrontAssault"][1]
        self.assertAlmostEqual(self.s["WC3PocFrontResistance"][1], 2.75)
        self.units[attacker] = self.orders[attacker]
        self.tick()
        self.assertAlmostEqual(self.s["WC3PocFrontResistance"][1], 0.15)
        self.assertEqual(self.s["WC3PocFactionLandService"][1], 4)
        self.assertEqual(self.s["WC3PocFactionLandService"][2], 3)
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 2)
        self.tick()
        self.assertEqual(self.s["WC3PocFrontStage"][1], 3)
        self.tick()
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 1)
        self.assertEqual(self.s["WC3PocFactionLandService"][1], 5)

    def test_original_infantry_and_commissioned_company_hold_same_front(self):
        s = self.s
        owners = {"native bow":0,"native guard":1,"company":1}
        rawcodes = {"native bow":"e008","native guard":"h007","company":"hfoo"}
        s["WC3PocAllegiance"].update({0:2,1:2})
        s["WC3PocLocalReserve"][3] = 1
        s["WC3PocMarketOffer"][49] = 4
        s.update(
            WC3PocCompanyUnit=defaultdict(lambda:None,{9:"company"}),
            WC3PocCompanyRations=defaultdict(int,{9:3}), WC3PocOriginalPostProvisioned=defaultdict(int),
            GetOwningPlayer=lambda u:owners.get(u,15), GetPlayerId=int,
            GetUnitTypeId=lambda u:rawcodes.get(u,int(u in self.units)),
            GetWidgetLife=lambda u:100. if u in owners or u in self.units else 0.,
            GetUnitX=lambda u:384. if u in owners else self.units[u][0],
            GetUnitY=lambda u:0. if u in owners else self.units[u][1],
            CreateGroup=list, GroupEnumUnitsInRange=lambda g,x,y,r,_:g.extend(owners),
            FirstOfGroup=lambda g:g[0] if g else None, GroupRemoveUnit=lambda g,u:g.remove(u),
            DestroyGroup=lambda g:g.clear(), WC3Poc_PortVisitorValid=lambda u:u in owners,
            IsUnitType=lambda *_:False, UNIT_TYPE_SUMMONED=1,
            GetPlayerController=lambda _:1, MAP_CONTROL_USER=1,
            GetPlayerSlotState=lambda _:1, PLAYER_SLOT_STATE_PLAYING=1,
            WC3Poc_Say=lambda *_:None,
        )
        run_functions(s, [(SRC / "garrison.j", "WC3Poc_" + name) for name in
                          ("NearbyGarrison","FrontGarrison","OriginalPostSoldier","OriginalPostParticipant","ProvisionOriginalPost")])
        self.tick()
        self.landed = 1
        self.tick()
        attacker = s["WC3PocFrontAssault"][1]
        self.units[attacker] = self.orders[attacker]
        before = s["WC3PocFrontStrength"][1]
        self.assertEqual(s["WC3Poc_FrontGarrison"](3,2),1)
        self.tick()
        self.assertEqual(s["WC3PocFrontStrength"][1],before-3)
        self.assertEqual(s["WC3PocMarketOffer"][49],3)
        self.assertEqual(s["WC3PocCompanyRations"][9],3)
        self.assertEqual(s["WC3PocPoliticalOwner"][3],2)
        self.assertEqual(s["WC3PocFactionLandService"][2],0)
        self.assertEqual(s["WC3Poc_ProvisionOriginalPost"](3,2,1),1)
        self.assertEqual(s["WC3PocMarketOffer"][49],3)

        # Both defense systems run out independently. The last market rice
        # remains civilian stock, and an unfed company no longer counts.
        s["WC3PocCompanyRations"][9] = 0
        s["WC3PocMarketOffer"][49] = 1
        s["WC3PocReserveLastWave"][3] = s["WC3PocCouncilRounds"]
        before = s["WC3PocFrontStrength"][1]
        self.assertEqual(s["WC3Poc_FrontGarrison"](3,2),0)
        self.tick()
        self.assertEqual(s["WC3PocFrontStrength"][1],before-1)
        self.assertEqual(s["WC3PocMarketOffer"][49],1)
        self.assertEqual(s["WC3PocFrontStage"][1],3)
        self.assertEqual(s["WC3PocPoliticalOwner"][3],2)
        self.tick()
        self.assertEqual(s["WC3PocPoliticalOwner"][3],1)
        self.assertEqual(s["WC3PocMarketOffer"][49],1)
        self.assertEqual(s["WC3PocFactionLandService"][1],1)

    def test_original_attackers_and_paid_company_share_one_supply_authority(self):
        for mode in ("original", "company", "transferred", "only_one_lot"):
            with self.subTest(mode=mode):
                self.setUp()
                g = self.s
                owners = {"bow":0,"guard":0,"company":0}
                raws = {"bow":"e008","guard":"h007","company":"hfoo"}
                g["WC3PocAllegiance"][0] = 1
                g["WC3PocFactionLandService"][2] = 12
                g["WC3PocOriginalAssaultProvisioned"] = defaultdict(int)
                g.update(GetPlayerId=int, GetOwningPlayer=lambda u:owners.get(u,15),
                         GetUnitTypeId=lambda u:raws.get(u,int(u in self.units)),
                         GetWidgetLife=lambda u:100. if u in owners or u in self.units else 0.,
                         GetUnitX=lambda u:384. if u in owners else self.units[u][0],
                         GetUnitY=lambda u:0. if u in owners else self.units[u][1],
                         CreateGroup=list, GroupEnumUnitsInRange=lambda group,*_:group.extend(owners),
                         FirstOfGroup=lambda group:group[0] if group else None,
                         GroupRemoveUnit=lambda group,u:group.remove(u), DestroyGroup=list.clear,
                         WC3Poc_PortVisitorValid=lambda u:u in owners, IsUnitType=lambda *_:False,
                         UNIT_TYPE_SUMMONED=1, GetPlayerController=lambda _:1, MAP_CONTROL_USER=1,
                         GetPlayerSlotState=lambda _:1, PLAYER_SLOT_STATE_PLAYING=1,
                         WC3Poc_Say=lambda *_:None,
                         WC3PocCompanyUnit=defaultdict(lambda:None,{1:"company"}),
                         WC3PocCompanyRations=defaultdict(int,{1:6}),
                         WC3PocCompanyFieldWork=defaultdict(bool),WC3PocCompanyRole=defaultdict(int,{1:1}),
                         WC3PocCompanyVariant=defaultdict(int),WC3PocCompanyOfferSupport=defaultdict(int),
                         WC3PocCompanyOfferSupportCost=defaultdict(int),
                         WC3PocWarehouseCount=defaultdict(int,{1:2}),
                         WC3PocWarehouseGood=defaultdict(int,{8:1,9:1}),
                         WC3PocWarehouseBasis=defaultdict(int,{8:14,9:15}),
                         WC3PocWarehouseOrigin=defaultdict(int,{8:2,9:3}),
                         WC3PocMerchantScore={0:6}, WC3Poc_PoliticalTradeOpen=lambda *_:True,
                         WC3Poc_FindPortMatching=lambda p,u,port:1 if port==1 else 0, WC3PocWorldLive=False, WC3Poc_CompanySupplyLocal=lambda *_:True)
                run_functions(g,[(SRC/"garrison.j","WC3Poc_"+n) for n in
                    ("OriginalPostSoldier","OriginalPostParticipant","ProvisionOriginalAssault",
                     "OperatingCompany","FrontSupportBonus","ApplyFrontSupport")]
                    +[(SRC/"company.j","WC3Poc_"+n) for n in
                      ("RationBurn","CompanyFrontSupport","CompanySupplySeat","CompanyConvoyStore")]
                    +[(SRC/"politics.j","WC3Poc_WarObjective")]
                    +[(SRC/"warehouse.j","WC3Poc_Warehouse"+n) for n in
                      ("Remove","KindCount","Spend","Row","Access")])
                self.tick()
                self.landed = 1
                self.tick()
                attacker=g["WC3PocFrontAssault"][1]
                self.units[attacker]=self.orders[attacker]
                self.tick()  # No donated reserve yet: ordinary damage only.
                self.assertEqual(g["WC3PocFrontResistance"][1],3.0)
                self.assertEqual(g["WC3PocFrontStage"][1],2)
                donate=g["WC3Poc_CompanyConvoyStore"]
                donate(0,0)
                if mode!="only_one_lot":
                    donate(0,0)
                reserved=g["WC3PocFactionSupplyReserve"][1]
                self.assertEqual(g["WC3PocWarehouseCount"][1],2-reserved)
                if mode=="company":
                    self.assertTrue(g["WC3Poc_CompanyFrontSupport"](0,1))
                if mode=="transferred":
                    owners["guard"]=1
                stock=g["WC3PocMarketOffer"][17]
                self.tick()
                self.assertEqual(g["WC3PocMarketOffer"][17],stock)
                self.assertEqual(g["WC3PocPoliticalOwner"][3],2)
                self.assertEqual(g["WC3PocFactionLandService"][1],0)
                if mode=="original":
                    self.assertEqual(g["WC3PocFrontResistance"][1],0.0)
                    self.assertEqual(g["WC3PocFactionSupplyReserve"][1],0)
                    self.assertEqual(g["WC3PocCompanyRations"][1],6)
                    self.assertFalse(g["WC3PocCompanyFieldWork"][1])
                elif mode=="company":
                    self.assertEqual(g["WC3PocFrontResistance"][1],0.0)
                    self.assertEqual(g["WC3PocFactionSupplyReserve"][1],1)
                    self.assertEqual(g["WC3PocCompanyRations"][1],4)
                    self.assertTrue(g["WC3PocCompanyFieldWork"][1])
                else:
                    self.assertEqual(g["WC3PocFrontResistance"][1],1.0)
                    self.assertEqual(g["WC3PocFactionSupplyReserve"][1],reserved-1)
                    self.assertFalse(g["WC3PocCompanyFieldWork"][1])
                # No direct resolution call can spend again after a successful
                # provision, including if another lot arrives in the same round.
                if mode=="original":
                    g["WC3PocFactionSupplyReserve"][1]=1
                    self.assertEqual(g["WC3Poc_ProvisionOriginalAssault"](3,1,2),0.0)
                    self.assertEqual(g["WC3PocFactionSupplyReserve"][1],1)

    def test_supplied_reserve_extends_real_siege_at_cost_and_does_not_respawn(self):
        self.s["WC3PocLocalReserve"][3] = 2
        self.s["WC3PocMarketOffer"][49] = 5
        self.tick()
        self.landed = 1
        self.tick()
        attacker = self.s["WC3PocFrontAssault"][1]
        self.units[attacker] = self.orders[attacker]
        self.tick()
        self.assertEqual(self.s["WC3PocFrontStage"][1], 2)
        self.assertEqual(self.s["WC3PocFrontResistance"][1], 1)
        self.assertEqual(self.s["WC3PocLocalReserve"][3], 1)
        self.assertEqual(self.s["WC3PocMarketOffer"][49], 3)
        self.assertEqual(self.s["WC3PocReserveLosses"][3], 1)
        self.tick()
        self.assertEqual(self.s["WC3PocFrontStage"][1], 3)
        self.assertEqual(self.s["WC3PocLocalReserve"][3], 1)
        self.tick()
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 1)
        self.assertEqual(self.s["WC3PocLocalReserve"][3], 0)
        self.assertEqual(self.s["WC3PocReserveLosses"][3], 1)

    def test_reserve_rebuild_waits_for_peace_and_has_real_resource_cost(self):
        rebuild = self.s["WC3Poc_ReserveRecruit"]
        s = self.s
        s["WC3PocMarketOffer"][49] = 4
        s["WC3PocCouncilRounds"] = 7
        s["WC3PocReserveLastWave"][3] = 4
        self.assertFalse(rebuild(3))
        s["WC3PocCouncilRounds"] = 8
        s["WC3PocCoastalWar"][2] = 1
        self.assertFalse(rebuild(3))
        s["WC3PocCoastalWar"][2] = 0
        self.assertTrue(rebuild(3))
        self.assertFalse(rebuild(3))
        self.assertEqual(s["WC3PocMarketOffer"][49], 2)
        self.assertEqual(s["WC3PocFactionWarChest"][2], 11)
        self.assertEqual(s["WC3PocLocalReserve"][3], 1)
        self.assertEqual(s["WC3PocReserveLastWave"][3], 8)

    def test_reserve_recruitment_preserves_civilian_rice_while_port_recovers(self):
        s = self.s
        recruit = s["WC3Poc_ReserveRecruit"]
        s["WC3PocMarketOffer"][49] = 4
        s["WC3PocCouncilRounds"] = 9
        s["WC3PocPortRepairUntil"][3] = 10
        def balances():
            return (s["WC3PocMarketOffer"][49], s["WC3PocFactionWarChest"][2], s["WC3PocLocalReserve"][3])
        self.assertFalse(recruit(3))
        self.assertEqual(balances(), (4, 12, 0))
        s["WC3PocCouncilRounds"] = 10
        s["WC3PocPoliticalPressure"][3] = 5
        self.assertFalse(recruit(3))
        self.assertEqual(balances(), (4, 12, 0))
        s["WC3PocPoliticalPressure"][3] = 4
        self.assertTrue(recruit(3))
        self.assertFalse(recruit(3))
        self.assertEqual(balances(), (2, 11, 1))

    def test_supplied_local_companies_rout_an_attacking_front(self):
        self.tick()
        self.landed = 1
        self.tick()
        infantry = self.s["WC3PocFrontAssault"][1]
        self.units[infantry] = self.orders[infantry]
        self.guards = 2
        for _ in range(3):
            self.tick()
        self.assertEqual(self.s["WC3PocPoliticalOwner"][3], 2)
        self.assertEqual(self.s["WC3PocFrontStage"][1], 4)
        self.assertEqual(self.units, {})
        chest = self.s["WC3PocFactionWarChest"][1]
        rice = self.s["WC3PocMarketOffer"][17]
        self.tick()
        self.assertEqual(self.s["WC3PocCoastalWar"][1], 0)
        self.assertEqual(self.s["WC3PocCoastalWar"][2], 0)
        self.assertEqual(self.s["WC3PocFactionWarChest"][1], chest)
        self.assertEqual(self.s["WC3PocMarketOffer"][17], rice)
        self.assertEqual(self.s["WC3PocPoliticalPressure"][3], 0)
        self.assertEqual(self.s["WC3PocPortRepairUntil"][3], 0)
        self.assertEqual(len(self.removed), 2)
        self.assertEqual(self.s["WC3PocFactionLandService"][1], 0)
        self.assertEqual(self.s["WC3PocFactionLandService"][2], 1)

    def test_built_granary_changes_capacity_not_recruitment_or_ownership_rules(self):
        s=self.s
        recruit=s["WC3Poc_ReserveRecruit"]
        def values():
            return (s["WC3PocLocalReserve"][1], s["WC3PocMarketOffer"][17],
                    s["WC3PocFactionWarChest"][1], s["WC3PocFactionWarChest"][2])
        s["WC3PocLocalReserve"][1]=3
        s["WC3PocGranaryReady"][1]=6
        s["WC3PocCouncilRounds"]=5
        self.assertFalse(recruit(1))
        self.assertEqual(values(),(3,20,16,12))
        s["WC3PocCouncilRounds"]=6
        s["WC3PocCoastalWar"][1]=2
        self.assertFalse(recruit(1))
        s["WC3PocCoastalWar"][1]=0
        # New controller inherits the completed structure, not the old treasury.
        s["WC3PocPoliticalOwner"][1]=2
        self.assertTrue(recruit(1))
        self.assertEqual(values(),(4,18,16,11))
        s["WC3PocCouncilRounds"]=11
        self.assertFalse(recruit(1))
        self.assertEqual(values(),(4,18,16,11))
