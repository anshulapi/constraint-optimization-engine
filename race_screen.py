# race_screen.py
# Real time BFS vs A* exploration visualizer.
#
# HOW REAL TIME EXPLORATION WORKS:
#   Instead of solving first then replaying,
#   we run the solver ONE STEP AT A TIME inside
#   the main game loop. Each frame we process
#   one state from the queue/heap, draw it,
#   and show live stats.
#
#   BFS: pops from a deque (FIFO queue)
#        explores level by level blindly
#
#   A*:  pops from a heap (priority queue)
#        always explores lowest f-score first
#        jumps toward the goal intelligently
#
# This means you literally watch the difference
# in exploration strategy in real time.

import pygame
import sys
import time
import heapq
from collections import deque
from puzzle import TUBE_CAPACITY, apply_move, is_solved, get_valid_moves

BG_COLOR      = (245, 245, 240)
TEXT_COLOR    = (40,  40,  40)
TEXT_MUTED    = (130, 130, 125)
TUBE_BG       = (210, 210, 205)
TUBE_BORDER   = (160, 160, 155)
SOLVED_COLOR  = (60,  179, 113)
STATUS_BG     = (230, 230, 225)
BTN_COLOR     = (70,  130, 180)
BTN_HOVER     = (90,  150, 200)
BTN_TEXT      = (255, 255, 255)
BTN_GREEN     = (70,  160,  90)
BTN_GREEN_H   = (90,  180, 110)
BTN_RED       = (180,  70,  70)
BTN_RED_H     = (200,  90,  90)

BFS_HEADER    = (180,  70,  70)
ASTAR_HEADER  = (60,  110, 170)
BFS_BG        = (255, 242, 242)
ASTAR_BG      = (242, 246, 255)
BFS_GLOW      = (255, 160, 100)
ASTAR_GLOW    = (100, 160, 255)
WIN_COLOR     = (60,  179, 113)
LOSE_COLOR    = (180,  80,  80)

LAYER_COLORS = [
    (0,   0,   0),
    (220, 80,  80),
    (80,  120, 220),
    (80,  200, 120),
    (240, 190, 60),
    (200, 100, 200),
    (240, 140, 60),
    (100, 210, 210),
    (210, 150, 100),
]

WINDOW_W  = 1100
WINDOW_H  = 700
DIVIDER_X = WINDOW_W // 2
SIDE_W    = DIVIDER_X
TUBE_W    = 44
TUBE_H    = 150
LAYER_H   = TUBE_H // TUBE_CAPACITY
TUBE_SPC  = 58
TUBES_Y   = 155


# ── Heuristic (same as solver.py) ─────────────────────────────────────────────

def heuristic(state):
    inc = 0
    for tube in state:
        if len(tube) == 0:
            continue
        if len(tube) == TUBE_CAPACITY and len(set(tube)) == 1:
            continue
        inc += 1
    return inc


# ── Step-by-step solver generators ───────────────────────────────────────────
# These are Python GENERATORS — they yield one step at a time
# instead of running to completion. This lets us animate each step.

def bfs_generator(initial_state):
    """
    BFS solver that yields after every state it explores.
    Each yield gives: (current_state, explored_count, queue_size, depth)
    When solved, yields: (solved_state, count, 0, depth, moves)
    """
    if is_solved(initial_state):
        yield ("SOLVED", initial_state, 0, 0, 0, [])
        return

    queue    = deque([(initial_state, 0)])
    visited  = {initial_state}
    parent   = {initial_state: None}
    explored = 0

    while queue:
        current_state, depth = queue.popleft()
        explored += 1

        # Yield current state so visualizer can draw it
        yield ("EXPLORING", current_state, explored,
               len(queue), depth, None)

        if is_solved(current_state):
            moves = _reconstruct(parent, current_state)
            yield ("SOLVED", current_state, explored,
                   0, depth, moves)
            return

        for move in get_valid_moves(current_state):
            next_state = apply_move(current_state, move)
            if next_state not in visited:
                visited.add(next_state)
                parent[next_state] = (current_state, move)
                queue.append((next_state, depth + 1))

    yield ("UNSOLVABLE", initial_state, explored, 0, 0, None)


def astar_generator(initial_state):
    """
    A* solver that yields after every state it explores.
    Each yield gives status, state, explored, heap_size, f_score, moves
    """
    if is_solved(initial_state):
        yield ("SOLVED", initial_state, 0, 0, 0, [])
        return

    h0      = heuristic(initial_state)
    heap    = [(h0, 0, initial_state)]
    visited = {initial_state: 0}
    parent  = {initial_state: None}
    explored = 0

    while heap:
        f, g, current_state = heapq.heappop(heap)

        if g > visited.get(current_state, float('inf')):
            continue

        explored += 1

        # Yield current state so visualizer can draw it
        yield ("EXPLORING", current_state, explored,
               len(heap), f, None)

        if is_solved(current_state):
            moves = _reconstruct(parent, current_state)
            yield ("SOLVED", current_state, explored,
                   0, f, moves)
            return

        for move in get_valid_moves(current_state):
            next_state = apply_move(current_state, move)
            new_g      = g + 1
            if new_g < visited.get(next_state, float('inf')):
                visited[next_state] = new_g
                parent[next_state]  = (current_state, move)
                h = heuristic(next_state)
                heapq.heappush(heap,
                               (new_g + h, new_g, next_state))

    yield ("UNSOLVABLE", initial_state, explored, 0, 0, None)


def _reconstruct(parent, goal_state):
    moves = []
    state = goal_state
    while parent[state] is not None:
        prev_state, move = parent[state]
        moves.append(move)
        state = prev_state
    moves.reverse()
    return moves


# ── Main race screen ──────────────────────────────────────────────────────────

class RaceScreen:

    def __init__(self, initial_state):
        pygame.init()
        pygame.display.set_caption("BFS vs A* — Real Time Exploration")

        self.screen     = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        self.clock      = pygame.time.Clock()
        self.font_large = pygame.font.SysFont("Segoe UI", 19)
        self.font_med   = pygame.font.SysFont("Segoe UI", 14)
        self.font_small = pygame.font.SysFont("Segoe UI", 12)
        self.font_tiny  = pygame.font.SysFont("Segoe UI", 11)
        self.font_bold  = pygame.font.SysFont("Segoe UI", 15)

        self.initial_state = initial_state

        # Speed slider
        self.speed         = 0.08   # seconds between steps
        self.slider_min    = 0.001
        self.slider_max    = 0.6
        self.slider_rect   = None
        self.dragging      = False

        self.reset_state()

        self.btn_start = None
        self.btn_reset = None
        self.btn_back  = None
        self.go_back   = False

    def reset_state(self):
        """Reset everything back to start."""
        self.state = "ready"
        # states: ready / running / finished

        # Generators (created fresh each run)
        self.bfs_gen   = None
        self.astar_gen = None

        # Current exploration state for each side
        self.bfs_status   = "EXPLORING"
        self.astar_status = "EXPLORING"

        self.bfs_current   = self.initial_state
        self.astar_current = self.initial_state

        self.bfs_explored   = 0
        self.astar_explored = 0

        self.bfs_queue_size   = 0
        self.astar_heap_size  = 0

        self.bfs_depth   = 0
        self.astar_fscore = 0

        self.bfs_moves   = None
        self.astar_moves = None

        self.bfs_done   = False
        self.astar_done = False

        self.bfs_time_ms   = 0.0
        self.astar_time_ms = 0.0

        self.bfs_start_time   = None
        self.astar_start_time = None

        self.last_step_time = 0

        # Glow animation
        self.glow_alpha = 0
        self.glow_dir   = 1

    # ── Drawing ───────────────────────────────────────────────────────────────

    def draw_tube(self, x, y, tube, glow_color=None):
        """Draw one tube. If glow_color given, draw glow border."""
        bg = pygame.Rect(x, y, TUBE_W, TUBE_H)

        # Glow effect — draw slightly larger rect behind tube
        if glow_color:
            alpha = abs(self.glow_alpha)
            glow_rect = pygame.Rect(x - 4, y - 4,
                                    TUBE_W + 8, TUBE_H + 8)
            glow_surf = pygame.Surface(
                (glow_rect.w, glow_rect.h), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf,
                             (*glow_color, min(200, alpha * 3)),
                             (0, 0, glow_rect.w, glow_rect.h),
                             border_radius=12)
            self.screen.blit(glow_surf, (glow_rect.x, glow_rect.y))

        pygame.draw.rect(self.screen, TUBE_BG, bg,
                         border_radius=8)

        for idx, cid in enumerate(tube):
            ly  = y + TUBE_H - (idx + 1) * LAYER_H
            col = LAYER_COLORS[cid] if cid < len(LAYER_COLORS) else (180, 180, 180)
            lr  = pygame.Rect(x + 2, ly, TUBE_W - 4, LAYER_H - 1)
            if idx == len(tube) - 1:
                pygame.draw.rect(self.screen, col, lr,
                                 border_top_left_radius=5,
                                 border_top_right_radius=5)
            else:
                pygame.draw.rect(self.screen, col, lr)

        complete = (
            len(tube) == 0 or
            (len(tube) == TUBE_CAPACITY and len(set(tube)) == 1)
        )
        border = SOLVED_COLOR if complete else TUBE_BORDER
        width  = 3 if complete else 1
        pygame.draw.rect(self.screen, border, bg,
                         width, border_radius=8)

    def draw_tubes_for_state(self, state, ox, glow_color=None):
        """Draw all tubes for one side."""
        n       = len(state)
        total_w = n * TUBE_W + (n - 1) * (TUBE_SPC - TUBE_W)
        start_x = ox + (SIDE_W - total_w) // 2

        for i, tube in enumerate(state):
            tx = start_x + i * TUBE_SPC
            self.draw_tube(tx, TUBES_Y, tube, glow_color)

    def draw_side(self, ox, label, header_color, bg_color,
                  state, status, explored, queue_size,
                  depth_or_f, is_depth, moves, glow_color,
                  time_ms, is_winner):
        """Draw one complete side (BFS or A*)."""

        # Background
        pygame.draw.rect(self.screen, bg_color,
                         (ox, 0, SIDE_W, WINDOW_H))

        # Header
        pygame.draw.rect(self.screen, header_color,
                         (ox, 0, SIDE_W, 44))
        title = self.font_large.render(label, True, (255, 255, 255))
        self.screen.blit(title, (
            ox + SIDE_W // 2 - title.get_width() // 2, 12
        ))

        # Winner / Loser badge
        if self.state == "finished":
            badge = "WINNER!" if is_winner else "slower"
            bcol  = WIN_COLOR if is_winner else (200, 200, 195)
            bs    = self.font_bold.render(badge, True, bcol)
            self.screen.blit(bs, (ox + SIDE_W - bs.get_width() - 10, 13))

        # Solved flash — green overlay
        if status == "SOLVED":
            flash = pygame.Surface((SIDE_W, WINDOW_H), pygame.SRCALPHA)
            flash.fill((60, 200, 100, 30))
            self.screen.blit(flash, (ox, 0))

        # Tubes
        gc = glow_color if status == "EXPLORING" else None
        self.draw_tubes_for_state(state, ox, gc)

        # Live stats panel
        stats_y = TUBES_Y + TUBE_H + 18
        pad     = ox + 14

        # Explored count
        exp_label = self.font_small.render("States explored:", True, TEXT_MUTED)
        exp_val   = self.font_bold.render(str(explored), True, TEXT_COLOR)
        self.screen.blit(exp_label, (pad, stats_y))
        self.screen.blit(exp_val,   (pad + 130, stats_y))

        # Queue / heap size
        qs_label = self.font_small.render(
            "Queue size:" if is_depth else "Heap size:",
            True, TEXT_MUTED
        )
        qs_val = self.font_bold.render(str(queue_size), True, TEXT_COLOR)
        self.screen.blit(qs_label, (pad, stats_y + 22))
        self.screen.blit(qs_val,   (pad + 130, stats_y + 22))

        # Depth / f-score
        df_label = self.font_small.render(
            "Current depth:" if is_depth else "Current f-score:",
            True, TEXT_MUTED
        )
        df_val = self.font_bold.render(str(depth_or_f), True, TEXT_COLOR)
        self.screen.blit(df_label, (pad, stats_y + 44))
        self.screen.blit(df_val,   (pad + 130, stats_y + 44))

        # Time
        t_label = self.font_small.render("Time elapsed:", True, TEXT_MUTED)
        t_val   = self.font_bold.render(
            "{:.1f} ms".format(time_ms), True, TEXT_COLOR)
        self.screen.blit(t_label, (pad, stats_y + 66))
        self.screen.blit(t_val,   (pad + 130, stats_y + 66))

        # Moves if solved
        if moves is not None:
            mv_label = self.font_small.render("Solution moves:", True, TEXT_MUTED)
            mv_val   = self.font_bold.render(str(len(moves)), True, WIN_COLOR)
            self.screen.blit(mv_label, (pad, stats_y + 88))
            self.screen.blit(mv_val,   (pad + 130, stats_y + 88))

        # Status message
        if status == "SOLVED":
            sm = self.font_bold.render("Solved!", True, WIN_COLOR)
        elif status == "UNSOLVABLE":
            sm = self.font_bold.render("No solution", True, LOSE_COLOR)
        elif status == "EXPLORING":
            sm = self.font_small.render("Exploring...", True, TEXT_MUTED)
        else:
            sm = self.font_small.render("", True, TEXT_MUTED)
        self.screen.blit(sm, (pad, stats_y + 115))

        # A* speedup (shown on A* side when both done)
        if (self.state == "finished" and
                not is_depth and
                self.bfs_time_ms > 0 and
                self.astar_time_ms > 0):
            speedup = self.bfs_time_ms / self.astar_time_ms
            sp = self.font_bold.render(
                "A* was {:.1f}x faster".format(speedup),
                True, WIN_COLOR
            )
            self.screen.blit(sp, (
                ox + SIDE_W // 2 - sp.get_width() // 2,
                stats_y + 140
            ))
            saved = self.bfs_explored - self.astar_explored
            if saved > 0:
                sv = self.font_small.render(
                    "Skipped " + str(saved) + " states",
                    True, ASTAR_GLOW
                )
                self.screen.blit(sv, (
                    ox + SIDE_W // 2 - sv.get_width() // 2,
                    stats_y + 162
                ))

    def draw_speed_slider(self, mouse_pos):
        """Draw the speed control slider at the bottom center."""
        slider_w = 300
        slider_h = 6
        sx       = WINDOW_W // 2 - slider_w // 2
        sy       = WINDOW_H - 52

        self.slider_rect = pygame.Rect(sx - 10, sy - 10,
                                       slider_w + 20, 30)

        # Track
        track = pygame.Rect(sx, sy, slider_w, slider_h)
        pygame.draw.rect(self.screen, (200, 200, 195), track,
                         border_radius=3)

        # Fill
        ratio     = 1 - ((self.speed - self.slider_min) /
                         (self.slider_max - self.slider_min))
        fill_w    = int(slider_w * ratio)
        fill_rect = pygame.Rect(sx, sy, fill_w, slider_h)
        pygame.draw.rect(self.screen, BTN_COLOR, fill_rect,
                         border_radius=3)

        # Thumb
        thumb_x = sx + fill_w
        pygame.draw.circle(self.screen, BTN_COLOR,
                           (thumb_x, sy + slider_h // 2), 9)
        pygame.draw.circle(self.screen, (255, 255, 255),
                           (thumb_x, sy + slider_h // 2), 5)

        # Labels
        slow = self.font_tiny.render("Slow", True, TEXT_MUTED)
        fast = self.font_tiny.render("Fast", True, TEXT_MUTED)
        spd  = self.font_tiny.render(
            "Speed", True, TEXT_MUTED)
        self.screen.blit(slow, (sx - 34, sy - 4))
        self.screen.blit(fast, (sx + slider_w + 6, sy - 4))
        self.screen.blit(spd,  (WINDOW_W // 2 - spd.get_width() // 2,
                                 sy - 18))

    def draw_buttons(self, mouse_pos):
        btn_y = WINDOW_H - 60
        btn_h = 36
        btn_w = 120
        gap   = 12

        # Positions
        total_w  = 3 * btn_w + 2 * gap
        center_x = WINDOW_W // 2
        bx       = center_x - total_w // 2 - 180

        self.btn_back  = pygame.Rect(bx, btn_y, btn_w, btn_h)
        self.btn_start = pygame.Rect(bx + btn_w + gap, btn_y,
                                     btn_w, btn_h)
        self.btn_reset = pygame.Rect(bx + 2 * (btn_w + gap), btn_y,
                                     btn_w, btn_h)

        # Back
        col = BTN_HOVER if self.btn_back.collidepoint(mouse_pos) else BTN_COLOR
        pygame.draw.rect(self.screen, col, self.btn_back, border_radius=8)
        lbl = self.font_med.render("< Back", True, BTN_TEXT)
        self.screen.blit(lbl, (
            self.btn_back.x + self.btn_back.w // 2 - lbl.get_width() // 2,
            self.btn_back.y + self.btn_back.h // 2 - lbl.get_height() // 2
        ))

        # Start
        can_start = self.state == "ready"
        col = (BTN_GREEN_H if self.btn_start.collidepoint(mouse_pos)
               else BTN_GREEN) if can_start else (150, 170, 150)
        pygame.draw.rect(self.screen, col, self.btn_start, border_radius=8)
        lbl = self.font_med.render(
            "Start!" if can_start else "Running", True, BTN_TEXT)
        self.screen.blit(lbl, (
            self.btn_start.x + self.btn_start.w // 2 - lbl.get_width() // 2,
            self.btn_start.y + self.btn_start.h // 2 - lbl.get_height() // 2
        ))

        # Reset
        col = (BTN_RED_H if self.btn_reset.collidepoint(mouse_pos)
               else BTN_RED)
        pygame.draw.rect(self.screen, col, self.btn_reset, border_radius=8)
        lbl = self.font_med.render("Reset", True, BTN_TEXT)
        self.screen.blit(lbl, (
            self.btn_reset.x + self.btn_reset.w // 2 - lbl.get_width() // 2,
            self.btn_reset.y + self.btn_reset.h // 2 - lbl.get_height() // 2
        ))

    def draw_divider(self):
        pygame.draw.line(self.screen, (185, 185, 180),
                         (DIVIDER_X, 0), (DIVIDER_X, WINDOW_H), 2)

    def draw_ready_message(self):
        msg = self.font_med.render(
            "Press Start to watch BFS and A* explore in real time",
            True, TEXT_MUTED
        )
        self.screen.blit(msg, (
            WINDOW_W // 2 - msg.get_width() // 2,
            TUBES_Y + TUBE_H + 30
        ))

    # ── Full frame render ─────────────────────────────────────────────────────

    def render(self):
        mouse_pos = pygame.mouse.get_pos()
        self.screen.fill(BG_COLOR)

        # Pulse glow alpha
        self.glow_alpha += self.glow_dir * 4
        if self.glow_alpha >= 80:
            self.glow_dir = -1
        elif self.glow_alpha <= 0:
            self.glow_dir = 1

        # BFS time elapsed
        bfs_ms = self.bfs_time_ms
        if self.bfs_start_time and not self.bfs_done:
            bfs_ms = (time.perf_counter() - self.bfs_start_time) * 1000

        # A* time elapsed
        astar_ms = self.astar_time_ms
        if self.astar_start_time and not self.astar_done:
            astar_ms = (time.perf_counter() - self.astar_start_time) * 1000

        astar_wins = (
            self.astar_explored <= self.bfs_explored and
            self.astar_done
        )

        # Draw both sides
        self.draw_side(
            0,
            "BFS  —  Breadth First Search",
            BFS_HEADER, BFS_BG,
            self.bfs_current,
            self.bfs_status,
            self.bfs_explored,
            self.bfs_queue_size,
            self.bfs_depth,
            True,
            self.bfs_moves,
            BFS_GLOW if not self.bfs_done else None,
            bfs_ms,
            not astar_wins and self.state == "finished"
        )

        self.draw_side(
            DIVIDER_X,
            "A*  —  A Star Search",
            ASTAR_HEADER, ASTAR_BG,
            self.astar_current,
            self.astar_status,
            self.astar_explored,
            self.astar_heap_size,
            self.astar_fscore,
            False,
            self.astar_moves,
            ASTAR_GLOW if not self.astar_done else None,
            astar_ms,
            astar_wins and self.state == "finished"
        )

        if self.state == "ready":
            self.draw_ready_message()

        self.draw_divider()
        self.draw_speed_slider(mouse_pos)
        self.draw_buttons(mouse_pos)
        pygame.display.flip()

    # ── Stepping ──────────────────────────────────────────────────────────────

    def step_bfs(self):
        """Advance BFS one step."""
        if self.bfs_done or self.bfs_gen is None:
            return
        try:
            result = next(self.bfs_gen)
            status, state, explored, q_size, depth, moves = result
            self.bfs_status     = status
            self.bfs_current    = state
            self.bfs_explored   = explored
            self.bfs_queue_size = q_size
            self.bfs_depth      = depth
            if status in ("SOLVED", "UNSOLVABLE"):
                self.bfs_moves    = moves
                self.bfs_done     = True
                self.bfs_time_ms  = (
                    (time.perf_counter() - self.bfs_start_time) * 1000
                )
        except StopIteration:
            self.bfs_done = True

    def step_astar(self):
        """Advance A* one step."""
        if self.astar_done or self.astar_gen is None:
            return
        try:
            result = next(self.astar_gen)
            status, state, explored, heap_size, fscore, moves = result
            self.astar_status    = status
            self.astar_current   = state
            self.astar_explored  = explored
            self.astar_heap_size = heap_size
            self.astar_fscore    = fscore
            if status in ("SOLVED", "UNSOLVABLE"):
                self.astar_moves   = moves
                self.astar_done    = True
                self.astar_time_ms = (
                    (time.perf_counter() - self.astar_start_time) * 1000
                )
        except StopIteration:
            self.astar_done = True

    # ── Slider handling ───────────────────────────────────────────────────────

    def update_speed_from_mouse(self, mouse_x):
        """Convert mouse x position to speed value."""
        if self.slider_rect is None:
            return
        slider_w = 300
        sx       = WINDOW_W // 2 - slider_w // 2
        ratio    = (mouse_x - sx) / slider_w
        ratio    = max(0.0, min(1.0, ratio))
        # Invert: left = slow, right = fast
        self.speed = self.slider_max - ratio * (
            self.slider_max - self.slider_min)

    # ── Click handling ────────────────────────────────────────────────────────

    def handle_click(self, mouse_pos):
        if self.btn_back and self.btn_back.collidepoint(mouse_pos):
            self.go_back = True

        elif (self.btn_start and
              self.btn_start.collidepoint(mouse_pos) and
              self.state == "ready"):
            # Create fresh generators
            self.bfs_gen          = bfs_generator(self.initial_state)
            self.astar_gen        = astar_generator(self.initial_state)
            self.bfs_start_time   = time.perf_counter()
            self.astar_start_time = time.perf_counter()
            self.state            = "running"
            self.last_step_time   = time.time()

        elif (self.btn_reset and
              self.btn_reset.collidepoint(mouse_pos)):
            self.reset_state()

    # ── Main loop ─────────────────────────────────────────────────────────────

    def run(self):
        """Returns True if user pressed Back."""
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.handle_click(event.pos)
                        # Start dragging slider
                        if (self.slider_rect and
                                self.slider_rect.collidepoint(event.pos)):
                            self.dragging = True
                            self.update_speed_from_mouse(event.pos[0])

                if event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.dragging = False

                if event.type == pygame.MOUSEMOTION:
                    if self.dragging:
                        self.update_speed_from_mouse(event.pos[0])

            if self.go_back:
                return True

            # Advance both solvers based on speed setting
            if self.state == "running":
                now = time.time()
                if now - self.last_step_time >= self.speed:
                    self.last_step_time = now

                    # Step both solvers
                    if not self.bfs_done:
                        self.step_bfs()
                    if not self.astar_done:
                        self.step_astar()

                    # Check if both finished
                    if self.bfs_done and self.astar_done:
                        self.state = "finished"

            self.render()
            self.clock.tick(60)