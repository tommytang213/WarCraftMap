from pathlib import Path
import unittest

from build import verify_original_sovereign_witness
from jass_subset import run_functions

SOURCE = Path(__file__).resolve().parents[1] / "src/sovereignty.j"


class SovereigntyTests(unittest.TestCase):
    def test_build_rejects_drift_in_exact_owner_witness(self):
        fixture = (
            b"set gg_unit_h00T_0043=CreateUnit(p,'h00T',fixture)\n"
            b"gg_trg_C_H_CHONTU1CHS,gg_unit_h00T_0043,EVENT_UNIT_CHANGE_OWNER\n"
            b"function Trig_HCZZ_JIESHUConditions takes nothing returns boolean\n"
            b"return(((GetTriggerUnit()==gg_unit_h00T_0043)and(GetOwningPlayer(GetTriggerUnit())==Player(9))))\n"
        )
        fixture += (
            b"set gg_unit_h00T_0359=CreateUnit(p,'h00T',fixture)\n"
            b"gg_trg_C_GUANGZHOU_JINGONG_KS,gg_unit_h00T_0359,EVENT_UNIT_CHANGE_OWNER\n"
            b"function Trig_JCZZ_JIESHU1Conditions takes nothing returns boolean\n"
            b"return(((GetTriggerUnit()==gg_unit_h00T_0359)and(GetOwningPlayer(GetTriggerUnit())==Player(6))))\n"
            b"function Trig_JCZZ_JIESHU1Actions takes nothing returns nothing\n"
            + 'call DisplayTextToForce(GetPlayersAll(),"廣州府被倭寇佔領！！")'.encode()
        )
        fixture += (
            b"\nset gg_unit_h00T_0616=CreateUnit(p,'h00T',fixture)\n"
            b"gg_trg_H_N_CHONTU1NHS,gg_unit_h00T_0616,EVENT_UNIT_CHANGE_OWNER\n"
            b"function Trig_HNZZ_JIESHU2Conditions takes nothing returns boolean\n"
            b"return(((GetTriggerUnit()==gg_unit_h00T_0616)and(GetOwningPlayer(GetTriggerUnit())==Player(9))))\n"
            b"function Trig_HNZZ_JIESHU2Actions takes nothing returns nothing\n"
            b"GetRandomLocInRect(gg_rct_MANILA)\nendfunction\n"
        )
        verify_original_sovereign_witness(fixture)
        with self.assertRaisesRegex(ValueError, "Manila original ownership witness"):
            verify_original_sovereign_witness(fixture.replace(b"gg_rct_MANILA", b"gg_rct_fixture"))
        with self.assertRaisesRegex(ValueError, "Guangzhou original ownership witness"):
            verify_original_sovereign_witness(fixture.replace(b"Player(6)", b"Player(7)"))
        with self.assertRaisesRegex(ValueError, "ownership witness"):
            verify_original_sovereign_witness(fixture.replace(b"Player(9)", b"Player(7)"))
        with self.assertRaisesRegex(ValueError, "ownership witness"):
            verify_original_sovereign_witness(fixture + fixture)

    def test_exact_live_residence_owner_not_inferred_from_customs(self):
        owner = [7]
        life = [50.]
        lines = []
        state = dict(gg_unit_h00T_0359="guangzhou-seat", gg_unit_h00T_0616="manila-seat", gg_unit_h00T_0043="verified-town-seat", GetUnitTypeId=lambda u:"h00T", GetWidgetLife=lambda _:life[0],
                     GetOwningPlayer=lambda u: owner[0], GetPlayerName=str, WC3PocPortCount=11,
                     WC3PocPoliticalOwner={5:2,6:0}, WC3PocPortName={5:"Tainan",6:"Ryukyu"},
                     WC3PocFactionName={2:"Customs"}, WC3Poc_Say=lambda p,text:lines.append((p,text)))
        run_functions(state, [(SOURCE, "WC3Poc_"+n) for n in ("OriginalResidence", "OriginalSovereign", "SovereigntyRead")])
        read = state["WC3Poc_SovereigntyRead"]
        read(0,5)
        owner[0] = 9
        read(0,5)
        read(0,6)
        life[0] = 0.
        read(0,5)
        self.assertIn((0,"Tainan | Original residence owner: 7"),lines)
        self.assertIn((0,"Tainan | Original residence owner: 9"),lines)
        self.assertEqual(lines.count((0,"Expansion trade authority: Customs")),3)
        self.assertIn((0,"Tainan | Original residence ownership not verified."),lines)
        self.assertIn((0,"Ryukyu | Original residence ownership not verified."),lines)
        self.assertEqual(state["WC3PocPoliticalOwner"],{5:2,6:0})

    def test_exact_owner_change_starts_existing_reconstruction_without_duplicate(self):
        target, owner, life = ["nearby"], [9], [50.]
        s = dict(gg_unit_h00T_0359="guangzhou-seat", gg_unit_h00T_0616="manila-seat", gg_unit_h00T_0043="legacy-seat", WC3PocOriginalOwner={1:7,5:7,8:11}, WC3PocPortCount=11,
                 WC3PocOfficeCaptain={1:0,5:1,6:2,8:0}, WC3PocOfficeCompanion={1:0,5:3,6:4,8:0},
                 WC3PocOfficeAtPort={3:5,12:6}, WC3PocOfficeTurnover={5:2,6:1},
                 WC3PocOfficeSince={5:11,6:38}, WC3PocSteward={5:1,6:2},
                 WC3PocCivicSavings={5:35,38:14}, WC3PocGrainCaptain={5:1}, WC3PocExchangeSteward={5:1}, WC3PocExchangeUntil={5:50},
                 WC3PocCouncilRounds=40, WC3PocPortRepairEpisode={1:0,5:0,6:0,8:0}, WC3PocPortRepairUntil={1:0,5:0,6:9,8:0},
                 WC3PocPoliticalOwner={5:2,6:1}, IMaxBJ=max,
                 GetTriggerUnit=lambda:target[0], GetUnitTypeId=lambda u:"h00T",
                 GetWidgetLife=lambda u:life[0], GetOwningPlayer=lambda u:owner[0])
        run_functions(s, [(SOURCE, "WC3Poc_OfficeVacate")] +
                         [(SOURCE,"WC3Poc_"+n) for n in ("OriginalResidence", "OriginalSovereign","OriginalSeatChanged")])
        s["WC3PocOriginalSeatEpoch"]={1:0,2:0,3:0,4:0,5:0,6:0,7:0,8:0,9:0,10:0,11:0}
        event=s["WC3Poc_OriginalSeatChanged"]
        event()
        self.assertEqual(s["WC3PocPortRepairUntil"][5],0)
        target[0]="legacy-seat"
        event()
        self.assertEqual((s["WC3PocPortRepairUntil"][5],s["WC3PocOriginalOwner"][5]),(44,9))
        self.assertEqual(s["WC3PocOfficeCaptain"], {1:0,5:0,6:2,8:0})
        self.assertEqual(s["WC3PocGrainCaptain"][5], 0)
        self.assertEqual((s["WC3PocExchangeSteward"][5],s["WC3PocExchangeUntil"][5]), (0,0))
        self.assertEqual(s["WC3PocOfficeAtPort"], {3:0,12:6})
        self.assertEqual(s["WC3PocOfficeTurnover"], {5:3,6:1})
        self.assertEqual(s["WC3PocOfficeSince"], {5:40,6:38})
        self.assertEqual(s["WC3PocSteward"], {5:1,6:2})
        self.assertEqual(s["WC3PocCivicSavings"], {5:35,38:14})
        s["WC3PocCouncilRounds"]=43
        event()
        self.assertEqual(s["WC3PocPortRepairUntil"][5],44)
        self.assertEqual(s["WC3PocOfficeTurnover"], {5:3,6:1})
        life[0]=0
        owner[0]=7
        event()
        self.assertEqual(s["WC3PocPortRepairUntil"][5],44)
        life[0]=50
        s["WC3PocPortRepairUntil"][5]=50
        event()
        self.assertEqual(s["WC3PocPortRepairUntil"],{1:0,5:50,6:9,8:0})
        target[0]="guangzhou-seat"
        owner[0]=6
        event()
        self.assertEqual(s["WC3PocPortRepairUntil"],{1:47,5:50,6:9,8:0})
        self.assertEqual(s["WC3PocOriginalOwner"],{1:6,5:7,8:11})
        s["WC3PocCouncilRounds"]=44
        event()
        self.assertEqual(s["WC3PocPortRepairUntil"][1],47)
        self.assertEqual(s["WC3PocPoliticalOwner"],{5:2,6:1})
        target[0]="manila-seat"
        owner[0]=9
        event()
        self.assertEqual(s["WC3PocPortRepairUntil"],{1:47,5:50,6:9,8:48})
        self.assertEqual(s["WC3PocPortRepairEpisode"][8],1)
        owner[0]=10
        event()
        self.assertEqual(s["WC3PocPortRepairUntil"][8],48)
        self.assertEqual(s["WC3PocPortRepairEpisode"][8],2)
        event()
        self.assertEqual(s["WC3PocPortRepairEpisode"][8],2)
        self.assertEqual(s["WC3PocOriginalOwner"][8],10)
        self.assertEqual(s["WC3PocPoliticalOwner"],{5:2,6:1})
