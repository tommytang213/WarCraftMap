from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "routes.j"


class LogbookTests(unittest.TestCase):
    def test_summary_and_companions_show_only_current_captains_state(self):
        fields = ("Ship ShipFreight ShipXP CompanyUnit CompanyRations DispatchActive "
                  "DispatchTitle DispatchDeadline ExploreCharted Steward CivicSavings PortName "
                  "FactionName PoliticalOwner PortRespect CivicLevel CrewUnit CrewTrust "
                  "CrewCoat CrewKit RelicAtCrew CargoUsed Allegiance ResearchStage MerchantScore "
                  "PirateInfamy CurrentStory CurrentBranch ExploreActive StoryTitle StoryDestination ExploreTitle")
        s = {f"WC3Poc{k}": defaultdict(int) for k in fields.split()}
        messages = []
        values = {
            "CrewUnit": {1: "Other", 9: "Mine"}, "CrewTrust": {1: 7, 9: 3},
            "CrewCoat": {9: 1}, "CrewKit": {9: 2}, "RelicAtCrew": {9: 5},
            "FactionName": {0: "Independent"}, "CargoUsed": {1: 7},
        }
        for field, mapping in values.items():
            s[f"WC3Poc{field}"].update(mapping)
        s.update(
            WC3Poc_HoldCapacity=lambda *_: 12, WC3PocCarrier=defaultdict(int),
            GetPlayerId=lambda p: p, I2S=str, R2I=int, WC3PocCrewCount=1,
            WC3PocPortCount=1, WC3PocCouncilRounds=11, PLAYER_STATE_RESOURCE_GOLD=1,
            PLAYER_STATE_RESOURCE_LUMBER=2, GetPlayerState=lambda p, g: {1: 180, 2: 24}[g],
            WC3Poc_Say=lambda p, message: messages.append((p, message)),
            GetOwningPlayer=lambda unit: {"Mine": 1, "Other": 0}.get(unit),
            GetUnitName=lambda u: u, GetWidgetLife=lambda _: 500,
            BlzGetUnitMaxHP=lambda _: 500, GetHeroLevel=lambda _: 2,
            WC3Poc_ExploreNextPort=lambda *_: 0,
        )
        run_functions(s, [(SRC, "WC3Poc_Logbook")])
        s["WC3Poc_Logbook"](1, 0)
        s["WC3Poc_Logbook"](1, 3)
        self.assertTrue(all(p == 1 for p, _ in messages))
        body = "\n".join(m for _, m in messages)
        self.assertIn("Gold 180 | lumber 24 | cargo 7 | hold limit 12", body)
        self.assertIn("Mine | level 2 | loyalty 3 | coat 1 | kit 2 | accessory #5", body)
        self.assertNotIn("Other", body)
        self.assertEqual(s["WC3PocCargoUsed"][1], 7)
        self.assertEqual(s["WC3PocCrewTrust"][9], 3)
