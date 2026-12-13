"""Path reconstruction and path measurement utilities."""

from core.grid import Grid


def reconstruct_path(
    came_from: dict[tuple[int, int], tuple[int, int] | None],
    start: tuple[int, int],
    end: tuple[int, int],
) -> list[tuple[int, int]]:
    """Trace parent pointers from `end` back to `start`.

    Returns an ordered list of (row, col) coordinates from Start to End,
    or an empty list if `end` was never reached.
    """
    if end not in came_from:
        return []

    path: list[tuple[int, int]] = []
    current: tuple[int, int] | None = end

    while current is not None:
        path.append(current)
        if current == start:
            break
        current = came_from.get(current)

    path.reverse()

    if not path or path[0] != start:
        return []

    return path


def calculate_path_length(path: list[tuple[int, int]]) -> int:
    """Return the number of movement steps in `path`.

    Note: A path of N cells has N - 1 transitions/steps.
    """
    if len(path) <= 1:
        return 0
    return len(path) - 1


def calculate_path_cost(grid: Grid, path: list[tuple[int, int]]) -> float:
    """Return the total terrain movement cost along `path`.

    The Start cell has 0 entry cost; each subsequent cell adds its terrain cost.
    """
    if len(path) <= 1:
        return 0.0

    total_cost = 0.0
    for row, col in path[1:]:
        total_cost += grid.get_cell(row, col).cost
    return total_cost
