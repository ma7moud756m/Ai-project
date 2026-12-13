"""Unit tests for Breadth-First Search (BFS)."""

import unittest

from algorithms.bfs import bfs
from core.cell import CellType
from core.grid import Grid


def build_grid(lines: list[str]) -> Grid:
    """Create a Grid from ASCII lines (., #, S, E, M, W)."""
    rows = len(lines)
    cols = len(lines[0])
    grid = Grid(rows, cols)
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


class TestBFS(unittest.TestCase):
    def test_direct_path(self) -> None:
        grid = build_grid([
            "S...E",
            ".....",
        ])
        result = bfs(grid)
        self.assertTrue(result.success)
        self.assertEqual(result.path_length, 4)
        self.assertEqual(result.path[0], grid.start_pos)
        self.assertEqual(result.path[-1], grid.end_pos)

    def test_adjacent_start_and_end(self) -> None:
        grid = Grid(2, 2)
        grid.set_start(0, 0)
        grid.set_end(0, 1)
        result = bfs(grid)
        self.assertTrue(result.success)
        self.assertEqual(result.path_length, 1)
        self.assertEqual(result.path, [(0, 0), (0, 1)])

    def test_multiple_paths_finds_shortest_unweighted(self) -> None:
        grid = build_grid([
            "S...E",
            ".###.",
            ".....",
        ])
        result = bfs(grid)
        self.assertTrue(result.success)
        # Top direct path is 4 steps; bottom detour is 8 steps
        self.assertEqual(result.path_length, 4)

    def test_no_solution(self) -> None:
        grid = build_grid([
            "S.#.E",
            "..#..",
            "..#..",
        ])
        result = bfs(grid)
        self.assertFalse(result.success)
        self.assertEqual(result.path, [])
        self.assertEqual(result.path_length, 0)
        self.assertEqual(result.path_cost, 0.0)

    def test_surrounded_by_walls(self) -> None:
        grid = build_grid([
            "#####",
            "#S.E#",
            "#####",
        ])
        result = bfs(grid)
        self.assertTrue(result.success)
        self.assertEqual(result.path_length, 2)

    def test_different_maze_sizes_and_clean_state(self) -> None:
        for rows, cols in [(4, 4), (10, 15), (18, 22)]:
            grid = Grid(rows, cols)
            result = bfs(grid)
            self.assertTrue(result.success)
            self.assertEqual(result.path_length, (rows - 1) + (cols - 1))
            # Algorithm must not mutate Grid visual_state directly
            self.assertIsNone(grid.get_cell(0, 1).visual_state)


if __name__ == "__main__":
    unittest.main()
