import unittest
from compare_native_logbook import compare, last_snapshot


class NativeReceiptTests(unittest.TestCase):
    def snapshot(self):
        # Parser fixture only; not native Warcraft evidence.
        return "\n".join(f"[#40] {piece}" for piece in
                         ("0:0:0,10", "1:0:41,82,1", "2:0:1,1,18,3,1,1,16",
                          "3:0:1,2,0,0,0,6,0,0", "4:0:0,0,0",
                          "5:1:2,375,600,3,1,1,1,0", "7:10:9=18,0", "8:1:3,2,4,7,6,2500,1,9,11",
                          "9:0:0,1,0,0,0,0", "10:0:1,4", "10:1:3,2,1", "11:0:2,1,1,6", "12:0:430,420", "13:1:6,0,2,1,10,0", "14:1:1,1,3,2,6,2,1,7", "19:0:1,1,2,18,1", "20:0:3=1,8=0,0", "21:0:180,33", "22:0:1,1,4,0,1,1", "23:0:1,0,2=22,0", "24:0:23", "25:0:1,0,6", "99:0:15,22"))

    def test_identical_audit_and_detects_lost_actor_and_march(self):
        old = self.snapshot()
        self.assertEqual(compare(old, old), [])
        new = old.replace("1:0:41,82,1", "1:0:41,82,0").replace("8:1:3,2,4,7,6,2500", "8:1:3,1,1,7,6,2500,1")
        self.assertEqual([key for key, _, _ in compare(old, new)], [(1,0), (8,1)])

    def test_no_incomplete_or_trailing_snapshot_allowed(self):
        old = self.snapshot()
        with self.assertRaises(ValueError):
            last_snapshot(old.split("[#40] 99:0:15,22")[0])
        with self.assertRaises(ValueError):
            last_snapshot(old + "\n[#40] 0:0:0,11")

    def test_truncated_latest_receipt_cannot_fall_back_to_earlier_save(self):
        earlier = self.snapshot()
        for trailing in ("[#40] 0:0:", "[#40] 1:0:41,82,0", "game log: [#40]"):
            with self.subTest(trailing=trailing):
                with self.assertRaisesRegex(ValueError, "(clipped|without a new header)"):
                    compare(earlier, earlier + "\n" + trailing)
        newer = earlier.replace("21:0:180,33", "21:0:181,33")
        self.assertEqual(compare(earlier, earlier + "\nGame saved\n" + newer),
                         [((21, 0), "180,33", "181,33")])

    def test_refinement_and_letter_provenance_reported(self):
        old = self.snapshot()
        new = old.replace("19:0:1,1,2,18,1", "19:0:1,1,3,18,1").replace("20:0:3=1,8=0,0", "20:0:3=0,8=0,0")
        self.assertEqual([key for key, _, _ in compare(old, new)], [(19, 0), (20, 0)])
        with self.assertRaises(ValueError):
            last_snapshot(old.replace("[#40] 20:0:3=1,8=0,0\n", ""))

    def test_losing_the_same_optional_row_in_both_transcripts_does_not_pass(self):
        old = self.snapshot()
        damaged = old.replace("[#40] 5:1:2,375,600,3,1,1,1,0\n","")
        with self.assertRaises(ValueError):
            compare(damaged,damaged)
        self.assertEqual(compare(old,old.replace("21:0:180,33","21:0:179,33"))[0][0],(21,0))

    def test_rig_and_haven_cooldown_losses_are_visible(self):
        old = self.snapshot()
        new = old.replace("5:1:2,375,600,3,1,1,1,0", "5:1:2,375,600,3,1,1,0,0")
        new = new.replace("24:0:23", "24:0:0")
        self.assertEqual([key for key, _, _ in compare(old, new)], [(5, 1), (24, 0)])
        with self.assertRaises(ValueError):
            last_snapshot(old.replace("[#40] 24:0:23\n", "").replace("99:0:15,22", "99:0:15,21"))

    def test_grant_flag_and_derived_relief_must_survive_same_state(self):
        old = self.snapshot()
        changed = compare(old, old.replace("25:0:1,0,6", "25:0:0,0,5"))
        self.assertEqual(changed, [((25, 0), "1,0,6", "0,0,5")])
        with self.assertRaises(ValueError):
            last_snapshot(old.replace("25:0:1,0,6", "25:0:1,6"))
        with self.assertRaises(ValueError):
            last_snapshot(old.replace("5:1:2,375,600,3,1,1,1,0", "5:1:2,375,600,3,1,1,0"))

    def test_trade_authority_rows_are_required_and_detect_a_changed_war_gate(self):
        rows = ("[#40] 26:1:7,2,1,2\n[#40] 26:5:-1,3,0,1\n"
                "[#40] 26:8:11,4,0,0\n")
        old = self.snapshot().replace("[#40] 99:0:15,22", rows + "[#40] 99:0:16,25")
        changed = old.replace("26:1:7,2,1,2","26:1:7,2,0,0")
        self.assertEqual(compare(old,changed), [((26,1),"7,2,1,2","7,2,0,0")])
        with self.assertRaises(ValueError):
            last_snapshot(old.replace("[#40] 26:8:11,4,0,0\n","").replace("16,25","16,24"))
        with self.assertRaises(ValueError):
            last_snapshot(old.replace("26:1:7,2,1,2","26:1:7,2,0,2"))

    def test_route_counters_must_all_be_present_even_if_both_logs_omit_a_row(self):
        authorities = "[#40] 26:1:7,2,0,0\n[#40] 26:5:-1,3,0,0\n[#40] 26:8:11,4,0,0\n"
        routes = "".join(f"[#40] 27:{origin}:" + "0" * 66 + "\n" for origin in range(1, 12))
        settled = "[#40] 27:1:" + "0000001" + "0" * 59
        empty = "[#40] 27:1:" + "0" * 66
        old = self.snapshot().replace("[#40] 99:0:15,22", authorities + routes + "[#40] 28:0:-6\n[#40] 99:0:17,37")
        changed = old.replace(empty, settled).replace("28:0:-6", "28:0:7")
        self.assertEqual([key for key, _, _ in compare(old, changed)], [(27, 1), (28, 0)])
        for invalid in (old.replace(empty + "\n","").replace("17,37","17,36"),
                        old.replace(empty, "[#40] 27:1:1" + "0" * 65),
                        old.replace(empty, "[#40] 27:1:" + "0" * 65 + "9")):
            with self.subTest(invalid=invalid[-900:]), self.assertRaises(ValueError):
                compare(invalid, invalid)

    def test_runtime_rows_serialize_private_directed_routes_in_goods_order(self):
        from pathlib import Path
        from jass_subset import run_functions

        src = Path(__file__).resolve().parents[1] / "src/audit.j"
        holdings = {(2, 1*256+3*8+2):3, (2, 3*256+1*8+6):2, (1, 1*256+3*8+1):1}
        rows = {}
        state = dict(WC3PocPortCount=11, WC3PocMarketGoods=6, WC3PocMerchantRoutes=holdings,
                     WC3PocMerchantProfit={2:-5}, I2S=str,
                     LoadInteger=lambda data, p, route:data.get((p, route), 0),
                     WC3Poc_AuditRow=lambda p, kind, key, data: rows.update({(p,kind,key):data}))
        run_functions(state, [(src,"WC3Poc_AuditMerchantRoutes")])
        state["WC3Poc_AuditMerchantRoutes"](2,2)
        self.assertEqual(len(rows),12)
        self.assertEqual(rows[2, 27, 1], "0"*13 + "3" + "0"*52)
        self.assertEqual(rows[2, 27, 3], "0"*5 + "2" + "0"*60)
        self.assertEqual(rows[2, 28, 0], "-5")

    def test_rice_audit_detects_lost_capacity_stock_or_shared_cooldown(self):
        authorities = "[#40] 26:1:7,2,0,0\n[#40] 26:5:-1,3,0,0\n[#40] 26:8:11,4,0,0\n"
        routes = "".join(f"[#40] 27:{origin}:" + "0" * 66 + "\n" for origin in range(1, 12))
        food = "[#40] 29:1:9,4,5\n" + "".join(f"[#40] 29:{p}:0,3,3\n" for p in range(2,12))
        logs = authorities + routes + "[#40] 28:0:18\n" + food + "[#40] 30:0:11\n[#40] 99:0:18,49"
        old = self.snapshot().replace("[#40] 99:0:15,22",logs)
        self.assertEqual(compare(old,old),[])
        new = old.replace("29:1:9,4,5","29:1:9,4,4").replace("30:0:11","30:0:0")
        self.assertEqual([key for key, _, _ in compare(old,new)], [(29,1),(30,0)])
        for damaged in (old.replace("29:1:9,4,5","29:1:0,4,5"),
                        old.replace("[#40] 30:0:11\n","").replace("18,49","18,48")):
            with self.assertRaises(ValueError):
                compare(damaged,damaged)

    def test_open_ended_goal_audit_keeps_round_zero_distinct_from_never_achieved(self):
        authorities = "[#40] 26:1:7,2,0,0\n[#40] 26:5:-1,3,0,0\n[#40] 26:8:11,4,0,0\n"
        routes = "".join(f"[#40] 27:{origin}:" + "0" * 66 + "\n" for origin in range(1, 12))
        food = "".join(f"[#40] 29:{p}:0,3,3\n" for p in range(1,12))
        rows = authorities + routes + "[#40] 28:0:18\n" + food + "[#40] 30:0:11\n"
        old = self.snapshot().replace("[#40] 99:0:15,22",rows + "[#40] 31:0:1,0,1,9,0,0\n[#40] 99:0:19,50")
        changed = old.replace("31:0:1,0,1,9,0,0","31:0:0,0,1,9,0,0")
        self.assertEqual([key for key,_,_ in compare(old,changed)],[(31,0)])
        for damaged in (old.replace("31:0:1,0,1,9,0,0","31:0:0,3,1,9,0,0"),
                        old.replace("[#40] 31:0:1,0,1,9,0,0\n","").replace("19,50","19,49")):
            with self.assertRaises(ValueError):
                compare(damaged,damaged)

    def test_personal_receipts_are_required_and_report_replay_guard_loss(self):
        authorities = "[#40] 26:1:7,2,0,0\n[#40] 26:5:-1,3,0,0\n[#40] 26:8:11,4,0,0\n"
        routes = "".join(f"[#40] 27:{origin}:" + "0" * 66 + "\n" for origin in range(1, 12))
        food = "".join(f"[#40] 29:{p}:0,3,3\n" for p in range(1,12))
        progression = ",".join(["1"+"0"*10,"0"*5+"1","0"*10+"1","0"*11,"1"+"0"*21])
        prefix = authorities + routes + "[#40] 28:0:18\n" + food + "[#40] 30:0:11\n[#40] 31:0:1,0,1,9,0,0\n"
        snapshot = self.snapshot().replace("[#40] 99:0:15,22",
                                           prefix + f"[#40] 32:0:{progression}\n[#40] 33:0:5,1,11\n[#40] 99:0:20,52")
        self.assertEqual(compare(snapshot,snapshot),[])
        changed = snapshot.replace("0"*5+"1,","0"*6+",").replace("33:0:5,1,11","33:0:5,0,11")
        self.assertEqual([key for key,_,_ in compare(snapshot,changed)],[(32,0),(33,0)])
        for invalid in (snapshot.replace("[#40] 33:0:5,1,11\n","").replace("20,52","20,51"),
                        snapshot.replace("33:0:5,1,11","33:0:0,1,11"),
                        snapshot.replace(f"32:0:{progression}",f"32:0:{progression[:-1]}"),
                        snapshot.replace("33:0:5,1,11","33:0:2,1,11"),
                        snapshot.replace("33:0:5,1,11","33:0:5,1,9")):
            with self.assertRaises(ValueError):
                compare(invalid,invalid)

    def test_runtime_personal_bits_use_exact_private_progress_rows(self):
        from pathlib import Path
        from collections import defaultdict
        from jass_subset import run_functions

        src = Path(__file__).resolve().parents[1] / "src/audit.j"
        arrays = dict(ExploreCharted={33:True,65:True}, WatchPaid={66:True},
                      PatrolCleared={65:True}, ExploreFound={21:True,38:True},
                      DispatchClosed={130:True,69:True}, ExploreScout={2:"Scout"},
                      ExploreActive={2:5}, ExploreWaypointSeen={2:True})
        s = {"WC3Poc"+k:defaultdict(int,v) for k,v in arrays.items()}
        rows = {}
        s.update(WC3PocPortCount=11, WC3PocExploreCount=6, WC3PocDispatchCount=22,I2S=str,
                 WC3Poc_AuditRow=lambda p,k,n,data:rows.update({(p,k,n):data}),
                 WC3Poc_AuditActor=lambda i,u:13 if i==2 and u=="Scout" else 0)
        run_functions(s,[(src,"WC3Poc_BoolAsInt"),(src,"WC3Poc_AuditPersonalProgress")])
        s["WC3Poc_AuditPersonalProgress"](2,2)
        self.assertEqual(rows[2,32,0],",".join(["1"+"0"*10,"0"*5+"1","01"+"0"*9,"1"+"0"*10,"01"+"0"*20]))
        self.assertEqual(rows[2,33,0],"5,1,13")
        self.assertEqual(set(rows),{(2,32,0),(2,33,0)})

    def test_standing_freight_requires_exact_success_flags_and_cooldowns(self):
        authorities = "[#40] 26:1:7,2,0,0\n[#40] 26:5:-1,3,0,0\n[#40] 26:8:11,4,0,0\n"
        routes = "".join(f"[#40] 27:{origin}:" + "0" * 66 + "\n" for origin in range(1, 12))
        food = "".join(f"[#40] 29:{p}:0,3,3\n" for p in range(1,12))
        personal = "[#40] 32:0:" + ",".join("0"*n for n in (11,6,11,11,22)) + "\n[#40] 33:0:0,0,0\n"
        prior = authorities + routes + "[#40] 28:0:18\n" + food + "[#40] 30:0:11\n[#40] 31:0:1,0,1,9,0,0\n" + personal
        bitset = "1" + "0"*21
        record = "[#40] 34:0:1," + bitset + ",29" + ",0"*21 + "\n"
        old = self.snapshot().replace("[#40] 99:0:15,22",prior + record + "[#40] 99:0:21,53")
        revised = old.replace(bitset + ",29",bitset + ",30")
        self.assertEqual([key for key,_,_ in compare(old,revised)],[(34,0)])
        for damaged in (old.replace(record,"").replace("21,53","21,52"),
                        old.replace(bitset + ",29",bitset + ",0"),
                        old.replace(bitset + ",29", "0"*22 + ",29")):
            with self.assertRaises(ValueError):
                compare(damaged,damaged)

    def finance_snapshot(self):
        auth = "".join(f"[#40] 26:{n}:-1,0,0,0\n" for n in (1,5,8))
        routes = "".join(f"[#40] 27:{n}:" + "0"*66 + "\n" for n in range(1,12))
        food = "".join(f"[#40] 29:{n}:0,3,3\n" for n in range(1,12))
        masks = ",".join("0"*n for n in (11,6,11,11,22))
        standing = "0,"+"0"*22+",0"*22
        body = auth+routes+"[#40] 28:0:0\n"+food+"[#40] 30:0:0\n[#40] 31:0:0,0,0,0,0,0\n"
        body += f"[#40] 32:0:{masks}\n[#40] 33:0:0,0,0\n[#40] 34:0:{standing}\n"
        return self.snapshot().replace("[#40] 99:0:15,22",body+"[#40] 35:0:1,-52\n[#40] 99:0:22,54")

    def test_native_finance_distinguishes_verified_debt_and_unsupported_slot(self):
        old = self.finance_snapshot()
        self.assertEqual(compare(old,old.replace("35:0:1,-52","35:0:1,-51")),[((35,0),"1,-52","1,-51")])
        self.assertEqual(last_snapshot(old.replace("35:0:1,-52","35:0:0,0"))[35,0],"0,0")
        with self.assertRaises(ValueError):
            last_snapshot(old.replace("35:0:1,-52","35:0:0,-52"))
        with self.assertRaises(ValueError):
            last_snapshot(old.replace("[#40] 35:0:1,-52\n","").replace("22,54","22,53"))

    def test_harbor_watch_receipt_detects_lost_binding_and_risk(self):
        watch = "[#40] 36:0:5,2,17,1,1\n"
        ports = "".join(f"[#40] 37:{n}:{'19,25' if n == 5 else '0,0'}\n" for n in range(1, 12))
        snapshot = self.finance_snapshot().replace("[#40] 99:0:22,54", watch + ports + "[#40] 99:0:23,66")
        next_ = snapshot.replace("36:0:5,2,17,1,1", "36:0:5,2,17,0,1").replace("37:5:19,25", "37:5:19,22")
        self.assertEqual(compare(snapshot, next_), [
            ((36, 0), "5,2,17,1,1", "5,2,17,0,1"),
            ((37, 5), "19,25", "19,22"),
        ])
        for broken in (
            snapshot.replace("5,2,17,1,1", "0,2,17,1,1"),
            snapshot.replace("5,2,17,1,1", "5,5,17,1,1"),
            snapshot.replace("[#40] 37:5:19,25\n", "").replace("23,66", "23,65"),
            snapshot.replace("99:0:23,66", "99:0:22,66"),
        ):
            with self.subTest(broken=broken.splitlines()[-1]):
                with self.assertRaises(ValueError):
                    last_snapshot(broken)

    def alliance_snapshot(self):
        ports = "".join(f"[#40] 37:{n}:0,0\n" for n in range(1, 12))
        allies = ("[#40] 38:1:3,35,1,3\n[#40] 38:2:0,0,0,0\n"
                  "[#40] 38:3:1,35,4,1\n[#40] 38:4:0,0,0,0\n[#40] 38:5:0,0,0,0\n")
        return self.finance_snapshot().replace("[#40] 99:0:22,54",
            "[#40] 36:0:0,0,0,0,0\n" + ports + allies + "[#40] 99:0:24,71")

    def test_alliance_receipt_preserves_both_end_dates_and_relief(self):
        snapshot = self.alliance_snapshot()
        reset = snapshot.replace("38:3:1,35,4,1", "38:3:1,35,0,1")
        self.assertEqual(compare(snapshot, reset), [((38, 3), "1,35,4,1", "1,35,0,1")])
        for damaged in (
            snapshot.replace("38:3:1,35,4,1", "38:3:1,35,5,1"),
            snapshot.replace("38:3:1,35,4,1", "38:3:3,35,4,3"),
            snapshot.replace("[#40] 38:5:0,0,0,0\n", "").replace("24,71", "24,70"),
            snapshot.replace("24,71", "23,71"),
        ):
            with self.assertRaises(ValueError):
                last_snapshot(damaged)

    def mastery_snapshot(self):
        rows = "[#40] 39:1:90,4,5,3,2,19,22,17\n"
        rows += "".join(f"[#40] 39:{n}:0,0,0,0,0,0,0,0\n" for n in range(2, 5))
        return self.alliance_snapshot().replace("[#40] 99:0:24,71", rows + "[#40] 99:0:25,75")

    def test_mastery_receipt_detects_lost_native_stat_and_inconsistent_choice(self):
        snapshot = self.mastery_snapshot()
        reduced = snapshot.replace("90,4,5,3,2,19,22,17", "90,4,5,3,2,19,21,17")
        self.assertEqual(compare(snapshot, reduced), [((39, 1), "90,4,5,3,2,19,22,17", "90,4,5,3,2,19,21,17")])
        for damaged in (
            snapshot.replace("90,4,5,3,2,19", "89,4,5,3,2,19"),
            snapshot.replace("90,4,5,3,2,19", "90,4,5,3,1,19"),
            snapshot.replace("90,4,5,3,2,19", "90,4,4,4,0,19"),
            snapshot.replace("[#40] 39:2:0,0,0,0,0,0,0,0\n", "").replace("25,75", "25,74"),
        ):
            with self.assertRaises(ValueError):
                last_snapshot(damaged)

    def current_snapshot(self):
        grants = "".join(f"[#40] 12:{i}:{int(i == 1)},0\n" for i in range(1, 6))
        return self.mastery_snapshot().replace("[#40] 99:0:25,75",
            grants + "[#40] 40:0:8,90,1,1\n[#40] 41:0:12000301000\n[#40] 99:0:26,82")

    def test_current_receipts_require_all_grants_and_recent_conversion_provenance(self):
        source = self.current_snapshot()
        changed = source.replace("12:1:1,0", "12:1:0,0")
        self.assertEqual(compare(source, changed), [((12, 1), "1,0", "0,0")])
        for invalid in (
            source.replace("[#40] 12:1:1,0\n", "").replace("26,82", "26,81"),
            source.replace("[#40] 13:1:6,0,2,1,10,0\n", "").replace("26,82", "26,81"),
            source.replace("13:1:6,0,2,1,10,0", "13:1:6,0,1,1,10,0"),
            source.replace("12:1:1,0", "12:1:1,2"),
            "[#40] 0:0:0,10\n" + source,
        ):
            with self.assertRaises(ValueError):
                compare(invalid, invalid)

    def test_land_watch_receipt_detects_timer_change_and_lost_attempt(self):
        snapshot = self.current_snapshot()
        changed = snapshot.replace("8,90,1,1", "8,89,1,1").replace("12000301000", "12000300000")
        self.assertEqual(compare(snapshot, changed), [
            ((40, 0), "8,90,1,1", "8,89,1,1"),
            ((41, 0), "12000301000", "12000300000"),
        ])
        for damaged in (
            snapshot.replace("8,90,1,1", "6,90,1,1"),
            snapshot.replace("12000301000", "12001301000"),
            snapshot.replace("12000301000", "42000301000"),
            snapshot.replace("[#40] 41:0:12000301000\n", "").replace("26,82", "26,81"),
        ):
            with self.assertRaises(ValueError):
                last_snapshot(damaged)

    def test_accessory_slot_witness_distinguishes_stored_last_slot_and_equipped_bonuses(self):
        pocket = "001000010000001"
        refined = "000000000000001"
        worn = "000000000000002"
        row = f"[#40] 42:0:{pocket},{refined},{worn}"
        old = self.current_snapshot().replace("20:0:3=1,8=0,0", "20:0:3=0,8=0,15=1,0")
        old = old.replace("[#40] 99:0:26,82", f"{row}\n[#40] 99:0:27,83")
        moved = old.replace(worn, "000000000000004")
        self.assertEqual([key for key, _, _ in compare(old, moved)], [(42,0)])
        mastered = old.replace(refined, "000000000000002").replace("15=1,0", "15=2,0")
        self.assertEqual([key for key, _, _ in compare(old, mastered)], [(20,0), (42,0)])
        for invalid in (mastered.replace("15=2,0","15=1,0"),
                        old.replace(refined,"000000000000003").replace("15=1,0","15=3,0"),
                        old.replace(row+"\n", "").replace("27,83","27,82"),
                        old.replace(worn, "002000000000002"),
                        old.replace("15=1,0","15=0,0"),
                        old.replace(pocket,pocket[:-1])):
            with self.assertRaises(ValueError):
                compare(invalid, invalid)

    def test_runtime_accessory_receipt_uses_exact_owner_slots(self):
        from collections import defaultdict
        from pathlib import Path
        from jass_subset import run_functions

        source = Path(__file__).resolve().parents[1] / "src/audit.j"
        rows = {}
        s = dict(WC3PocRelicOwned=defaultdict(int,{21:True,53:True}),
                 WC3PocRelicRefined=defaultdict(int,{21:1,53:0}),
                 WC3PocRelicWearer=defaultdict(int,{21:2,53:3}),
                 WC3PocRelicCount=21, I2S=str,
                 WC3Poc_AuditRow=lambda p,k,n,data: rows.update({(p,k,n):data}))
        run_functions(s, [(source,"WC3Poc_BoolAsInt"),(source,"WC3Poc_AuditAccessories")])
        s["WC3Poc_AuditAccessories"](1,1)
        self.assertEqual(rows, {(1,42,0): "0"*20+"1,"+"0"*21+","+"0"*20+"3"})

    def test_v29_receipt_checks_exact_appended_slots_and_preserves_v28(self):
        owned = "0"*14+"1"
        zeros = "0"*15
        rows = "".join(f"[#40] 43:{f}:0,0,0,0,0\n" for f in range(1,6))
        old = self.current_snapshot().replace("20:0:3=1,8=0,0","20:0:15=0,0")
        old = old.replace("[#40] 99:0:26,82",f"[#40] 42:0:{owned},{zeros},{zeros}\n{rows}[#40] 99:0:28,88")
        new = old.replace("28,88","29,88").replace(f"{owned},{zeros},{zeros}",f"{owned}000001,{zeros}000001,{zeros}000003")
        new = new.replace("20:0:15=0,0","20:0:15=0,21=1,0")
        self.assertEqual(compare(old,old),[])
        self.assertEqual(compare(new,new),[])
        for wrong in (new.replace("29,88","28,88"), new.replace("21=1","21=0"),
                      old.replace("28,88","29,88")):
            with self.assertRaises(ValueError):
                last_snapshot(wrong)

    def test_campaign_logistics_detects_lost_rice_and_incomplete_war_state(self):
        owned, refined, worn = "001000010000000", "001000000000000", "000000000000000"
        base = self.current_snapshot().replace("[#40] 99:0:26,82",
            f"[#40] 42:0:{owned},{refined},{worn}\n[#40] 99:0:27,83")
        rows = "[#40] 43:1:2,3,12,2,3\n[#40] 43:2:1,0,10,0,0\n"
        rows += "".join(f"[#40] 43:{f}:0,0,8,0,0\n" for f in (3, 4, 5))
        snapshot = base.replace("99:0:27,83", "99:0:28,88").replace("[#40] 99",rows+"[#40] 99")
        lost = snapshot.replace("43:1:2,3,12,2,3", "43:1:2,3,12,1,3")
        self.assertEqual(compare(snapshot,lost), [((43,1),"2,3,12,2,3","2,3,12,1,3")])
        for invalid in (
            snapshot.replace("[#40] 43:5:0,0,8,0,0\n","").replace("28,88","28,87"),
            snapshot.replace("43:1:2,3,12,2,3","43:1:2,3,12,4,3"),
            snapshot.replace("43:2:1,0,10,0,0","43:2:0,0,10,0,0"),
            snapshot.replace("43:5:0,0,8,0,0","43:5:0,0,8,1,0"),
        ):
            with self.assertRaises(ValueError):
                last_snapshot(invalid)

    def test_runtime_campaign_logistics_reports_all_factions_reserve_and_budget(self):
        from collections import defaultdict
        from pathlib import Path
        from jass_subset import run_functions

        source = Path(__file__).resolve().parents[1] / "src/audit.j"
        pairs = ((2,3,11,2,4),(1,0,6,0,0),(0,0,10,0,0),(0,0,20,0,1),(0,0,5,0,0))
        state = {f"WC3Poc{name}": defaultdict(int,{i: row[j] for i,row in enumerate(pairs,1)})
                 for j,name in enumerate(("CoastalWar","FactionCampaignGoal","FactionWarChest",
                                          "FactionSupplyReserve","FactionExhaustion"))}
        seen = []
        state.update(WC3PocFactionCount=5,I2S=str,WC3Poc_AuditRow=lambda *row:seen.append(row))
        run_functions(state, [(source,"WC3Poc_AuditCampaignLogistics")])
        state["WC3Poc_AuditCampaignLogistics"](3)
        self.assertEqual(seen,[(3,43,i,",".join(map(str,row))) for i,row in enumerate(pairs,1)])

    def test_v30_documents_exact_late_freight_institutions_and_fittings(self):
        freight = "0"*25+"1"
        charts = ",".join("0"*n for n in (11,6,11,11))
        rows = "".join(f"[#40] 43:{f}:0,0,0,0,0\n" for f in range(1,6))
        accessories = ",".join(("001000010000000000000","001000000000000000000","0"*21))
        def fixture(version, count):
            bits = "0"*(count - 1) + "1"
            old = self.current_snapshot().replace(f"{charts}," + "0"*22, f"{charts},{bits}")
            old = old.replace("[#40] 34:0:0,"+"0"*22+",0"*22,
                              "[#40] 34:0:0,"+bits+",0"*(count-1)+",19")
            old = old.replace("9:0:0,1,0,0,0,0", "9:0:"+"0,"*44+"0")
            return old.replace("[#40] 99:0:26,82",
                               f"[#40] 42:0:{accessories}\n{rows}[#40] 99:0:{version},88")
        for count in (22,24,26):
            self.assertTrue(last_snapshot(fixture(29,count)))
        base = fixture(29,26)
        snapshot = base.replace("[#40] 99:0:29,88", "[#40] 44:0:0000000001\n[#40] 45:0:1,0,1\n[#40] 46:1:6,0\n[#40] 99:0:30,91")
        self.assertEqual(last_snapshot(snapshot)[32,0].split(",")[-1],freight)
        updated = snapshot.replace("0000000001\n[#40] 45","0000000000\n[#40] 45").replace("45:0:1,0,1","45:0:0,1,1")
        self.assertEqual([k for k,_,_ in compare(snapshot,updated)],[(44,0),(45,0)])
        for damaged in (
                snapshot.replace("46:1:6,0","46:1:4,0"),
                snapshot.replace("46:1:6,0","46:1:6,1"),
                snapshot.replace("[#40] 46:1:6,0\n","").replace("30,91","30,90"),
                snapshot.replace("44:0:0000000001","44:0:000000001"),
                snapshot.replace(f"{charts},{freight}", f"{charts},"+"0"*26),
                snapshot.replace("9:0:"+"0,"*44+"0", "9:0:"+"0,"*43+"0"),
                snapshot.replace("30,91","29,91")):
            with self.assertRaises(ValueError):
                last_snapshot(damaged)

    def test_runtime_outfit_serializes_exact_company_and_engine_stats(self):
        from pathlib import Path
        from jass_subset import run_functions
        source = Path(__file__).resolve().parents[1] / "src/audit.j"
        seen = []
        g = dict(WC3PocCompanyRole={17: 2}, WC3PocCompanyRations={17: 4},
                 WC3PocCompanyVariant={17: 8}, WC3PocCompanyFieldWork={17: True},
                 WC3PocCompanyKit={17: 2}, I2S=str, R2I=int,
                 GetUnitMoveSpeed=lambda u: 264, BlzGetUnitArmor=lambda u: -0.5,
                 BlzGetUnitBaseDamage=lambda u, attack: 19,
                 WC3Poc_AuditRow=lambda p,k,n,value: seen.append((p,k,n,value)))
        run_functions(g, [(source, "WC3Poc_" + name) for name in ("BoolAsInt", "AuditCompany")])
        g["WC3Poc_AuditCompany"](2, 1, 17, "bowmen")
        self.assertEqual(seen, [(2,17,1,"2,4,264"), (2,47,1,"8,1,2,-500,19")])

    def test_v31_requires_outfit_row_for_each_living_company(self):
        charts = ",".join("0"*n for n in (11,6,11,11))
        base = self.current_snapshot().replace(f"{charts}," + "0"*22, f"{charts}," + "0"*26)
        base = base.replace("[#40] 34:0:0,"+"0"*22+",0"*22,
                            "[#40] 34:0:0,"+"0"*26+",0"*26)
        base = base.replace("9:0:0,1,0,0,0,0","9:0:"+"0,"*44+"0")
        accessories = ",".join(("001000010000000000000","001000000000000000000","0"*21))
        rows = "".join(f"[#40] 43:{f}:0,0,0,0,0\n" for f in range(1,6))
        shared = f"[#40] 42:0:{accessories}\n{rows}[#40] 44:0:0000000000\n[#40] 45:0:0,0,0\n[#40] 46:1:0,0\n"
        with_company = shared + "[#40] 17:1:2,4,264\n"
        old = base.replace("[#40] 99:0:26,82", with_company + "[#40] 99:0:30,92")
        self.assertTrue(last_snapshot(old))
        new = old.replace("[#40] 99:0:30,92", "[#40] 47:1:8,1,2,-500,19\n[#40] 99:0:31,93")
        self.assertEqual(compare(new, new), [])
        v32 = new.replace("9:0:"+"0,"*44+"0", "9:0:"+"0,"*45+"0").replace("31,93","32,93")
        self.assertEqual(compare(v32, v32), [])
        expanded = ",".join(bits + "0000" for bits in accessories.split(","))
        v33 = v32.replace(accessories, expanded).replace("32,93", "33,93")
        self.assertEqual(compare(v33, v33), [])
        v34 = v33.replace("46:1:0,0", "46:1:5,0").replace(
            "[#40] 99:0:33,93", "[#40] 48:0:1,2,1,0,1\n[#40] 49:0:00000000000\n[#40] 99:0:34,95")
        stale = v34.replace("48:0:1,2,1,0,1", "48:0:1,2,-1,0,1")
        self.assertEqual([row[0] for row in compare(v34, stale)], [(48, 0)])
        for wrong in (
            v34.replace("48:0:1,2,1,0,1", "48:0:1,2,1,1,1"),
            v34.replace("48:0:1,2,1,0,1", "48:0:1,2,2,0,1"),
            v34.replace("49:0:00000000000", "49:0:00000000004"),
            v34.replace("49:0:00000000000", "49:0:02000000000"),
        ):
            with self.assertRaises(ValueError):
                last_snapshot(wrong)

        round_now = int(last_snapshot(v34)[(0, 0)].split(",")[1])
        row = f"50:0:0,0,1,{round_now + 5},1"
        v35 = v34.replace("[#40] 99:0:34,95", f"[#40] {row}\n[#40] 99:0:35,96")
        self.assertEqual(compare(v35, v35), [])
        v36 = v35.replace("48:0:1,2,1,0,1","48:0:3,3,1,1,1,0").replace("35,96","36,96")
        self.assertEqual(compare(v36, v36), [])
        def expand_opening(text, closed="00", fulfilled="00", dates="0,0"):
            return (text.replace(f"{charts}," + "0"*26, f"{charts}," + "0"*26 + closed)
                    .replace("34:0:0,"+"0"*26+",0"*26, "34:0:0,"+"0"*26+fulfilled+",0"*26+","+dates)
                    .replace("9:0:"+"0,"*45+"0", "9:0:"+"0,"*48+"0")
                    .replace("36,96","37,96"))

        v37 = expand_opening(v36)
        self.assertEqual(compare(v37, v37), [])
        completed = expand_opening(v36, "11", "10", "12,0")
        self.assertEqual([part[0] for part in compare(v37,completed)], [(32,0),(34,0)])
        self.assertEqual(last_snapshot(completed)[32,0].split(",")[-1][-2:],"11")
        self.assertEqual(last_snapshot(completed)[34,0].split(",")[1][-2:],"10")
        for malformed in (v37.replace("37,96","36,96"), v36.replace("36,96","37,96")):
            with self.assertRaisesRegex(ValueError, "freight slots"):
                last_snapshot(malformed)
        with self.assertRaisesRegex(ValueError, "fulfilled freight"):
            last_snapshot(expand_opening(v36, "01", "10", "12,0"))
        with self.assertRaisesRegex(ValueError, "dated campaign"):
            last_snapshot(v37.replace("9:0:"+"0,"*48+"0", "9:0:"+"0,"*45+"0"))
        with self.assertRaisesRegex(ValueError, "dated campaign"):
            last_snapshot(v36.replace("9:0:"+"0,"*45+"0", "9:0:"+"0,"*48+"0"))
        late = v37.replace("99:0:37,96","7:259:255=511,256=513,257=-1,259=519,0\n[#40] 99:0:37,97")
        self.assertEqual(last_snapshot(late)[7,259],"255=511,256=513,257=-1,259=519,0")
        self.assertEqual([part[0] for part in compare(late,late.replace("259=519","259=518"))],[(7,259)])
        for bad in (late.replace("259=519","259=513"),late.replace("257=-1","256=-1"),
                    late.replace("255=511","250=500"),late.replace("7:259:","7:260:"),
                    late.replace("259=519,0","259=519,1")):
            with self.assertRaisesRegex(ValueError, "personal story outcome"):
                last_snapshot(bad)
        # v38 matches the actual 49-milestone catalog and exact story
        # chunk boundaries, including retained v37 compatibility above.
        v38 = v37.replace("9:0:"+"0,"*48+"0","9:0:"+"0,"*49+"0").replace("99:0:37,96","99:0:38,96")
        self.assertTrue(last_snapshot(v38))
        predecessor=v37.replace("9:0:"+"0,"*48+"0","9:0:"+"0,"*49+"0")
        self.assertTrue(last_snapshot(predecessor))
        with self.assertRaisesRegex(ValueError,"dated campaign"):
            last_snapshot(v37.replace("9:0:"+"0,"*48+"0","9:0:"+"0,"*50+"0"))
        v38late=v38.replace("99:0:38,96","7:260:259=519,260=520,0\n[#40] 7:263:261=522,263=-1,0\n[#40] 99:0:38,98")
        self.assertEqual(last_snapshot(v38late)[7,260],"259=519,260=520,0")
        self.assertEqual(last_snapshot(v38late)[7,263],"261=522,263=-1,0")
        for wrong in (v38late.replace("7:263:","7:264:"),v38late.replace("261=522","260=520"),v38late.replace("263=-1","263=519")):
            with self.assertRaisesRegex(ValueError,"personal story outcome"):
                last_snapshot(wrong)
        with self.assertRaisesRegex(ValueError,"dated campaign"):
            last_snapshot(v38.replace("9:0:"+"0,"*49+"0","9:0:"+"0,"*48+"0"))
        for field in ("3,3,1,1,0,0", "2,3,1,1,0,0", "3,3,1,1,1,1"):
            with self.assertRaisesRegex(ValueError, "survey receipt"):
                last_snapshot(v36.replace("3,3,1,1,1,0",field))
        with self.assertRaisesRegex(ValueError, "receipt version"):
            last_snapshot(v36.replace("36,96","35,96"))
        paused_row = row[:-1] + "0"
        self.assertEqual([part[0] for part in compare(v35, v35.replace(row, paused_row))], [(50, 0)])
        for bad in ("50:0:1,0,0,0,0", "50:0:13,0,0,0,0", f"50:0:0,0,1,{round_now},1",
                    "50:0:0,0,1,0,0", f"50:0:0,{round_now + 4},0,0,0", f"50:0:0,0,1,{round_now + 11},0"):
            with self.assertRaisesRegex(ValueError, "grain and exchange"):
                last_snapshot(v35.replace(row, bad))
        for wrong in (v35.replace("35,96","34,96"), v34.replace("34,95","35,95")):
            with self.assertRaisesRegex(ValueError, "incomplete"):
                last_snapshot(wrong)

        for wrong in (v33.replace("33,93", "32,93"), v32.replace("32,93", "33,93")):
            with self.assertRaisesRegex(ValueError, "accessory slots"):
                last_snapshot(wrong)

        for wrong in (new.replace("31,93","32,93"),v32.replace("32,93","31,93")):
            with self.assertRaisesRegex(ValueError,"incomplete dated"):
                last_snapshot(wrong)
        self.assertEqual([row[0] for row in compare(new, new.replace("8,1,2,-500,19", "8,0,0,500,14"))], [(47, 1)])
        for bad in (new.replace("31,93", "30,93"),
                    new.replace("[#40] 47:1:8,1,2,-500,19\n","").replace("31,93","31,92"),
                    new.replace("[#40] 17:1:2,4,264\n","").replace("31,93","31,92"),
                    new.replace("47:1:8,1,2", "47:2:8,1,2"),
                    new.replace("47:1:8,1,2", "47:1:8,0,2"),
                    new.replace("17:1:2,4,264", "17:1:2,11,264")):
            with self.assertRaises(ValueError):
                last_snapshot(bad)

    def test_runtime_receipt_reports_exact_institution_owner_and_late_slots(self):
        from collections import defaultdict
        from pathlib import Path
        from jass_subset import run_functions
        source = Path(__file__).resolve().parents[1] / "src/audit.j"
        seen = {}
        g = dict(WC3PocBranchStudyCount=10, WC3PocBranchStudyDone=defaultdict(bool,{10:True,41:True}),
                 WC3PocDispatchCount=28, WC3PocDispatchFulfilled=defaultdict(bool,{26:True,91:True,92:True}),
                 WC3PocDispatchRenewAfter=defaultdict(int,{26:12,91:18,92:23}),
                 WC3PocDispatchRenewing=defaultdict(bool,{1:True}), I2S=str,
                 WC3Poc_AuditRow=lambda p,k,n,data:seen.update({(p,k,n):data}))
        run_functions(g,[(source,"WC3Poc_"+name) for name in
                         ("BoolAsInt","AuditInstitutions","AuditStandingFreight")])
        g["WC3Poc_AuditInstitutions"](1,1)
        g["WC3Poc_AuditStandingFreight"](1,1)
        self.assertEqual(seen[(1,44,0)],"0000000010")
        values=seen[(1,34,0)].split(",")
        self.assertEqual(len(values),30)
        self.assertEqual(values[0:2],["1","0"*26+"11"])
        self.assertEqual(values[-2:],["18","23"])
