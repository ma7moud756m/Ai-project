"""Color palette for the Maze Pathfinding Visualizer UI and grid."""

from core.cell import CellType

# Window & panel theme colors (clean, high-contrast academic light theme)
BG_COLOR = (241, 245, 249)          # Slate-100 background
PANEL_BG = (255, 255, 255)          # White cards
PANEL_BORDER = (203, 213, 225)      # Slate-300 borders
TEXT_DARK = (15, 23, 42)            # Slate-900 primary text
TEXT_MUTED = (71, 85, 105)          # Slate-600 secondary text
ACCENT_BLUE = (37, 99, 235)         # Primary accent
ACCENT_BLUE_HOVER = (29, 78, 216)
BTN_BG = (248, 250, 252)
BTN_HOVER = (226, 232, 240)
BTN_ACTIVE = (219, 234, 254)
BTN_ACTIVE_BORDER = (37, 99, 235)
GRID_LINE = (203, 213, 225)
CURRENT_NODE_COLOR = (168, 85, 247)  # Purple highlight for active expansion

CELL_COLORS: dict[CellType, tuple[int, int, int]] = {
    CellType.EMPTY: (255, 255, 255),      # White
    CellType.WALL: (30, 41, 59),          # Dark slate
    CellType.START: (22, 163, 74),        # Green
    CellType.END: (220, 38, 38),          # Red
    CellType.MUD: (161, 98, 7),           # Brown (cost 3)
    CellType.WATER: (56, 189, 248),       # Light blue (cost 5)
    CellType.FRONTIER: (253, 224, 71),    # Yellow
    CellType.VISITED: (191, 219, 254),    # Soft blue
    CellType.PATH: (249, 115, 22),        # Bright orange
}

LEGEND_ITEMS: list[tuple[str, tuple[int, int, int]]] = [
    ("Start (S)", CELL_COLORS[CellType.START]),
    ("End (E)", CELL_COLORS[CellType.END]),
    ("Wall", CELL_COLORS[CellType.WALL]),
    ("Mud (3)", CELL_COLORS[CellType.MUD]),
    ("Water (5)", CELL_COLORS[CellType.WATER]),
    ("Frontier", CELL_COLORS[CellType.FRONTIER]),
    ("Visited", CELL_COLORS[CellType.VISITED]),
    ("Current", CURRENT_NODE_COLOR),
    ("Path", CELL_COLORS[CellType.PATH]),
]
