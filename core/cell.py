"""Cell model and terrain definitions for the Maze Pathfinding Visualizer."""

from enum import Enum


class CellType(Enum):
    """Represents either a permanent terrain type or a search visualization state."""

    # Permanent maze terrain types
    EMPTY = "EMPTY"
    WALL = "WALL"
    START = "START"
    END = "END"
    MUD = "MUD"
    WATER = "WATER"

    # Temporary search visualization states
    VISITED = "VISITED"
    FRONTIER = "FRONTIER"
    PATH = "PATH"


# Permanent terrain types stored in the maze itself
TERRAIN_TYPES = {
    CellType.EMPTY,
    CellType.WALL,
    CellType.START,
    CellType.END,
    CellType.MUD,
    CellType.WATER,
}

# Temporary visualization states overlaid during/after a search
VISUAL_STATES = {
    CellType.VISITED,
    CellType.FRONTIER,
    CellType.PATH,
}

# Movement cost to enter each walkable terrain type
TERRAIN_COSTS: dict[CellType, int] = {
    CellType.EMPTY: 1,
    CellType.START: 1,
    CellType.END: 1,
    CellType.MUD: 3,
    CellType.WATER: 5,
}


class Cell:
    """Represents a single square in the 2D maze grid.

    Actual maze data (`terrain_type`) is kept separate from temporary
    visualization state (`visual_state`) so running one algorithm never
    alters the underlying maze for another algorithm.
    """

    def __init__(self, row: int, col: int, terrain_type: CellType = CellType.EMPTY) -> None:
        if terrain_type not in TERRAIN_TYPES:
            raise ValueError(f"Invalid initial terrain type: {terrain_type}")

        self.row: int = row
        self.col: int = col
        self.terrain_type: CellType = terrain_type
        self.visual_state: CellType | None = None

    @property
    def position(self) -> tuple[int, int]:
        """Return the (row, col) coordinates of this cell."""
        return (self.row, self.col)

    @property
    def cost(self) -> float:
        """Return the movement cost required to step into this cell."""
        if self.terrain_type == CellType.WALL:
            return float("inf")
        return TERRAIN_COSTS[self.terrain_type]

    def is_walkable(self) -> bool:
        """Return True if an agent can move onto this cell."""
        return self.terrain_type != CellType.WALL

    def set_terrain(self, terrain_type: CellType) -> None:
        """Update the permanent terrain type and clear any search overlay."""
        if terrain_type not in TERRAIN_TYPES:
            raise ValueError(f"'{terrain_type}' is not a permanent terrain type.")
        self.terrain_type = terrain_type
        self.visual_state = None

    def set_visual_state(self, state: CellType | None) -> None:
        """Set or clear the temporary search visualization state."""
        if state is not None and state not in VISUAL_STATES:
            raise ValueError(f"'{state}' is not a valid visualization state.")
        self.visual_state = state

    def clear_visual_state(self) -> None:
        """Remove any search visualization state from this cell."""
        self.visual_state = None

    def get_display_type(self) -> CellType:
        """Return the CellType that should be drawn on screen.

        Start and End markers always stay visible above search overlays.
        """
        if self.terrain_type in (CellType.START, CellType.END):
            return self.terrain_type
        if self.visual_state is not None:
            return self.visual_state
        return self.terrain_type

    def __repr__(self) -> str:
        return (
            f"Cell(row={self.row}, col={self.col}, "
            f"terrain={self.terrain_type.value}, visual={self.visual_state})"
        )
