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
