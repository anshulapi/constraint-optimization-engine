# puzzle.py
# This file defines WHAT the puzzle is:
#   - How tubes are stored
#   - What counts as a valid move
#   - What counts as "solved"
#
# KEY CONCEPT: We store the puzzle as a tuple-of-tuples.
# Tuples are IMMUTABLE (can't change them) and HASHABLE (can be used
# in sets). This is critical for the solver — we need to track which
# states we've already visited, and sets require hashable items.
#
# Example state:
#   ( (1, 2, 2, 1),   <- tube 0: bottom=1, top=1
#     (2, 1, 1, 2),   <- tube 1
#     (),             <- tube 2: empty
#   )
# Colors are just integers. 0 = empty slot (we don't use 0 as a color).

TUBE_CAPACITY = 4  # Every tube holds exactly 4 layers


def make_puzzle(tubes: list[list[int]]) -> tuple:
    """
    Convert a list-of-lists into our immutable tuple-of-tuples format.

    WHY: Lists are mutable — someone could accidentally change them.
    Tuples are safe, hashable, and perfect for tracking visited states.

    Args:
        tubes: e.g. [[1, 2, 2, 1], [2, 1, 1, 2], []]

    Returns:
        tuple of tuples: ((1,2,2,1), (2,1,1,2), ())
    """
    return tuple(tuple(t) for t in tubes)


def get_top_color(tube: tuple) -> int | None:
    """
    Return the color on TOP of a tube, or None if the tube is empty.

    WHY: In Water Sort you always pour from the top. We need to know
    what color is currently accessible.

    Example:
        tube = (1, 2, 2)  → top is index -1 → returns 2
        tube = ()         → empty           → returns None
    """
    if not tube:
        return None
    return tube[-1]  # -1 means last element in Python


def get_top_count(tube: tuple) -> int:
    """
    Count how many consecutive same-color layers are at the top.

    WHY: When you pour, ALL matching top layers move together.
    If the top 3 layers are all color 2, they all pour at once.

    Example:
        tube = (1, 2, 2, 2)  → top color is 2, count = 3
        tube = (1, 2, 1, 2)  → top color is 2, count = 1
        tube = ()            → count = 0
    """
    if not tube:
        return 0

    top_color = tube[-1]
    count = 0

    # Walk from top (end) downward while color matches
    for color in reversed(tube):
        if color == top_color:
            count += 1
        else:
            break  # Stop as soon as color changes

    return count


def is_tube_complete(tube: tuple) -> bool:
    """
    A tube is 'complete' if it's either:
      - Empty (fine, we might not need it), OR
      - Full with exactly one color (4 layers all same color)

    WHY: The puzzle is solved when ALL tubes are complete.

    Example:
        (1, 1, 1, 1)  → True  (full, one color)
        ()            → True  (empty is fine)
        (1, 2, 1, 1)  → False (mixed colors)
        (1, 1, 1)     → False (not full, not empty)
    """
    if len(tube) == 0:
        return True
    if len(tube) == TUBE_CAPACITY and len(set(tube)) == 1:
        return True
    return False


def is_solved(state: tuple) -> bool:
    """
    The puzzle is solved when every single tube is complete.

    Args:
        state: our tuple-of-tuples puzzle state

    Returns:
        True if puzzle is solved, False otherwise
    """
    return all(is_tube_complete(tube) for tube in state)


def get_valid_moves(state: tuple) -> list[tuple[int, int]]:
    """
    Find all legal moves from the current state.
    A move is (from_index, to_index) — pour from one tube into another.

    RULES for a valid pour (from tube A → tube B):
      1. Tube A must not be empty (nothing to pour)
      2. Tube B must not be full (no room to receive)
      3. Tube B must be empty OR its top color == tube A's top color
      4. Tube A must not already be 'complete' (no point disturbing it)

    OPTIMIZATION — skip useless moves:
      5. Don't pour a full single-color tube into an empty tube
         (this just wastes a move, same result)

    Returns:
        List of (from_idx, to_idx) tuples representing valid moves
    """
    moves = []
    n = len(state)

    for i in range(n):         # i = source tube
        for j in range(n):     # j = destination tube
            if i == j:
                continue       # Can't pour into yourself

            from_tube = state[i]
            to_tube = state[j]

            # Rule 1: source must have something
            if not from_tube:
                continue

            # Rule 4: don't disturb an already-complete tube
            if is_tube_complete(from_tube):
                continue

            # Rule 2: destination must have room
            if len(to_tube) >= TUBE_CAPACITY:
                continue

            top_from = get_top_color(from_tube)
            top_to = get_top_color(to_tube)

            # Rule 3: destination empty, or colors match
            if top_to is not None and top_to != top_from:
                continue

            # Optimization 5: skip moving a uniform tube to empty slot
            # (the tube has only one color but isn't full yet — still useful)
            # But if it's fully uniform AND we're moving to empty, skip
            if top_to is None:  # destination is empty
                if len(set(from_tube)) == 1:  # source is all one color
                    continue    # pointless move

            moves.append((i, j))

    return moves


def apply_move(state: tuple, move: tuple[int, int]) -> tuple:
    """
    Apply a move and return the NEW state. Never modifies the original.

    WHY IMMUTABILITY MATTERS: The BFS solver explores many branches.
    If we modified the state in-place, different branches would
    interfere with each other. By always creating a NEW state,
    each branch is independent and safe.

    Args:
        state: current puzzle state (tuple of tuples)
        move:  (from_idx, to_idx)

    Returns:
        New state after the move is applied
    """
    from_idx, to_idx = move

    # Convert to lists temporarily so we can modify them
    tubes = [list(tube) for tube in state]

    from_tube = tubes[from_idx]
    to_tube = tubes[to_idx]

    # Figure out how many layers to move (all matching top layers)
    top_color = from_tube[-1]
    count = get_top_count(state[from_idx])  # use original tuple version

    # How many can actually fit in the destination?
    space_in_dest = TUBE_CAPACITY - len(to_tube)
    layers_to_move = min(count, space_in_dest)

    # Move the layers
    for _ in range(layers_to_move):
        from_tube.pop()           # Remove from top of source
        to_tube.append(top_color) # Add to top of destination

    # Convert back to immutable tuples
    return make_puzzle(tubes)


# ─── Quick self-test (runs when you execute this file directly) ──────────────
if __name__ == "__main__":
    # Build a simple 2-color, 3-tube puzzle
    initial = make_puzzle([
        [1, 2, 1, 2],   # tube 0: mixed red and blue
        [2, 1, 2, 1],   # tube 1: mixed
        [],             # tube 2: empty buffer tube
    ])

    print("Initial state:")
    for i, tube in enumerate(initial):
        print(f"  Tube {i}: {tube}")

    print(f"\nIs solved? {is_solved(initial)}")
    print(f"Valid moves: {get_valid_moves(initial)}")

    # Test a move
    moves = get_valid_moves(initial)
    if moves:
        first_move = moves[0]
        new_state = apply_move(initial, first_move)
        print(f"\nAfter move {first_move}:")
        for i, tube in enumerate(new_state):
            print(f"  Tube {i}: {tube}")