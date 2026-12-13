"""Pygame rendering and step-by-step animation package."""

from visualization.animation import AnimationController
from visualization.colors import CELL_COLORS, LEGEND_ITEMS
from visualization.renderer import MazeRenderer

__all__ = ["AnimationController", "MazeRenderer", "CELL_COLORS", "LEGEND_ITEMS"]
