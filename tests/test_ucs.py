"""Unit tests for Uniform Cost Search (UCS)."""

import unittest

from algorithms.bfs import bfs
from algorithms.ucs import ucs
from core.cell import CellType
from core.grid import Grid


def build_grid(lines: list[str]) -> Grid:
    grid = Grid(len(lines), len(lines[0]))
    mapping = {
        ".": CellType.EMPTY,
        "#": CellType.WALL,
        "S": CellType.START,
        "E": CellType.END,
        "M": CellType.MUD,
        "W": CellType.WATER,
    }
    for r, line in enumerate(lines):
        for c, ch in enumerate(line):
            terrain = mapping[ch]
            if terrain == CellType.START:
                grid.set_start(r, c)
            elif terrain == CellType.END:
                grid.set_end(r, c)
            else:
                grid.set_cell_type(r, c, terrain)
    return grid


class TestUCS(unittest.TestCase):
    def test_weighted_terrain_avoids_expensive_water(self) -> None:
        # Top path: S -> W -> W -> E = 3 steps, cost = 5 + 5 + 1 = 11
        # Bottom path: S -> (1,0) -> (1,1) -> (1,2) -> (1,3) -> E = 5 steps, cost = 5
        grid = build_grid([
            "SWWE",
            "....",
        ])
        bfs_res = bfs(grid)
        ucs_res = ucs(grid)

        self.assertTrue(bfs_res.success)
        self.assertTrue(ucs_res.success)
        self.assertEqual(bfs_res.path_length, 3)
        self.assertEqual(bfs_res.path_cost, 11.0)

        self.assertEqual(ucs_res.path_cost, 5.0)
        self.assertEqual(ucs_res.path_length, 5)

    def test_mud_vs_empty_choice(self) -> None:
        # Top through Mud: S -> M -> M -> E = cost 3 + 3 + 1 = 7
        # Bottom empty detour: 7 steps -> cost 7, or 5 steps -> cost 5
        grid = build_grid([
            "SMME",
            "....",
        ])
        ucs_res = ucs(grid)
        self.assertTrue(ucs_res.success)
        self.assertEqual(ucs_res.path_cost, 5.0)

    def test_direct_path_and_adjacent_cells(self) -> None:
        grid = Grid(2, 3)
        grid.set_start(0, 0)
        grid.set_end(0, 1)
        res = ucs(grid)
        self.assertTrue(res.success)
        self.assertEqual(res.path_length, 1)
        self.assertEqual(res.path_cost, 1.0)

    def test_no_solution_with_walls(self) -> None:
        grid = build_grid([
            "#####",
            "#S#E#",
            "#M#W#",
            "#####",
        ])
        res = ucs(grid)
        self.assertFalse(res.success)
        self.assertEqual(res.path, [])
        self.assertEqual(res.path_cost, 0.0)

    def test_different_sizes(self) -> None:
        for rows, cols in [(5, 5), (12, 16)]:
            grid = Grid(rows, cols)
            res = ucs(grid)
            self.assertTrue(res.success)
            self.assertEqual(res.path_cost, float((rows - 1) + (cols - 1)))


if __name__ == "__main__":
    unittest.main()
