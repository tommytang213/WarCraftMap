from collections import defaultdict
from pathlib import Path
import unittest
from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src/country.j"

class CountryWritTests(unittest.TestCase):
    def setUp(self):
        self.ranks = defaultdict(int)
        self.spent = defaultdict(bool)
        self.allies = set()
        self.accounts = {0: 80, 2: 50, 4: 95}
        self.messages = []
        self.s = dict(WC3Poc_CoastalHonor=lambda *_:False, GetPlayerId=int, Player=int, WC3PocOriginalRank=self.ranks,
                      WC3PocSponsorWritSpent=self.spent,
                      IsPlayerAlly=lambda a,b:(a,b) in self.allies,
                      WC3Poc_Say=lambda p,m:self.messages.append((p,m)), WC3Poc_StoryCost=self.cost)
        run_functions(self.s, [(SRC.with_name("country_identity.j"), "WC3Poc_OriginalSponsor"),
                              *((SRC, "WC3Poc_"+n) for n in ("SponsorWritKind","SponsorRefitCost"))])

    def cost(self, p, gold, lumber):
        if gold > self.accounts[p] or lumber > 18:
            return False
        self.accounts[p] -= gold
        return True

    def test_distinct_fittings_and_no_second_award(self):
        for p,sponsor,kind,price in ((0,7,1,95),(2,10,2,65),(4,11,3,110)):
            self.allies.update({(p,sponsor),(sponsor,p)})
            self.ranks[p] = 2
            action = self.s["WC3Poc_SponsorRefitCost"]
            self.assertFalse(action(p, kind % 3+1, price, 0))
            self.assertFalse(action(p, kind, price, 19))
            self.assertFalse(self.spent[p])
            self.assertTrue(action(p, kind, price, 0))
            self.assertEqual(self.accounts[p], 0)
            self.assertTrue(self.spent[p])
            self.accounts[p] = price-15
            self.ranks[p] = 5
            self.assertFalse(action(p, kind, price, 0))

    def test_unearned_wrong_sponsor_or_defection_denies(self):
        kind = self.s["WC3Poc_SponsorWritKind"]
        self.allies.update({(0,7),(7,0),(2,7),(7,2)})
        self.assertEqual(kind(0), 0)
        self.ranks[0] = 1
        self.assertEqual(kind(0), 0)
        self.ranks[0] = self.ranks[2] = 2
        self.assertEqual(kind(2), 0)
        self.assertEqual(kind(0), 1)
        self.allies.remove((7,0))
        self.assertEqual(kind(0), 0)
        self.assertFalse(self.spent[0])
        self.ranks[6] = 5
        self.assertEqual(kind(6), 0)

    def test_freight_privilege_is_earned_and_committed_at_booking(self):
        from collections import defaultdict
        dispatch = SRC.with_name("dispatch.j")
        for field in ("DispatchFrom DispatchTo DispatchActive DispatchStudy DispatchCarrier DispatchClosed DispatchGood "
                      "DispatchLots Carrier Cargo DispatchDeadline DispatchRenewing DispatchRenewAfter PortName").split():
            self.s["WC3Poc"+field] = defaultdict(int)
        unavailable = set()
        self.s.update(WC3PocDispatchCount=3, WC3PocCouncilRounds=40,
                      WC3Poc_DispatchOffer=lambda _:True, WC3Poc_DispatchRenewable=lambda *_:False, WC3Poc_MarketPort=lambda _:1,
                      WC3Poc_PoliticalTradeOpen=lambda _,port:port not in unavailable, WC3Poc_HasIllicitPrefix=lambda *_:False,
                      GetUnitName=str, I2S=str)
        run_functions(self.s, [(SRC,"WC3Poc_SponsorDispatchKind"),(SRC,"WC3Poc_DispatchWindow"),
                               (dispatch,"WC3Poc_DispatchTerms"),(dispatch,"WC3Poc_DispatchBook"),(dispatch,"WC3Poc_DispatchStart")])
        self.s["WC3PocStoryResult"] = defaultdict(int)
        window = self.s["WC3Poc_DispatchWindow"]
        start = self.s["WC3Poc_DispatchStart"]
        for n, (p,sponsor,g) in enumerate(((0,7,1),(2,10,3),(4,11,5)),1):
            self.s["WC3PocDispatchFrom"][n] = 1
            self.s["WC3PocDispatchTo"][n] = 2
            self.s["WC3PocDispatchGood"][n] = g
            self.s["WC3PocDispatchLots"][n] = 1
            self.s["WC3PocPortName"][2] = "destination"
            self.s["WC3PocCarrier"][p] = "ship"
            self.s["WC3PocCargo"][p*16+g] = 1
            self.ranks[p] = 2
            self.allies.update({(p,sponsor), (sponsor,p)})
            self.assertEqual(window(p,g),12)
            self.ranks[p] = 3
            self.assertEqual(window(p,g),15)
            self.assertEqual(window(p,6),12)
            before = self.accounts[p]
            unavailable.add(2)
            start(p,p,n)
            self.assertEqual(self.accounts[p],before)
            self.assertEqual(self.s["WC3PocDispatchActive"][p],0)
            self.assertEqual(self.s["WC3PocDispatchDeadline"][p],0)
            unavailable.remove(2)
            start(p,p,n)
            self.assertEqual(self.accounts[p],before-10)
            self.assertEqual(self.s["WC3PocDispatchDeadline"][p],55)
            self.allies.remove((sponsor,p))
            self.assertEqual(window(p,g),12)
            self.assertEqual(self.s["WC3PocDispatchDeadline"][p],55)
            start(p,p,n)
            self.assertEqual(self.accounts[p],before-10)

    def test_covercloth_surety_is_personal_and_local(self):
        self.s.update(WC3PocDispatchGood={1: 4, 2: 4, 3: 4},
                      WC3PocDispatchFrom={1: 4, 2: 2, 3: 5}, WC3PocStoryResult=defaultdict(int))
        run_functions(self.s, [(SRC, "WC3Poc_SponsorDispatchKind"), (SRC, "WC3Poc_DispatchWindow"),
                               (SRC.with_name("dispatch.j"), "WC3Poc_DispatchTerms")])
        terms = self.s["WC3Poc_DispatchTerms"]
        self.assertEqual([terms(0, 0, n) for n in (1,2,3)], [12,12,12])
        self.s["WC3PocStoryResult"][216] = 432
        self.s["WC3PocStoryResult"][2 * 256 + 216] = 433
        self.assertEqual([terms(0, 0, n) for n in (1,2,3)], [14,12,12])
        self.assertEqual([terms(2, 2, n) for n in (1,2,3)], [12,14,12])
        self.assertEqual([terms(4, 4, n) for n in (1,2,3)], [12,12,12])

    def test_rank_four_works_warrant_keeps_prerequisites_and_debits_once(self):
        civic = SRC.with_name("civic.j")
        for field in ("SponsorWorksSpent Steward CivicLevel CivicGood CivicWorkName ResearchStage OfferCap MarketOffer GoodName TechTitle PortRepairUntil PoliticalPressure").split():
            self.s["WC3Poc"+field] = defaultdict(int)
        self.s.update(I2S=str, WC3PocCouncilRounds=10)
        run_functions(self.s, [(SRC,"WC3Poc_"+fn) for fn in
                               ("SponsorWorksKind","SponsorWorksPrice","SponsorWorksPay")] +
                              [(civic,"WC3Poc_CivicImprove")])
        works = self.s["WC3Poc_CivicImprove"]
        for p,sponsor,good,port in ((0,7,6,5),(2,10,4,6),(4,11,2,9)):
            self.accounts[p] = 39
            self.ranks[p] = 4
            self.allies.update({(p,sponsor),(sponsor,p)})
            self.s["WC3PocSteward"][port] = p+1
            self.s["WC3PocCivicGood"][port] = good
            self.s["WC3PocCivicWorkName"][port] = "works"
            self.s["WC3PocGoodName"][good] = "goods"
            self.s["WC3PocTechTitle"][1] = "school"
            self.assertEqual(self.s["WC3Poc_SponsorWorksPrice"](p,good,60),40)
            self.assertEqual(self.s["WC3Poc_SponsorWorksPrice"](p,1,60),60)
            works(p,port)  # Research hasn't happened.
            self.s["WC3PocResearchStage"][p] = 1
            works(p,port)  # 39 is short of 40.
            self.assertEqual((self.accounts[p],self.s["WC3PocCivicLevel"][port]),(39,0))
            self.assertFalse(self.s["WC3PocSponsorWorksSpent"][p])
            self.accounts[p] = 40
            current = self.s["WC3PocCouncilRounds"]
            self.s["WC3PocPortRepairUntil"][port] = current + 1
            works(p,port)
            self.s["WC3PocPortRepairUntil"][port] = current
            self.s["WC3PocPoliticalPressure"][port] = 5
            works(p,port)
            self.assertEqual((self.accounts[p],self.s["WC3PocCivicLevel"][port]),(40,0))
            self.assertFalse(self.s["WC3PocSponsorWorksSpent"][p])
            self.assertEqual((self.s["WC3PocOfferCap"][16*port+good],
                              self.s["WC3PocMarketOffer"][16*port+good]),(0,0))
            self.s["WC3PocPoliticalPressure"][port] = 0
            self.allies.remove((sponsor,p))
            works(p,port)
            self.assertFalse(self.s["WC3PocSponsorWorksSpent"][p])
            self.allies.add((sponsor,p))
            works(p,port)
            self.assertEqual((self.accounts[p],self.s["WC3PocCivicLevel"][port]),(0,1))
            self.assertTrue(self.s["WC3PocSponsorWorksSpent"][p])
            self.assertEqual(self.s["WC3PocOfferCap"][16*port+good],2)
            self.ranks[p] = 5
            self.assertEqual(self.s["WC3Poc_SponsorWorksPrice"](p,good,95),95)

    def test_rank_report_does_not_advertise_closed_or_other_captains_commissions(self):
        eligible = {0}
        results = defaultdict(int)
        g = dict(WC3PocStoryCount=3, WC3PocStoryGateKind={1:17,2:17,3:14},
                 WC3PocStoryGateValue={1:7,2:10,3:7}, WC3PocStoryPort={1:1,2:11,3:1},
                 WC3PocStoryResult=results, WC3PocCurrentStory=defaultdict(int),
                 WC3PocCurrentBranch=defaultdict(int), WC3PocPortName={1:"Guangzhou",11:"Nagasaki"},
                 WC3Poc_StoryIsOffered=lambda n,i:n==1 and i in eligible,
                 WC3Poc_Say=lambda p,m:self.messages.append((p,m)))
        run_functions(g, [(SRC.with_name("deeds.j"),"WC3Poc_RankCommissionRead")])
        report = g["WC3Poc_RankCommissionRead"]
        report(0,0,7,17,"Rank 1 commission")
        self.assertEqual(self.messages.pop(),(0,"Rank 1 commission | available at Guangzhou."))
        report(1,1,7,17,"Rank 1 commission")
        report(0,0,7,14,"Rank 5 commission")
        self.assertEqual(self.messages,[])
        eligible.clear()  # Losing sponsor eligibility must not hide an already committed order.
        g["WC3PocCurrentStory"][0] = 1
        g["WC3PocCurrentBranch"][0] = 2
        report(0,0,7,17,"Rank 1 commission")
        self.assertIn("underway", self.messages.pop()[1])
        for receipt, state in ((2,"completed"),(-1,"abandoned")):
            results[1] = receipt
            report(0,0,7,17,"Rank 1 commission")
            self.assertIn(state, self.messages.pop()[1])
            self.assertEqual(results[1],receipt)
        report(1,1,7,17,"Rank 1 commission")
        self.assertEqual(self.messages,[])
        self.assertEqual(g["WC3PocCurrentBranch"][0],2)

    def test_rank_five_audience_is_personal_and_sponsor_specific(self):
        ports = SRC.with_name("ports.j")
        self.s.update(WC3PocStoryGateKind={81:14,82:14,83:14},
                      WC3PocStoryGateValue={81:7,82:10,83:11},
                      WC3Poc_TownPetitionChoice=lambda *_:0, WC3Poc_StoryGateOpen=lambda _:False, WC3PocStoryPort={81:1,82:11,83:9},
                      WC3Poc_PoliticalTradeOpen=lambda *_:True)
        self.s.update(Player=int,GetOwningPlayer=lambda _:0,GetWidgetLife=lambda _:50.)
        run_functions(self.s, [(SRC.with_name("country_identity.j"),"WC3Poc_SponsorAudience"),
                              (SRC.with_name("country_identity.j"),"WC3Poc_SponsorPetition"),(ports,"WC3Poc_StoryPlayerGateOpen")])
        gate = self.s["WC3Poc_StoryPlayerGateOpen"]
        for i,sponsor,story in ((0,7,81),(2,10,82),(4,11,83)):
            self.ranks[i] = 4
            self.allies.update({(i,sponsor),(sponsor,i)})
            self.assertFalse(gate(story,i))
            self.ranks[i] = 5
            self.assertTrue(gate(story,i))
            port = self.s["WC3PocStoryPort"][story]
            self.s["WC3Poc_PoliticalTradeOpen"] = lambda _, where: where != port
            self.assertFalse(gate(story,i))
            self.s["WC3Poc_PoliticalTradeOpen"] = lambda *_:True
            self.assertFalse(gate(story,i+1))
            self.assertFalse(gate(81+(story-80)%3,i))
            self.allies.remove((sponsor,i))
            self.assertFalse(gate(story,i))
        self.assertFalse(gate(83,12))


    def test_earned_rank_one_petition_needs_the_current_bilateral_sponsor(self):
        self.s.update(WC3PocStoryGateKind={171:17,172:17,173:17},
                      WC3PocStoryGateValue={171:7,172:10,173:11},
                      WC3Poc_TownPetitionChoice=lambda *_:0, WC3Poc_StoryGateOpen=lambda _:False, WC3PocStoryPort={171:1,172:11,173:9},
                      WC3Poc_PoliticalTradeOpen=lambda *_:True,
                      GetOwningPlayer=lambda _:0,GetWidgetLife=lambda _:50.)
        identity = SRC.with_name("country_identity.j")
        run_functions(self.s, [(identity,"WC3Poc_SponsorAudience"),(identity,"WC3Poc_SponsorPetition"),
                               (SRC.with_name("ports.j"),"WC3Poc_StoryPlayerGateOpen")])
        gate = self.s["WC3Poc_StoryPlayerGateOpen"]
        for i,sponsor,story in ((0,7,171),(2,10,172),(4,11,173)):
            self.allies.update({(i,sponsor),(sponsor,i)})
            self.assertFalse(gate(story,i))  # Alliance alone is not a promotion.
            self.ranks[i] = 1
            self.assertTrue(gate(story,i))
            self.assertFalse(gate(171+(story-170)%3,i))
            self.assertFalse(gate(story,i+1))
            self.ranks[i] = 5
            self.assertTrue(gate(story,i))
            self.allies.remove((sponsor,i))
            self.assertFalse(gate(story,i))
        self.assertFalse(gate(173,12))
