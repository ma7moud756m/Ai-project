"""Greedy Best-First Search pathfinding algorithm."""

import heapq
import time

from analysis.metrics import SearchResult, SearchStep
from core.grid import Grid
from core.path_reconstruction import (
    calculate_path_cost,
    calculate_path_length,
    reconstruct_path,
)


def manhattan_distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    """Compute Manhattan distance |r1 - r2| + |c1 - c2| for 4-way grids."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def greedy_best_first(grid: Grid, record_steps: bool = True) -> SearchResult:
    """Run Greedy Best-First Search using Manhattan Distance h(n).

    Always expands the node that appears closest to the goal. Because it
    ignores the path cost accumulated so far g(n), it does not guarantee
    an optimal (shortest or lowest-cost) path.
    """
    start_time = time.perf_counter()

    start = grid.start_pos
    end = grid.end_pos

    counter = 0
    start_h = manhattan_distance(start, end)
    priority_queue: list[tuple[int, int, tuple[int, int]]] = [(start_h, counter, start)]
    discovered: set[tuple[int, int]] = {start}
    visited: set[tuple[int, int]] = set()
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start: None}

    steps: list[SearchStep] = []
    expanded_nodes = 0
    found = False

    while priority_queue:
        h_cost, _, current = heapq.heappop(priority_queue)
        visited.add(current)
        expanded_nodes += 1

        if current == end:
            found = True
            if record_steps:
                path_preview = reconstruct_path(came_from, start, end)
                frontier = {pos for _, _, pos in priority_queue if pos not in visited}
                steps.append(
                    SearchStep(
                        current=current,
                        frontier=frontier,
                        visited=set(visited),
                        path=path_preview,
                        message="Goal reached with Greedy Best-First!",
                    )
                )
            break

        for neighbor in grid.get_neighbors(*current):
            npos = neighbor.position
            if npos not in discovered:
                discovered.add(npos)
                came_from[npos] = current
                h_val = manhattan_distance(npos, end)
                counter += 1
                heapq.heappush(priority_queue, (h_val, counter, npos))

        if record_steps:
            frontier = {pos for _, _, pos in priority_queue if pos not in visited}
            steps.append(
                SearchStep(
                    current=current,
                    frontier=frontier,
                    visited=set(visited),
                    message=f"Greedy expanding {current} with h={h_cost}",
                )
            )

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    path = reconstruct_path(came_from, start, end) if found else []

    return SearchResult(
        algorithm_name="Greedy",
        success=found,
        path=path,
        path_length=calculate_path_length(path),
        path_cost=calculate_path_cost(grid, path) if found else 0.0,
        expanded_nodes=expanded_nodes,
        explored_cells=len(visited),
        execution_time_ms=elapsed_ms,
        steps=steps,
        heuristic_name="Manhattan",
    )
