# solver.py

import heapq
from collections import deque
from puzzle import get_valid_moves, apply_move, is_solved, TUBE_CAPACITY


def heuristic(state):
    """
    Count tubes that are not yet complete.
    Used by A* to estimate remaining moves.
    Admissible: never overestimates true cost.
    """
    incomplete = 0
    for tube in state:
        if len(tube) == 0:
            continue
        if len(tube) == TUBE_CAPACITY and len(set(tube)) == 1:
            continue
        incomplete += 1
    return incomplete


def solve_astar(initial_state):
    """
    A* search solver.
    Uses heuristic to explore most promising states first.
    Faster than BFS on medium and hard puzzles.
    """
    if is_solved(initial_state):
        return []

    h0   = heuristic(initial_state)
    heap = [(h0, 0, initial_state)]

    visited = {initial_state: 0}
    parent  = {initial_state: None}

    while heap:
        f, g, current_state = heapq.heappop(heap)

        if g > visited.get(current_state, float('inf')):
            continue

        if is_solved(current_state):
            return _reconstruct_path(parent, current_state)

        for move in get_valid_moves(current_state):
            next_state = apply_move(current_state, move)
            new_g      = g + 1

            if new_g < visited.get(next_state, float('inf')):
                visited[next_state] = new_g
                parent[next_state]  = (current_state, move)
                h                   = heuristic(next_state)
                heapq.heappush(heap, (new_g + h, new_g, next_state))

    return None


def solve_bfs(initial_state):
    """
    Breadth First Search solver.
    Explores all states level by level.
    Guarantees shortest solution but slower than A*.
    """
    if is_solved(initial_state):
        return []

    queue   = deque([initial_state])
    visited = {initial_state}
    parent  = {initial_state: None}

    while queue:
        current_state = queue.popleft()

        for move in get_valid_moves(current_state):
            next_state = apply_move(current_state, move)

            if next_state in visited:
                continue

            visited.add(next_state)
            parent[next_state] = (current_state, move)

            if is_solved(next_state):
                return _reconstruct_path(parent, next_state)

            queue.append(next_state)

    return None


def solve(initial_state):
    """
    Default solver used by visualizer and main.py.
    Uses A* for best performance.
    """
    return solve_astar(initial_state)


def _reconstruct_path(parent, goal_state):
    """
    Walk backwards from goal to start,
    collect moves, then reverse them.
    """
    moves = []
    state = goal_state

    while parent[state] is not None:
        prev_state, move = parent[state]
        moves.append(move)
        state = prev_state

    moves.reverse()
    return moves


def get_solution_states(initial_state, moves):
    """
    Replay all moves from initial state.
    Returns list of every intermediate state.
    Used by visualizer for step by step animation.
    """
    states  = [initial_state]
    current = initial_state

    for move in moves:
        current = apply_move(current, move)
        states.append(current)

    return states


if __name__ == "__main__":
    import time
    from puzzle import make_puzzle

    puzzles = {
        "Easy   (2 colors)": [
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
        "Hard   (6 colors)": [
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

    print("=" * 55)
    print("  BFS vs A* comparison")
    print("=" * 55)

    for name, tubes in puzzles.items():
        state = make_puzzle(tubes)

        t0      = time.perf_counter()
        bfs     = solve_bfs(state)
        t1      = time.perf_counter()
        bfs_ms  = (t1 - t0) * 1000

        t0       = time.perf_counter()
        astar    = solve_astar(state)
        t1       = time.perf_counter()
        astar_ms = (t1 - t0) * 1000

        speedup = bfs_ms / astar_ms if astar_ms > 0 else 0

        print("")
        print(name)
        print("  BFS : {:.3f} ms   {} moves".format(
            bfs_ms, len(bfs) if bfs else 0))
        print("  A*  : {:.3f} ms   {} moves".format(
            astar_ms, len(astar) if astar else 0))
        print("  A* is {:.1f}x faster".format(speedup))

    print("")
    print("=" * 55)