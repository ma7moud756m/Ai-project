"""Main entry point for the Maze Pathfinding Visualizer (Pygame GUI)."""

from pathlib import Path
import sys
import pygame

from algorithms import astar, bfs, dfs, greedy_best_first, ucs
from analysis.comparison import (
    compare_algorithms_on_grid,
    run_team6_benchmark,
    save_comparison_chart,
    save_results_csv,
)
from analysis.metrics import SearchResult
from core.cell import CellType
from core.grid import Grid
from core.maze_generator import (
    create_predefined_mazes,
    generate_carved_maze,
    generate_random_maze,
)
from ui.buttons import Button, Slider
from ui.panels import (
    ComparisonModal,
    draw_educational_panel,
    draw_metrics_panel,
)
from visualization.animation import AnimationController
from visualization.colors import BG_COLOR, PANEL_BG, PANEL_BORDER, TEXT_DARK, TEXT_MUTED
from visualization.renderer import MazeRenderer

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 760
FPS = 60

GRID_SIZES: list[tuple[int, int]] = [(10, 15), (15, 20), (20, 25), (25, 30)]
ASTAR_MODES: list[str] = ["manhattan", "euclidean", "non_admissible"]
ASTAR_SHORT_LABELS: dict[str, str] = {
    "manhattan": "H: Manhattan",
    "euclidean": "H: Euclidean",
    "non_admissible": "H: Non-Admiss",
}


class MazeVisualizerApp:
    """Coordinates the Maze Grid, AI Search Algorithms, Animation, and Pygame UI."""

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Maze Pathfinding Visualizer - Intro to AI")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        self.font_title = pygame.font.SysFont("segoeui", 16, bold=True)
        self.font_bold = pygame.font.SysFont("segoeui", 13, bold=True)
        self.font_body = pygame.font.SysFont("segoeui", 13)
        self.font_small = pygame.font.SysFont("segoeui", 12)

        # Ensure predefined mazes exist on disk
        self.mazes_dir = Path("mazes")
        self.results_dir = Path("results")
        create_predefined_mazes(self.mazes_dir)
        self._load_index = 0

        # Core state
        self.size_index = 2  # Default 20x25
        rows, cols = GRID_SIZES[self.size_index]
        self.grid = Grid(rows, cols)
        self.selected_algo = "A*"
        self.astar_mode_index = 0
        self.active_tool = "WALL"  # WALL, ERASE, START, END, MUD, WATER
        self.last_result: SearchResult | None = None
        self.painting_button: int | None = None

        # Regions
        self.left_panel_rect = pygame.Rect(14, 14, 252, WINDOW_HEIGHT - 28)
        self.toolbar_rect = pygame.Rect(280, 14, 664, 54)
        self.grid_area_rect = pygame.Rect(280, 76, 664, 580)
        self.legend_rect = pygame.Rect(280, 664, 664, 82)
        self.metrics_rect = pygame.Rect(958, 14, 308, 224)
        self.edu_rect = pygame.Rect(958, 246, 308, 500)

        self.renderer = MazeRenderer(self.grid_area_rect)
        self.animation = AnimationController(speed_steps_per_sec=25.0)

        self.comparison_modal = ComparisonModal(
            (WINDOW_WIDTH, WINDOW_HEIGHT),
            on_run_current=self.show_current_maze_comparison,
            on_run_team6=self.run_team6_comparison,
        )

        self.buttons: list[Button] = []
        self.tool_buttons: dict[str, Button] = {}
        self.algo_buttons: dict[str, Button] = {}
        self._build_ui()

        # Populate an initial solvable weighted maze
        self.generate_random()

    def _build_ui(self) -> None:
        x = self.left_panel_rect.x + 10
        half_w = 112
        full_w = 232
        gap = 8
        h = 32

        # Algorithms section
        self.algo_buttons["BFS"] = Button(
            pygame.Rect(x, 46, half_w, h), "Run BFS", lambda: self.run_algorithm("BFS")
        )
        self.algo_buttons["DFS"] = Button(
            pygame.Rect(x + half_w + gap, 46, half_w, h), "Run DFS", lambda: self.run_algorithm("DFS")
        )
        self.algo_buttons["UCS"] = Button(
            pygame.Rect(x, 84, half_w, h), "Run UCS", lambda: self.run_algorithm("UCS")
        )
        self.algo_buttons["Greedy"] = Button(
            pygame.Rect(x + half_w + gap, 84, half_w, h), "Run Greedy", lambda: self.run_algorithm("Greedy")
        )
        self.algo_buttons["A*"] = Button(
            pygame.Rect(x, 122, half_w, h), "Run A*", lambda: self.run_algorithm("A*")
        )
        self.btn_heuristic = Button(
            pygame.Rect(x + half_w + gap, 122, half_w, h),
            ASTAR_SHORT_LABELS[self.current_astar_mode()],
            self.cycle_astar_heuristic,
        )

        # Playback section
        btn_pause = Button(pygame.Rect(x, 190, half_w, h), "Pause", self.animation.pause)
        btn_resume = Button(pygame.Rect(x + half_w + gap, 190, half_w, h), "Resume", self.animation.play)
        btn_step = Button(pygame.Rect(x, 228, half_w, h), "Step Forward", self.step_once)
        btn_reset = Button(pygame.Rect(x + half_w + gap, 228, half_w, h), "Reset", self.clear_search_results)
        self.speed_slider = Slider(
            pygame.Rect(x, 268, full_w, 44), "Speed", 1.0, 60.0, 25.0, "{:.0f} steps/s"
        )

        # Maze & Files section
        btn_random = Button(pygame.Rect(x, 346, half_w, h), "Random Maze", self.generate_random)
        btn_carved = Button(pygame.Rect(x + half_w + gap, 346, half_w, h), "Carved Maze", self.generate_carved)
        btn_clr_search = Button(
            pygame.Rect(x, 384, half_w, h), "Clear Search", self.clear_search_results
        )
        btn_clr_maze = Button(
            pygame.Rect(x + half_w + gap, 384, half_w, h), "Clear Maze", self.clear_maze
        )
        btn_load = Button(pygame.Rect(x, 422, half_w, h), "Load Maze", self.load_next_maze)
        btn_save = Button(pygame.Rect(x + half_w + gap, 422, half_w, h), "Save Maze", self.save_current_maze)

        self.density_slider = Slider(
            pygame.Rect(x, 462, full_w, 44), "Wall Density", 0.0, 0.50, 0.25, "{:.0%}"
        )
        r, c = GRID_SIZES[self.size_index]
        self.btn_size = Button(
            pygame.Rect(x, 514, full_w, h), f"Grid Size: {r}x{c}", self.cycle_grid_size
        )

        # Analysis section
        btn_compare = Button(
            pygame.Rect(x, 584, full_w, 38),
            "Show Performance Results",
            self.show_current_maze_comparison,
            primary=True,
        )

        self.buttons = [
            *self.algo_buttons.values(),
            self.btn_heuristic,
            btn_pause,
            btn_resume,
            btn_step,
            btn_reset,
            btn_random,
            btn_carved,
            btn_clr_search,
            btn_clr_maze,
            btn_load,
            btn_save,
            self.btn_size,
            btn_compare,
        ]

        # Top Mouse Tool Palette
        tool_specs = [
            ("WALL", "Wall"),
            ("ERASE", "Erase"),
            ("START", "Start"),
            ("END", "End"),
            ("MUD", "Mud (3)"),
            ("WATER", "Water (5)"),
        ]
        tx = self.toolbar_rect.x + 10
        ty = self.toolbar_rect.y + 11
        for key, label in tool_specs:
            btn = Button(pygame.Rect(tx, ty, 84, 32), label, lambda k=key: self.select_tool(k))
            self.tool_buttons[key] = btn
            self.buttons.append(btn)
            tx += 90

        self._refresh_button_states()

    def current_astar_mode(self) -> str:
        return ASTAR_MODES[self.astar_mode_index]

    def _refresh_button_states(self) -> None:
        for key, btn in self.algo_buttons.items():
            btn.active = key == self.selected_algo
        for key, btn in self.tool_buttons.items():
            btn.active = key == self.active_tool

    def select_tool(self, tool_key: str) -> None:
        self.active_tool = tool_key
        self._refresh_button_states()

    def cycle_astar_heuristic(self) -> None:
        self.astar_mode_index = (self.astar_mode_index + 1) % len(ASTAR_MODES)
        self.btn_heuristic.text = ASTAR_SHORT_LABELS[self.current_astar_mode()]
        self.selected_algo = "A*"
        self._refresh_button_states()

    def cycle_grid_size(self) -> None:
        self.size_index = (self.size_index + 1) % len(GRID_SIZES)
        rows, cols = GRID_SIZES[self.size_index]
        self.grid.resize(rows, cols)
        self.btn_size.text = f"Grid Size: {rows}x{cols}"
        self.generate_random()

    def generate_random(self) -> None:
        self.last_result = None
        self.animation.reset(self.grid)
        generate_random_maze(
            self.grid,
            wall_density=self.density_slider.value,
            mud_density=0.10,
            water_density=0.06,
            ensure_solvable=True,
        )
        self.animation.status_message = "Generated new random maze."

    def generate_carved(self) -> None:
        self.last_result = None
        self.animation.reset(self.grid)
        generate_carved_maze(self.grid, mud_density=0.08, water_density=0.04)
        self.animation.status_message = "Generated carved corridor maze."

    def clear_search_results(self) -> None:
        self.last_result = None
        self.animation.reset(self.grid)

    def clear_maze(self) -> None:
        self.last_result = None
        self.animation.reset(self.grid)
        self.grid.clear_maze()
        self.animation.status_message = "Maze cleared."

    def load_next_maze(self) -> None:
        maze_files = sorted(self.mazes_dir.glob("*.txt"))
        if not maze_files:
            self.animation.status_message = "No .txt mazes found in mazes/."
            return

        file_path = maze_files[self._load_index % len(maze_files)]
        self._load_index += 1
        self.grid = Grid.load_from_file(file_path)
        self.last_result = None
        self.animation.reset(self.grid)
        self.btn_size.text = f"Grid Size: {self.grid.rows}x{self.grid.cols}"
        self.animation.status_message = f"Loaded {file_path.name} ({self.grid.rows}x{self.grid.cols})."

    def save_current_maze(self) -> None:
        save_path = self.mazes_dir / "saved_maze.txt"
        self.grid.save_to_file(save_path)
        self.animation.status_message = f"Saved current maze to {save_path}."

    def step_once(self) -> None:
        self.animation.pause()
        self.animation.step_forward(self.grid)

    def run_algorithm(self, algo_key: str) -> None:
        self.selected_algo = algo_key
        self._refresh_button_states()
        self.grid.clear_search_states()

        if algo_key == "BFS":
            result = bfs(self.grid, record_steps=True)
        elif algo_key == "DFS":
            result = dfs(self.grid, record_steps=True)
        elif algo_key == "UCS":
            result = ucs(self.grid, record_steps=True)
        elif algo_key == "Greedy":
            result = greedy_best_first(self.grid, record_steps=True)
        elif algo_key == "A*":
            result = astar(self.grid, heuristic_mode=self.current_astar_mode(), record_steps=True)
        else:
            return

        self.last_result = result
        self.animation.load_result(result, self.grid, auto_play=True)

    def show_current_maze_comparison(self) -> None:
        self.animation.pause()
        results = compare_algorithms_on_grid(
            self.grid, astar_heuristic=self.current_astar_mode()
        )
        chart_path = save_comparison_chart(
            results,
            output_path=self.results_dir / "comparison_chart.png",
            title=f"Algorithm Comparison ({self.grid.rows}x{self.grid.cols} Maze)",
        )
        save_results_csv(results, output_path=self.results_dir / "comparison_results.csv")
        self.comparison_modal.show(
            title=f"Performance Comparison on Current Maze ({self.grid.rows}x{self.grid.cols})",
            results=results,
            chart_path=chart_path,
            footer_note="Saved chart & CSV to results/",
        )

    def run_team6_comparison(self) -> None:
        avg_results, chart_path, _ = run_team6_benchmark(
            results_dir=self.results_dir,
            astar_heuristic=self.current_astar_mode(),
        )
        self.comparison_modal.show(
            title="Team 6 Benchmark: Average Performance Across 10 Mazes",
            results=avg_results,
            chart_path=chart_path,
            footer_note="Saved 10-maze CSV & chart to results/",
        )

    def _apply_mouse_paint(self, pos: tuple[int, int], mouse_button: int) -> None:
        cell_coords = self.renderer.screen_to_grid(pos, self.grid)
        if cell_coords is None:
            return

        row, col = cell_coords
        changed = False

        if mouse_button == 3:  # Right click always erases
            changed = self.grid.set_cell_type(row, col, CellType.EMPTY)
        elif mouse_button == 1:
            if self.active_tool == "WALL":
                changed = self.grid.set_cell_type(row, col, CellType.WALL)
            elif self.active_tool == "ERASE":
                changed = self.grid.set_cell_type(row, col, CellType.EMPTY)
            elif self.active_tool == "MUD":
                changed = self.grid.set_cell_type(row, col, CellType.MUD)
            elif self.active_tool == "WATER":
                changed = self.grid.set_cell_type(row, col, CellType.WATER)
            elif self.active_tool == "START":
                changed = self.grid.set_start(row, col)
            elif self.active_tool == "END":
                changed = self.grid.set_end(row, col)

        if changed and self.last_result is not None:
            self.last_result = None
            self.animation.reset(self.grid)

    def handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if self.comparison_modal.visible:
                self.comparison_modal.handle_event(event)
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.animation.is_playing:
                        self.animation.pause()
                    else:
                        self.animation.play()
                elif event.key == pygame.K_RIGHT:
                    self.step_once()

            if self.speed_slider.handle_event(event):
                self.animation.speed_steps_per_sec = self.speed_slider.value
                continue
            if self.density_slider.handle_event(event):
                continue

            clicked_ui = False
            for btn in self.buttons:
                if btn.handle_event(event):
                    clicked_ui = True
                    break
            if clicked_ui:
                continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                if self.grid_area_rect.collidepoint(event.pos):
                    self.painting_button = event.button
                    self._apply_mouse_paint(event.pos, event.button)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == self.painting_button:
                self.painting_button = None
            elif event.type == pygame.MOUSEMOTION and self.painting_button is not None:
                if self.active_tool not in ("START", "END") or self.painting_button == 3:
                    self._apply_mouse_paint(event.pos, self.painting_button)
                elif self.active_tool in ("START", "END") and self.painting_button == 1:
                    self._apply_mouse_paint(event.pos, 1)

        return True

    def draw(self) -> None:
        self.screen.fill(BG_COLOR)

        # Left Control Panel background & section headers
        pygame.draw.rect(self.screen, PANEL_BG, self.left_panel_rect, border_radius=8)
        pygame.draw.rect(self.screen, PANEL_BORDER, self.left_panel_rect, width=1, border_radius=8)

        lx = self.left_panel_rect.x + 10
        self.screen.blit(self.font_title.render("Algorithms", True, TEXT_DARK), (lx, 20))
        self.screen.blit(self.font_title.render("Playback", True, TEXT_DARK), (lx, 164))
        self.screen.blit(self.font_title.render("Maze & Files", True, TEXT_DARK), (lx, 320))
        self.screen.blit(self.font_title.render("Analysis", True, TEXT_DARK), (lx, 558))

        tips = [
            "Tips:",
            "- Left-drag grid to draw/move",
            "- Right-drag grid to erase",
            "- Space: Pause / Resume",
            "- Right Arrow: Step Forward",
        ]
        ty = 640
        for tip in tips:
            self.screen.blit(self.font_small.render(tip, True, TEXT_MUTED), (lx, ty))
            ty += 18

        # Top Brush Toolbar background
        pygame.draw.rect(self.screen, PANEL_BG, self.toolbar_rect, border_radius=8)
        pygame.draw.rect(self.screen, PANEL_BORDER, self.toolbar_rect, width=1, border_radius=8)
        hint_surf = self.font_small.render("Mouse Tool", True, TEXT_MUTED)
        self.screen.blit(hint_surf, (self.toolbar_rect.right - hint_surf.get_width() - 12, self.toolbar_rect.y + 18))

        # All buttons and sliders
        for btn in self.buttons:
            btn.draw(self.screen, self.font_bold)
        self.speed_slider.draw(self.screen, self.font_small)
        self.density_slider.draw(self.screen, self.font_small)

        # Center Grid + Legend
        self.renderer.draw_grid(self.screen, self.grid, current_node=self.animation.current_node)
        self.renderer.draw_legend_and_status(self.screen, self.legend_rect, self.animation.status_message)

        # Right Panels
        draw_metrics_panel(
            self.screen,
            self.metrics_rect,
            self.last_result,
            self.selected_algo,
            self.current_astar_mode(),
            self.font_title,
            self.font_body,
            self.font_bold,
        )
        draw_educational_panel(
            self.screen,
            self.edu_rect,
            self.selected_algo,
            self.current_astar_mode(),
            self.font_title,
            self.font_body,
            self.font_bold,
        )

        # Comparison Modal overlay
        self.comparison_modal.draw(self.screen, self.font_title, self.font_body, self.font_bold)

        pygame.display.flip()

    def run(self) -> None:
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            running = self.handle_events()
            self.animation.update(dt, self.grid)
            self.draw()

        pygame.quit()


def main() -> None:
    app = MazeVisualizerApp()
    app.run()


if __name__ == "__main__":
    main()
    sys.exit(0)
