from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from jass_subset import run_functions
from original_traditions import shared_attack_projection

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"


class SharedTraditionEffect(unittest.TestCase):
    def test_original_levels_update_exact_managed_combat_units_and_do_not_stack(self):
        raw=(SRC/"naval.j").read_bytes()+(SRC/"doctrine.j").read_bytes()+(SRC/"gameplay.j").read_bytes()
        projected=shared_attack_projection(raw,(SRC/"tradition_combat_stats.j").read_bytes(),
                                          (SRC/"tradition_combat_refresh.j").read_bytes())
        with TemporaryDirectory() as root:
            path=Path(root)/"production.j"
            path.write_bytes(projected)
            self.run_projected(path)

    def run_projected(self,path):
        tech={(0,10):1,(0,11):2,(0,12):3,(0,13):4}
        owner={"guard":0,"bow":0,"foreign":1,"escort":0,"original":0}
        dmg={}; arm={}; speed={}
        d=lambda x=None:defaultdict(int,x or {})
        env=dict(GetPlayerTechCount=lambda p,t,_:tech.get((p,t),0),udg_KeJiLeiXing={0:10,1:11,2:12,3:13},
            GetPlayerId=int,Player=int,GetOwningPlayer=owner.get,GetUnitTypeId=lambda _:1,GetWidgetLife=lambda _:100.0,
            GetPlayerController=lambda p:1 if p==0 else 0,GetPlayerSlotState=lambda _:1,MAP_CONTROL_USER=1,PLAYER_SLOT_STATE_PLAYING=1,
            WC3PocTraditionLastAttack=d(),WC3PocCompanyUnit={1:"guard",2:"bow",3:"foreign",4:None},
            WC3PocCompanyRations=d({1:5,2:5,3:5}),WC3PocCompanyKit=d(),WC3PocCompanyRole=d({1:1,2:2,3:3}),
            WC3PocCompanyLaunchArmor=d({1:2,2:1}),WC3PocCompanyLaunchDamage=d({1:10,2:20,3:30}),
            WC3PocShip={1:"escort",2:None,3:None,4:None,5:None,6:None,7:"original"},
            WC3PocShipClass=d({1:2,7:2}),WC3PocShipLaunchSpeed=d({1:250.}),WC3PocShipLaunchDamage=d({1:25,7:50}),
            WC3PocShipXP=d(),WC3PocShipFreight=d(),WC3PocShipDrilled=d(),WC3PocShipRigged=d(),
            WC3PocShipMerchantFit=d(),IMaxBJ=max,IMinBJ=min,RMinBJ=min,I2R=float,R2I=int,
            SetUnitMoveSpeed=lambda u,v:speed.update({u:v}),
            BlzSetUnitArmor=lambda u,v:arm.update({u:v}),BlzSetUnitBaseDamage=lambda u,v,_:dmg.update({u:v}))
        names=("TraditionAttack","CompanyTradition","DoctrineLandApply","VeteranBonus","ConvoySpeedBonus","VeteranUpdate","TraditionRefresh")
        run_functions(env, [(path,"WC3Poc_"+n) for n in names])
        refresh=env["WC3Poc_TraditionRefresh"]
        refresh()
        self.assertEqual(dmg,{"guard":12,"bow":24,"escort":30})
        self.assertEqual(arm,{"guard":2})
        refresh()
        self.assertEqual(dmg,{"guard":12,"bow":24,"escort":30})
        tech[(0,10)]=2
        tech[(0,13)]=5
        env["WC3PocShipXP"][1]=1
        refresh()
        self.assertEqual(dmg,{"guard":12,"bow":25,"escort":35})
        tech[(0,13)]=0
        refresh()
        self.assertEqual(dmg["bow"],20)
        self.assertNotIn("original",dmg)
        self.assertNotIn("foreign",dmg)
