import hashlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from legacy_controls import share_player_action


class OriginalControlTests(unittest.TestCase):
    def test_click_and_chat_use_one_action_and_reject_unknown_base(self):
        before = b"globals\nendglobals\n"
        header = b"function Old takes nothing returns nothing\n"
        body = b"call ExistingDialog(GetTriggerPlayer())\n"
        old = header + body + b"endfunction\n"
        after = b"function main takes nothing returns nothing\nendfunction\n"
        digest = hashlib.sha256(body).hexdigest()
        out = share_player_action(before + old + after, b"Old", b"Shared", digest)
        self.assertTrue(out.startswith(before))
        self.assertTrue(out.endswith(after))
        self.assertEqual(out.count(b"call ExistingDialog("), 1)
        self.assertIn(b"function Shared takes player p returns nothing\ncall ExistingDialog(p)", out)
        self.assertIn(header + b"call Shared(GetTriggerPlayer())\nendfunction", out)
        for invalid in (before + after, before + old + old + after,
                        before + old.replace(b"ExistingDialog", b"UnexpectedDialog") + after,
                        out):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                share_player_action(invalid, b"Old", b"Shared", digest)
