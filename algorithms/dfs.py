"""Depth-First Search (DFS) pathfinding algorithm."""

import time

from analysis.metrics import SearchResult, SearchStep
from core.grid import Grid
from core.path_reconstruction import (
    calculate_path_cost,
    calculate_path_length,
    reconstruct_path,
)


def dfs(grid: Grid, record_steps: bool = True) -> SearchResult:
    """Run iterative Depth-First Search on `grid` using a LIFO stack.

    Explores one branch deeply before backtracking. Does not guarantee the
    shortest or lowest-cost path.
    """
    start_time = time.perf_counter()

    start = grid.start_pos
    end = grid.end_pos

    stack: list[tuple[int, int]] = [start]
    visited: set[tuple[int, int]] = set()
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start: None}

    steps: list[SearchStep] = []
    expanded_nodes = 0
    found = False

    while stack:
        current = stack.pop()
        if current in visited:
            continue

        visited.add(current)
        expanded_nodes += 1

        if current == end:
            found = True
            if record_steps:
                path_preview = reconstruct_path(came_from, start, end)
                frontier = {pos for pos in stack if pos not in visited}
                steps.append(
                    SearchStep(
                        current=current,
                        frontier=frontier,
                        visited=set(visited),
                        path=path_preview,
                        message="Goal reached with DFS!",
                    )
                )
            break

        # Push neighbors in reverse so Up, Down, Left, Right are popped in order
        for neighbor in reversed(grid.get_neighbors(*current)):
            npos = neighbor.position
            if npos not in visited:
                came_from[npos] = current
                stack.append(npos)

        if record_steps:
            frontier = {pos for pos in stack if pos not in visited}
            steps.append(
                SearchStep(
                    current=current,
                    frontier=frontier,
                    visited=set(visited),
                    message=f"DFS expanding {current} (stack size: {len(frontier)})",
                )
            )

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    path = reconstruct_path(came_from, start, end) if found else []

    return SearchResult(
        algorithm_name="DFS",
        success=found,
        path=path,
        path_length=calculate_path_length(path),
        path_cost=calculate_path_cost(grid, path) if found else 0.0,
        expanded_nodes=expanded_nodes,
        explored_cells=len(visited),
        execution_time_ms=elapsed_ms,
        steps=steps,
        heuristic_name="None",
    )
