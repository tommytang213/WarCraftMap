from pathlib import Path
import unittest

from jass_subset import run_functions


SRC = Path(__file__).resolve().parents[1] / "src" / "landwatch.j"


class WatchRuntimeTests(unittest.TestCase):
    def test_distinct_port_bounties_and_threat_modifiers(self):
        namespace = {
            "BlzGetUnitMaxHP": lambda u: u["max_hp"],
            "BlzSetUnitMaxHP": lambda u, hp: u.update(max_hp=hp),
            "BlzGetUnitArmor": lambda u: u["armor"],
            "BlzSetUnitArmor": lambda u, arm: u.update(armor=arm),
            "SetWidgetLife": lambda u, hp: u.update(hp=hp),
            "I2R": float,
        }
        operations = ("Title", "Name", "Time", "Gold", "Trust", "Tune")
        run_functions(namespace, [(SRC, "WC3Poc_Watch" + op) for op in operations])
        titles, names = set(), set()
        for port, seconds, gold, trust, extra_hp, extra_armor in (
            (1, 90, 50, 2, 0, 0), (2, 75, 65, 2, 40, 0),
            (6, 45, 75, 3, 0, 1), (8, 110, 95, 3, 80, 2),
        ):
            with self.subTest(port=port):
                titles.add(namespace["WC3Poc_WatchTitle"](port))
                names.add(namespace["WC3Poc_WatchName"](port))
                self.assertEqual(namespace["WC3Poc_WatchTime"](port), seconds)
                self.assertEqual(namespace["WC3Poc_WatchGold"](port), gold)
                self.assertEqual(namespace["WC3Poc_WatchTrust"](port), trust)
                threat = {"max_hp": 100, "hp": 100, "armor": 1}
                namespace["WC3Poc_WatchTune"](threat, port)
                self.assertEqual(threat, dict(max_hp=100 + extra_hp,
                                              hp=100 + extra_hp, armor=1 + extra_armor))
        self.assertEqual(len(titles), 4)
        self.assertEqual(len(names), 4)
        for port in (0, 3, 4, 5, 7, 9, 10, 11):
            self.assertEqual(namespace["WC3Poc_WatchTime"](port), 0)
            self.assertEqual(namespace["WC3Poc_WatchGold"](port), 0)

    def test_preview_and_abandon_do_not_pay_or_restore_the_slot(self):
        notes, removed = [], []
        cmd = ["-watch preview 1"]
        ns = dict(GetTriggerPlayer=lambda: 0, GetPlayerId=int, GetEventPlayerChatString=lambda: cmd[0],
                  IMaxBJ=max, I2S=str, WC3Poc_Say=lambda p,m: notes.append((p,m)),
                  WC3Poc_WatchStart=lambda *_: self.fail("must not start"),
                  WC3Poc_CrewAlive=lambda u,p: u == "owned" and p == 0,
                  WC3Poc_FindPort=lambda *_: 2, WC3Poc_PoliticalTradeOpen=lambda *_: True,
                  WC3PocCompanyUnit={1: "owned"}, WC3PocCompanyRations={1: 0},
                  WC3PocWatchAttempts={2: 1}, WC3PocWatchPaid={2: False},
                  WC3PocWatchPort={0: 2}, WC3PocWatchSeconds={0: 45},
                  WC3PocWatchCaptain={0: "owned"}, WC3PocWatchThreat={0: "exact threat"},
                  GetWidgetLife=lambda _: 45.0, RemoveUnit=removed.append)
        run_functions(ns, [(SRC, "WC3Poc_Watch" + name) for name in
            ("Title", "Time", "Gold", "Trust", "End", "Preview", "Abandon", "Chat")])
        ns["WC3Poc_WatchChat"]()
        self.assertIn((0, "Attempts remaining here: 2. No attempt started."), notes)
        self.assertIn((0, "Your company needs rations before it can accept."), notes)
        self.assertEqual(ns["WC3PocWatchSeconds"][0], 45)
        cmd[0] = "-watch abandon"
        ns["WC3Poc_WatchChat"]()
        ns["WC3Poc_WatchChat"]()
        self.assertEqual(removed, ["exact threat"])
        self.assertEqual(ns["WC3PocWatchPort"][0], 0)
        self.assertEqual(ns["WC3PocWatchAttempts"], {2: 1})
        self.assertEqual(ns["WC3PocWatchPaid"], {2: False})

    def test_owner_change_cancels_exact_watch_even_if_company_returns_before_next_tick(self):
        from collections import defaultdict
        active = defaultdict(int,{0:1,1:2})
        registered = defaultdict(int,{0:"guard",1:"other"})
        owner = {"guard":0,"other":1,"legacy":0}
        current=["legacy"]
        ended=[]
        def end(i):
            active[i]=0
            ended.append(i)
        env = dict(Player=int, GetTriggerUnit=lambda:current[0], GetOwningPlayer=owner.__getitem__,
                   WC3PocWatchPort=active, WC3PocWatchCaptain=registered,
                   WC3Poc_WatchEnd=end, WC3Poc_Say=lambda *args:None)
        run_functions(env, [(Path(__file__).resolve().parents[1]/"src"/"landwatch.j","WC3Poc_WatchOwnerChanged")])
        changed=env["WC3Poc_WatchOwnerChanged"]
        changed()  # An old-map unit, even of the same class, is not the actor.
        current[0]="guard"; changed()
        owner["guard"]=1; changed()
        owner["guard"]=0; changed()  # Transferring back does not revive the order.
        self.assertEqual((ended,active[0],active[1]),([0],0,2))


    def test_original_and_expansion_units_cannot_both_settle_the_same_watch(self):
        from collections import defaultdict
        family = "WatchPort WatchThreat WatchCaptain WatchSeconds WatchPaid PortRespect CompanyUnit CompanyLaunchArmor CompanyLaunchDamage CompanyKit CompanyRole CompanyRations LandDrills"
        g = {"WC3Poc"+key: defaultdict(int) for key in family.split()}
        owner = {"legacy":0,"assigned":0,"peer":0,"hired-later":0}
        g.update(Player=int, GetPlayerId=int, GetOwningPlayer=lambda u:owner.get(u,-1),
                 WC3Poc_CrewAlive=lambda u,p: owner.get(u,-1)==p,
                 WC3Poc_FindPortMatching=lambda p,u,port:port if owner.get(u,-1)==p else 0,
                 GetWidgetLife=lambda u:10.0, RemoveUnit=lambda u: None,
                 WC3PocGuardArmorPerService=0.5, WC3PocBowDamagePerService=1.25,
                 IMaxBJ=max, R2I=int, I2R=float, RMinBJ=min, IMinBJ=min, I2S=str)
        armor, damage, payments = {}, {}, []
        g.update(BlzSetUnitArmor=armor.__setitem__, BlzSetUnitBaseDamage=lambda u,x,_:damage.__setitem__(u,x),
                 WC3Poc_StoryCost=lambda *a:payments.append(a) or True, WC3Poc_Say=lambda *_:None)
        g["WC3PocCompanyUnit"].update({1:"assigned",2:"peer"})
        g["WC3PocCompanyRations"].update({1:5,2:4})
        g["WC3PocCompanyRole"].update({1:1,2:2})
        g["WC3PocCompanyLaunchArmor"][1]=2
        g["WC3PocCompanyLaunchDamage"][2]=20
        dead,killer=["watch-one"],["legacy"]
        g.update(GetTriggerUnit=lambda:dead[0],GetKillingUnit=lambda:killer[0])
        run_functions(g,[(SRC.with_name("service_curve.j"),"WC3Poc_EffectiveService")] +
                         [(SRC.with_name("doctrine.j"),"WC3Poc_"+n) for n in ("DoctrineLandApply","DoctrineLandAward")] +
                         [(SRC,"WC3Poc_Watch"+n) for n in ("Gold","Trust","Title","End","Death","OwnerChanged")])
        def active(port,victim,captain):
            g["WC3PocWatchPort"][0]=port
            g["WC3PocWatchThreat"][0]=victim
            g["WC3PocWatchCaptain"][0]=captain

        execute=g["WC3Poc_WatchDeath"]
        active(1,dead[0],"assigned")
        execute()  # Same player's original army kills the exact opponent: no expansion reward.
        killer[0]="assigned"
        execute()  # A replay cannot settle the now-closed assignment.
        self.assertEqual((g["WC3PocLandDrills"][0],payments,armor,damage),(0,[],{},{}))
        active(1,"watch-two","assigned")
        dead[0]="watch-two"
        execute(); execute()
        self.assertEqual((g["WC3PocLandDrills"][0],g["WC3PocPortRespect"][1]),(1,2))
        self.assertEqual((payments,armor,damage),([(0,-50,0)],{"assigned":2.5},{"peer":21}))
        active(2,"watch-three","assigned")
        owner["assigned"]=1
        dead[0]="assigned";g["WC3Poc_WatchOwnerChanged"]()
        owner["assigned"]=0
        g["WC3PocCompanyUnit"][1]="hired-later"
        dead[0]="watch-three"; killer[0]="hired-later"
        execute()
        self.assertEqual((g["WC3PocLandDrills"][0],g["WC3PocPortRespect"][2],payments),(1,0,[(0,-50,0)]))
        self.assertNotIn("legacy", armor)
        self.assertNotIn("hired-later", armor)
