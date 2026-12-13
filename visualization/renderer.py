"""Pygame maze grid and legend renderer."""

import pygame

from core.cell import CellType
from core.grid import Grid
from visualization.colors import (
    CELL_COLORS,
    CURRENT_NODE_COLOR,
    GRID_LINE,
    LEGEND_ITEMS,
    PANEL_BG,
    PANEL_BORDER,
    TEXT_DARK,
    TEXT_MUTED,
)


class MazeRenderer:
    """Renders the 2D Grid, terrain markers, active node, and color legend."""

    def __init__(self, area_rect: pygame.Rect) -> None:
        self.area_rect = area_rect
        self.cell_size: int = 20
        self.origin_x: int = area_rect.x
        self.origin_y: int = area_rect.y
        self.grid_pixel_w: int = 0
        self.grid_pixel_h: int = 0
        self._font_label: pygame.font.Font | None = None
        self._font_legend: pygame.font.Font | None = None

    def _ensure_fonts(self) -> None:
        if self._font_label is None:
            self._font_label = pygame.font.SysFont("segoeui", 13, bold=True)
            self._font_legend = pygame.font.SysFont("segoeui", 13)

    def _compute_layout(self, grid: Grid) -> None:
        padding = 12
        avail_w = self.area_rect.width - 2 * padding
        avail_h = self.area_rect.height - 2 * padding
        self.cell_size = max(8, min(avail_w // grid.cols, avail_h // grid.rows))
        self.grid_pixel_w = self.cell_size * grid.cols
        self.grid_pixel_h = self.cell_size * grid.rows
        self.origin_x = self.area_rect.x + (self.area_rect.width - self.grid_pixel_w) // 2
        self.origin_y = self.area_rect.y + (self.area_rect.height - self.grid_pixel_h) // 2

    def screen_to_grid(self, pos: tuple[int, int], grid: Grid) -> tuple[int, int] | None:
        """Convert screen (x, y) pixel coordinates into (row, col), or None if outside."""
        self._compute_layout(grid)
        mx, my = pos
        if not (
            self.origin_x <= mx < self.origin_x + self.grid_pixel_w
            and self.origin_y <= my < self.origin_y + self.grid_pixel_h
        ):
            return None

        col = (mx - self.origin_x) // self.cell_size
        row = (my - self.origin_y) // self.cell_size
        if grid.in_bounds(row, col):
            return (row, col)
        return None

    def draw_grid(
        self,
        surface: pygame.Surface,
        grid: Grid,
        current_node: tuple[int, int] | None = None,
    ) -> None:
        """Draw the maze grid container and every cell inside `surface`."""
        self._ensure_fonts()
        self._compute_layout(grid)

        # Card background
        pygame.draw.rect(surface, PANEL_BG, self.area_rect, border_radius=8)
        pygame.draw.rect(surface, PANEL_BORDER, self.area_rect, width=1, border_radius=8)

        for r in range(grid.rows):
            for c in range(grid.cols):
                cell = grid.get_cell(r, c)
                display_type = cell.get_display_type()
                color = CELL_COLORS[display_type]

                if (
                    current_node == (r, c)
                    and cell.terrain_type not in (CellType.START, CellType.END)
                    and cell.visual_state != CellType.PATH
                ):
                    color = CURRENT_NODE_COLOR

                rect = pygame.Rect(
                    self.origin_x + c * self.cell_size,
                    self.origin_y + r * self.cell_size,
                    self.cell_size,
                    self.cell_size,
                )
                pygame.draw.rect(surface, color, rect)

                # Subtle inner terrain indicator so Mud/Water costs stay visible under overlays
                if cell.terrain_type == CellType.MUD and cell.visual_state is not None:
                    pygame.draw.rect(surface, CELL_COLORS[CellType.MUD], rect, width=2)
                elif cell.terrain_type == CellType.WATER and cell.visual_state is not None:
                    pygame.draw.rect(surface, CELL_COLORS[CellType.WATER], rect, width=2)

                pygame.draw.rect(surface, GRID_LINE, rect, width=1)

                # Draw crisp labels for Start, End, and weighted terrains when cells are large enough
                if self.cell_size >= 16 and self._font_label is not None:
                    label_text = None
                    text_color = TEXT_DARK
                    if cell.terrain_type == CellType.START:
                        label_text = "S"
                        text_color = (255, 255, 255)
                    elif cell.terrain_type == CellType.END:
                        label_text = "E"
                        text_color = (255, 255, 255)
                    elif cell.terrain_type == CellType.MUD and cell.visual_state != CellType.PATH:
                        label_text = "3"
                        text_color = (255, 255, 255) if cell.visual_state is None else TEXT_DARK
                    elif cell.terrain_type == CellType.WATER and cell.visual_state != CellType.PATH:
                        label_text = "5"
                        text_color = TEXT_DARK

                    if label_text is not None:
                        img = self._font_label.render(label_text, True, text_color)
                        surface.blit(img, img.get_rect(center=rect.center))

    def draw_legend_and_status(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        status_message: str,
    ) -> None:
        """Draw the color legend and current step status message below the grid."""
        self._ensure_fonts()
        pygame.draw.rect(surface, PANEL_BG, rect, border_radius=8)
        pygame.draw.rect(surface, PANEL_BORDER, rect, width=1, border_radius=8)

        assert self._font_legend is not None
        x = rect.x + 12
        y = rect.y + 10
        box_size = 14

        for label, color in LEGEND_ITEMS:
            label_surf = self._font_legend.render(label, True, TEXT_DARK)
            item_width = box_size + 6 + label_surf.get_width() + 14
            if x + item_width > rect.right - 12:
                x = rect.x + 12
                y += 22

            swatch = pygame.Rect(x, y + 2, box_size, box_size)
            pygame.draw.rect(surface, color, swatch, border_radius=3)
            pygame.draw.rect(surface, TEXT_MUTED, swatch, width=1, border_radius=3)
            surface.blit(label_surf, (x + box_size + 5, y))
            x += item_width

        status_surf = self._font_legend.render(f"Status: {status_message}", True, TEXT_MUTED)
        surface.blit(status_surf, (rect.x + 12, rect.bottom - 24))
