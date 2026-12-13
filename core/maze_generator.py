"""Maze generation utilities and predefined example mazes."""

from collections import deque
from pathlib import Path
import random

from core.cell import CellType
from core.grid import Grid


def _is_reachable(grid: Grid) -> bool:
    """Return True if End can be reached from Start using 4-way movement."""
    queue: deque[tuple[int, int]] = deque([grid.start_pos])
    visited: set[tuple[int, int]] = {grid.start_pos}

    while queue:
        row, col = queue.popleft()
        if (row, col) == grid.end_pos:
            return True
        for neighbor in grid.get_neighbors(row, col):
            if neighbor.position not in visited:
                visited.add(neighbor.position)
                queue.append(neighbor.position)

    return False


def _carve_guarantee_path(grid: Grid, rng: random.Random) -> None:
    """Carve a randomized monotonic-plus-jitter path from Start to End."""
    row, col = grid.start_pos
    end_row, end_col = grid.end_pos

    while (row, col) != (end_row, end_col):
        possible_moves: list[tuple[int, int]] = []
        if row < end_row:
            possible_moves.append((row + 1, col))
        elif row > end_row:
            possible_moves.append((row - 1, col))

        if col < end_col:
            possible_moves.append((row, col + 1))
        elif col > end_col:
            possible_moves.append((row, col - 1))

        # Occasionally add a small sideways step for a less predictable corridor
        if rng.random() < 0.25:
            for d_r, d_c in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = row + d_r, col + d_c
                if grid.in_bounds(nr, nc):
                    possible_moves.append((nr, nc))

        row, col = rng.choice(possible_moves)
        if (row, col) not in (grid.start_pos, grid.end_pos):
            if grid.get_cell(row, col).terrain_type == CellType.WALL:
                grid.set_cell_type(row, col, CellType.EMPTY)


def _apply_terrain_distribution(
    grid: Grid,
    mud_density: float,
    water_density: float,
    rng: random.Random,
) -> None:
    """Sprinkle Mud and Water cells onto existing EMPTY cells."""
    mud_density = max(0.0, min(0.6, mud_density))
    water_density = max(0.0, min(0.6, water_density))

    for r in range(grid.rows):
        for c in range(grid.cols):
            if (r, c) in (grid.start_pos, grid.end_pos):
                continue
            cell = grid.get_cell(r, c)
            if cell.terrain_type != CellType.EMPTY:
                continue

            roll = rng.random()
            if roll < mud_density:
                cell.set_terrain(CellType.MUD)
            elif roll < mud_density + water_density:
                cell.set_terrain(CellType.WATER)


def generate_random_maze(
    grid: Grid,
    wall_density: float = 0.25,
    mud_density: float = 0.10,
    water_density: float = 0.06,
    ensure_solvable: bool = True,
    seed: int | None = None,
) -> None:
    """Populate `grid` with random walls and weighted terrain.

    Start and End positions remain valid and unobstructed.
    """
    rng = random.Random(seed)
    wall_density = max(0.0, min(0.75, wall_density))
    mud_density = max(0.0, min(0.50, mud_density))
    water_density = max(0.0, min(0.50, water_density))

    grid.clear_maze()

    for r in range(grid.rows):
        for c in range(grid.cols):
            if (r, c) in (grid.start_pos, grid.end_pos):
                continue
            if rng.random() < wall_density:
                grid.set_cell_type(r, c, CellType.WALL)

    if ensure_solvable and not _is_reachable(grid):
        _carve_guarantee_path(grid, rng)

    _apply_terrain_distribution(grid, mud_density, water_density, rng)


def generate_carved_maze(
    grid: Grid,
    mud_density: float = 0.08,
    water_density: float = 0.04,
    seed: int | None = None,
) -> None:
    """Generate a structured corridor maze using iterative randomized DFS."""
    rng = random.Random(seed)
    grid.clear_maze()

    # Fill everything except Start and End with walls
    for r in range(grid.rows):
        for c in range(grid.cols):
            if (r, c) not in (grid.start_pos, grid.end_pos):
                grid.set_cell_type(r, c, CellType.WALL)

    start_r, start_c = grid.start_pos
    stack: list[tuple[int, int]] = [(start_r, start_c)]
    visited: set[tuple[int, int]] = {(start_r, start_c)}

    while stack:
        curr_r, curr_c = stack[-1]
        candidates: list[tuple[int, int, int, int]] = []

        for d_r, d_c in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            next_r, next_c = curr_r + d_r, curr_c + d_c
            if grid.in_bounds(next_r, next_c) and (next_r, next_c) not in visited:
                wall_r = curr_r + d_r // 2
                wall_c = curr_c + d_c // 2
                candidates.append((next_r, next_c, wall_r, wall_c))

        if candidates:
            next_r, next_c, wall_r, wall_c = rng.choice(candidates)
            if (wall_r, wall_c) not in (grid.start_pos, grid.end_pos):
                grid.set_cell_type(wall_r, wall_c, CellType.EMPTY)
            if (next_r, next_c) not in (grid.start_pos, grid.end_pos):
                grid.set_cell_type(next_r, next_c, CellType.EMPTY)
            visited.add((next_r, next_c))
            stack.append((next_r, next_c))
        else:
            stack.pop()

    # Ensure End is connected when grid dimensions are even
    if not _is_reachable(grid):
        _carve_guarantee_path(grid, rng)

    _apply_terrain_distribution(grid, mud_density, water_density, rng)


PREDEFINED_MAZES: dict[str, list[str]] = {
    "01_simple_corridor.txt": [
        "S....#......",
        ".###.#.####.",
        ".#...#....#.",
        ".#.######.#.",
        ".#........#.",
        ".####.###.#.",
        "....#...#..E",
        "###.###.#.##",
        "............",
    ],
    "02_weighted_terrain.txt": [
        "S.WWWWWW..E",
        ".#WWWWWW.#.",
        ".#MMMMMM.#.",
        ".#.......#.",
        ".#########.",
        "...........",
    ],
    "03_greedy_trap.txt": [
        "................",
        "#.############.#",
        "#...S........#E#",
        "#.##########.#.#",
        "#.#........#.#.#",
        "#.#.######.#.#.#",
        "#............#.#",
        "#.############.#",
        "................",
    ],
    "04_no_solution.txt": [
        "S....#.....",
        ".....#.....",
        "..M..#..W..",
        ".....#.....",
        ".....#....E",
    ],
    "05_open_mixed_field.txt": [
        "S..M..#......W..",
        ".#MM..#..###.W..",
        ".#....#..#...W..",
        ".###..##.#.MMM..",
        "......W..#..#...",
        ".####.W..##.#...",
        ".#....W.....#...",
        ".#.MMMM.###.#..E",
        "................",
    ],
}


def create_predefined_mazes(mazes_dir: str | Path = "mazes") -> list[Path]:
    """Write predefined educational maze files into `mazes_dir` if missing."""
    directory = Path(mazes_dir)
    directory.mkdir(parents=True, exist_ok=True)

    created_paths: list[Path] = []
    for filename, lines in PREDEFINED_MAZES.items():
        file_path = directory / filename
        file_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        created_paths.append(file_path)
    return created_paths
