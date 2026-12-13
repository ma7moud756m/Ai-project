"""Unit tests for Greedy Best-First Search and Maze File I/O."""

import tempfile
import unittest
from pathlib import Path

from algorithms.greedy import greedy_best_first
from core.cell import CellType
from core.grid import Grid


class TestGreedyAndGrid(unittest.TestCase):
    def test_greedy_finds_path_on_open_grid(self) -> None:
        grid = Grid(10, 12)
        res = greedy_best_first(grid)
        self.assertTrue(res.success)
        self.assertEqual(res.path[0], grid.start_pos)
        self.assertEqual(res.path[-1], grid.end_pos)

    def test_greedy_suboptimal_on_weighted_terrain(self) -> None:
        grid = Grid(2, 4)
        grid.set_start(0, 0)
        grid.set_end(0, 3)
        grid.set_cell_type(0, 1, CellType.WATER)
        grid.set_cell_type(0, 2, CellType.WATER)

        res = greedy_best_first(grid)
        self.assertTrue(res.success)
        # Greedy walks straight across Water (cost 11) instead of cheaper detour (cost 5)
        self.assertEqual(res.path_cost, 11.0)

    def test_greedy_no_solution(self) -> None:
        grid = Grid(3, 3)
        grid.set_start(0, 0)
        grid.set_end(2, 2)
        grid.set_cell_type(0, 1, CellType.WALL)
        grid.set_cell_type(1, 0, CellType.WALL)

        res = greedy_best_first(grid)
        self.assertFalse(res.success)
        self.assertEqual(res.path, [])

    def test_save_and_load_roundtrip(self) -> None:
        grid = Grid(4, 5)
        grid.set_cell_type(1, 1, CellType.WALL)
        grid.set_cell_type(2, 2, CellType.MUD)
        grid.set_cell_type(2, 3, CellType.WATER)

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "maze.txt"
            grid.save_to_file(p)
            loaded = Grid.load_from_file(p)
            self.assertEqual(str(loaded), str(grid))


if __name__ == "__main__":
    unittest.main()
