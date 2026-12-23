from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path
import re
import unittest

from company_catalog import compile_companies
from institution_catalog import compile_institutions
from jass_subset import run_functions

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "src"


class CompanyRosterTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads((HERE / "scenario/company-roster.json").read_text())
        self.source = (SRC / "company.j").read_bytes()
        self.ports = {1, 2, 6, 8}

    def test_catalog_fails_closed_on_bad_id_sponsor_stats_or_location(self):
        self.assertIn(b"set WC3PocCompanyOfferLast = 9", compile_companies(self.catalog, self.source, self.ports))
        for key, value in (("id", 6), ("rank", True), ("sponsor", 8), ("port", 9), ("rations", 11), ("speed", 83), ("supportCost", 5), ("support", 11)):
            with self.subTest(key=key):
                c = deepcopy(self.catalog)
                c["companies"][0][key] = value
                with self.assertRaises(ValueError):
                    compile_companies(c, self.source, self.ports)

    def test_every_sponsor_company_has_live_gates_and_a_distinct_stat_and_cost(self):
        for row in self.catalog["companies"]:
            with self.subTest(offer=row["id"]):
                self.exercise(row)

    def test_coastal_studies_to_actual_front_supply_across_the_campaign(self):
        # Exercise the real price, study, recruit, and inland support code on one
        # captain's shared ledger. The only substitutes are the game engine
        # boundaries (time, travel, purses and unit handles).
        results = {}
        for row in self.catalog["companies"]:
            with self.subTest(offer=row["id"], year=row["year"]):
                results[row["id"]] = self.exercise(row, integrated=True)
        self.assertEqual(results, {4:(153,25,2,1.25), 5:(208,31,2,1.5),
                                   6:(382,54,3,2.0), 7:(316,50,3,2.25),
                                   8:(317,39,1,1.25), 9:(589,84,4,2.5)})

    def exercise(self, row, integrated=False):
        rendered = compile_companies(self.catalog, self.source, self.ports).decode()
        s = {"WC3PocCompanyOfferLast": 9}
        for field, index, value in re.findall(r"set (WC3PocCompanyOffer\w+)\[(\d+)\] = (.*)", rendered):
            s.setdefault(field, defaultdict(int))[int(index)] = json.loads(value)
        fields = ("CrewPort PortRespect CrewLandX CrewLandY CompanyRole CompanyVariant CompanySpeed "
                  "CompanyLaunchArmor CompanyLaunchDamage CompanyRations CompanyFieldWork CompanyKit ScoutReportAfter OriginalRank ResearchStage")
        s.update({f"WC3Poc{k}": defaultdict(int) for k in fields.split()})
        s["WC3PocCrewPort"].update(enumerate(sorted(self.ports), 1))
        s["WC3PocCompanyUnit"] = defaultdict(lambda: None)
        sponsor_player = {7:0, 10:2, 11:4}[row["sponsor"]]
        i, port = sponsor_player, row["port"]
        slot = i * 8 + 1
        statements = []
        notices = []
        stats = {"armor": 4.0, "damage": 12, "speed": 280.0}
        current = {"port": port, "allied": True, "open": True, "research": True}
        s["WC3PocOriginalRank"][i] = row["rank"]
        s["WC3PocResearchStage"][i] = row["study"]
        s["WC3PocPortRespect"][i*32+port] = row["trust"]
        s.update(
            WC3PocWorldLive=False, WC3Poc_CrewRecruitVisitor=lambda *_:None, GetPlayerId=int, Player=int, GetUnitTypeId=lambda _:1, GetWidgetLife=lambda _:100,
            IsPlayerAlly=lambda *_:current["allied"], WC3Poc_Say=lambda _, message:notices.append(message), WC3PocCrewCount=4,
            WC3Poc_LocalPort=lambda _:current["port"], WC3Poc_PoliticalTradeOpen=lambda *_:current["open"],
            WC3Poc_CrewAlive=lambda u, p:u is not None, WC3Poc_BranchStudyReady=lambda *_:current["research"],
            IsTerrainPathable=lambda *_:False, PATHING_TYPE_WALKABILITY=1, I2R=float, I2S=str,
            WC3Poc_StoryCost=lambda p,g,l:statements.append(("charge",p,g,l)) or True,
            CreateUnit=lambda *args:statements.append(("spawn",args[0])) or "unit",
            GetUnitMoveSpeed=lambda _:stats["speed"], BlzGetUnitArmor=lambda _:stats["armor"],
            BlzGetUnitBaseDamage=lambda *_:stats["damage"],
            SetUnitMoveSpeed=lambda _,value:stats.update(speed=value),
            BlzSetUnitArmor=lambda _,value:stats.update(armor=value),
            BlzSetUnitBaseDamage=lambda _, value, __: stats.update(damage=value),
            BlzSetUnitName=lambda _,name:statements.append(("name",name)), GetUnitName=str,
            WC3Poc_DoctrineLandApply=lambda *_:None, udg_Date=[row["year"]],
        )
        if integrated:
            return self.exercise_campaign_path(row, s, i, port, slot, current, stats)
        run_functions(s, [(SRC / "country_identity.j","WC3Poc_" + n) for n in ("OriginalSponsor", "SponsorPetition")]
                      + [(SRC / "company.j","WC3Poc_" + n) for n in ("CompanyName", "CompanyHire", "CompanyRelease")])
        hire = s["WC3Poc_CompanyHire"]
        for key in ("allied", "open", "research"):
            current[key] = False
            hire(i, row["id"])
            current[key] = True
        self.assertIn("muster officer", notices[-1])
        self.assertIn("at the school", notices[-1])
        self.assertNotIn("-company", notices[-1])
        self.assertNotIn("-civic", notices[-1])
        for field in ("OriginalRank", "ResearchStage"):
            s["WC3Poc"+field][i] -= 1
            hire(i, row["id"])
            s["WC3Poc"+field][i] += 1
        s["WC3PocPortRespect"][i*32+port] -= 1
        hire(i, row["id"])
        s["WC3PocPortRespect"][i*32+port] += 1
        self.assertEqual(statements, [])
        hire(i, row["id"])
        self.assertEqual(statements, [("charge", i, row["gold"], row["lumber"]),
                                      ("spawn", i), ("name", row["name"] + " 1")])
        self.assertEqual((s["WC3PocCompanyRole"][slot], s["WC3PocCompanyVariant"][slot],
                          s["WC3PocCompanyRations"][slot]), (row["role"], row["id"], row["rations"]))
        self.assertEqual(stats, {"speed":280.0+row["speed"], "armor":4.0+row["armor"], "damage":12+row["damage"]})
        self.assertEqual([s["WC3PocCompanySpeed"][slot], s["WC3PocCompanyLaunchArmor"][slot],
                          s["WC3PocCompanyLaunchDamage"][slot]],
                         [stats["speed"], stats["armor"], stats["damage"]])

    def exercise_campaign_path(self, row, s, i, port, slot, current, stats):
        def load_catalog(name):
            return json.loads((HERE / "scenario" / (name + ".json")).read_text())

        institutions = load_catalog("branch-research")
        by_id = {entry["id"]: entry for entry in institutions["institutions"]}
        school = next(entry for entry in by_id.values() if entry.get("company") == row["id"])
        script = compile_institutions(
            institutions, (SRC / "institutions.j").read_bytes(),
            {c["id"]: c for c in self.catalog["companies"]},
            load_catalog("dispatches")["licensed"]).decode()
        for field, index, value in re.findall(r"set (WC3PocBranchStudy\w+)\[(\d+)\] = (.*)", script):
            s.setdefault(field, defaultdict(int))[int(index)] = json.loads(value)
        chain = [school]
        while chain[-1]["requires"]:
            chain.append(by_id[chain[-1]["requires"]])
        chain.reverse()
        gold = row["gold"] + sum(step["gold"] for step in chain)
        timber = row["lumber"] + sum(step["lumber"] for step in chain)
        purses = {i:[gold,timber], (i+1)%12:[gold,timber]}
        debits = []
        def use_money(p, g, l):
            if purses[p][0] < g or purses[p][1] < l:
                return False
            purses[p][0] -= g
            purses[p][1] -= l
            debits.append((p,g,l))
            return True
        for step in chain:
            key = i * 32 + step["port"]
            s["WC3PocPortRespect"][key] = max(s["WC3PocPortRespect"][key], step["trust"])
        for field in ("Allegiance CoastalWar FactionCampaignGoal PoliticalOwner FrontStage "
                      "FrontSupportRound PoliticalSortieRound FrontSupportKey FrontSupportUnit "
                      "FrontPostX FrontPostY BranchStudyDone").split():
            s["WC3Poc"+field] = defaultdict(int)
        s["WC3PocBranchStudyCount"] = len(by_id)
        s["WC3PocAllegiance"][i] = 1
        s["WC3PocCoastalWar"].update({1:2,2:1})
        s["WC3PocFactionCampaignGoal"][1] = 3
        s["WC3PocPoliticalOwner"][3] = 2
        s["WC3PocFrontStage"][1] = 2
        position = [240.01, 0.0]
        s.update(WC3PocCouncilRounds=9, IMaxBJ=max, WC3Poc_StoryCost=use_money,
                 GetUnitX=lambda u:position[0], GetUnitY=lambda u:position[1],
                 IsUnitHidden=lambda u:False, IsUnitLoaded=lambda u:False,
                 GetOwningPlayer=lambda u:i)
        s["WC3Poc_BranchStudyLocalPrice"] = lambda p,n,y:s["WC3Poc_BranchStudyPrice"](n,y)
        s["WC3Poc_SchoolVisitReady"] = lambda *_: True  # Economy model; physical visit checked separately.
        run_functions(s, [(SRC / file, "WC3Poc_" + n) for file, names in (
            ("country_identity.j", "OriginalSponsor SponsorPetition"),
            ("institutions.j", "BranchStudyPrice BranchStudyBlock BranchStudyReady StudyBranch"),
            ("company.j", "CompanyName CompanyHire CompanyRelease RationBurn CompanyFrontSupport"),
            ("garrison.j", "OperatingCompany FrontSupportBonus"),
        ) for n in names.split()])
        hire, study = s["WC3Poc_CompanyHire"], s["WC3Poc_StudyBranch"]
        hire(i, row["id"])
        self.assertEqual(debits, [])
        s["udg_Date"][0] = school["year"] - 11
        study(i, school["port"], school["id"])
        self.assertEqual(debits, [])
        for step in chain:
            s["udg_Date"][0] = step["year"]
            study(i, step["port"], step["id"])
            study(i, step["port"], step["id"])
        self.assertEqual(debits, [(i,step["gold"],step["lumber"]) for step in chain])
        other = (i+1)%12
        self.assertFalse(s["WC3Poc_BranchStudyReady"](other, row["id"]))
        purses[i][1] -= 1
        before_purchase = purses[i].copy()
        hire(i, row["id"])
        self.assertIsNone(s["WC3PocCompanyUnit"][slot])
        self.assertEqual(purses[i], before_purchase)
        self.assertEqual(len(debits), len(chain))
        purses[i][1] += 1
        hire(i, row["id"])
        self.assertEqual(s["WC3PocCompanyVariant"][slot], row["id"])
        self.assertEqual(debits[-1], (i,row["gold"],row["lumber"]))
        self.assertEqual(purses, {i:[0,0], other:[gold,timber]})
        self.assertEqual(stats, {"speed":280.0+row["speed"], "armor":4.0+row["armor"],
                                 "damage":12+row["damage"]})

        support, bonus = s["WC3Poc_CompanyFrontSupport"], s["WC3Poc_FrontSupportBonus"]
        ration = s["WC3PocCompanyRations"]
        self.assertFalse(support(i, slot))
        self.assertEqual(ration[slot],row["rations"])
        position[0] = 240.0
        self.assertTrue(support(i, slot))
        self.assertFalse(support(i, slot))  # No second payment in a round.
        self.assertEqual(ration[slot], row["rations"] - row["supportCost"])
        self.assertEqual(bonus(1,3), 0.0)
        s["WC3PocCouncilRounds"] += 1
        actual = bonus(1,3)
        self.assertEqual(actual, row["support"] / 4)
        original = s["WC3PocCompanyUnit"][slot]
        s["WC3PocCompanyUnit"][slot] = "replacement"
        self.assertEqual(bonus(1,3), 0.0)
        s["WC3PocCompanyUnit"][slot] = original
        self.assertEqual(bonus(1,3), actual)
        s["WC3PocCouncilRounds"] += 1
        self.assertEqual(bonus(1,3), 0.0)
        return gold,timber,row["supportCost"],actual
