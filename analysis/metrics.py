"""Data structures for step-by-step search snapshots and performance metrics."""

from dataclasses import dataclass, field


@dataclass
class SearchStep:
    """Snapshot of a single iteration of a pathfinding algorithm."""

    current: tuple[int, int] | None
    frontier: set[tuple[int, int]]
    visited: set[tuple[int, int]]
    path: list[tuple[int, int]] = field(default_factory=list)
    message: str = ""


@dataclass
class SearchResult:
    """Complete output and performance metrics of a single search run."""

    algorithm_name: str
    success: bool
    path: list[tuple[int, int]]
    path_length: int
    path_cost: float
    expanded_nodes: int
    explored_cells: int
    execution_time_ms: float
    steps: list[SearchStep] = field(default_factory=list)
    heuristic_name: str = "None"

    def to_table_row(self) -> dict[str, str]:
        """Format metrics as strings ready for display in comparison tables."""
        return {
            "Algorithm": self.algorithm_name,
            "Path Length": str(self.path_length) if self.success else "-",
            "Path Cost": f"{self.path_cost:.1f}" if self.success else "-",
            "Expanded Nodes": str(self.expanded_nodes),
            "Explored Cells": str(self.explored_cells),
            "Execution Time (ms)": f"{self.execution_time_ms:.3f}",
            "Success": "Yes" if self.success else "No",
        }
