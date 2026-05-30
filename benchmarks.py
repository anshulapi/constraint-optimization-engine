# benchmarks.py
# Run this file to generate the performance numbers for your CV.
#
# What it measures:
#   - How many milliseconds each puzzle takes to solve
#   - How many states were explored
#   - Solution length (number of moves)
#
# Later, you'll run this same file under PyPy and Cython
# to get the comparison numbers for your CV / README.
#
# Usage:
#   python benchmarks.py

import time
from puzzle import make_puzzle
from solver import solve, get_solution_states


# ── Puzzle bank ───────────────────────────────────────────────────────────────

PUZZLES = {
    "Easy (2 colors)": [
        [1, 2, 1, 2],
        [2, 1, 2, 1],
        [],
    ],
    "Medium (4 colors)": [
        [1, 2, 3, 4],
        [4, 3, 2, 1],
        [2, 1, 4, 3],
        [3, 4, 1, 2],
        [],
        [],
    ],
    "Hard (6 colors)": [
        [1, 2, 3, 4],
        [5, 6, 1, 2],
        [3, 4, 5, 6],
        [2, 1, 6, 5],
        [4, 3, 2, 1],
        [6, 5, 4, 3],
        [],
        [],
    ],
}


def run_benchmark():
    print("=" * 55)
    print("  Water Sort Solver — Benchmark Results")
    print("=" * 55)

    for name, tubes in PUZZLES.items():
        state = make_puzzle(tubes)

        # Time the solve (run 3 times, take the best)
        times = []
        solution = None
        for _ in range(3):
            t0 = time.perf_counter()         # High-resolution timer
            solution = solve(state)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)  # Convert to milliseconds

        best_ms = min(times)

        if solution is None:
            print(f"\n{name}: UNSOLVABLE")
        else:
            print(f"\n{name}:")
            print(f"  Solve time : {best_ms:.3f} ms")
            print(f"  Moves      : {len(solution)}")

    print("\n" + "=" * 55)
    print("  Save these numbers!")
    print("  Run again with PyPy and Cython to compare.")
    print("=" * 55)


if __name__ == "__main__":
    run_benchmark()
