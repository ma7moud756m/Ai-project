"""UI widgets and panels package."""

from ui.buttons import Button, Slider
from ui.panels import (
    ALGORITHM_INFO,
    ComparisonModal,
    draw_educational_panel,
    draw_metrics_panel,
)

__all__ = [
    "Button",
    "Slider",
    "ALGORITHM_INFO",
    "ComparisonModal",
    "draw_metrics_panel",
    "draw_educational_panel",
]
