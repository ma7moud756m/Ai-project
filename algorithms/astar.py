"""A* (A-Star) Search pathfinding algorithm."""

import heapq
import math
import time

from analysis.metrics import SearchResult, SearchStep
from core.grid import Grid
from core.path_reconstruction import (
    calculate_path_cost,
    calculate_path_length,
    reconstruct_path,
)

HEURISTIC_MODES: dict[str, str] = {
    "manhattan": "Manhattan (Admissible)",
    "euclidean": "Euclidean (Admissible)",
    "non_admissible": "Weighted 2.5x (Non-Admissible)",
}


def compute_heuristic(
    pos: tuple[int, int],
    end: tuple[int, int],
    min_cost: int,
    heuristic_mode: str = "manhattan",
) -> float:
    """Compute h(n) scaled by the grid's minimum movement cost.

    Admissibility:
        A heuristic h(n) is admissible if it never overestimates the true
        lowest cost h*(n) from node n to the goal. On a 4-way grid where
        every step costs at least `min_cost`, both `min_cost * Manhattan`
        and `min_cost * Euclidean` are admissible, guaranteeing A* finds
        an optimal path.

        In `"non_admissible"` mode, multiplying by 2.5 can overestimate
        h*(n), making A* greedier and faster at the expense of optimality.
    """
    d_row = abs(pos[0] - end[0])
    d_col = abs(pos[1] - end[1])

    if heuristic_mode == "manhattan":
        return float((d_row + d_col) * min_cost)
    if heuristic_mode == "euclidean":
        return math.hypot(d_row, d_col) * min_cost
    if heuristic_mode == "non_admissible":
        return 2.5 * (d_row + d_col) * min_cost

    raise ValueError(
        f"Unknown heuristic_mode '{heuristic_mode}'. "
        f"Choose from: {list(HEURISTIC_MODES.keys())}"
    )


def astar(
    grid: Grid,
    heuristic_mode: str = "manhattan",
    record_steps: bool = True,
) -> SearchResult:
    """Run A* Search on `grid` using f(n) = g(n) + h(n)."""
    if heuristic_mode not in HEURISTIC_MODES:
        raise ValueError(f"Unsupported heuristic_mode: {heuristic_mode}")

    start_time = time.perf_counter()

    start = grid.start_pos
    end = grid.end_pos
    min_cost = grid.get_min_movement_cost()

    counter = 0
    start_h = compute_heuristic(start, end, min_cost, heuristic_mode)
    priority_queue: list[tuple[float, float, int, tuple[int, int]]] = [
        (start_h, start_h, counter, start)
    ]

    g_score: dict[tuple[int, int], float] = {start: 0.0}
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    visited: set[tuple[int, int]] = set()

    steps: list[SearchStep] = []
    expanded_nodes = 0
    found = False

    while priority_queue:
        f_cost, h_cost, _, current = heapq.heappop(priority_queue)

        if current in visited:
            continue

        visited.add(current)
        expanded_nodes += 1

        if current == end:
            found = True
            if record_steps:
                path_preview = reconstruct_path(came_from, start, end)
                frontier = {pos for _, _, _, pos in priority_queue if pos not in visited}
                steps.append(
                    SearchStep(
                        current=current,
                        frontier=frontier,
                        visited=set(visited),
                        path=path_preview,
                        message=f"Goal reached with A*! Total cost g={g_score[current]:.1f}",
                    )
                )
            break

        for neighbor in grid.get_neighbors(*current):
            npos = neighbor.position
            if npos in visited:
                continue

            tentative_g = g_score[current] + neighbor.cost
            if tentative_g < g_score.get(npos, float("inf")):
                came_from[npos] = current
                g_score[npos] = tentative_g
                h_val = compute_heuristic(npos, end, min_cost, heuristic_mode)
                f_val = tentative_g + h_val
                counter += 1
                heapq.heappush(priority_queue, (f_val, h_val, counter, npos))

        if record_steps:
            frontier = {pos for _, _, _, pos in priority_queue if pos not in visited}
            steps.append(
                SearchStep(
                    current=current,
                    frontier=frontier,
                    visited=set(visited),
                    message=(
                        f"A* expanding {current} "
                        f"(g={g_score[current]:.1f}, h={h_cost:.1f}, f={f_cost:.1f})"
                    ),
                )
            )

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0
    path = reconstruct_path(came_from, start, end) if found else []

    return SearchResult(
        algorithm_name="A*",
        success=found,
        path=path,
        path_length=calculate_path_length(path),
        path_cost=calculate_path_cost(grid, path) if found else 0.0,
        expanded_nodes=expanded_nodes,
        explored_cells=len(visited),
        execution_time_ms=elapsed_ms,
        steps=steps,
        heuristic_name=HEURISTIC_MODES[heuristic_mode],
    )
