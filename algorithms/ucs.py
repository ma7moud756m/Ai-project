"""Uniform Cost Search (UCS) pathfinding algorithm."""

import heapq
import time

from analysis.metrics import SearchResult, SearchStep
from core.grid import Grid
from core.path_reconstruction import (
    calculate_path_cost,
    calculate_path_length,
    reconstruct_path,
)


def ucs(grid: Grid, record_steps: bool = True) -> SearchResult:
    """Run Uniform Cost Search on `grid` using a min-heap priority queue.

    Expands the frontier node with the smallest accumulated path cost g(n).
    Guarantees the minimum-cost path when all movement costs are non-negative.
    """
    start_time = time.perf_counter()

    start = grid.start_pos
    end = grid.end_pos

    counter = 0
    priority_queue: list[tuple[float, int, tuple[int, int]]] = [(0.0, counter, start)]
    best_cost: dict[tuple[int, int], float] = {start: 0.0}
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    visited: set[tuple[int, int]] = set()

    steps: list[SearchStep] = []
    expanded_nodes = 0
    found = False

    while priority_queue:
        current_cost, _, current = heapq.heappop(priority_queue)

        if current in visited or current_cost > best_cost[current]:
            continue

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
                        message=f"Goal reached with UCS! Total cost g={current_cost:.1f}",
                    )
                )
            break

        for neighbor in grid.get_neighbors(*current):
            npos = neighbor.position
            if npos in visited:
                continue

            new_cost = current_cost + neighbor.cost
            if new_cost < best_cost.get(npos, float("inf")):
                best_cost[npos] = new_cost
                came_from[npos] = current
                counter += 1
                heapq.heappush(priority_queue, (new_cost, counter, npos))

        if record_steps:
            frontier = {pos for _, _, pos in priority_queue if pos not in visited}
            steps.append(
                SearchStep(
                    current=current,
                    frontier=frontier,
                    visited=set(visited),
                    message=f"UCS expanding {current} with g={current_cost:.1f}",
                )
            )

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    path = reconstruct_path(came_from, start, end) if found else []

    return SearchResult(
        algorithm_name="UCS",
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
