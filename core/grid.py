"""2D Grid representation, neighbor lookup, and maze file I/O."""

from pathlib import Path

from core.cell import TERRAIN_COSTS, Cell, CellType

# Four allowed movement directions: Up, Down, Left, Right (no diagonals)
DIRECTIONS: list[tuple[int, int]] = [
    (-1, 0),  # Up
    (1, 0),   # Down
    (0, -1),  # Left
    (0, 1),   # Right
]

# Character mapping for saving/loading mazes as plain text files
CHAR_TO_TERRAIN: dict[str, CellType] = {
    ".": CellType.EMPTY,
    "#": CellType.WALL,
    "S": CellType.START,
    "E": CellType.END,
    "M": CellType.MUD,
    "W": CellType.WATER,
}

TERRAIN_TO_CHAR: dict[CellType, str] = {
    terrain: symbol for symbol, terrain in CHAR_TO_TERRAIN.items()
}


class Grid:
    """Represents a 2D maze grid made of Cell objects."""

    def __init__(self, rows: int = 20, cols: int = 25) -> None:
        if rows < 2 or cols < 2:
            raise ValueError("Grid dimensions must be at least 2x2.")

        self.rows: int = rows
        self.cols: int = cols
        self.cells: list[list[Cell]] = [
            [Cell(r, c, CellType.EMPTY) for c in range(cols)]
            for r in range(rows)
        ]

        # Every grid starts with valid Start and End positions
        self.start_pos: tuple[int, int] = (0, 0)
        self.end_pos: tuple[int, int] = (rows - 1, cols - 1)
        self.cells[0][0].set_terrain(CellType.START)
        self.cells[rows - 1][cols - 1].set_terrain(CellType.END)

    def in_bounds(self, row: int, col: int) -> bool:
        """Return True if (row, col) is inside the grid."""
        return 0 <= row < self.rows and 0 <= col < self.cols

    def get_cell(self, row: int, col: int) -> Cell:
        """Return the Cell at (row, col), raising IndexError if out of bounds."""
        if not self.in_bounds(row, col):
            raise IndexError(f"Position ({row}, {col}) is outside the {self.rows}x{self.cols} grid.")
        return self.cells[row][col]

    def set_start(self, row: int, col: int) -> bool:
        """Move the Start position to (row, col).

        Returns False if the target is out of bounds or currently the End cell.
        """
        if not self.in_bounds(row, col) or (row, col) == self.end_pos:
            return False

        old_row, old_col = self.start_pos
        self.cells[old_row][old_col].set_terrain(CellType.EMPTY)

        self.start_pos = (row, col)
        self.cells[row][col].set_terrain(CellType.START)
        return True

    def set_end(self, row: int, col: int) -> bool:
        """Move the End position to (row, col).

        Returns False if the target is out of bounds or currently the Start cell.
        """
        if not self.in_bounds(row, col) or (row, col) == self.start_pos:
            return False

        old_row, old_col = self.end_pos
        self.cells[old_row][old_col].set_terrain(CellType.EMPTY)

        self.end_pos = (row, col)
        self.cells[row][col].set_terrain(CellType.END)
        return True

    def set_cell_type(self, row: int, col: int, cell_type: CellType) -> bool:
        """Set the permanent terrain type at (row, col).

        Protects Start and End from being overwritten by walls or terrain.
        """
        if not self.in_bounds(row, col):
            return False

        if cell_type == CellType.START:
            return self.set_start(row, col)
        if cell_type == CellType.END:
            return self.set_end(row, col)

        if (row, col) == self.start_pos or (row, col) == self.end_pos:
            return False

        self.cells[row][col].set_terrain(cell_type)
        return True

    def get_neighbors(self, row: int, col: int) -> list[Cell]:
        """Return walkable 4-directional neighbor Cells (Up, Down, Left, Right)."""
        neighbors: list[Cell] = []
        for d_row, d_col in DIRECTIONS:
            next_row = row + d_row
            next_col = col + d_col
            if self.in_bounds(next_row, next_col):
                neighbor = self.cells[next_row][next_col]
                if neighbor.is_walkable():
                    neighbors.append(neighbor)
        return neighbors

    def get_min_movement_cost(self) -> int:
        """Return the smallest positive movement cost across all walkable terrains.

        Used to scale admissible heuristics (such as Manhattan or Euclidean
        distance) when weighted terrain is present.
        """
        return min(TERRAIN_COSTS.values())

    def clear_search_states(self) -> None:
        """Clear all temporary visualization states while keeping the maze intact."""
        for row in self.cells:
            for cell in row:
                cell.clear_visual_state()

    def clear_maze(self) -> None:
        """Reset all cells to EMPTY except Start and End, and clear search overlays."""
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) == self.start_pos:
                    self.cells[r][c].set_terrain(CellType.START)
                elif (r, c) == self.end_pos:
                    self.cells[r][c].set_terrain(CellType.END)
                else:
                    self.cells[r][c].set_terrain(CellType.EMPTY)

    def resize(self, rows: int, cols: int) -> None:
        """Rebuild the grid with new dimensions and default Start/End positions."""
        if rows < 2 or cols < 2:
            raise ValueError("Grid dimensions must be at least 2x2.")

        self.rows = rows
        self.cols = cols
        self.cells = [
            [Cell(r, c, CellType.EMPTY) for c in range(cols)]
            for r in range(rows)
        ]
        self.start_pos = (0, 0)
        self.end_pos = (rows - 1, cols - 1)
        self.cells[0][0].set_terrain(CellType.START)
        self.cells[rows - 1][cols - 1].set_terrain(CellType.END)

    def save_to_file(self, filepath: str | Path) -> None:
        """Save the current maze terrain layout to a text file."""
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        lines: list[str] = []
        for row in self.cells:
            line = "".join(TERRAIN_TO_CHAR[cell.terrain_type] for cell in row)
            lines.append(line)

        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    @classmethod
    def load_from_file(cls, filepath: str | Path) -> "Grid":
        """Load a maze layout from a text file and return a new Grid."""
        path = Path(filepath)
        raw_lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

        if len(raw_lines) < 2 or len(raw_lines[0]) < 2:
            raise ValueError("Maze file must define at least a 2x2 grid.")

        rows = len(raw_lines)
        cols = len(raw_lines[0])
        for line in raw_lines:
            if len(line) != cols:
                raise ValueError("All rows in the maze file must have the same length.")

        grid = cls(rows, cols)
        # Clear default start/end markers before reading file contents
        grid.cells[0][0].set_terrain(CellType.EMPTY)
        grid.cells[rows - 1][cols - 1].set_terrain(CellType.EMPTY)

        found_start: tuple[int, int] | None = None
        found_end: tuple[int, int] | None = None

        for r, line in enumerate(raw_lines):
            for c, symbol in enumerate(line):
                if symbol not in CHAR_TO_TERRAIN:
                    raise ValueError(f"Unknown maze symbol '{symbol}' at ({r}, {c}).")

                terrain = CHAR_TO_TERRAIN[symbol]
                grid.cells[r][c].set_terrain(terrain)

                if terrain == CellType.START:
                    if found_start is not None:
                        raise ValueError("Maze file contains multiple Start ('S') positions.")
                    found_start = (r, c)
                elif terrain == CellType.END:
                    if found_end is not None:
                        raise ValueError("Maze file contains multiple End ('E') positions.")
                    found_end = (r, c)

        if found_start is None or found_end is None:
            raise ValueError("Maze file must contain both a Start ('S') and an End ('E') cell.")

        grid.start_pos = found_start
        grid.end_pos = found_end
        return grid

    def __str__(self) -> str:
        """Return a simple ASCII representation of the grid for debugging."""
        return "\n".join(
            "".join(TERRAIN_TO_CHAR[cell.terrain_type] for cell in row)
            for row in self.cells
        )
