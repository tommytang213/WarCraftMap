from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src"


class GazetteRuntimeTests(unittest.TestCase):
    def test_timed_war_event_only_applies_once_and_reverts_when_peace_returns(self):
        fields = (
            "GazettePort GazetteGood GazetteEarliest GazetteCondition GazetteDuration GazetteAsk "
            "GazetteBid GazetteUntil GazettePerWar GazetteLastWar WarEpisode GazetteSeen GazetteAskNow GazetteBidNow GazetteTitle "
            "PoliticalOwner CivicLevel CoastalWar FreeFormerFaction"
        )
        s = {f"WC3Poc{name}": defaultdict(int) for name in fields.split()}
        announcements = []
        s.update(WC3PocGazetteCount=1, WC3PocCouncilRounds=4, WC3Poc_WorldAnnounce=announcements.append)
        for field, value in {
            "GazettePort": 1, "GazetteGood": 2, "GazetteEarliest": 4,
            "GazetteCondition": 3, "GazetteDuration": 5, "GazetteAsk": 3,
            "GazetteBid": 2, "GazetteTitle": "Wartime", "PoliticalOwner": 1,
        }.items():
            s[f"WC3Poc{field}"][1] = value
        run_functions(s, [(SRC / "gazette.j", f"WC3Poc_Gazette{op}") for op in ("Eligible", "Minute")])
        tick = s["WC3Poc_GazetteMinute"]
        tick()
        self.assertEqual(s["WC3PocGazetteAskNow"][18], 0)
        s["WC3PocCoastalWar"][1] = 2
        tick()
        tick()
        self.assertEqual(s["WC3PocGazetteAskNow"][18], 3)
        self.assertEqual(s["WC3PocGazetteBidNow"][18], 2)
        self.assertEqual(s["WC3PocGazetteUntil"][1], 9)
        s["WC3PocCoastalWar"][1] = 0
        tick()
        self.assertEqual(s["WC3PocGazetteAskNow"][18], 0)
        self.assertEqual(s["WC3PocGazetteBidNow"][18], 0)
        s["WC3PocCoastalWar"][1] = 2
        s["WC3PocCouncilRounds"] = 11
        tick()
        self.assertEqual(len(announcements), 1)
        self.assertEqual(s["WC3PocGazetteAskNow"][18], 0)

    def test_recurring_bulletin_uses_new_war_not_ownership_flip_or_stale_tick(self):
        fields = ("GazettePort GazetteGood GazetteEarliest GazetteCondition GazetteDuration GazetteAsk "
                  "GazetteBid GazetteUntil GazettePerWar GazetteLastWar WarEpisode GazetteSeen "
                  "GazetteAskNow GazetteBidNow GazetteTitle PoliticalOwner CoastalWar")
        s = {f"WC3Poc{name}": defaultdict(int) for name in fields.split()}
        announced = []
        s.update(WC3PocGazetteCount=1,WC3PocCouncilRounds=4,WC3Poc_WorldAnnounce=announced.append)
        for name,value in dict(GazettePort=5,GazetteGood=1,GazetteEarliest=4,GazetteCondition=3,
                               GazetteDuration=5,GazetteAsk=3,GazetteBid=3,GazettePerWar=True,
                               GazetteTitle="Rice barges").items():
            s[f"WC3Poc{name}"][1]=value
        s["WC3PocPoliticalOwner"][5]=1
        s["WC3PocCoastalWar"].update({1:2,2:1})
        s["WC3PocWarEpisode"].update({1:1,2:1})
        s["WC3PocGazetteAskNow"][81]=2  # Existing unrelated modifier.
        run_functions(s,[(SRC/"gazette.j",f"WC3Poc_Gazette{name}") for name in ("Eligible","Minute")])
        tick=s["WC3Poc_GazetteMinute"]
        tick()
        self.assertEqual(s["WC3PocGazetteAskNow"][81],5)
        s["WC3PocPoliticalOwner"][5]=2
        tick()
        self.assertEqual(len(announced),1)
        s["WC3PocCouncilRounds"]=9
        tick()
        tick()
        self.assertEqual(s["WC3PocGazetteAskNow"][81],2)
        self.assertEqual(len(announced),1)
        s["WC3PocWarEpisode"].update({1:2,2:2})
        tick()
        tick()
        self.assertEqual(len(announced),2)
        self.assertEqual(s["WC3PocGazetteAskNow"][81],5)
        s["WC3PocCoastalWar"][2]=0
        tick()
        self.assertEqual(s["WC3PocGazetteAskNow"][81],2)
