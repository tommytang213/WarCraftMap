from hashlib import sha256
import json
from pathlib import Path
import struct
import unittest

from build import build
from import_pack import REVIEWED_WORLD_GEAR_W3T
from satchel_gear_ui_codegen import wire
from satchel_item_catalog import FIELDS, GEAR_IDS, compile_gear
from satchel_ui_codegen import inject
from world_gear_pack import (GEAR_ART, SKINS, remove_test_controls, remove_test_custody,
                             remove_test_declarations, validate_art)

ROOT=Path(__file__).resolve().parents[1]


class IntegratedWorldGearPackage(unittest.TestCase):
    def test_explicit_candidate_mode_and_complete_art_never_mix_with_fixture(self):
        for path, manifest, extra in (
            ("candidate.w3x", Path("/missing-manifest.json"), {}),
            ("candidate.world-gear.w3x", None, {}),
            ("candidate.world-gear.w3x", Path("/missing-manifest.json"), {"satchel_fixture": True}),
        ):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError,"internal candidate"):
                build(Path("/missing-base.w3x"),Path(path),
                      authored_assets=manifest,world_gear=True,**extra)
        rows=[(group,role,None,None,None) for group,roles in SKINS.items() for role in roles]
        arts={name:b"BLP1placeholder" for name in GEAR_ART}
        validate_art(arts,rows)
        for bad, binding in ((arts,rows[:-1]),
                             ({**arts,"war3mapImported\\HarborTrials\\satchel_token.blp":b"BLP1placeholder"},rows),
                             ({k:v for n,(k,v) in enumerate(arts.items()) if n},rows)):
            with self.assertRaisesRegex(ValueError,"twelve authored"):
                validate_art(bad,binding)

    def test_exact_w3t_has_only_the_twelve_passive_free_world_gear_objects(self):
        d=json.loads((ROOT/"scenario/harbor-gear.json").read_text())
        arts={r["icon"]:b"BLP1" for r in d["gearItems"]}
        buf=compile_gear(d,assets=arts,occupied_ids=set())
        self.assertEqual(struct.unpack_from("<III",buf),(2,0,12))
        self.assertEqual(sha256(buf).hexdigest(), REVIEWED_WORLD_GEAR_W3T)
        i=12
        for expect in GEAR_IDS:
            parent,raw,n=struct.unpack_from("<4s4sI",buf,i); i+=12
            self.assertEqual((parent,raw),(b"phea",expect))
            parsed={}
            for _ in range(n):
                code,typ=struct.unpack_from("<4sI",buf,i); i+=8
                if typ==0:
                    parsed[code],=struct.unpack_from("<I",buf,i)
                    i+=4
                else:
                    end=buf.index(0,i)
                    parsed[code]=buf[i:end].decode()
                    i=end+1
                self.assertEqual(buf[i:i+4],raw);i+=4
            self.assertEqual({k:parsed[k] for k in FIELDS},FIELDS)
        self.assertEqual(i,len(buf))
        self.assertNotIn(b"ZI01",buf)

    def test_only_live_recovery_and_world_rewards_remain_accessible(self):
        source=lambda name:(ROOT/"src"/name).read_bytes()
        _, satchel=wire(inject(source("inventory_view.j")),source("satchel_ui.j"))
        bag, gear=remove_test_controls(satchel,source("satchel_gear_ui.j"))
        for payload in (bag,gear,remove_test_custody(source("satchel_custody.j")),
                        remove_test_declarations(source("satchel_custody_globals.j"))):
            for marker in (b"WC3PocSatchelUiIssue", b"WC3Poc_SatchelIssue", b"'ZI01'", b"Collect fixture item"):
                self.assertNotIn(marker,payload)
        self.assertIn(b"WC3Poc_SatchelRecover(p, hero)",bag)
        self.assertIn(b'"Recover an abandoned piece"',bag)
        self.assertIn(b"boolean WC3PocSatchelUiReady", remove_test_declarations(source("satchel_custody_globals.j")))

    def test_packed_skin_resolves_exact_object_and_refuses_corrupt_art(self):
        from authored_art import PREFIX
        from skin_bindings import append_model_skins
        from verify_private_candidate import verify_packed_art

        texture = PREFIX + "test.blp"
        model = PREFIX + "clerk.mdx"
        mdx = (b"MDLXTEXS" + struct.pack("<II", 268, 0)
               + texture.encode().ljust(260, b"\0") + bytes(4))
        art = {texture:b"BLP1test", model:mdx}
        manifest = {"files":[{"file":name.removeprefix(PREFIX), "sha256":sha256(data).hexdigest()}
                             for name,data in art.items()], "bindings":{"npc":{"1":model}}}
        empty = struct.pack("<III",2,0,0)
        units = append_model_skins(empty, [(4,1,"nvil","ZHN1",model)])
        contents = {**art, "war3map.w3u":units}
        script = b"    set WC3PocWorldNpcSkin[1] = 'ZHN1'\n"
        self.assertEqual(verify_packed_art(contents.__getitem__,script,manifest),
                         {"authoredMembers":2,"skinBindings":1,"nativeRendering":"not_run"})
        with self.assertRaisesRegex(ValueError, "missing, incorrect or duplicated"):
            verify_packed_art(contents.__getitem__,script+script,manifest)
        with self.assertRaisesRegex(ValueError, "does not match reviewed binding"):
            verify_packed_art({**contents,"war3map.w3u":empty}.__getitem__,script,manifest)
        with self.assertRaisesRegex(ValueError, "does not match reviewed manifest"):
            verify_packed_art({**contents,texture:b"BLP1changed"}.__getitem__,script,manifest)

    def test_paid_supply_archive_matches_both_item_bytes_and_runtime_prices(self):
        from authored_art import PREFIX
        from supplies_codegen import compile_supplies
        from verify_private_candidate import verify_paid_supply_binding

        gear=json.loads((ROOT/"scenario/harbor-gear.json").read_text())
        supplies=json.loads((ROOT/"scenario/harbor-supplies.json").read_text())
        art={row["icon"]:b"BLP1test" for row in gear["gearItems"]}
        art.update({PREFIX+row["icon"]:b"BLP1test" for row in supplies["supplies"]})
        w3t,jass=compile_supplies(supplies,gear,assets=art,occupied_ids=set(),existing_w3t=None)
        archive={**art,"war3map.w3t":w3t}
        self.assertEqual(verify_paid_supply_binding(archive.__getitem__,jass,gear,supplies),
                         {"equipmentTypes":12,"stackableSupplies":2})
        with self.assertRaisesRegex(ValueError,"differ from reviewed item records"):
            verify_paid_supply_binding({**archive,"war3map.w3t":w3t[:-1]}.__getitem__,jass,gear,supplies)
        with self.assertRaisesRegex(ValueError,"reviewed Gold rule"):
            verify_paid_supply_binding(archive.__getitem__,jass.replace(b"WC3Poc_SupplyGold",b"WC3Poc_SupplyGoldOld"),gear,supplies)
