# Constraint-Based Optimization Engine

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Algorithm](https://img.shields.io/badge/Algorithm-BFS%20%2B%20A*-green)
![Domains](https://img.shields.io/badge/Domains-4-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

A domain-agnostic constraint satisfaction engine that applies 
BFS and A* search algorithms to solve combinatorial segregation 
problems across four real-world domains using identical solver logic.

> The same algorithm that sorts colored tubes also schedules 
> factory machines, allocates hospital wards, and routes 
> warehouse conveyor belts.

---

## Live Demo

![demo](demo.gif)

*(Record your screen running Auto Play and save as demo.gif)*

---

## What This Project Does

Most people see a puzzle game. This is actually a 
**constraint-based optimization engine**.

The core problem across all four domains is identical:
N bounded containers + M item types + constrained moves
= segregate items into uniform groups optimally

| Concept    | Water Sort   | Job Shop     | Hospital      | Warehouse     |
|------------|--------------|--------------|---------------|---------------|
| Container  | Tube         | Machine      | Ward          | Belt          |
| Item type  | Color        | Job type     | Patient type  | Product cat   |
| Capacity   | 4 layers     | 4 task slots | 4 beds        | 4 order slots |
| Move       | Pour         | Reassign     | Transfer      | Reroute       |
| Buffer     | Empty tube   | Idle machine | Holding ward  | Staging area  |
| Goal       | One color    | One job type | One specialty | One category  |

The solver has zero knowledge of which domain it is solving.
It only sees states, valid moves, and a goal condition.

---

## Features

- **BFS solver** — guarantees shortest solution path
- **A\* solver** — admissible heuristic achieving up to 8x 
  speedup over BFS while maintaining optimality guarantee
- **Real-time dual visualizer** — watch BFS and A\* explore 
  simultaneously with live stats
- **Speed slider** — control exploration speed from very slow 
  to very fast
- **Live stats** — states explored, queue/heap size, 
  current depth, f-score, elapsed time, speedup ratio
- **Glow effect** — tubes highlight as each algorithm 
  examines them
- **Custom puzzle builder** — design Easy to Hard puzzles 
  with 3-10 tubes and up to 8 colors
- **Four real-world domains** — Job Shop, Hospital, Warehouse, 
  Water Sort
- **Smooth pour animation** — arc motion between tubes
- **Benchmark suite** — measure and compare performance

---

## How to Run

```bash
git clone https://github.com/yourusername/constraint-optimization-engine
cd constraint-optimization-engine
pip install pygame
python main.py
```

---

## Project Structure
constraint-optimization-engine/
│
├── puzzle.py          # Core state engine — rules, moves, validation
├── solver.py          # BFS + A* algorithms, path reconstruction
├── visualizer.py      # pygame GUI with pour animation
├── input_screen.py    # Custom puzzle builder
├── race_screen.py     # Real-time BFS vs A* dual visualizer
├── domain_screen.py   # Real-world domain selector
├── main.py            # Entry point — main menu
├── benchmarks.py      # Performance measurement suite
│
└── domains/
├── init.py
├── base.py        # Shared domain interface
├── job_shop.py    # Manufacturing scheduling
├── hospital.py    # Hospital patient allocation
└── warehouse.py   # Warehouse order batching

---

## Algorithm Design

### State Representation

```python
# Immutable tuple-of-tuples — hashable for O(1) visited set lookups
state = (
    (1, 2, 1, 2),   # tube 0: bottom=1, top=2
    (2, 1, 2, 1),   # tube 1
    (),             # tube 2: empty buffer
)
```

Tuples are used instead of lists because they are immutable 
and hashable — critical for the visited set in BFS and A*.

### BFS vs A\*
BFS                              A*
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Uses deque (FIFO queue)          Uses heap (priority queue)
Explores level by level          Explores by f = g + h
Blind — no domain knowledge      Guided by heuristic
Guaranteed optimal               Guaranteed optimal if h admissible
Slower on large problems         Up to 8x faster