"""Unit tests for A* Search (Manhattan, Euclidean, and Non-Admissible)."""

import unittest

from algorithms.astar import astar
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


class TestAStar(unittest.TestCase):
    def test_admissible_heuristics_match_ucs_optimal_cost(self) -> None:
        grid = build_grid([
            "S.WWWWWW..E",
            ".#WWWWWW.#.",
            ".#MMMMMM.#.",
            ".#.......#.",
            ".#########.",
            "...........",
        ])
        ucs_res = ucs(grid)
        man_res = astar(grid, heuristic_mode="manhattan")
        euc_res = astar(grid, heuristic_mode="euclidean")

        self.assertTrue(ucs_res.success)
        self.assertTrue(man_res.success)
        self.assertTrue(euc_res.success)

        self.assertEqual(man_res.path_cost, ucs_res.path_cost)
        self.assertEqual(euc_res.path_cost, ucs_res.path_cost)
        # Manhattan heuristic should guide A* to expand no more nodes than UCS
        self.assertLessEqual(man_res.expanded_nodes, ucs_res.expanded_nodes)

    def test_non_admissible_mode_runs_and_finds_valid_path(self) -> None:
        grid = build_grid([
            "S...M...E",
            ".###.###.",
            ".........",
        ])
        res = astar(grid, heuristic_mode="non_admissible")
        self.assertTrue(res.success)
        self.assertEqual(res.path[0], grid.start_pos)
        self.assertEqual(res.path[-1], grid.end_pos)

    def test_direct_path_and_adjacent(self) -> None:
        grid = Grid(2, 2)
        grid.set_start(0, 0)
        grid.set_end(0, 1)
        res = astar(grid, heuristic_mode="manhattan")
        self.assertTrue(res.success)
        self.assertEqual(res.path_length, 1)
        self.assertEqual(res.path_cost, 1.0)

    def test_no_solution_surrounded_by_walls(self) -> None:
        grid = build_grid([
            "#####",
            "#S#E#",
            "#####",
        ])
        for mode in ("manhattan", "euclidean", "non_admissible"):
            res = astar(grid, heuristic_mode=mode)
            self.assertFalse(res.success)
            self.assertEqual(res.path, [])

    def test_multiple_paths_and_large_open_grid(self) -> None:
        grid = Grid(15, 20)
        ucs_res = ucs(grid)
        astar_res = astar(grid, heuristic_mode="manhattan")
        self.assertTrue(astar_res.success)
        self.assertEqual(astar_res.path_cost, ucs_res.path_cost)
        self.assertLess(astar_res.expanded_nodes, ucs_res.expanded_nodes)


if __name__ == "__main__":
    unittest.main()
