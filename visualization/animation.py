"""Step-by-step search playback and animation timing controller."""

from analysis.metrics import SearchResult, SearchStep
from core.cell import CellType
from core.grid import Grid


class AnimationController:
    """Plays back SearchStep snapshots onto a Grid without altering maze terrain."""

    def __init__(self, speed_steps_per_sec: float = 25.0) -> None:
        self.result: SearchResult | None = None
        self.step_index: int = -1
        self.is_playing: bool = False
        self.is_finished: bool = False
        self.speed_steps_per_sec: float = speed_steps_per_sec
        self._accumulator: float = 0.0
        self.current_node: tuple[int, int] | None = None
        self.status_message: str = "Draw a maze or choose an algorithm to start."

    def load_result(self, result: SearchResult, grid: Grid, auto_play: bool = True) -> None:
        """Load a completed SearchResult and prepare step-by-step visualization."""
        grid.clear_search_states()
        self.result = result
        self.step_index = -1
        self._accumulator = 0.0
        self.current_node = None

        if not result.steps:
            self.is_playing = False
            self.is_finished = True
            self.status_message = "No steps recorded."
            return

        self.is_finished = False
        self.is_playing = auto_play
        self.status_message = f"Running {result.algorithm_name}..."

    def play(self) -> None:
        """Start or resume playback if a search result is loaded and unfinished."""
        if self.result is not None and not self.is_finished:
            self.is_playing = True

    def pause(self) -> None:
        """Pause automatic playback."""
        self.is_playing = False

    def reset(self, grid: Grid) -> None:
        """Clear search visualization states and reset playback."""
        grid.clear_search_states()
        self.result = None
        self.step_index = -1
        self.is_playing = False
        self.is_finished = False
        self._accumulator = 0.0
        self.current_node = None
        self.status_message = "Search results cleared. Ready."

    def step_forward(self, grid: Grid) -> bool:
        """Advance the visualization by one search step.

        Returns True if a step was applied, False if already at the end.
        """
        if self.result is None or not self.result.steps:
            return False

        if self.step_index + 1 >= len(self.result.steps):
            self.is_playing = False
            self.is_finished = True
            return False

        self.step_index += 1
        step = self.result.steps[self.step_index]
        self._apply_step_to_grid(step, grid)

        if self.step_index + 1 >= len(self.result.steps):
            self.is_playing = False
            self.is_finished = True
            if self.result.success:
                self.status_message = (
                    f"{self.result.algorithm_name}: Path found! "
                    f"Length={self.result.path_length}, Cost={self.result.path_cost:.1f}"
                )
            else:
                self.status_message = f"{self.result.algorithm_name}: No path exists."
        else:
            self.status_message = step.message or f"Step {self.step_index + 1}/{len(self.result.steps)}"

        return True

    def update(self, dt_seconds: float, grid: Grid) -> None:
        """Advance animation frames based on elapsed time and speed setting."""
        if not self.is_playing or self.is_finished or self.result is None:
            return

        step_interval = 1.0 / max(1.0, self.speed_steps_per_sec)
        self._accumulator += dt_seconds

        # Cap steps per frame so the UI stays responsive at very high speeds
        max_steps_per_frame = 10
        steps_taken = 0
        while self._accumulator >= step_interval and steps_taken < max_steps_per_frame:
            self._accumulator -= step_interval
            if not self.step_forward(grid):
                break
            steps_taken += 1

    def _apply_step_to_grid(self, step: SearchStep, grid: Grid) -> None:
        """Project a SearchStep snapshot onto the grid's temporary visual_state."""
        grid.clear_search_states()
        self.current_node = step.current

        for r, c in step.visited:
            if grid.in_bounds(r, c):
                grid.get_cell(r, c).set_visual_state(CellType.VISITED)

        for r, c in step.frontier:
            if grid.in_bounds(r, c):
                grid.get_cell(r, c).set_visual_state(CellType.FRONTIER)

        for r, c in step.path:
            if grid.in_bounds(r, c):
                grid.get_cell(r, c).set_visual_state(CellType.PATH)
