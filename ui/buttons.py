"""Reusable Pygame Button and Slider UI widgets."""

from typing import Callable
import pygame

from visualization.colors import (
    ACCENT_BLUE,
    ACCENT_BLUE_HOVER,
    BTN_ACTIVE,
    BTN_ACTIVE_BORDER,
    BTN_BG,
    BTN_HOVER,
    PANEL_BORDER,
    TEXT_DARK,
    TEXT_MUTED,
)


class Button:
    """Clickable rectangular button with hover, active, and primary states."""

    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        callback: Callable[[], None],
        primary: bool = False,
    ) -> None:
        self.rect = rect
        self.text = text
        self.callback = callback
        self.primary = primary
        self.active = False
        self.enabled = True

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Trigger callback on left click inside the button."""
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.callback()
                return True
        return False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        """Render the button onto `surface`."""
        hovered = self.enabled and self.rect.collidepoint(pygame.mouse.get_pos())

        if self.primary:
            bg = ACCENT_BLUE_HOVER if hovered else ACCENT_BLUE
            border = ACCENT_BLUE_HOVER
            text_color = (255, 255, 255)
        elif self.active:
            bg = BTN_ACTIVE
            border = BTN_ACTIVE_BORDER
            text_color = ACCENT_BLUE_HOVER
        else:
            bg = BTN_HOVER if hovered else BTN_BG
            border = PANEL_BORDER
            text_color = TEXT_DARK if self.enabled else TEXT_MUTED

        pygame.draw.rect(surface, bg, self.rect, border_radius=6)
        pygame.draw.rect(surface, border, self.rect, width=2 if self.active else 1, border_radius=6)

        label = font.render(self.text, True, text_color)
        surface.blit(label, label.get_rect(center=self.rect.center))


class Slider:
    """Horizontal draggable slider for numeric controls like speed and density."""

    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        min_val: float,
        max_val: float,
        initial_val: float,
        value_fmt: str = "{:.0f}",
    ) -> None:
        self.rect = rect
        self.label = label
        self.min_val = min_val
        self.max_val = max_val
        self.value = max(min_val, min(max_val, initial_val))
        self.value_fmt = value_fmt
        self.dragging = False

    def _track_rect(self) -> pygame.Rect:
        return pygame.Rect(self.rect.x + 4, self.rect.y + 26, self.rect.width - 8, 6)

    def _update_from_x(self, mouse_x: int) -> None:
        track = self._track_rect()
        ratio = (mouse_x - track.left) / max(1, track.width)
        ratio = max(0.0, min(1.0, ratio))
        self.value = self.min_val + ratio * (self.max_val - self.min_val)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Handle mouse press, drag, and release for the slider."""
        track = self._track_rect()
        hit_rect = track.inflate(10, 18)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if hit_rect.collidepoint(event.pos):
                self.dragging = True
                self._update_from_x(event.pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_from_x(event.pos[0])
            return True
        return False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        """Render the slider label, value, track, and thumb."""
        formatted = self.value_fmt.format(self.value)
        text_surf = font.render(f"{self.label}: {formatted}", True, TEXT_DARK)
        surface.blit(text_surf, (self.rect.x + 2, self.rect.y + 2))

        track = self._track_rect()
        pygame.draw.rect(surface, PANEL_BORDER, track, border_radius=3)

        ratio = (self.value - self.min_val) / max(1e-9, self.max_val - self.min_val)
        fill_w = int(track.width * ratio)
        if fill_w > 0:
            fill_rect = pygame.Rect(track.left, track.top, fill_w, track.height)
            pygame.draw.rect(surface, ACCENT_BLUE, fill_rect, border_radius=3)

        thumb_x = track.left + fill_w
        thumb_y = track.centery
        pygame.draw.circle(surface, ACCENT_BLUE, (thumb_x, thumb_y), 7)
        pygame.draw.circle(surface, (255, 255, 255), (thumb_x, thumb_y), 3)
