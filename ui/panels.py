"""Educational panel, live metrics card, and comparison results modal."""

from pathlib import Path
from typing import Callable
import pygame

from algorithms.astar import HEURISTIC_MODES
from analysis.metrics import SearchResult
from ui.buttons import Button
from visualization.colors import (
    ACCENT_BLUE,
    BG_COLOR,
    PANEL_BG,
    PANEL_BORDER,
    TEXT_DARK,
    TEXT_MUTED,
)

ALGORITHM_INFO: dict[str, dict[str, str]] = {
    "BFS": {
        "name": "Breadth-First Search (BFS)",
        "category": "Uninformed Search",
        "data_structure": "FIFO Queue (collections.deque)",
        "how_it_works": (
            "Explores the maze level by level from Start, visiting all "
            "neighbors at distance d before moving to distance d + 1."
        ),
        "shortest_path": "Yes, on unweighted grids (ignores Mud/Water costs).",
        "complete": "Yes (always finds a solution if one exists).",
        "complexity": "Time: O(V + E) | Space: O(V)",
        "concepts": (
            "Uses no heuristic h(n) and ignores terrain weights. Every edge "
            "is treated as 1 step."
        ),
    },
    "DFS": {
        "name": "Depth-First Search (DFS)",
        "category": "Uninformed Search",
        "data_structure": "LIFO Stack (Python list)",
        "how_it_works": (
            "Pushes neighbors onto a stack and follows one branch deeply "
            "until reaching a dead end or goal, then backtracks."
        ),
        "shortest_path": "No (may find a long, winding path).",
        "complete": "Yes on finite grids with visited tracking.",
        "complexity": "Time: O(V + E) | Space: O(V)",
        "concepts": (
            "Uses no heuristic or path cost. Memory-friendly on trees, "
            "but suboptimal for shortest paths."
        ),
    },
    "UCS": {
        "name": "Uniform Cost Search (UCS)",
        "category": "Uninformed Search",
        "data_structure": "Min-Heap Priority Queue (heapq)",
        "how_it_works": (
            "Expands the frontier node with the smallest accumulated path "
            "cost g(n) from Start, checking goal on pop."
        ),
        "shortest_path": "Yes (guaranteed minimum-cost path for costs >= 0).",
        "complete": "Yes (when step costs are strictly positive).",
        "complexity": "Time: O((V + E) log V) | Space: O(V)",
        "concepts": (
            "Uses g(n) = actual cost from Start to n. Avoids Mud (3) and "
            "Water (5) when cheaper detours exist."
        ),
    },
    "Greedy": {
        "name": "Greedy Best-First Search",
        "category": "Informed Search",
        "data_structure": "Min-Heap Priority Queue ordered by h(n)",
        "how_it_works": (
            "Always expands the cell that appears closest to End according "
            "to the Manhattan Distance heuristic h(n)."
        ),
        "shortest_path": "No (ignores g(n), so it can take costly/long detours).",
        "complete": "Yes on finite grids with visited tracking.",
        "complexity": "Time: O(V log V) | Space: O(V)",
        "concepts": (
            "Evaluates f(n) = h(n) only. Fast, but easily lured into traps "
            "or expensive Mud/Water cells."
        ),
    },
    "A*": {
        "name": "A* Search (A-Star)",
        "category": "Informed Search",
        "data_structure": "Min-Heap Priority Queue ordered by f(n)",
        "how_it_works": (
            "Combines actual cost so far g(n) and estimated cost to End h(n), "
            "expanding nodes with smallest f(n) = g(n) + h(n)."
        ),
        "shortest_path": "Yes, when h(n) is admissible (never overestimates).",
        "complete": "Yes (on finite grids with positive step costs).",
        "complexity": "Time: O((V + E) log V) | Space: O(V)",
        "concepts": (
            "Admissible h(n) <= h*(n) (scaled by min terrain cost) guarantees "
            "optimality while expanding far fewer nodes than UCS."
        ),
    },
}


def draw_wrapped_text(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    color: tuple[int, int, int],
    x: int,
    y: int,
    max_width: int,
    line_spacing: int = 3,
) -> int:
    """Draw word-wrapped text and return the new y coordinate below it."""
    words = text.split(" ")
    current_line = ""
    curr_y = y

    for word in words:
        test_line = f"{current_line} {word}".strip()
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                surf = font.render(current_line, True, color)
                surface.blit(surf, (x, curr_y))
                curr_y += font.get_linesize() + line_spacing
            current_line = word

    if current_line:
        surf = font.render(current_line, True, color)
        surface.blit(surf, (x, curr_y))
        curr_y += font.get_linesize() + line_spacing

    return curr_y


def draw_metrics_panel(
    surface: pygame.Surface,
    rect: pygame.Rect,
    result: SearchResult | None,
    selected_algo: str,
    heuristic_mode: str,
    font_title: pygame.font.Font,
    font_body: pygame.font.Font,
    font_bold: pygame.font.Font,
) -> None:
    """Draw live SearchResult performance metrics in the top-right card."""
    pygame.draw.rect(surface, PANEL_BG, rect, border_radius=8)
    pygame.draw.rect(surface, PANEL_BORDER, rect, width=1, border_radius=8)

    x = rect.x + 14
    y = rect.y + 10
    surface.blit(font_title.render("Performance Metrics", True, TEXT_DARK), (x, y))
    y += 26
    pygame.draw.line(surface, PANEL_BORDER, (x, y), (rect.right - 14, y), 1)
    y += 8

    if result is None:
        h_label = HEURISTIC_MODES.get(heuristic_mode, "None") if selected_algo == "A*" else ("Manhattan" if selected_algo == "Greedy" else "None")
        rows = [
            ("Algorithm", selected_algo),
            ("Heuristic", h_label),
            ("Execution Time", "-"),
            ("Expanded Nodes", "-"),
            ("Explored Cells", "-"),
            ("Path Length", "-"),
            ("Total Path Cost", "-"),
            ("Status", "Ready"),
        ]
    else:
        rows = [
            ("Algorithm", result.algorithm_name),
            ("Heuristic", result.heuristic_name),
            ("Execution Time", f"{result.execution_time_ms:.3f} ms"),
            ("Expanded Nodes", str(result.expanded_nodes)),
            ("Explored Cells", str(result.explored_cells)),
            ("Path Length", f"{result.path_length} steps" if result.success else "-"),
            ("Total Path Cost", f"{result.path_cost:.1f}" if result.success else "-"),
            ("Status", "Success" if result.success else "No Path"),
        ]

    for label, val in rows:
        lbl_surf = font_body.render(f"{label}:", True, TEXT_MUTED)
        val_color = TEXT_DARK
        if label == "Status" and result is not None:
            val_color = (22, 163, 74) if result.success else (220, 38, 38)
        val_surf = font_bold.render(val, True, val_color)
        surface.blit(lbl_surf, (x, y))
        surface.blit(val_surf, (rect.right - 14 - val_surf.get_width(), y))
        y += 21


def draw_educational_panel(
    surface: pygame.Surface,
    rect: pygame.Rect,
    algorithm_key: str,
    heuristic_mode: str,
    font_title: pygame.font.Font,
    font_body: pygame.font.Font,
    font_bold: pygame.font.Font,
) -> None:
    """Draw the educational explanation card for the selected algorithm."""
    pygame.draw.rect(surface, PANEL_BG, rect, border_radius=8)
    pygame.draw.rect(surface, PANEL_BORDER, rect, width=1, border_radius=8)

    info = ALGORITHM_INFO.get(algorithm_key, ALGORITHM_INFO["BFS"])
    x = rect.x + 14
    y = rect.y + 10
    max_w = rect.width - 28

    surface.blit(font_title.render("Algorithm Guide", True, TEXT_DARK), (x, y))
    y += 26
    pygame.draw.line(surface, PANEL_BORDER, (x, y), (rect.right - 14, y), 1)
    y += 8

    surface.blit(font_bold.render(info["name"], True, ACCENT_BLUE), (x, y))
    y += 22

    fields = [
        ("Category", info["category"]),
        ("Data Structure", info["data_structure"]),
        ("How It Works", info["how_it_works"]),
        ("Shortest Path?", info["shortest_path"]),
        ("Complete?", info["complete"]),
        ("Complexity", info["complexity"]),
        ("Key Concepts", info["concepts"]),
    ]

    if algorithm_key == "A*":
        fields.append(("Active Heuristic", HEURISTIC_MODES.get(heuristic_mode, heuristic_mode)))

    for heading, content in fields:
        if y > rect.bottom - 24:
            break
        head_surf = font_bold.render(f"{heading}:", True, TEXT_DARK)
        surface.blit(head_surf, (x, y))
        y += 18
        y = draw_wrapped_text(surface, content, font_body, TEXT_MUTED, x, y, max_w, line_spacing=1)
        y += 5


class ComparisonModal:
    """Overlay modal displaying the comparison table and Matplotlib PNG chart."""

    def __init__(
        self,
        screen_size: tuple[int, int],
        on_run_current: Callable[[], None],
        on_run_team6: Callable[[], None],
    ) -> None:
        sw, sh = screen_size
        self.rect = pygame.Rect(40, 26, sw - 80, sh - 52)
        self.visible = False
        self.title = "Algorithm Performance Comparison"
        self.results: list[SearchResult] = []
        self.chart_surface: pygame.Surface | None = None
        self.footer_note = ""

        btn_y = self.rect.bottom - 46
        self.btn_current = Button(
            pygame.Rect(self.rect.x + 18, btn_y, 190, 34),
            "Refresh Current Maze",
            on_run_current,
        )
        self.btn_team6 = Button(
            pygame.Rect(self.rect.x + 220, btn_y, 230, 34),
            "Run Team 6 (10 Mazes)",
            on_run_team6,
            primary=True,
        )
        self.btn_close = Button(
            pygame.Rect(self.rect.right - 128, btn_y, 110, 34),
            "Close (Esc)",
            self.hide,
        )
        self.buttons = [self.btn_current, self.btn_team6, self.btn_close]

    def show(
        self,
        title: str,
        results: list[SearchResult],
        chart_path: Path,
        footer_note: str = "",
    ) -> None:
        """Open the modal with comparison rows and the rendered chart image."""
        self.title = title
        self.results = results
        self.footer_note = footer_note
        self.visible = True

        if chart_path.exists():
            raw_img = pygame.image.load(str(chart_path)).convert()
            max_w = self.rect.width - 36
            max_h = self.rect.height - 265
            iw, ih = raw_img.get_size()
            scale = min(max_w / iw, max_h / ih)
            new_size = (max(1, int(iw * scale)), max(1, int(ih * scale)))
            self.chart_surface = pygame.transform.smoothscale(raw_img, new_size)
        else:
            self.chart_surface = None

    def hide(self) -> None:
        """Close the comparison overlay."""
        self.visible = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Process events while modal is open; return True if consumed."""
        if not self.visible:
            return False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.hide()
            return True

        for btn in self.buttons:
            if btn.handle_event(event):
                return True
        return True

    def draw(
        self,
        surface: pygame.Surface,
        font_title: pygame.font.Font,
        font_body: pygame.font.Font,
        font_bold: pygame.font.Font,
    ) -> None:
        """Render the comparison modal overlay."""
        if not self.visible:
            return

        # Dimmed backdrop
        dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dim.fill((15, 23, 42, 150))
        surface.blit(dim, (0, 0))

        pygame.draw.rect(surface, PANEL_BG, self.rect, border_radius=10)
        pygame.draw.rect(surface, PANEL_BORDER, self.rect, width=2, border_radius=10)

        x = self.rect.x + 20
        y = self.rect.y + 14
        surface.blit(font_title.render(self.title, True, TEXT_DARK), (x, y))
        y += 30

        # Comparison table
        col_offsets = [0, 140, 290, 420, 580, 740, 910]
        headers = [
            "Algorithm",
            "Path Length",
            "Path Cost",
            "Expanded Nodes",
            "Explored Cells",
            "Exec Time (ms)",
            "Success",
        ]
        table_header_rect = pygame.Rect(x, y, self.rect.width - 40, 24)
        pygame.draw.rect(surface, BG_COLOR, table_header_rect, border_radius=4)
        for offset, h_text in zip(col_offsets, headers):
            surface.blit(font_bold.render(h_text, True, TEXT_DARK), (x + 8 + offset, y + 3))
        y += 26

        for res in self.results:
            row_vals = [
                res.algorithm_name,
                str(res.path_length) if res.success else "-",
                f"{res.path_cost:.1f}" if res.success else "-",
                str(res.expanded_nodes),
                str(res.explored_cells),
                f"{res.execution_time_ms:.3f}",
                "Yes" if res.success else "No",
            ]
            for idx, (offset, val) in enumerate(zip(col_offsets, row_vals)):
                color = TEXT_DARK
                if idx == 6:
                    color = (22, 163, 74) if res.success else (220, 38, 38)
                surface.blit(font_body.render(val, True, color), (x + 8 + offset, y + 2))
            y += 22
            pygame.draw.line(surface, BG_COLOR, (x, y), (self.rect.right - 20, y), 1)

        if self.chart_surface is not None:
            chart_x = self.rect.centerx - self.chart_surface.get_width() // 2
            chart_y = y + 8
            surface.blit(self.chart_surface, (chart_x, chart_y))

        if self.footer_note:
            note_surf = font_body.render(self.footer_note, True, TEXT_MUTED)
            surface.blit(note_surf, (x + 462, self.rect.bottom - 38))

        for btn in self.buttons:
            btn.draw(surface, font_bold)
