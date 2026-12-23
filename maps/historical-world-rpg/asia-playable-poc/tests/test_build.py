import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build
from warcraft_campaign import write_mpq


class BuildTests(unittest.TestCase):
    def test_script_hook_is_after_original_startup(self):
        text = (b'globals\ninteger x\nendglobals\n' + build.MAIN + b'\ncall Setup()\nendfunction\n'
                + build.CONFIG + b'\ncall SetMapName("old")\nendfunction\n')
        src = b'function WC3Poc_Init takes nothing returns nothing\nendfunction\n'
        out = build.inject_jass(text, b'integer WC3Poc_X', src)
        self.assertIn(b'integer x\ninteger WC3Poc_X\nendglobals', out)
        self.assertIn(b'call Setup()\ncall WC3Poc_Init()\nendfunction', out)
        self.assertIn(b'call SetMapName("' + build.MAP_NAME + b'")', out)
        with self.assertRaises(ValueError):
            build.inject_jass(out, b'integer WC3Poc_X', src)

    def test_original_rank_bridge_records_all_commits_without_removing_base_behavior(self):
        import re
        baseline = b"".join(
            (f"function Trig_WANJIA{slot}_{step}Conditions takes nothing returns boolean\n"
             f"return((IsPlayerEnemy(GetOwningPlayer(GetTriggerUnit()),Player({(7,7,10,10,11,11)[slot-1]}))==false))\n"
             "endfunction\n").encode()
            + f"function Trig_WANJIA{slot}_{step}Actions takes nothing returns nothing\n".encode()
            + b"if qualifies then\ncall SetPlayerName(p, title)\ncall DeliverBaseReward()\n"
              b"call DestroyTrigger(GetTriggeringTrigger())\nendif\nendfunction\n"
            for slot in range(1, 7) for step in build.RANK_STEPS
        )
        candidate = build.record_original_promotions(baseline)
        self.assertEqual(candidate.count(b"set WC3PocOriginalRank["), 30)
        self.assertEqual(re.sub(rb"(?m)^set WC3PocOriginalRank.*\n", b"", candidate), baseline)
        self.assertIn(b"call DeliverBaseReward()\nset WC3PocOriginalRank[0] = IMaxBJ(WC3PocOriginalRank[0], 1)\ncall DestroyTrigger", candidate)
        self.assertIn(b"set WC3PocOriginalRank[5] = IMaxBJ(WC3PocOriginalRank[5], 5)", candidate)
        with self.assertRaises(ValueError):
            build.record_original_promotions(candidate)
        with self.assertRaises(ValueError):
            build.record_original_promotions(baseline.replace(b"call SetPlayerName(p, title)", b"call Test()", 1))
        with self.assertRaisesRegex(ValueError, "sponsor"):
            build.record_original_promotions(baseline.replace(b"Player(7)", b"Player(8)", 1))

    def test_map_info_title_preserves_author_and_tail(self):
        header = struct.pack('<III', 25, 1, 1)
        self.assertEqual(build.map_info_name(header + b'old\0author\0tail'),
                         header + build.MAP_NAME + b'\0author\0tail')
        with self.assertRaises(ValueError):
            build.map_info_name(bytes(20))

    def test_lossless_archive_member_replacement(self):
        with tempfile.TemporaryDirectory() as td:
            src, dst = Path(td) / "original.w3x", Path(td) / "copy.w3x"
            write_mpq(src, {'war3map.j': b'oldscript', 'war3map.w3i': b'oldinfo',
                            'war3map.w3u': b'old units', 'unknown.bin': b'\x01\x02\x03'})
            wrapper = (b'HM3W' + bytes(4) + b'old title\0\xaa\xbb').ljust(512, b'\0')
            src.write_bytes(wrapper + src.read_bytes())
            before = build.MpqReader(src)
            result = build.replace_members(before, {'war3map.j': b'new script',
                                                     'war3map.w3i': b'new info',
                                                     'war3map.w3u': b'localized units'})
            dst.write_bytes(result)
            after = build.MpqReader(dst)
            self.assertEqual(after.hashes, before.hashes)
            self.assertEqual(after.read('unknown.bin'), before.read('unknown.bin'))
            self.assertEqual(after.read('war3map.j'), b'new script')
            self.assertEqual(after.read('war3map.w3i'), b'new info')
            self.assertEqual(after.read('war3map.w3u'), b'localized units')
            self.assertEqual(result[544:len(before.data)], before.data[544:])

    def test_candidate_checksum_binds_the_bytes_used_for_readback(self):
        from hashlib import sha256
        from verify_private_candidate import verify_bound_archive

        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "exact.w3x"
            write_mpq(src, {"war3map.j": b"checked script"})
            expected = src.read_bytes()
        class VolatilePath:
            count = 0
            def read_bytes(self):
                self.count += 1
                return expected if self.count == 1 else b"replacement"
        path = VolatilePath()
        archive, digest = verify_bound_archive(path, sha256(expected).hexdigest(), "wrong candidate")
        self.assertEqual(path.count, 1)
        self.assertEqual(archive.read("war3map.j"), b"checked script")
        self.assertEqual(digest, sha256(expected).hexdigest())
        with self.assertRaisesRegex(ValueError, "wrong candidate"):
            verify_bound_archive(path, digest, "wrong candidate")

    def test_contract_content_is_generated_from_scenario_data(self):
        p = build.HERE / "scenario" / "contracts.json"
        runtime = (build.HERE / "src" / "gameplay.j").read_bytes()
        generated = build.compile_catalog(p, runtime)
        self.assertNotIn(b"@HARBOR_CONTRACT_CATALOG@", generated)
        self.assertIn(b'set WC3PocTitle[3] = "Planks for the Breakwater"', generated)
        self.assertIn(b'set WC3PocLumberPay[3] = 0', generated)
        self.assertIn(b'set WC3PocTarget[3] = 20', generated)
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.json"
            doc = json.loads(p.read_text())
            doc["contracts"][2]["kind"] = "travel"
            bad.write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError, "mechanic"):
                build.compile_catalog(bad, runtime)

    def test_requires_exact_baseline_and_new_output(self):
        with tempfile.TemporaryDirectory() as td:
            src, dst = Path(td) / "original.w3x", Path(td) / "copy.w3x"
            src.write_bytes(b"not the requested map")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                build.build(src, dst)
            self.assertFalse(dst.exists())
            with self.assertRaisesRegex(ValueError, "new output"):
                build.build(src, src)
            self.assertEqual(src.read_bytes(), b"not the requested map")

    def test_original_wood_and_wine_identities_must_match_pinned_catalog(self):
        native = b"set udg_WuPingLeiXing[1]='I014'\nset udg_WuPingLeiXing[2]='I00H'\n"
        profiles = "[I014]\nName=01红酒\n[I00H]\nName=02木材\n".encode()
        build.verify_legacy_timber_items(native,profiles)
        with self.assertRaises(ValueError):
            build.verify_legacy_timber_items(native.replace(b"I00H",b"I000"),profiles)
        with self.assertRaises(ValueError):
            build.verify_legacy_timber_items(native,profiles.replace("02木材".encode(),"02红酒".encode()))

    def test_legacy_receipt_observes_committed_original_turnin_without_removing_code(self):
        import re
        rows = []
        debit = b"call RemoveItem(YDWEGetItemOfTypeFromUnitBJNull(GetTriggerUnit(),'I00H'))"
        ship = b"call CreateNUnitsAtLoc(1,'h01B',GetOwningPlayer(GetTriggerUnit()),udg_dian11,bj_UNIT_FACING)"
        item = b"call CreateItemLoc('I05B',udg_dian11)"
        close = b"call DestroyTrigger(GetTriggeringTrigger())"
        for suffix in (b"", b"_______u"):
            wine = b"Trig_P_XINSHOURENWU2S" + suffix
            root = b"Trig_P_XINSHOURENWU3S" + suffix
            rows += [b"function " + wine + b"Actions takes nothing returns nothing\n",
                     debit.replace(b"I00H",b"I014")+b"\nendfunction\n",
                     b"function " + root + b"Conditions takes nothing returns boolean\n",
                     b"return(GetItemTypeId(YDWEGetItemOfTypeFromUnitBJNull(GetTriggerUnit(),'I00H'))=='I00H')\nendfunction\n",
                     b"function " + root + b"Actions takes nothing returns nothing\n",
                     b"\n".join((debit,ship,item,close))+b"\nendfunction\n"]
        old = b"".join(rows)
        annotated = build.record_legacy_wood_delivery(old)
        self.assertEqual(annotated.count(b"call WC3Poc_ObserveLegacyWood("),2)
        self.assertEqual(annotated.count(b"'I014'"),2)
        self.assertEqual(re.sub(rb"(?m)^call WC3Poc_ObserveLegacyWood.*\n",b"",annotated),old)
        for drift in (old.replace(debit,b"call FakeDebit()",1), old.replace(ship,b"call FakeShip()",1), old.replace(item,b"call FakeItem()",1), annotated):
            with self.assertRaises(ValueError):
                build.record_legacy_wood_delivery(drift)


if __name__ == '__main__':
    unittest.main()


class LegacyTraditionWitnessTests(unittest.TestCase):
    def test_exact_four_source_bindings_and_no_duplicate_overwrite(self):
        source = b"".join(b"set udg_KeJiLeiXing[" + str(i).encode() + b"]='" + raw + b"'\n"
                          for i, raw in enumerate((b"R00F",b"R00E",b"R00C",b"R00D")))
        build.verify_original_tradition_witness(source)
        for invalid in (source.replace(b"R00D",b"R00E"),source.splitlines()[0],source+source):
            with self.assertRaises(ValueError):
                build.verify_original_tradition_witness(invalid)
