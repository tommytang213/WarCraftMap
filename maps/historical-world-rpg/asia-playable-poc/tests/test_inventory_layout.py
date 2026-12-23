from pathlib import Path
import unittest
from inventory_layout import inventory_control_rectangles,verify_inventory_layout

class NativePaidInventoryLayout(unittest.TestCase):
    def test_all_active_cards_have_entire_hit_area_and_no_native_hud_overlap(self):
        boxes=inventory_control_rectangles()
        self.assertEqual(len(boxes),56)
        self.assertEqual(len([k for k in boxes if k.startswith("slot")]),30)
        self.assertEqual(len([k for k in boxes if k.startswith("quick")]),6)
        self.assertEqual(len([k for k in boxes if k.startswith("gear")]),6)
        for x,y,w,h in boxes.values():
            self.assertGreaterEqual(x,.08)
            self.assertLessEqual(x+w,.720000001)
            self.assertLessEqual(y,.56)
            self.assertGreaterEqual(y-h,.169999999)
        items=list(boxes.items())
        for n,(name,(x,y,w,h)) in enumerate(items):
            for other,(a,b,c,d) in items[n+1:]:
                self.assertFalse(min(x+w,a+c)-max(x,a)>1e-7 and min(y,b)-max(y-h,b-d)>1e-7,(name,other))
        self.assertGreater(boxes["slot0"][2],.021)
        self.assertGreater(boxes["slot0"][3],.021)
    def test_unchanged_legacy_packed_geometry_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"geometry"):
            verify_inventory_layout(b'call BlzFrameSetSize(WC3PocSatchelUiCell[n], 0.021, 0.021)')
