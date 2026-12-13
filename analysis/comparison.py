"""Multi-algorithm comparison, Team 6 10-maze benchmark, and Matplotlib charts."""

import csv
from pathlib import Path
from typing import Callable

import matplotlib

matplotlib.use("Agg")  # Render charts off-screen safely alongside Pygame
import matplotlib.pyplot as plt

from algorithms import astar, bfs, dfs, greedy_best_first, ucs
from analysis.metrics import SearchResult
from core.grid import Grid
from core.maze_generator import generate_carved_maze, generate_random_maze


def get_all_algorithms(
    astar_heuristic: str = "manhattan",
) -> list[tuple[str, Callable[[Grid], SearchResult]]]:
    """Return the ordered list of (name, runner_fn) for all 5 algorithms."""
    return [
        ("BFS", lambda g: bfs(g, record_steps=False)),
        ("DFS", lambda g: dfs(g, record_steps=False)),
        ("UCS", lambda g: ucs(g, record_steps=False)),
        ("Greedy", lambda g: greedy_best_first(g, record_steps=False)),
        ("A*", lambda g: astar(g, heuristic_mode=astar_heuristic, record_steps=False)),
    ]


def compare_algorithms_on_grid(
    grid: Grid,
    astar_heuristic: str = "manhattan",
) -> list[SearchResult]:
    """Run all 5 search algorithms fairly on the exact same `grid`."""
    results: list[SearchResult] = []
    for _, runner in get_all_algorithms(astar_heuristic=astar_heuristic):
        grid.clear_search_states()
        result = runner(grid)
        results.append(result)
    grid.clear_search_states()
    return results


def format_comparison_table(results: list[SearchResult]) -> str:
    """Format a list of SearchResult objects as an aligned text table."""
    header = (
        f"{'Algorithm':<10} | {'Path Length':>11} | {'Path Cost':>9} | "
        f"{'Expanded Nodes':>14} | {'Exec Time (ms)':>14} | {'Success':>7}"
    )
    separator = "-" * len(header)
    rows = [header, separator]

    for res in results:
        length_str = str(res.path_length) if res.success else "-"
        cost_str = f"{res.path_cost:.1f}" if res.success else "-"
        success_str = "Yes" if res.success else "No"
        rows.append(
            f"{res.algorithm_name:<10} | {length_str:>11} | {cost_str:>9} | "
            f"{res.expanded_nodes:>14} | {res.execution_time_ms:>14.3f} | {success_str:>7}"
        )

    return "\n".join(rows)


def save_comparison_chart(
    results: list[SearchResult],
    output_path: str | Path = "results/comparison_chart.png",
    title: str = "Maze Pathfinding Algorithm Comparison",
) -> Path:
    """Generate a 2x2 Matplotlib bar chart for Time, Expanded Nodes, Length, and Cost."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    names = [r.algorithm_name for r in results]
    times = [r.execution_time_ms for r in results]
    expanded = [r.expanded_nodes for r in results]
    lengths = [r.path_length if r.success else 0 for r in results]
    costs = [r.path_cost if r.success else 0.0 for r in results]

    colors = ["#2563EB", "#7C3AED", "#059669", "#D97706", "#DC2626"]

    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5), dpi=120)
    fig.suptitle(title, fontsize=14, fontweight="bold", y=0.98)

    chart_specs = [
        (axes[0, 0], times, "Execution Time (ms)", "Milliseconds", "{:.3f}"),
        (axes[0, 1], expanded, "Expanded Nodes", "Nodes", "{:.0f}"),
        (axes[1, 0], lengths, "Path Length (Steps)", "Steps", "{:.0f}"),
        (axes[1, 1], costs, "Total Path Cost", "Cost", "{:.1f}"),
    ]

    for ax, values, subtitle, ylabel, fmt in chart_specs:
        bars = ax.bar(names, values, color=colors[: len(names)], edgecolor="#1E293B", linewidth=0.8)
        ax.set_title(subtitle, fontsize=11, fontweight="bold")
        ax.set_ylabel(ylabel, fontsize=9)
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.set_axisbelow(True)

        max_val = max(values) if values else 1.0
        ax.set_ylim(0, max(max_val * 1.18, 1.0))

        for bar, val in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                bar.get_height() + max(max_val * 0.02, 0.02),
                fmt.format(val),
                ha="center",
                va="bottom",
                fontsize=8.5,
                fontweight="bold",
            )

    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path)
    plt.close(fig)
    return path


def save_results_csv(
    results: list[SearchResult],
    output_path: str | Path = "results/comparison_results.csv",
) -> Path:
    """Save single-maze comparison metrics to a CSV file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "Algorithm",
                "Heuristic",
                "Path Length",
                "Path Cost",
                "Expanded Nodes",
                "Explored Cells",
                "Execution Time (ms)",
                "Success",
            ]
        )
        for r in results:
            writer.writerow(
                [
                    r.algorithm_name,
                    r.heuristic_name,
                    r.path_length if r.success else 0,
                    f"{r.path_cost:.2f}" if r.success else "0.00",
                    r.expanded_nodes,
                    r.explored_cells,
                    f"{r.execution_time_ms:.4f}",
                    r.success,
                ]
            )
    return path


def _build_team6_mazes() -> list[tuple[str, Grid]]:
    """Create 10 mazes of varied sizes, wall densities, and terrains for Team 6."""
    specs = [
        ("Maze 01 (10x12 Low Walls)", 10, 12, "random", 0.15, 0.05, 0.02, 101),
        ("Maze 02 (12x15 Weighted)", 12, 15, "random", 0.20, 0.18, 0.12, 102),
        ("Maze 03 (15x18 Corridor)", 15, 18, "carved", 0.0, 0.05, 0.02, 103),
        ("Maze 04 (15x20 Dense Walls)", 15, 20, "random", 0.35, 0.08, 0.04, 104),
        ("Maze 05 (18x22 Heavy Water)", 18, 22, "random", 0.22, 0.12, 0.18, 105),
        ("Maze 06 (20x25 Balanced)", 20, 25, "random", 0.25, 0.10, 0.06, 106),
        ("Maze 07 (21x25 Carved+Mud)", 21, 25, "carved", 0.0, 0.15, 0.05, 107),
        ("Maze 08 (24x28 Large Sparse)", 24, 28, "random", 0.18, 0.12, 0.08, 108),
        ("Maze 09 (25x30 Large Dense)", 25, 30, "random", 0.32, 0.10, 0.08, 109),
        ("Maze 10 (30x35 Extra Large)", 30, 35, "random", 0.26, 0.12, 0.07, 110),
    ]

    mazes: list[tuple[str, Grid]] = []
    for label, rows, cols, mode, wall_d, mud_d, water_d, seed in specs:
        grid = Grid(rows, cols)
        if mode == "carved":
            generate_carved_maze(grid, mud_density=mud_d, water_density=water_d, seed=seed)
        else:
            generate_random_maze(
                grid,
                wall_density=wall_d,
                mud_density=mud_d,
                water_density=water_d,
                ensure_solvable=True,
                seed=seed,
            )
        mazes.append((label, grid))
    return mazes


def run_team6_benchmark(
    results_dir: str | Path = "results",
    astar_heuristic: str = "manhattan",
) -> tuple[list[SearchResult], Path, Path]:
    """Run all 5 algorithms across 10 varied mazes (Team 6 benchmark).

    Saves per-maze & averaged results to CSV and generates an averaged
    performance chart in `results/`.
    """
    out_dir = Path(results_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    mazes = _build_team6_mazes()
    algo_names = ["BFS", "DFS", "UCS", "Greedy", "A*"]
    totals: dict[str, dict[str, float]] = {
        name: {
            "time_ms": 0.0,
            "expanded": 0.0,
            "explored": 0.0,
            "length": 0.0,
            "cost": 0.0,
            "success_count": 0.0,
        }
        for name in algo_names
    }

    csv_path = out_dir / "team6_10_mazes_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "Maze",
                "Size",
                "Algorithm",
                "Path Length",
                "Path Cost",
                "Expanded Nodes",
                "Explored Cells",
                "Execution Time (ms)",
                "Success",
            ]
        )

        for label, grid in mazes:
            maze_results = compare_algorithms_on_grid(grid, astar_heuristic=astar_heuristic)
            for res in maze_results:
                writer.writerow(
                    [
                        label,
                        f"{grid.rows}x{grid.cols}",
                        res.algorithm_name,
                        res.path_length if res.success else 0,
                        f"{res.path_cost:.2f}" if res.success else "0.00",
                        res.expanded_nodes,
                        res.explored_cells,
                        f"{res.execution_time_ms:.4f}",
                        res.success,
                    ]
                )
                bucket = totals[res.algorithm_name]
                bucket["time_ms"] += res.execution_time_ms
                bucket["expanded"] += res.expanded_nodes
                bucket["explored"] += res.explored_cells
                if res.success:
                    bucket["length"] += res.path_length
                    bucket["cost"] += res.path_cost
                    bucket["success_count"] += 1

    num_mazes = float(len(mazes))
    averaged_results: list[SearchResult] = []
    for name in algo_names:
        b = totals[name]
        succ = max(b["success_count"], 1.0)
        averaged_results.append(
            SearchResult(
                algorithm_name=name,
                success=b["success_count"] == num_mazes,
                path=[],
                path_length=round(b["length"] / succ),
                path_cost=round(b["cost"] / succ, 2),
                expanded_nodes=round(b["expanded"] / num_mazes),
                explored_cells=round(b["explored"] / num_mazes),
                execution_time_ms=round(b["time_ms"] / num_mazes, 4),
                heuristic_name=astar_heuristic if name == "A*" else ("Manhattan" if name == "Greedy" else "None"),
            )
        )

    chart_path = save_comparison_chart(
        averaged_results,
        output_path=out_dir / "team6_10_mazes_chart.png",
        title="Team 6 Benchmark: Average Performance Across 10 Mazes",
    )
    return averaged_results, chart_path, csv_path


if __name__ == "__main__":
    avg_results, chart_file, csv_file = run_team6_benchmark()
    print("Team 6 - 10-Maze Average Performance:")
    print(format_comparison_table(avg_results))
    print(f"\nSaved chart to: {chart_file}")
    print(f"Saved CSV to:   {csv_file}")
