# 8-Puzzle Solver

A high-performance web application for solving the classic 8-puzzle problem using multiple AI search strategies. Features a real-time animated board, live performance benchmarking, and a sleek dark-themed analytics dashboard.

---

## Demo

> Shuffle the board → select an algorithm → watch it solve in real time.
> Run the benchmark to compare all four algorithms side by side on the same puzzle.

---

## Algorithms

| Algorithm | Strategy | Optimal | Notes |
|-----------|----------|---------|-------|
| A* Search | Informed | ✅ | Manhattan distance + linear conflict heuristic |
| BFS | Uninformed | ✅ | Guarantees shortest path |
| DFS | Uninformed | ❌ | Depth-limited to 40 |
| Greedy | Informed | ❌ | Fastest execution, sacrifices optimality |

The A* implementation uses a composite heuristic combining **Manhattan distance** and **linear conflict**, which provides a tighter admissible lower bound than Manhattan distance alone — resulting in significantly fewer node expansions.

---

## Features

- Animated step-by-step solution playback
- Drag-and-drop tile interaction
- Solvability validation via inversion count before search
- Live stats — move count, nodes explored, execution time
- Benchmark mode — runs all 4 algorithms on the same state and displays a comparison table
- Node expansion limit of 250,000 to prevent browser/server overload

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Flask |
| Frontend | HTML5, Tailwind CSS, Vanilla JavaScript |
| Search | Custom implementations — no AI libraries used |

---

## Getting Started

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
git clone https://github.com/ianilbishnoi/8-puzzle-solver.git
cd 8-puzzle-solver
pip install -r requirements.txt
```

### Running

```bash
cd backend
python app.py
```

Open `http://localhost:5001` in your browser.

---

## Project Structure

```
8-puzzle-solver/
├── backend/
│   └── app.py          # Flask API + all search algorithm implementations
├── frontend/
│   └── index.html      # Single-page UI with dashboard
├── requirements.txt
└── README.md
```

---

## API Reference

### `POST /solve`
Solves the puzzle using a single algorithm.

**Request**
```json
{
  "state": [1, 2, 3, 4, 0, 5, 7, 8, 6],
  "algo": "AStar"
}
```

**Response**
```json
{
  "success": true,
  "path": [[1,2,3,4,5,0,7,8,6], [1,2,3,4,5,6,7,8,0]],
  "nodes": 4,
  "time": 0.18
}
```

### `POST /benchmark`
Runs all four algorithms on the same state and returns a comparison.

**Request**
```json
{
  "state": [1, 2, 3, 4, 0, 5, 7, 8, 6]
}
```

**Response**
```json
{
  "success": true,
  "results": [
    { "name": "A* (Optimal)", "moves": 2, "nodes": 4,   "time": "0.2ms"  },
    { "name": "BFS (Blind)",  "moves": 2, "nodes": 12,  "time": "1.1ms"  },
    { "name": "DFS (Deep)",   "moves": 6, "nodes": 8,   "time": "0.5ms"  },
    { "name": "Greedy",       "moves": 2, "nodes": 3,   "time": "0.1ms"  }
  ],
  "best_path": [...]
}
```

---

## How the Heuristic Works

Standard Manhattan distance counts the sum of row and column distances for each tile from its current position to its goal position. This implementation adds **linear conflict** on top — when two tiles are in their goal row but in the wrong order relative to each other, at least two extra moves are required. Adding this to the admissible heuristic reduces node expansions substantially on harder puzzle configurations.

---

## License
MIT