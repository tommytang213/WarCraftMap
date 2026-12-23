from pathlib import Path
import unittest

from jass_subset import run_functions

ROOT = Path(__file__).resolve().parents[1]


class SingleBankRuntime(unittest.TestCase):
    def test_reading_actual_bank_never_creates_or_spends_a_second_balance(self):
        state = {"bank_owner":7, "hero_owner":0, "ally":True, "hidden":False, "distance":140.}
        bank = {"cash":540, "original":500}
        statements = []
        env = dict(
            WC3Poc_OriginalBankPlayer=lambda i:0<=i<6, GetPlayerId=int, Player=int,
            PLAYER_NEUTRAL_PASSIVE=27, UNIT_TYPE_HERO="hero", IsUnitType=lambda u,t:u=="captain" and t=="hero",
            GetUnitTypeId=lambda u:"n003" if u=="original bank" else "other",
            GetWidgetLife=lambda _:100., IsUnitHidden=lambda _:state["hidden"],
            GetOwningPlayer=lambda u:state["hero_owner"] if u=="captain" else state["bank_owner"],
            IsUnitAlly=lambda u,p:state["ally"], WC3Poc_PortVisitorValid=lambda u:u=="captain",
            GetUnitX=lambda u:state["distance"] if u=="captain" else 0., GetUnitY=lambda u:0.,
            WC3Poc_FinanceStatement=lambda p:statements.append((p,bank["cash"],bank["original"])))
        run_functions(env, [(ROOT/"src/world_services.j","WC3Poc_OriginalBankReady"),(ROOT/"src/world_services.j","WC3Poc_InspectOriginalBank")])
        quote=env["WC3Poc_InspectOriginalBank"]
        self.assertTrue(quote(0,"captain","original bank"))
        self.assertEqual(statements,[(0,540,500)])
        self.assertEqual(bank,{"cash":540,"original":500})
        # The same original withdrawal changes exactly the ledger and player
        # purse which the bank readout reports, not any council account.
        bank["original"]-=500
        bank["cash"]+=500
        self.assertTrue(quote(0,"captain","original bank"))
        self.assertEqual(statements[-1],(0,1040,0))
        for change in ({"ally":False}, {"ally":True,"distance":225.},
                       {"distance":140.,"hidden":True}, {"hidden":False,"hero_owner":1}):
            state.update(change)
            self.assertFalse(quote(0,"captain","original bank"))
        self.assertFalse(quote(0,"captain","duplicate council"))
        self.assertEqual(len(statements),2)
