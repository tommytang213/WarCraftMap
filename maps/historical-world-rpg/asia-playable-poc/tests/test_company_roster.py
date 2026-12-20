from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path
import re
import unittest

from company_catalog import compile_companies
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

    def exercise(self, row):
        rendered = compile_companies(self.catalog, self.source, self.ports).decode()
        s = {"WC3PocCompanyOfferLast": 9}
        for field, index, value in re.findall(r"set (WC3PocCompanyOffer\w+)\[(\d+)\] = (.*)", rendered):
            s.setdefault(field, defaultdict(int))[int(index)] = json.loads(value)
        fields = ("CrewPort PortRespect CrewLandX CrewLandY CompanyRole CompanyVariant CompanySpeed "
                  "CompanyLaunchArmor CompanyLaunchDamage CompanyRations CompanyFieldWork CompanyKit OriginalRank ResearchStage")
        s.update({f"WC3Poc{k}": defaultdict(int) for k in fields.split()})
        s["WC3PocCrewPort"].update(enumerate(sorted(self.ports), 1))
        s["WC3PocCompanyUnit"] = defaultdict(lambda: None)
        sponsor_player = {7:0, 10:2, 11:4}[row["sponsor"]]
        i, port = sponsor_player, row["port"]
        slot = i * 8 + 1
        statements = []
        stats = {"armor": 4.0, "damage": 12, "speed": 280.0}
        current = {"port": port, "allied": True, "open": True, "research": True}
        s["WC3PocOriginalRank"][i] = row["rank"]
        s["WC3PocResearchStage"][i] = row["study"]
        s["WC3PocPortRespect"][i*32+port] = row["trust"]
        s.update(
            GetPlayerId=int, Player=int, GetUnitTypeId=lambda _:1, GetWidgetLife=lambda _:100,
            IsPlayerAlly=lambda *_:current["allied"], WC3Poc_Say=lambda *_:None, WC3PocCrewCount=4,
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
        run_functions(s, [(SRC / "country_identity.j","WC3Poc_" + n) for n in ("OriginalSponsor", "SponsorPetition")]
                      + [(SRC / "company.j","WC3Poc_" + n) for n in ("CompanyName", "CompanyHire")])
        hire = s["WC3Poc_CompanyHire"]
        for key in ("allied", "open", "research"):
            current[key] = False
            hire(i, row["id"])
            current[key] = True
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
