from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src"


class PrizeRuntimeTests(unittest.TestCase):
    def setUp(self):
        fields = (
            "Allegiance PoliticalOwner CoastalWar Privateer LetterIssuer LetterTarget LetterExpires LetterSerial PrizePreviewLetter FactionSeat FactionName PatrolShip PatrolPort PatrolAuthority PatrolIssuer PatrolJurisdiction PatrolLetter Ship "
            "PatrolRaider PrizeObservedTarget PrizeLastHit CargoUsed Carrier PrizePreviewAction "
            "PrizePreviewTarget PrizePreviewOwner PrizePreviewFaction PrizePreviewCommission "
            "PatrolCleared PatrolCampaign Cargo PortRespect PrizePreviewShip PrizePreviewCarrier PrizePreviewRegistry PrizePreviewBroker CaptiveEscort CaptiveSource CaptiveBroker CaptivePayer CaptiveUntil CaptiveAuthority FactionWarChest PortName "
            "PrizePreviewPort PrizePreviewUsed PrizePreviewTargetHP PrizePreviewTargetMaxHP PatrolRaid MarketOffer PirateRaidSpent PirateInfamy PiratePrizeCases PiratePrizeProceeds PirateBanUntil PiracyRiskUntil PatrolPublicWatch Steward PoliticalPressure"
        )
        self.s = {f"WC3Poc{name}": defaultdict(int) for name in fields.split()}
        self.hitpoints = {"escort": 500.0, "raider": 150.0}
        self.place = {"escort": 64.0, "raider": 128.0}
        self.owners = {"raider": 12, "escort": 0}
        self.slot = 2
        self.broker = 3
        self.escort_port = None
        self.funds = True
        self.costs, self.registered, self.removed = [], [], []
        self.awards = []
        self.lots = []
        self.messages = []
        self.s.update(
            GetOwningPlayer=self.owners.get, GetWidgetLife=self.hitpoints.get,
            PLAYER_NEUTRAL_AGGRESSIVE=12, Player=lambda p: p,
            GetPlayerId=lambda p: p, I2S=str, GetUnitName=lambda u: u,
            GetUnitTypeId=lambda u: "hbsh", IsUnitLoaded=lambda u: False, IsUnitHidden=lambda u: False,
            WC3Poc_FindFreeShip=lambda p: self.slot,
            WC3Poc_CaptiveBrokerFor=lambda p, port: self.broker,
            WC3Poc_PoliticalTradeOpen=lambda p, port: True,
            WC3Poc_StoryCost=self.cost, SetUnitOwner=lambda u, p, color: self.owners.update({u: p}),
            IssueImmediateOrder=lambda *_: True, SetWidgetLife=lambda u, n: self.hitpoints.update({u: n}),
            WC3Poc_RegisterShip=lambda *entry: self.registered.append(entry),
            GetUnitX=self.place.get, GetUnitY=lambda unit: 0.0,
            BlzGetUnitMaxHP=lambda unit: 500, I2R=float,
            WC3Poc_FindPortMatching=lambda p, unit, port: port if self.escort_port is None else self.escort_port,
            GetTriggerUnit=lambda: "raider", GetKillingUnit=lambda: "escort",
            WC3Poc_ScreenResolve=lambda *_: False, WC3Poc_FlotillaGuardWin=lambda *_: None,
            WC3Poc_Say=lambda p, msg: self.messages.append(msg),
            WC3Poc_LotAdd=lambda *entry: self.lots.append(entry),
            WC3Poc_LotMarkIllicit=lambda *_: None,
            WC3Poc_HoldCapacity=lambda *_: 12,
            WC3Poc_DoctrineSeaAward=lambda p, key: self.awards.append(key),
            WC3Poc_EndPatrol=self.end, WC3PocCouncilRounds=4, IMinBJ=min, IMaxBJ=max,
        )
        entries = ("WC3Poc_PrizeHullEligible", "WC3Poc_PrizeKeepHull", "WC3Poc_PrizeDetain", "WC3Poc_PrizeClear", "WC3Poc_PrizeAuthority", "WC3Poc_PrizeReady", "WC3Poc_PrizePreview", "WC3Poc_PrizeConfirm")
        self.s["WC3Poc_OriginalWarship"] = lambda *_:False
        run_functions(self.s, [(SRC / "prize.j", name) for name in entries] +
                      [(SRC / "captives.j", f"WC3Poc_Captive{name}") for name in
                       ("Clear", "Aboard", "Tick", "Resolve", "Status")] +
                      [(SRC / "naval.j", name) for name in ("WC3Poc_RaidEligible", "WC3Poc_PatrolAuthorityNow", "WC3Poc_ActivePatrolAuthority", "WC3Poc_PublicWatchReady", "WC3Poc_ShipDeath")] +
                      [
                       (SRC / "politics.j", "WC3Poc_LetterValid"), (SRC / "politics.j", "WC3Poc_LetterIssue"), (SRC / "politics.j", "WC3Poc_PiracyRecord"), (SRC / "politics.j", "WC3Poc_PiracySuppress")])
        self.s["WC3PocPatrolPort"][0] = 1
        self.s["WC3PocPatrolAuthority"][0] = 2
        self.s["WC3PocPatrolIssuer"][0] = 1
        self.s["WC3PocPatrolJurisdiction"][0] = 2
        self.s["WC3PocPatrolLetter"][0] = 1
        self.s["WC3PocPatrolShip"][0] = 1
        self.s["WC3PocShip"][1] = "escort"
        self.s["WC3PocPatrolRaider"][0] = "raider"
        self.s["WC3PocPrizeObservedTarget"][0] = "raider"
        self.s["WC3PocPrizeLastHit"][0] = "escort"
        self.s["WC3PocAllegiance"][0] = 1
        self.s["WC3PocCoastalWar"][1] = 2
        self.s["WC3PocCoastalWar"][2] = 1
        self.s["WC3PocLetterIssuer"][0] = 1
        self.s["WC3PocLetterTarget"][0] = 2
        self.s["WC3PocLetterExpires"][0] = 12
        self.s["WC3PocLetterSerial"][0] = 1
        self.s["WC3PocPoliticalOwner"][1] = 2
        self.s["WC3PocPrivateer"][0] = 1
        self.s["WC3PocPortName"][3] = "Broker Harbor"
        self.s["WC3PocFactionWarChest"][2] = 10

    def cost(self, p, gold, lumber):
        self.costs.append((p, gold, lumber))
        return self.funds

    def end(self, i):
        target = self.s["WC3PocPatrolRaider"][i]
        if target is not None:
            self.removed.append(target)
        self.s["WC3PocPatrolPort"][i] = 0
        self.s["WC3PocPatrolRaider"][i] = None

    def preview(self, action=1):
        self.s["WC3Poc_PrizePreview"](0, 0, action)

    def commit(self):
        self.s["WC3Poc_PrizeConfirm"](0, 0)

    def test_preview_has_no_economic_effect_and_exact_seizure_only_once(self):
        self.preview()
        self.assertTrue(any("1 lot of Sailcloth" in message for message in self.messages))
        self.assertFalse(any("-prize" in message for message in self.messages))
        self.assertEqual(self.awards, [])
        self.assertEqual(self.s["WC3PocPrivateer"][0], 1)
        self.commit()
        self.commit()
        self.assertEqual(self.lots, [(0, 4, 0, 0)])
        self.assertEqual(self.awards, [1])
        self.assertEqual(self.s["WC3PocCargoUsed"][0], 1)
        self.assertEqual(self.s["WC3PocCarrier"][0], "escort")
        self.assertTrue(self.s["WC3PocPatrolCleared"][1])
        self.assertEqual(self.s["WC3PocPrivateer"][0], 2)

    def test_stale_war_authority_never_falls_back_to_a_new_kind(self):
        self.preview()
        self.s["WC3PocCoastalWar"][1] = 0
        self.commit()
        self.assertEqual(self.lots, [])
        self.assertEqual(self.awards, [])
        self.assertEqual(self.s["WC3PocPatrolPort"][0], 1)
        self.assertFalse(self.s["WC3PocPatrolCleared"][1])

    def test_expired_or_reissued_letter_invalidates_existing_preview(self):
        for field, value in (("expiry", 12), ("serial", 2)):
            with self.subTest(field=field):
                self.setUp()
                self.preview()
                if field == "expiry":
                    self.s["WC3PocCouncilRounds"] = value
                else:
                    self.s["WC3PocLetterSerial"][0] = value
                self.commit()
                self.assertFalse(self.lots)
                self.assertFalse(self.costs)
                self.assertEqual(self.s["WC3PocPrivateer"][0], 1)
                self.assertEqual(self.s["WC3PocPatrolPort"][0], 1)

    def test_raid_pressure_compounds_is_bounded_and_patrols_reduce_it(self):
        g = self.s
        g["WC3PocCouncilRounds"] = 40
        for i, until in enumerate((44, 47, 50, 50)):
            g["WC3Poc_PiracyRecord"](i, i, 1, 3)
            self.assertEqual(g["WC3PocPiracyRiskUntil"][1], until)
        g["WC3Poc_PoliticalTradeOpen"] = lambda *_: False
        self.assertFalse(g["WC3Poc_PiracySuppress"](0, 1))
        g["WC3Poc_PoliticalTradeOpen"] = lambda *_: True
        self.assertTrue(g["WC3Poc_PiracySuppress"](8, 1))
        self.assertEqual(g["WC3PocPiracyRiskUntil"][1], 47)
        self.assertEqual(g["WC3PocPirateBanUntil"][1], 48)
        g["WC3PocCouncilRounds"] = 47
        self.assertFalse(g["WC3Poc_PiracySuppress"](8, 1))

    def test_letter_issue_binds_target_once_only_and_respects_expiry(self):
        issue, valid = self.s["WC3Poc_LetterIssue"], self.s["WC3Poc_LetterValid"]
        g = self.s
        g["WC3PocPrivateer"][0] = 0
        g["WC3PocFactionSeat"][1] = 5
        g["WC3PocFactionName"][2] = "Rival"
        issue(0, 0, 5)
        self.assertFalse(self.costs)
        g["WC3PocPoliticalOwner"][5] = 1
        g["WC3Poc_PoliticalTradeOpen"] = lambda p, port: False
        issue(0, 0, 5)
        self.assertFalse(self.costs)
        self.assertEqual(g["WC3PocPrivateer"][0], 0)
        self.assertEqual(g["WC3PocLetterSerial"][0], 1)
        g["WC3Poc_PoliticalTradeOpen"] = lambda p, port: True
        issue(0, 0, 5)
        self.assertEqual(self.costs, [(0, 35, 0)])
        self.assertEqual(g["WC3PocLetterSerial"][0], 2)
        self.assertEqual(g["WC3PocLetterExpires"][0], 12)
        self.assertTrue(valid(0, 2))
        g["WC3PocCouncilRounds"] = 12
        self.assertFalse(valid(0, 2))
        issue(0, 0, 5)
        self.assertEqual(len(self.costs), 1)

    def test_named_target_and_mutual_war_required_at_execution(self):
        valid = self.s["WC3Poc_LetterValid"]
        self.assertTrue(valid(0, 2))
        self.assertFalse(valid(0, 3))
        self.s["WC3PocCoastalWar"][2] = 0
        self.assertFalse(valid(0, 2))

    def test_changed_capacity_and_target_distance_reject(self):
        self.preview()
        self.s["WC3PocCargoUsed"][0] = 12
        self.commit()
        self.assertEqual(self.lots, [])
        self.s["WC3PocCargoUsed"][0] = 0
        self.preview()
        self.place["raider"] = 1024.0
        self.commit()
        self.assertEqual(self.lots, [])
        self.assertEqual(self.s["WC3PocPrivateer"][0], 1)

    def test_release_never_creates_cargo_or_a_victory(self):
        self.preview(2)
        self.commit()
        self.commit()
        self.assertEqual(self.s["WC3PocPortRespect"][1], 2)
        self.assertEqual(self.awards, [])
        self.assertEqual(self.lots, [])


    def test_needs_new_preview_after_nonfull_hold_or_target_condition_changes(self):
        self.preview()
        self.s["WC3PocCargoUsed"][0] = 1
        self.s["WC3PocCarrier"][0] = "escort"
        self.commit()
        self.assertFalse(self.lots)
        self.assertEqual(self.s["WC3PocPrivateer"][0], 1)
        self.preview()
        self.hitpoints["raider"] -= 1
        self.commit()
        self.assertFalse(self.lots)
        self.assertIsNone(self.s["WC3PocPrizePreviewShip"][0])
        self.assertIsNone(self.s["WC3PocPrizePreviewCarrier"][0])
        self.preview()
        self.commit()
        self.assertEqual(self.lots, [(0, 4, 0, 0)])

    def test_flotilla_screen_is_not_a_loot_encounter(self):
        self.s["WC3PocPatrolCampaign"][0] = 2
        self.preview()
        self.commit()
        self.assertEqual(self.lots, [])
        self.assertEqual(self.s["WC3PocPrivateer"][0], 1)

    def test_illicit_prize_consumes_stock_once_without_legitimate_credit(self):
        self.s["WC3PocPatrolPort"][0] = 5
        self.s["WC3PocPoliticalOwner"][5] = 2
        self.s["WC3PocAllegiance"][0] = 0
        self.s["WC3PocPatrolRaid"][0] = True
        self.s["WC3PocMarketOffer"][84] = 1
        self.s["WC3PocPortRespect"][5] = 8
        self.preview()
        self.assertFalse(self.lots)
        self.s["WC3PocMarketOffer"][84] = 0
        self.commit()
        self.assertFalse(self.lots)
        self.s["WC3PocMarketOffer"][84] = 1
        self.preview()
        self.commit()
        self.commit()
        self.assertEqual(self.lots, [(0, 4, 0, 0)])
        self.assertFalse(self.awards)
        self.assertEqual(self.s["WC3PocMarketOffer"][84], 0)
        self.assertEqual(self.s["WC3PocPortRespect"][5], 5)
        self.assertEqual(self.s["WC3PocPirateInfamy"][0], 3)
        self.assertEqual(self.s["WC3PocPirateBanUntil"][5], 12)
        self.assertEqual(self.s["WC3PocPiracyRiskUntil"][5], 8)
        self.assertTrue(self.s["WC3PocPirateRaidSpent"][5])
        self.assertEqual(self.s["WC3PocPiratePrizeCases"][0],1)
        self.assertEqual(self.s["WC3PocPiratePrizeProceeds"][0],0)

    def test_capture_registers_exact_hull_without_removing_or_healing_it(self):
        self.preview(3)
        self.assertEqual(self.costs, [])
        self.assertEqual(self.owners["raider"], 12)
        self.commit()
        self.commit()
        self.assertEqual(self.registered, [(0, 2, "raider", 2)])
        self.assertEqual(self.costs, [(0, 95, 12)])
        self.assertEqual(self.owners["raider"], 0)
        self.assertEqual(self.hitpoints["raider"], 150.0)
        self.assertEqual(self.removed, [])
        self.assertTrue(self.s["WC3PocPatrolCleared"][1])
        self.assertEqual(self.s["WC3PocPrivateer"][0], 2)
        self.assertEqual(self.awards, [])
        self.assertEqual(self.lots, [])

    def test_registry_change_or_empty_purse_cannot_take_hull(self):
        self.preview(3)
        self.slot = 3
        self.commit()
        self.assertEqual(self.costs, [])
        self.assertEqual(self.owners["raider"], 12)
        self.assertEqual(self.s["WC3PocPatrolPort"][0], 1)
        self.preview(3)
        self.funds = False
        self.commit()
        self.assertEqual(self.registered, [])
        self.assertEqual(self.owners["raider"], 12)
        self.assertEqual(self.s["WC3PocPatrolPort"][0], 1)

    def test_owner_transfer_failure_refunds_and_leaves_sortie(self):
        self.preview(3)
        self.s["SetUnitOwner"] = lambda *_: None
        self.commit()
        self.assertEqual(self.costs, [(0, 95, 12), (0, -95, -12)])
        self.assertEqual(self.registered, [])
        self.assertEqual(self.s["WC3PocPatrolRaider"][0], "raider")

    def test_broker_changes_invalidate_preview_and_detention_spends_the_commission(self):
        self.preview(4)
        self.broker = 4
        self.commit()
        self.assertEqual(self.s["WC3PocCaptiveBroker"][0], 0)
        self.assertEqual(self.s["WC3PocPatrolRaider"][0], "raider")
        self.broker = 3
        self.preview(4)
        self.commit()
        self.assertEqual(self.s["WC3PocCaptiveEscort"][0], "escort")
        self.assertEqual(self.s["WC3PocPrivateer"][0], 2)
        self.assertEqual(self.s["WC3PocPatrolRaider"][0], None)
        self.assertEqual(self.costs, [])

    def test_ransom_checks_trust_ship_port_and_pays_only_once(self):
        self.preview(4)
        self.commit()
        resolve = self.s["WC3Poc_CaptiveResolve"]
        self.escort_port = 4
        resolve(0, 0, 1)
        self.escort_port = None
        resolve(0, 0, 2)
        self.assertEqual(self.costs, [])
        self.s["WC3PocPortRespect"][3] = 5
        self.s["WC3PocFactionWarChest"][2] = 2
        resolve(0, 0, 2)
        self.assertEqual(self.costs, [])
        self.s["WC3PocFactionWarChest"][2] = 5
        resolve(0, 0, 2)
        resolve(0, 0, 2)
        self.assertEqual(self.costs, [(0, -75, 0)])
        self.assertEqual(self.s["WC3PocFactionWarChest"][2], 2)
        self.assertEqual(self.s["WC3PocPiratePrizeProceeds"][0],0)

    def test_lost_escort_and_expiration_prevent_payment(self):
        for expire in (False, True):
            with self.subTest(expire=expire):
                self.setUp()
                self.preview(4)
                self.commit()
                if expire:
                    self.s["WC3PocCouncilRounds"] = self.s["WC3PocCaptiveUntil"][0]
                else:
                    self.owners["escort"] = 1
                self.s["WC3Poc_CaptiveTick"]()
                self.s["WC3Poc_CaptiveResolve"](0, 0, 1)
                self.assertEqual(self.s["WC3PocCaptiveBroker"][0], 0)
                self.assertEqual(self.costs, [])

    def test_conquered_source_cannot_pay_but_parole_remains(self):
        self.preview(4)
        self.commit()
        self.s["WC3PocPoliticalOwner"][1] = 1
        self.s["WC3Poc_CaptiveResolve"](0, 0, 1)
        self.assertEqual(self.costs, [])
        self.s["WC3Poc_CaptiveResolve"](0, 0, 0)
        self.assertEqual(self.s["WC3PocCaptiveBroker"][0], 0)
        self.assertEqual(self.s["WC3PocPortRespect"][3], 2)

    def test_reward_depends_on_exact_local_live_patrol_authority(self):
        for obstacle in ("expiry", "peace", "reissued", "displaced", "personal ban"):
            with self.subTest(obstacle=obstacle):
                self.setUp()
                g=self.s
                if obstacle == "expiry":
                    g["WC3PocCouncilRounds"]=12
                elif obstacle == "peace":
                    g["WC3PocCoastalWar"][1]=0
                elif obstacle == "reissued":
                    g["WC3PocLetterSerial"][0]=2
                elif obstacle == "displaced":
                    self.escort_port=3
                else:
                    g["WC3PocPirateBanUntil"][1]=5
                g["WC3Poc_ShipDeath"]()
                self.assertEqual((self.costs,self.awards),([],[]))
                self.assertFalse(g["WC3PocPatrolCleared"][1])
                self.assertEqual(g["WC3PocPatrolPort"][0],0)

        self.setUp()
        g=self.s
        g["WC3Poc_ShipDeath"]()
        g["WC3Poc_ShipDeath"]()
        self.assertEqual(self.costs,[(0,-85,0),(0,-60,0)])
        self.assertEqual(self.awards,[1])
        self.assertEqual(g["WC3PocPrivateer"][0],2)

    def test_illicit_ransom_realizes_proceeds_only_after_payment(self):
        g=self.s
        self.preview(4)
        self.commit()
        g["WC3PocCaptiveAuthority"][0]=3
        settle=g["WC3Poc_CaptiveResolve"]
        self.funds=False
        settle(0,0,1)
        self.assertEqual(g["WC3PocPiratePrizeProceeds"][0],0)
        self.funds=True
        settle(0,0,1)
        settle(0,0,1)
        self.assertEqual(g["WC3PocPiratePrizeProceeds"][0],45)


    def test_public_watch_settlement_has_no_prizes_or_duplicate_bounty(self):
        g = self.s
        g["WC3PocCoastalWar"][1] = 0
        g["WC3PocPatrolAuthority"][0] = 1
        g["WC3PocSteward"][1] = 1
        g["WC3PocPiracyRiskUntil"][1] = 12
        g["WC3PocPatrolPublicWatch"][0] = True
        g["WC3PocPatrolCleared"][1] = True
        self.assertTrue(g["WC3Poc_PublicWatchReady"](0,0,1))
        for action in (1,2,3,4):
            self.assertFalse(g["WC3Poc_PrizeReady"](0,0,action))
        g["WC3Poc_ShipDeath"]()
        g["WC3Poc_ShipDeath"]()
        self.assertEqual(g["WC3PocPiracyRiskUntil"][1],9)
        self.assertEqual(self.costs,[])
        self.assertEqual(self.awards,[])
        self.assertEqual(g["WC3PocPortRespect"][1],0)

    def test_public_watch_loses_credit_if_customs_changes(self):
        g = self.s
        g["WC3PocCoastalWar"][1] = 0
        g["WC3PocPatrolAuthority"][0] = 1
        g["WC3PocSteward"][1] = 1
        g["WC3PocPiracyRiskUntil"][1] = 12
        g["WC3PocPatrolPublicWatch"][0] = True
        g["WC3PocPoliticalOwner"][1] = 3
        g["WC3Poc_ShipDeath"]()
        self.assertEqual(g["WC3PocPiracyRiskUntil"][1],12)
        self.assertEqual(self.costs,[])
        self.assertEqual(self.awards,[])
