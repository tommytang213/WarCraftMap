import unittest

from verify_private_candidate import calendar_pacing


class TestCalendarPacing(unittest.TestCase):
    def test_timing_receipt_distinguishes_dated_span_from_largest_gap(self):
        scripted = b"""call TriggerRegisterTimerEventPeriodic(gg_trg_MeiGuoYiTian,8.)
set udg_Date[0]=1591
if((udg_Date[2]==31))then
if((udg_Date[1]==13))then
    set WC3PocHistoryStartDate[1] = 15570101
    set WC3PocHistoryStartDate[2] = 15920101
    set WC3PocHistoryStartDate[3] = 16000301
    set WC3PocHistoryStartDate[4] = 16020101
"""
        receipt = calendar_pacing(scripted)
        self.assertEqual(receipt["latestAuthoredDate"],16020101)
        self.assertEqual(receipt["unpausedHoursToLatestAuthoredDate"],8.8)
        self.assertEqual(receipt["longestDatedGap"],[15920101,16000301])
        self.assertEqual(receipt["longestDatedGapUnpausedHours"],6.53)
        with self.assertRaises(ValueError):
            calendar_pacing(scripted.replace(b",8.)",b",5.)"))
        with self.assertRaises(ValueError):
            calendar_pacing(scripted.replace(b"==31",b"==30"))
