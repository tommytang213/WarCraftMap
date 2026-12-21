from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from jass_subset import run_functions
from original_hangzhou import bind_hangzhou_dispatch, record_hangzhou_opening

SRC = Path(__file__).resolve().parents[1] / "src"


class HangzhouLegacyOpeningTests(unittest.TestCase):
    def test_personal_receipt_changes_future_hangzhou_windows_without_stacking(self):
        notices, enemies = [], set()
        g = dict(GetPlayerId=int, Player=int, IsPlayerEnemy=lambda a,b:(a,b) in enemies,
                 WC3PocLegacyHangzhouOpened=defaultdict(bool), WC3PocDispatchFrom={1:4,2:2},
                 WC3PocDispatchGood={1:3,2:1}, WC3Poc_DispatchWindow=lambda p,g:15 if g==3 else 12,
                 WC3PocStoryResult=defaultdict(int), WC3Poc_CoastalHonor=lambda *_:False,
                 DisplayTextToPlayer=lambda p,*_:notices.append(p))
        with TemporaryDirectory() as d:
            patch = Path(d)/"dispatch.j"
            patch.write_bytes(bind_hangzhou_dispatch((SRC/"dispatch.j").read_bytes()))
            run_functions(g, [(SRC/"legacy_hangzhou.j","WC3Poc_ObserveHangzhouOpening"), (patch,"WC3Poc_DispatchTerms")])
        quote, observe = g["WC3Poc_DispatchTerms"], g["WC3Poc_ObserveHangzhouOpening"]
        self.assertEqual(quote(0,0,1),15)
        observe(0)
        observe(0)
        observe(6)
        self.assertEqual(notices,[0])
        self.assertEqual((quote(0,0,1), quote(1,1,1), quote(0,0,2)), (17,15,12))
        g["WC3PocStoryResult"][216]=432
        self.assertEqual(quote(0,0,1),17)
        g["WC3PocStoryResult"][216]=0
        enemies.add((7,0))
        self.assertEqual(quote(0,0,1),15)
        enemies.clear()
        self.assertEqual(quote(0,0,1),17)

    def test_missing_exact_committed_quest_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "witness changed"):
            record_hangzhou_opening(b"function Trig_RENWU79KAISHIActions takes nothing returns nothing\nendfunction")
