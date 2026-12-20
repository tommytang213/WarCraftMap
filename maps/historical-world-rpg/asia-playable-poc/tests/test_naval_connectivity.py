import unittest

from verify_private_candidate import connected_moorings, water_corridor, water_steps


class NavalConnectivityTests(unittest.TestCase):
    def test_a_single_floatable_cell_gap_cannot_connect_berths(self):
        width, height = 11, 9
        grid = bytearray(width * height)
        points = {(2, 4), (8, 4)}
        for y in range(height):
            if y != 4:
                grid[y*width + 5] = 0x40
        self.assertEqual(connected_moorings(width, height, grid, lambda x, y: True, points), 1)
        grid[3*width+5] = grid[5*width+5] = 0
        self.assertEqual(connected_moorings(width, height, grid, lambda x, y: True, points), 2)

    def test_dry_route_with_open_static_flags_does_not_count_as_water(self):
        width, height = 11, 9
        points = {(2, 4), (8, 4)}
        mask = bytearray(width * height)
        self.assertEqual(connected_moorings(width, height, mask, lambda x, y: x != 5, points), 1)
        self.assertEqual(connected_moorings(width, height, mask, lambda x, y: True, set()), 0)

    def test_convoy_corridor_lengths_follow_water_and_reject_unreachable_destination(self):
        width, height = 11, 9
        grid = bytearray(width * height)
        source, target = (4 * width + x for x in (2, 8))
        clear = water_corridor(width, height, grid, lambda x, y: True)
        self.assertEqual(water_steps(width, clear, source, target), 6)
        self.assertEqual(water_steps(width, clear, target, source), 6)
        for y in range(2, 7):
            grid[y*width+5] = 0x40
        clear = water_corridor(width, height, grid, lambda x, y: True)
        self.assertIsNone(water_steps(width, clear, source, target))
        grid = bytearray(width * height)
        grid[4*width+5] = 0x40
        clear = water_corridor(width, height, grid, lambda x, y: True)
        self.assertEqual(water_steps(width, clear, source, target), 10)
