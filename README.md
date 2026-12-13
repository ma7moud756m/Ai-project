# Maze Pathfinding Visualizer

An interactive **Maze Pathfinding Visualizer** built in Python with **Pygame** and **Matplotlib** for the *Introduction to Artificial Intelligence* university course. Every search algorithm is implemented cleanly from scratch without any external pathfinding libraries.

---

## Project Overview

This application models a 2D maze grid with walls, configurable Start/End positions, and weighted terrains (**Empty**, **Mud**, **Water**). It visualizes how five classic AI search algorithms explore the grid step by step, compares their performance fairly on identical mazes, and generates Matplotlib charts saved to `results/`.

---

## Project Features

- **Five Search Algorithms Implemented from Scratch:**
  - Uninformed: **Breadth-First Search (BFS)**, **Depth-First Search (DFS)**, **Uniform Cost Search (UCS)**
  - Informed: **Greedy Best-First Search**, **A\* Search** (Manhattan, Euclidean, and optional Non-Admissible weighted heuristic)
- **Step-by-Step Visualization:**
  - Color-coded Frontier, Visited, Currently Expanded Cell, and Final Path.
  - Play, Pause, Resume, Step Forward, Reset, and an Animation Speed slider.
- **Interactive Maze Editor (Mouse Controls):**
  - Draw or erase walls (`Left-drag` / `Right-drag`).
  - Move `Start` and `End` positions.
  - Place weighted terrain cells: **Mud (cost 3)** and **Water (cost 5)**.
- **Maze Generation & File I/O:**
  - Random maze generator with adjustable **Wall Density** and **Grid Size**.
  - Carved corridor maze generator (randomized DFS).
  - Predefined educational mazes in `mazes/` plus saving/loading `.txt` maze files.
- **Educational Info & Performance Comparison:**
  - Live **Algorithm Guide** panel explaining category, data structure, optimality, completeness, complexity, and `g(n)` / `h(n)` / `f(n)`.
  - Fair multi-algorithm comparison table + 2×2 **Matplotlib** charts saved in `results/`.
  - **Team 6 10-Maze Benchmark** testing all 5 algorithms across 10 varied mazes.

---

## Required Libraries & Installation

- **Python 3.12+** (tested on Python 3.13.5)
- `pygame >= 2.5.0`
- `matplotlib >= 3.8.0`

Install dependencies from the project root:

```bash
pip install -r requirements.txt
```

*(On Windows with Python Launcher, use `py -m pip install -r requirements.txt`.)*

---

## How to Run

### 1. Launch the Interactive Visualizer
```bash
py main.py
```

### 2. Run the Team 6 10-Maze Benchmark (CLI)
```bash
py -m analysis.comparison
```
This tests all 5 algorithms on 10 mazes of different sizes and terrain configurations and writes `results/team6_10_mazes_chart.png` and `results/team6_10_mazes_results.csv`.

### 3. Run Unit Tests
```bash
py -m unittest discover -s tests -v
```

---

## Search Algorithms Explained

### 1. Breadth-First Search (BFS) — *Uninformed*
- **Data Structure:** FIFO Queue (`collections.deque`)
- **Behavior:** Explores cells level by level outward from `Start`.
- **Optimality:** Guarantees the shortest path in **number of steps** on unweighted grids, but ignores Mud/Water costs.
- **Completeness:** Complete on finite grids.

### 2. Depth-First Search (DFS) — *Uninformed*
- **Data Structure:** LIFO Stack (Python `list`)
- **Behavior:** Explores one branch deeply until hitting a dead end or goal, then backtracks.
- **Optimality:** Does **not** guarantee the shortest or lowest-cost path.
- **Completeness:** Complete on finite grids when tracking visited cells.

### 3. Uniform Cost Search (UCS) — *Uninformed*
- **Data Structure:** Min-Heap Priority Queue (`heapq`) ordered by `g(n)`
- **Behavior:** Always expands the frontier cell with the lowest accumulated movement cost `g(n)` from `Start`.
- **Optimality:** Guarantees the **minimum-cost path** whenever all step costs are non-negative.
- **Completeness:** Complete when step costs are strictly positive.

### 4. Greedy Best-First Search — *Informed*
- **Data Structure:** Min-Heap Priority Queue (`heapq`) ordered by `h(n)`
- **Heuristic:** Manhattan Distance `|r1 - r2| + |c1 - c2|`.
- **Behavior:** Always expands the cell that appears closest to `End`.
- **Why It Is Not Optimal:** It completely ignores `g(n)` (the cost already spent), so it can walk directly into expensive Mud/Water cells or long dead-end detours.

### 5. A\* Search — *Informed*
- **Evaluation Function:** `f(n) = g(n) + h(n)`
  - `g(n)`: actual movement cost from `Start` to `n`.
  - `h(n)`: estimated cost from `n` to `End`.
  - `f(n)`: estimated total cost of the cheapest path through `n`.
- **Supported Heuristics:**
  - **Manhattan Distance (Admissible):** `(|dr| + |dc|) * min_cost`
  - **Euclidean Distance (Admissible):** `sqrt(dr^2 + dc^2) * min_cost`
  - **Weighted 2.5× Manhattan (Non-Admissible):** Optional mode showing that overestimating `h(n)` can expand fewer nodes at the cost of losing the optimality guarantee.
- **Why Admissibility & Scaling Matter:** A heuristic is *admissible* if `h(n) <= h*(n)` (never overestimates the true remaining cost). Scaling by `grid.get_min_movement_cost()` guarantees admissibility even with weighted terrains, ensuring A\* finds an optimal path while expanding far fewer nodes than UCS.

---

## Project Structure & File Responsibilities

```text
project/
├── main.py                        # Entry point, Pygame event loop, layout, and user actions
├── requirements.txt               # Python package dependencies (pygame, matplotlib)
├── README.md                      # Project documentation and exam reference
│
├── core/
│   ├── __init__.py                # Exports core classes and helpers
│   ├── cell.py                    # Cell class, CellType enum, and TERRAIN_COSTS
│   ├── grid.py                    # 2D Grid, 4-way neighbors, Start/End safety, file I/O
│   ├── maze_generator.py          # Random & carved maze generators + predefined mazes
│   └── path_reconstruction.py     # Parent-pointer tracing, path length, and path cost helpers
│
├── algorithms/
│   ├── __init__.py                # Exports all 5 search algorithm functions
│   ├── bfs.py                     # From-scratch BFS using collections.deque
│   ├── dfs.py                     # From-scratch iterative DFS using a stack
│   ├── ucs.py                     # From-scratch UCS using heapq
│   ├── greedy.py                  # From-scratch Greedy Best-First Search
│   └── astar.py                   # From-scratch A* Search with Manhattan/Euclidean/Non-Admissible
│
├── visualization/
│   ├── __init__.py                # Exports renderer, animation controller, and colors
│   ├── colors.py                  # Centralized RGB color palette and legend entries
│   ├── renderer.py                # Dynamic grid drawing, terrain labels, screen-to-grid mapping
│   └── animation.py               # Play/Pause/Step-Forward playback controller
│
├── ui/
│   ├── __init__.py                # Exports UI widgets and panels
│   ├── buttons.py                 # Reusable Button and Slider Pygame widgets
│   └── panels.py                  # Live Metrics card, Algorithm Guide panel, Comparison Modal
│
├── analysis/
│   ├── __init__.py                # Exports SearchStep and SearchResult
│   ├── metrics.py                 # SearchStep and SearchResult dataclasses
│   └── comparison.py              # Fair multi-algorithm comparison, CSV export, Matplotlib charts, Team 6 10-maze benchmark
│
├── tests/
│   ├── __init__.py
│   ├── test_bfs.py                # Unit tests for BFS
│   ├── test_dfs.py                # Unit tests for DFS
│   ├── test_ucs.py                # Unit tests for UCS
│   ├── test_astar.py              # Unit tests for A*
│   └── test_greedy.py             # Unit tests for Greedy Best-First and Grid file I/O
│
├── mazes/                         # Predefined and user-saved .txt maze files
└── results/                       # Generated Matplotlib charts (.png) and metrics (.csv)
```

---

## How to Use the GUI

1. **Edit the Maze (Top Toolbar + Mouse):**
   - Select **Wall**, **Erase**, **Start**, **End**, **Mud (3)**, or **Water (5)**, then click or drag on the grid.
   - `Right-click` or `Right-drag` on any cell always erases it back to Empty.
2. **Generate or Load Mazes (Left Panel):**
   - Adjust **Wall Density** and **Grid Size**, then click **Random Maze** or **Carved Maze**.
   - Click **Load Maze** to cycle through `.txt` files in `mazes/`, or **Save Maze** to save `mazes/saved_maze.txt`.
3. **Run & Control Search (Left Panel):**
   - Click **Run BFS**, **Run DFS**, **Run UCS**, **Run Greedy**, or **Run A\*** (use the adjacent button to cycle A\* heuristics).
   - Control playback with **Pause**, **Resume**, **Step Forward** (`Right Arrow`), **Reset**, and the **Speed** slider (`Space` toggles Pause/Resume).
4. **Compare Performance:**
   - Click **Show Performance Results** to run all 5 algorithms cleanly on the current maze, view the comparison table and 2×2 Matplotlib chart, or click **Run Team 6 (10 Mazes)** for the 10-maze benchmark.

---

## Performance Metrics Explained

| Metric | Definition |
|---|---|
| **Execution Time (ms)** | Wall-clock time taken by the search algorithm in milliseconds. |
| **Expanded Nodes** | Total number of nodes popped from the frontier and expanded. |
| **Explored Cells** | Total number of distinct grid cells visited during the search. |
| **Path Length** | Number of movement **steps** from `Start` to `End` (`len(path) - 1`). |
| **Total Path Cost** | Sum of terrain movement costs entered along the final path (`Empty=1`, `Mud=3`, `Water=5`). |
| **Success** | `Yes` if `End` was reached from `Start`, otherwise `No`. |

> **Important Distinction:** **Path Length** counts *steps*, while **Total Path Cost** sums *terrain weights*. On weighted mazes, BFS may find a shorter *Path Length* by walking through Water (`cost 5`), whereas UCS and A\* find the lowest *Total Path Cost* by routing around expensive terrain.
