from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/deeds.j"


class DeedTests(unittest.TestCase):
    def setUp(self):
        self.messages = []
        self.balance, self.palaces = 4999, 5
        self.s = dict(
            WC3PocDeedDone=defaultdict(bool), WC3PocDeedRound=defaultdict(int),
            WC3PocCouncilRounds=14, GetPlayerId=int, Player=int,
            MAP_CONTROL_USER=0, PLAYER_SLOT_STATE_PLAYING=1, PLAYER_STATE_RESOURCE_LUMBER=2,
            GetPlayerController=lambda p: 0 if p < 3 else 1, GetPlayerSlotState=lambda p: 1,
            GetOwningPlayer=lambda unit: 0, GetTriggerUnit=lambda: "residence",
            GetTriggerPlayer=lambda: 0, IsPlayerAlly=lambda a, b: a == 1 and b == 0,
            YDWECountLivingPlayerUnitsOfTypeIdNull=lambda rawcode, p: self.palaces,
            GetPlayerState=lambda p, resource: self.balance if resource == 2 else 9999,
            WC3Poc_Say=lambda p, msg: self.messages.append((p, msg)), I2S=str,
        )
        run_functions(self.s, [(SRC, "WC3Poc_" + name) for name in
                               ("DeedTitle", "DeedRecord", "DragonDeed", "PalaceDeed", "TreasuryDeed", "DeedRead", "DeedChat")])

    def test_palaces_credit_only_ruler_and_ally_once(self):
        event = self.s["WC3Poc_PalaceDeed"]
        event()
        self.assertEqual(self.messages, [])
        self.palaces = 6
        event()
        self.s["WC3PocCouncilRounds"] = 15
        self.palaces = 7
        event()
        self.assertEqual([p for p, _ in self.messages], [0, 1])
        self.assertEqual(self.s["WC3PocDeedRound"][2], 14)
        self.assertFalse(self.s["WC3PocDeedDone"][10])

    def test_wealth_uses_original_gold_threshold_once(self):
        event = self.s["WC3Poc_TreasuryDeed"]
        event()
        self.assertEqual(self.messages, [])
        self.balance = 5000
        event()
        self.balance = 5100
        event()
        self.assertEqual(len(self.messages), 1)
        self.assertEqual(self.balance, 5100)
        self.assertTrue(self.s["WC3PocDeedDone"][3])

    def test_dragon_is_cooperative_and_players_can_read_all_deeds(self):
        self.s["WC3Poc_DragonDeed"]()
        self.s["WC3Poc_DragonDeed"]()
        self.assertEqual([p for p, _ in self.messages], [0, 1, 2])
        self.messages.clear()
        self.s["WC3Poc_DeedChat"]()
        self.assertTrue(all(p == 0 for p, _ in self.messages))
        self.assertEqual(len(self.messages), 3)
        self.assertIn("council round 14", self.messages[0][1])
        self.assertIn("not yet achieved", self.messages[1][1])

    def test_only_legacy_goal_actions_are_rebound(self):
        text = SRC.read_text()
        expected = ("SHENGLITIAOJIAN1", "SHENGLITOAOJIAN2", "SHENGLITOAOJIAN3")
        self.assertEqual(text.count("TriggerClearActions("), len(expected))
        self.assertTrue(all(f"TriggerClearActions(gg_trg_{trigger})" in text for trigger in expected))
        for forbidden in ("CustomVictoryBJ", "CustomDefeatBJ", "PauseGame", "SetPlayerState"):
            self.assertNotIn(forbidden, text)

    def test_country_commendations_use_exact_completed_branch_and_cannot_redeem_twice(self):
        s=self.s
        rows={
            "OriginalRank":{0:5,2:5,4:5},
            "StoryGateKind":{1:14,2:14,3:14},
            "StoryGateValue":{1:7,2:10,3:11},
            "StoryResult":{1:3,514:4,1027:7},
            "StoryDestination":{3:2,4:11,7:8},
            "ShipSelected":{2:17,4:33}, "Ship":{17:"escort",33:"provision"}, "ShipClass":{17:2,33:3},
            "ShipVariant":{33:4}, "ShipMerchantFit":{}, "BranchStudyDone":{},
            "DispatchActive":{}, "DispatchCarrier":{},
            "ShipRigged":{}, "ShipBraced":{}, "MarketOffer":{33:1}, "OfferCap":{33:3},
            "CountryCommendation":{}, "CountryBondReady":{},
        }
        s.update({f"WC3Poc{k}":defaultdict(int,v) for k,v in rows.items()})
        s.update({f"WC3Poc{k}":defaultdict(int,v) for k,v in {
            "Allegiance":{0:1}, "FactionSeat":{1:1}, "FactionSupplyReserve":{1:2},
            "PoliticalOwner":{1:1,3:2}, "CoastalWar":{1:2,2:1}, "FactionCampaignGoal":{1:3}, "PoliticalPressure":{},
        }.items()})
        closed = set()
        alliance, locations, assigned = {7,10,11}, {0:2,2:11,4:8}, [True]
        owners={0:7,2:10,4:11}
        hp, armor, life = {"escort": 500}, {"escort": 2.0}, {"escort": 300.0, "provision": 400.0}
        berth, owner, funds, cost_calls, updated = [8], [4], [False], [], []
        def pay(player, gold, lumber):
            cost_calls.append((player, gold, lumber))
            return funds[0]
        s.update(WC3PocStoryCount=3, WC3Poc_PoliticalTradeOpen=lambda p,port: port not in closed,
                 IsPlayerAlly=lambda a,b: ((owners.get(a)==b and b in alliance) or (owners.get(b)==a and a in alliance)),
                 WC3Poc_LocalPort=lambda p: locations[p], GetUnitTypeId=lambda u: 1,
                 GetOwningPlayer=lambda u: 2 if u=="escort" else owner[0], GetWidgetLife=life.__getitem__,
                 BlzGetUnitMaxHP=hp.__getitem__, BlzSetUnitMaxHP=hp.__setitem__,
                 BlzGetUnitArmor=armor.__getitem__, BlzSetUnitArmor=armor.__setitem__,
                 IsUnitHidden=lambda u: False, IsUnitLoaded=lambda u: False,
                 WC3Poc_FindPortMatching=lambda p,u,port: port if u=="escort" else berth[0],
                 WC3Poc_StoryCost=pay, WC3Poc_VeteranUpdate=updated.append,
                 WC3Poc_ShipAssigned=lambda *args: assigned[0],
                 WC3Poc_InstallRig=lambda key: s["WC3PocShipRigged"].__setitem__(key, True))
        run_functions(s, [(SRC.with_name("country_identity.j"),"WC3Poc_"+n) for n in ("OriginalSponsor","SponsorAudience")]+
                         [(SRC,"WC3Poc_"+n) for n in ("CountryCommendationPort","CountryCommendation")] +
                         [(SRC.with_name("naval.j"),"WC3Poc_"+n) for n in ("InstallBracing","InstallDeepHold")] +
                         [(SRC.with_name("company.j"),"WC3Poc_CompanySupplySeat")] +
                         [(SRC.with_name("politics.j"),"WC3Poc_"+n) for n in ("WarObjective","CampaignSupply")])
        claim=s["WC3Poc_CountryCommendation"]
        s["WC3PocOriginalRank"][0]=4
        self.assertFalse(claim(0,0))
        s["WC3PocOriginalRank"][0]=5
        locations[0]=1
        self.assertFalse(claim(0,0))
        locations[0]=2
        s["WC3PocMarketOffer"][33]=2
        self.assertFalse(claim(0,0))
        s["WC3PocMarketOffer"][33]=1
        self.assertTrue(claim(0,0))
        self.assertFalse(claim(0,0))
        self.assertEqual(s["WC3PocMarketOffer"][33],3)
        self.assertFalse(claim(0,1))  # Market claim uses the same one-time commendation.

        s["WC3PocCountryCommendation"][0] = False  # Independent choice fixture.
        self.assertFalse(claim(0,1))  # Reserve cannot accept both lots.
        s["WC3PocFactionSupplyReserve"][1] = 1
        s["WC3PocAllegiance"][0] = 2
        self.assertFalse(claim(0,1))
        s["WC3PocAllegiance"][0] = 1
        closed.add(1)
        self.assertFalse(claim(0,1))
        closed.clear()
        s["WC3PocPoliticalOwner"][3] = 1
        self.assertFalse(claim(0,1))
        s["WC3PocPoliticalOwner"][3] = 2
        self.assertFalse(claim(2,1))
        self.assertTrue(claim(0,1))
        self.assertEqual(s["WC3PocFactionSupplyReserve"][1],3)
        self.assertEqual(s["WC3PocMarketOffer"][33],3)
        for _ in range(3):
            self.assertTrue(s["WC3Poc_CampaignSupply"](1))
        self.assertFalse(s["WC3Poc_CampaignSupply"](1))  # Guangzhou's public stock is empty.
        self.assertEqual(s["WC3PocMarketOffer"][33],3)
        self.assertFalse(claim(0,0))
        self.assertFalse(claim(0,1))

        self.assertFalse(claim(2,0))
        assigned[0]=False
        self.assertTrue(claim(2,0))
        self.assertTrue(s["WC3PocShipRigged"][17])
        self.assertFalse(claim(2,0))
        alliance.remove(11)
        self.assertFalse(claim(4,0))
        alliance.add(11)
        s["WC3PocStoryResult"][1027]=-1
        self.assertFalse(claim(4,0))
        s["WC3PocStoryResult"][1027]=7
        self.assertTrue(claim(4,0))
        self.assertTrue(s["WC3PocCountryBondReady"][4])
        s["WC3PocCountryBondReady"][4]=False
        self.assertFalse(claim(4,0))

        # Fresh independent Ryukyu choice on the same damaged, already rigged ship.
        s["WC3PocCountryCommendation"][2] = False
        self.assertFalse(claim(0,2))
        self.assertFalse(claim(2,0))  # Already rigged; does not spend the claim.
        self.assertFalse(s["WC3PocCountryCommendation"][2])
        assigned[0] = True
        self.assertFalse(claim(2,2))
        assigned[0] = False
        alliance.remove(10)
        self.assertFalse(claim(2,2))
        alliance.add(10)
        self.assertTrue(claim(2,2))
        self.assertEqual((hp["escort"], armor["escort"], life["escort"]), (650, 3.5, 300.0))
        self.assertTrue(s["WC3PocShipBraced"][17])
        self.assertFalse(claim(2,2))
        self.assertEqual(hp["escort"], 650)

        # Fresh Manila fixture, using the Haojing commission branch.
        s["WC3PocCountryCommendation"][4] = False
        s["WC3PocStoryResult"][1027] = 6
        s["WC3PocStoryDestination"][6] = 9
        self.assertFalse(claim(4,3))  # The workshop is not yet researched.
        s["WC3PocBranchStudyDone"][133] = True
        locations[4] = 9
        self.assertFalse(claim(4,3))  # Refits remain in Manila.
        locations[4] = 8
        closed.add(8)
        self.assertFalse(claim(4,3))
        closed.clear()
        owner[0] = 1
        self.assertFalse(claim(4,3))
        owner[0] = 4
        berth[0] = 9
        self.assertFalse(claim(4,3))
        berth[0] = 8
        s["WC3PocShipVariant"][33] = 0
        self.assertFalse(claim(4,3))
        s["WC3PocShipVariant"][33] = 4
        s["WC3PocDispatchActive"][4] = 1
        s["WC3PocDispatchCarrier"][4] = "provision"
        self.assertFalse(claim(4,3))
        s["WC3PocDispatchActive"][4] = 0
        s["WC3PocShipMerchantFit"][33] = 2
        self.assertFalse(claim(4,3))  # Do not replace a permanent packet rig.
        s["WC3PocShipMerchantFit"][33] = 0
        self.assertEqual(cost_calls, [])
        self.assertFalse(claim(4,3))  # Insufficient funds, eligible on retry.
        self.assertEqual(s["WC3PocShipMerchantFit"][33], 0)
        self.assertFalse(s["WC3PocCountryCommendation"][4])
        funds[0] = True
        self.assertTrue(claim(4,3))
        self.assertEqual(cost_calls, [(4,97,17),(4,97,17)])
        self.assertEqual(updated, [33])
        self.assertEqual(s["WC3PocShipMerchantFit"][33], 1)
        self.assertFalse(s["WC3PocCountryBondReady"][4])
        self.assertFalse(claim(4,3))
        locations[4] = 9
        self.assertFalse(claim(4,0))
