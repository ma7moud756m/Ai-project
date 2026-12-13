"""Breadth-First Search (BFS) pathfinding algorithm."""

from collections import deque
import time

from analysis.metrics import SearchResult, SearchStep
from core.grid import Grid
from core.path_reconstruction import (
    calculate_path_cost,
    calculate_path_length,
    reconstruct_path,
)


def bfs(grid: Grid, record_steps: bool = True) -> SearchResult:
    """Run Breadth-First Search on `grid` using a FIFO queue.

    Explores nodes level by level and guarantees the shortest path in terms
    of step count on unweighted grids. Does not consider terrain weights.
    """
    start_time = time.perf_counter()

    start = grid.start_pos
    end = grid.end_pos

    queue: deque[tuple[int, int]] = deque([start])
    discovered: set[tuple[int, int]] = {start}
    visited: set[tuple[int, int]] = set()
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start: None}

    steps: list[SearchStep] = []
    expanded_nodes = 0
    found = False

    while queue:
        current = queue.popleft()
        visited.add(current)
        expanded_nodes += 1

        if current == end:
            found = True
            if record_steps:
                path_preview = reconstruct_path(came_from, start, end)
                steps.append(
                    SearchStep(
                        current=current,
                        frontier=set(queue),
                        visited=set(visited),
                        path=path_preview,
                        message="Goal reached with BFS!",
                    )
                )
            break

        for neighbor in grid.get_neighbors(*current):
            npos = neighbor.position
            if npos not in discovered:
                discovered.add(npos)
                came_from[npos] = current
                queue.append(npos)

        if record_steps:
            steps.append(
                SearchStep(
                    current=current,
                    frontier=set(queue),
                    visited=set(visited),
                    message=f"BFS expanding {current} (queue size: {len(queue)})",
                )
            )

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    path = reconstruct_path(came_from, start, end) if found else []

    return SearchResult(
        algorithm_name="BFS",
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
