from collections import defaultdict
from pathlib import Path
import unittest

from jass_subset import run_functions

SRC = Path(__file__).resolve().parents[1] / "src" / "company.j"


class CompanyTransferTests(unittest.TestCase):
    def test_exact_company_loses_old_modifiers_immediately_and_cannot_reacquire(self):
        roster = defaultdict(lambda: None, {9: "neighbor", 10: "outgoing", 18: "other owner's company"})
        changed = ["ordinary"]
        former = [1]
        owner = defaultdict(lambda: 2)
        speed, armor, damage = {}, {}, {}
        rations = {9: 10, 10: 8, 18: 6}
        kit = {9: 1, 10: 2, 18: 2}
        service = {9: True, 10: True, 18: True}
        env = dict(
            GetTriggerUnit=lambda: changed[0], GetChangingUnitPrevOwner=lambda: former[0],
            GetPlayerId=int, GetOwningPlayer=owner.__getitem__,
            GetUnitTypeId=lambda _: 1, GetWidgetLife=lambda _: 100.0,
            WC3PocCompanyUnit=roster, WC3PocCompanySpeed={10: 260.0},
            WC3PocCompanyLaunchArmor={10: 3.0}, WC3PocCompanyLaunchDamage={10: 28},
            WC3PocCompanyRations=rations, WC3PocCompanyFieldWork=service, WC3PocCompanyKit=kit,
            SetUnitMoveSpeed=speed.__setitem__, BlzSetUnitArmor=armor.__setitem__,
            BlzSetUnitBaseDamage=lambda u, n, _: damage.__setitem__(u, n))
        run_functions(env, [(SRC, "WC3Poc_" + n) for n in ("CompanyRelease", "CompanyOwnerChanged")])
        on_transfer = env["WC3Poc_CompanyOwnerChanged"]
        on_transfer()
        self.assertEqual(damage, {})
        changed[0] = "outgoing"
        on_transfer()
        self.assertEqual((speed, armor, damage),
                         ({"outgoing": 260.0}, {"outgoing": 3.0}, {"outgoing": 28}))
        self.assertIsNone(roster[10])
        self.assertEqual((rations[10], kit[10], service[10]), (0, 0, False))
        self.assertEqual((roster[9], rations[18], kit[9]), ("neighbor", 6, 1))
        former[0] = 2
        owner["outgoing"] = 1
        on_transfer()
        self.assertIsNone(roster[10])
        self.assertEqual(roster[18], "other owner's company")
        self.assertIn("call TriggerAddAction(transfers, function WC3Poc_CompanyOwnerChanged)", SRC.read_text())
