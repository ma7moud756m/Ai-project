"""Unit tests for Depth-First Search (DFS)."""

import unittest

from algorithms.dfs import dfs
from core.cell import CellType
from core.grid import Grid


def is_valid_4way_path(grid: Grid, path: list[tuple[int, int]]) -> bool:
    """Verify path connects Start to End using valid 4-way walkable steps."""
    if not path or path[0] != grid.start_pos or path[-1] != grid.end_pos:
        return False
    for r, c in path:
        if not grid.in_bounds(r, c) or not grid.get_cell(r, c).is_walkable():
            return False
    for (r1, c1), (r2, c2) in zip(path, path[1:]):
        if abs(r1 - r2) + abs(c1 - c2) != 1:
            return False
    return True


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


class TestDFS(unittest.TestCase):
    def test_direct_path(self) -> None:
        grid = build_grid([
            "S...E",
        ] if False else [
            "S...E",
            "#####",
        ])
        result = dfs(grid)
        self.assertTrue(result.success)
        self.assertTrue(is_valid_4way_path(grid, result.path))
        self.assertEqual(result.path_length, 4)

    def test_multiple_paths_valid_even_if_not_shortest(self) -> None:
        grid = build_grid([
            "S....",
            ".....",
            "....E",
        ])
        result = dfs(grid)
        self.assertTrue(result.success)
        self.assertTrue(is_valid_4way_path(grid, result.path))
        # Shortest possible is 6 steps; DFS is allowed to be >= 6
        self.assertGreaterEqual(result.path_length, 6)

    def test_no_solution(self) -> None:
        grid = build_grid([
            "S.#..",
            "..#.E",
            "..#..",
        ])
        result = dfs(grid)
        self.assertFalse(result.success)
        self.assertEqual(result.path, [])

    def test_adjacent_start_and_end(self) -> None:
        grid = Grid(3, 3)
        grid.set_start(1, 1)
        grid.set_end(2, 1)
        result = dfs(grid)
        self.assertTrue(result.success)
        self.assertTrue(is_valid_4way_path(grid, result.path))

    def test_surrounded_by_walls(self) -> None:
        grid = build_grid([
            "######",
            "#S..##",
            "#.#..#",
            "#...E#",
            "######",
        ])
        result = dfs(grid)
        self.assertTrue(result.success)
        self.assertTrue(is_valid_4way_path(grid, result.path))


if __name__ == "__main__":
    unittest.main()
