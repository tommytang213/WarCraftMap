"""Verify exact catalog conservation and independent startup callback ordering."""
import re
import unittest

from world_boot import CATALOG_BATCH, segment_startup


def fixture(rows):
    return (b"function WC3Poc_PortsInit takes nothing returns nothing\n"
            b"    local integer i = 0\n    set WC3PocPortCount = 11\n" + rows +
            b"    set WC3PocStorySeed = 1\nendfunction\n"
            b"function WC3Poc_TestTick takes nothing returns nothing\n"
            b"    local integer i = 0\n    set i = 1\nendfunction\n"
            b"function WC3Poc_Init takes nothing returns nothing\n"
            b"    local trigger chat = null\n    if WC3PocStarted then\n"
            b"        return\n    endif\n    set WC3PocStarted = true\n"
            b"    call WC3Poc_PortsInit()\n    call WC3Poc_MarketInit()\n"
            b"    call WC3Poc_HistoryInit()\n    call WC3Poc_WorldServicesInit()\n"
            b"    call WC3Poc_DeedsInit()\n    set chat = CreateTrigger()\n"
            b"    call TimerStart(CreateTimer(), 1.0, true, function WC3Poc_TestTick)\nendfunction\n")


class WorldBootTests(unittest.TestCase):
    def test_bounded_batches_preserve_each_catalog_write_and_dependency_order(self):
        rows = b"".join(b"    set WC3PocStoryPort[%d] = 1\n" % i for i in range(1030))
        result = segment_startup(fixture(rows))
        chunks = re.findall(rb"(?ms)^function WC3Poc_LoadPortRows\d+ takes nothing returns nothing\n(.*?)^endfunction\n", result)
        self.assertEqual(b"".join(chunks), b"    set WC3PocPortCount = 11\n" + rows)
        self.assertTrue(all(len(chunk.splitlines()) <= CATALOG_BATCH for chunk in chunks))
        order = re.findall(rb"(?m)^        call (WC3Poc_(?:LoadPortRows\d+|\w+Init|BootHooks))\(\)$", result)
        self.assertEqual(order, [b"WC3Poc_LoadPortRows1", b"WC3Poc_LoadPortRows2", b"WC3Poc_LoadPortRows3",
                                 b"WC3Poc_PortsInit", b"WC3Poc_MarketInit", b"WC3Poc_HistoryInit",
                                 b"WC3Poc_WorldServicesInit", b"WC3Poc_BootHooks"])
        self.assertIn(b"if WC3PocBootComplete or GetExpiredTimer() != WC3PocBootTimer then", result)
        self.assertIn(b"if WC3PocBootEntered then\n        set WC3PocBootInterrupted = true\n        call DestroyTimer", result)
        self.assertIn(b"set WC3PocBootComplete = true\n        call DestroyTimer(WC3PocBootTimer)", result)
        self.assertIn(b"local integer i = 0\n    if not WC3PocBootComplete then\n        return", result)
        self.assertIn(b"call WC3Poc_DeedsInit()\n    set WC3PocBootTimer", result)
        self.assertEqual(result.count(b"call TimerStart(WC3PocBootTimer,"), 1)

    def test_rejects_catalog_with_control_flow_or_local_dependencies(self):
        with self.assertRaisesRegex(ValueError, "catalog assignments"):
            segment_startup(fixture(b"    call SomeUnboundedOperation()\n"))

    def test_history_and_world_assets_have_individual_bounded_phases_before_hooks(self):
        history_rows=b"".join(b"    set WC3PocHistoryTitle[%d] = \"event\"\n" % i for i in range(412))
        site_rows=(b"    set WC3PocWorldSkin[2] = 'ZHB2'\n"+
                   b"".join(b'    call WC3Poc_WorldPlace(%d, 2, 0., 0., 0., "wharf")\n' % i for i in range(1,19)))
        history=(b"function WC3Poc_HistoryInit takes nothing returns nothing\n"
                 b"    local trigger chat = CreateTrigger()\n    local integer i = 0\n"
                 +history_rows+b"    loop\n        exitwhen i > 0\n    endloop\nendfunction\n")
        layout=(b"function WC3Poc_WorldPlaceSites takes nothing returns nothing\n"+site_rows+b"endfunction\n"
                b"function WC3Poc_WorldServicesInit takes nothing returns nothing\n"
                b"    set WC3PocWorldObject = InitHashtable()\n    call WC3Poc_WorldPlaceSites()\n"
                b"    set WC3PocWorldLive = true\nendfunction\n")
        result=segment_startup(history+layout+fixture(b""))
        def chunks(name):
            return re.findall(rb"(?ms)^function WC3Poc_Load"+name+rb"\d+ takes nothing returns nothing\n(.*?)^endfunction\n",result)
        self.assertEqual(b"".join(chunks(b"HistoryRows")),history_rows)
        self.assertEqual(b"".join(chunks(b"WorldSites")),b"    set WC3PocWorldObject = InitHashtable()\n"+site_rows)
        self.assertEqual([len(x.splitlines()) for x in chunks(b"HistoryRows")],[192,192,28])
        self.assertEqual([len(x.splitlines()) for x in chunks(b"WorldSites")],[8,8,4])
        self.assertLess(result.index(b"        call WC3Poc_LoadHistoryRows3()"),result.index(b"        call WC3Poc_HistoryInit()"))
        self.assertLess(result.index(b"        call WC3Poc_LoadWorldSites3()"),result.index(b"        call WC3Poc_WorldServicesInit()"))
        self.assertNotIn(b"call WC3Poc_WorldPlaceSites()",result)
        self.assertEqual(result.count(b"set WC3PocWorldObject = InitHashtable()"),1)
        with self.assertRaisesRegex(ValueError,"unexpected executable work"):
            segment_startup(history+layout.replace(b"    set WC3PocWorldSkin[2] = 'ZHB2'",b"    call Unsafe()")+fixture(b""))

    def test_generated_boot_is_single_use_and_stops_after_interrupted_phase(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from jass_subset import run_functions

        packed_boot_script = getattr(self, "packed_boot_script", None)
        generated = packed_boot_script.read_bytes() if packed_boot_script else segment_startup(fixture(b""))
        calls = []
        expired = ["other"]
        owned = "boot"
        state = dict(
            WC3PocBootTimer=owned, WC3PocBootStage=0, WC3PocBootEntered=False,
            WC3PocBootComplete=False, WC3PocBootInterrupted=False,
            GetExpiredTimer=lambda: expired[0],
            DestroyTimer=lambda t: calls.append(("destroy", t)),
        )
        stages = re.findall(
            rb"(?m)^    (?:if|elseif) WC3PocBootStage == \d+ then\n"
            rb"((?:        call WC3Poc_\w+\(\)\n)+)", generated)
        phases = [[n.decode() for n in re.findall(rb"call (\w+)", stage)]
                  for stage in stages]
        self.assertTrue(phases)
        for phase in (name for stage in phases for name in stage):
            state[phase] = lambda name=phase: calls.append(name)
        with TemporaryDirectory() as directory:
            script = Path(directory) / "generated.j"
            script.write_bytes(generated)
            run_functions(state, [(script, "WC3Poc_BootStep")])
        step = state["WC3Poc_BootStep"]
        step()
        self.assertEqual(calls, [])
        self.assertEqual(state["WC3PocBootStage"], 0)
        expired[0] = owned
        expected = []
        for index, stage in enumerate(phases, 1):
            step()
            expected.extend(stage)
            self.assertEqual(calls, expected)
            self.assertEqual(state["WC3PocBootStage"], index)
            self.assertFalse(state["WC3PocBootComplete"])
        step()
        step()
        self.assertEqual(calls, expected + [("destroy", owned)])
        self.assertTrue(state["WC3PocBootComplete"])
        self.assertIsNone(state["WC3PocBootTimer"])

        def fail():
            calls.append("partial phase")
            raise RuntimeError("test callback did not return")

        calls.clear()
        state.update(WC3PocBootTimer=owned, WC3PocBootStage=0,
                     WC3PocBootComplete=False)
        state[phases[0][0]] = fail
        with self.assertRaisesRegex(RuntimeError, "did not return"):
            step()
        step()
        step()
        self.assertEqual(calls, ["partial phase", ("destroy", owned)])
        self.assertTrue(state["WC3PocBootInterrupted"])
        self.assertFalse(state["WC3PocBootComplete"])
        self.assertIsNone(state["WC3PocBootTimer"])

    def test_packed_startup_audit_rejects_dropped_phase_and_unguarded_periodic_work(self):
        from verify_private_candidate import verify_packed_boot

        combined = (
            b"function WC3Poc_HistoryInit takes nothing returns nothing\n"
            b"    local trigger chat = CreateTrigger()\n    local integer i = 0\n"
            b"    set WC3PocHistoryTitle[1] = \"event\"\n"
            b"    loop\n        exitwhen i > 0\n    endloop\nendfunction\n"
            b"function WC3Poc_WorldPlaceSites takes nothing returns nothing\n"
            b"    call WC3Poc_WorldPlace(1, 2, 0., 0., 0., \"wharf\")\nendfunction\n"
            b"function WC3Poc_WorldServicesInit takes nothing returns nothing\n"
            b"    set WC3PocWorldObject = InitHashtable()\n    call WC3Poc_WorldPlaceSites()\n"
            b"endfunction\n" + fixture(b"")
        )
        packed = segment_startup(combined)
        self.assertEqual(verify_packed_boot(packed)["guardedPeriodicCallbacks"], 1)
        with self.assertRaisesRegex(ValueError, "packed boot phases are not contiguous"):
            verify_packed_boot(packed.replace(b"set WC3PocBootStage = 1\n", b"set WC3PocBootStage = 7\n"))
        with self.assertRaisesRegex(ValueError, "WorldSites do not all load"):
            verify_packed_boot(packed.replace(
                b"call WC3Poc_LoadWorldSites1()", b"call WC3Poc_WorldPlaceSites()"))
        with self.assertRaisesRegex(ValueError, "periodic callback can run before boot completes"):
            verify_packed_boot(packed.replace(
                b"    if not WC3PocBootComplete then\n        return\n    endif\n", b""))
