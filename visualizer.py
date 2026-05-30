# visualizer.py

import pygame
import sys
import time
from puzzle import TUBE_CAPACITY
from solver import solve, get_solution_states

BG_COLOR       = (245, 245, 240)
TUBE_BG_COLOR  = (210, 210, 205)
TUBE_BORDER    = (160, 160, 155)
TEXT_COLOR     = (40,  40,  40)
BUTTON_COLOR   = (70,  130, 180)
BUTTON_HOVER   = (90,  150, 200)
BUTTON_TEXT    = (255, 255, 255)
SOLVED_COLOR   = (60,  179, 113)
STATUS_BG      = (230, 230, 225)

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

WINDOW_W     = 900
WINDOW_H     = 650
TUBE_W       = 60
TUBE_H       = 220
LAYER_H      = TUBE_H // TUBE_CAPACITY
TUBE_RADIUS  = 10
TUBE_SPACING = 90
TOP_MARGIN   = 80
BUTTON_H     = 40
BUTTON_W     = 120

ANIM_STEPS   = 40
ANIM_DELAY   = 0.02


class WaterSortVisualizer:

    def __init__(self, initial_state):
        pygame.init()
        pygame.display.set_caption("Water Sort Solver")

        self.screen     = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        self.clock      = pygame.time.Clock()
        self.font_large = pygame.font.SysFont("Segoe UI", 22)
        self.font_med   = pygame.font.SysFont("Segoe UI", 16)
        self.font_small = pygame.font.SysFont("Segoe UI", 13)

        self.initial_state   = initial_state
        self.current_state   = initial_state
        self.solution_moves  = None
        self.solution_states = None
        self.current_step    = 0
        self.status_msg      = "Press Solve to find solution"
        self.go_back         = False
        self.auto_playing    = False
        self.last_auto_time  = 0
        self.AUTO_DELAY      = 2.0

        # Button rects set during draw_ui
        self.btn_back  = None
        self.btn_solve = None
        self.btn_prev  = None
        self.btn_next  = None
        self.btn_auto  = None
        self.btn_reset = None

    # ── Tube position helpers ─────────────────────────────────────────────────

    def get_tube_x(self, index, total):
        total_width = total * TUBE_W + (total - 1) * (TUBE_SPACING - TUBE_W)
        start_x     = (WINDOW_W - total_width) // 2
        return start_x + index * TUBE_SPACING

    def get_tube_y(self):
        return TOP_MARGIN + 30

    # ── Drawing ───────────────────────────────────────────────────────────────

    def draw_tube(self, x, y, tube, index):
        bg_rect = pygame.Rect(x, y, TUBE_W, TUBE_H)
        pygame.draw.rect(self.screen, TUBE_BG_COLOR, bg_rect,
                         border_radius=TUBE_RADIUS)

        for layer_idx, color_id in enumerate(tube):
            layer_y = y + TUBE_H - (layer_idx + 1) * LAYER_H
            color   = LAYER_COLORS[color_id] if color_id < len(LAYER_COLORS) else (180, 180, 180)
            lr      = pygame.Rect(x + 2, layer_y, TUBE_W - 4, LAYER_H - 1)

            if layer_idx == len(tube) - 1:
                pygame.draw.rect(self.screen, color, lr,
                                 border_top_left_radius=6,
                                 border_top_right_radius=6)
            else:
                pygame.draw.rect(self.screen, color, lr)

        border_color = SOLVED_COLOR if self._is_tube_complete(tube) else TUBE_BORDER
        border_width = 3 if self._is_tube_complete(tube) else 1
        pygame.draw.rect(self.screen, border_color, bg_rect,
                         border_width, border_radius=TUBE_RADIUS)

        label = self.font_small.render(str(index), True, TEXT_COLOR)
        self.screen.blit(label, (
            x + TUBE_W // 2 - label.get_width() // 2,
            y + TUBE_H + 5
        ))

    def _is_tube_complete(self, tube):
        if len(tube) == 0:
            return True
        if len(tube) == TUBE_CAPACITY and len(set(tube)) == 1:
            return True
        return False

    def draw_all_tubes(self, state):
        n = len(state)
        for i, tube in enumerate(state):
            x = self.get_tube_x(i, n)
            y = self.get_tube_y()
            self.draw_tube(x, y, tube, i)

    def draw_button(self, rect, text, mouse_pos, active=True):
        color = BUTTON_COLOR if active else (170, 170, 165)
        if active and rect.collidepoint(mouse_pos):
            color = BUTTON_HOVER

        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        label = self.font_med.render(text, True, BUTTON_TEXT)
        self.screen.blit(label, (
            rect.x + rect.w // 2 - label.get_width() // 2,
            rect.y + rect.h // 2 - label.get_height() // 2
        ))

    def draw_ui(self, mouse_pos):
        title = self.font_large.render("Water Sort Puzzle Solver", True, TEXT_COLOR)
        self.screen.blit(title, (WINDOW_W // 2 - title.get_width() // 2, 20))

        btn_y = WINDOW_H - 110
        gap   = 12

        self.btn_back  = pygame.Rect(20, btn_y, 90, BUTTON_H)
        self.btn_solve = pygame.Rect(
            self.btn_back.right + gap, btn_y, BUTTON_W, BUTTON_H)
        self.btn_prev  = pygame.Rect(
            self.btn_solve.right + gap, btn_y, BUTTON_W, BUTTON_H)
        self.btn_next  = pygame.Rect(
            self.btn_prev.right + gap, btn_y, BUTTON_W, BUTTON_H)
        self.btn_auto  = pygame.Rect(
            self.btn_next.right + gap, btn_y, BUTTON_W, BUTTON_H)
        self.btn_reset = pygame.Rect(
            self.btn_auto.right + gap, btn_y, BUTTON_W, BUTTON_H)

        has_solution = self.solution_states is not None
        at_start     = self.current_step == 0
        at_end       = (has_solution and
                        self.current_step == len(self.solution_states) - 1)

        self.draw_button(self.btn_back,  "< Back",    mouse_pos, active=True)
        self.draw_button(self.btn_solve, "Solve",     mouse_pos, active=not has_solution)
        self.draw_button(self.btn_prev,  "< Prev",    mouse_pos, active=has_solution and not at_start)
        self.draw_button(self.btn_next,  "Next >",    mouse_pos, active=has_solution and not at_end)
        self.draw_button(self.btn_auto,  "Auto Play", mouse_pos, active=has_solution and not at_end)
        self.draw_button(self.btn_reset, "Reset",     mouse_pos)

        if has_solution:
            total     = len(self.solution_states) - 1
            step_text = self.font_med.render(
                "Step " + str(self.current_step) + " / " + str(total),
                True, TEXT_COLOR
            )
            self.screen.blit(step_text, (
                WINDOW_W // 2 - step_text.get_width() // 2,
                btn_y - 30
            ))

        status_rect = pygame.Rect(0, WINDOW_H - 55, WINDOW_W, 55)
        pygame.draw.rect(self.screen, STATUS_BG, status_rect)
        status_surf = self.font_med.render(self.status_msg, True, TEXT_COLOR)
        self.screen.blit(status_surf, (20, WINDOW_H - 38))

    # ── Animation ─────────────────────────────────────────────────────────────

    def animate_pour(self, state_before, state_after, move):
        from_idx, to_idx = move
        n        = len(state_before)
        from_tube = state_before[from_idx]

        move_color = from_tube[-1]
        count      = 0
        for color in reversed(from_tube):
            if color == move_color:
                count += 1
            else:
                break

        tube_y  = self.get_tube_y()
        from_x  = self.get_tube_x(from_idx, n)
        to_x    = self.get_tube_x(to_idx,   n)

        layers_left = len(from_tube) - count
        start_y     = tube_y + TUBE_H - (layers_left + count) * LAYER_H

        layers_in_dest = len(state_before[to_idx])
        end_y          = tube_y + TUBE_H - (layers_in_dest + count) * LAYER_H

        block_h = count * LAYER_H
        color   = (LAYER_COLORS[move_color]
                   if move_color < len(LAYER_COLORS) else (180, 180, 180))

        tubes_mid          = list(state_before)
        tubes_mid[from_idx] = from_tube[:-count]
        state_mid          = tuple(tubes_mid)

        lift_y = tube_y - 50

        for step in range(ANIM_STEPS + 1):
            t        = step / ANIM_STEPS
            t_smooth = 3 * t * t - 2 * t * t * t

            current_x = from_x + (to_x - from_x) * t_smooth

            if t_smooth < 0.5:
                t2        = t_smooth / 0.5
                current_y = start_y + (lift_y - start_y) * t2
            else:
                t2        = (t_smooth - 0.5) / 0.5
                current_y = lift_y + (end_y - lift_y) * t2

            self.screen.fill(BG_COLOR)
            self.draw_all_tubes(state_mid)

            block_rect = pygame.Rect(
                int(current_x) + 2,
                int(current_y),
                TUBE_W - 4,
                block_h
            )
            pygame.draw.rect(self.screen, color, block_rect,
                             border_top_left_radius=6,
                             border_top_right_radius=6)

            self.draw_ui(pygame.mouse.get_pos())
            pygame.display.flip()
            self.clock.tick(60)
            time.sleep(ANIM_DELAY)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

    # ── Step logic ────────────────────────────────────────────────────────────

    def _advance_step_with_animation(self):
        if (self.solution_states and
                self.current_step < len(self.solution_states) - 1):

            state_before = self.solution_states[self.current_step]
            move         = self.solution_moves[self.current_step]
            state_after  = self.solution_states[self.current_step + 1]

            self.animate_pour(state_before, state_after, move)

            self.current_step += 1
            self.current_state = state_after
            self._update_step_status()

            if self.current_step == len(self.solution_states) - 1:
                self.auto_playing = False
                self.status_msg   = "Puzzle solved! Press Reset or Back."

    def _update_step_status(self):
        if self.solution_moves and self.current_step > 0:
            move = self.solution_moves[self.current_step - 1]
            self.status_msg = (
                "Step " + str(self.current_step) +
                ": Poured tube " + str(move[0]) +
                " -> tube "      + str(move[1])
            )
        else:
            self.status_msg = "Step 0: Initial state"

    # ── Click handling ────────────────────────────────────────────────────────

    def handle_click(self, mouse_pos):
        # Back button
        if self.btn_back and self.btn_back.collidepoint(mouse_pos):
            self.go_back = True
            return

        # Solve button
        if (self.btn_solve and
                self.btn_solve.collidepoint(mouse_pos) and
                self.solution_states is None):
            self.status_msg = "Solving... please wait"
            self.render()
            moves = solve(self.initial_state)
            if moves is None:
                self.status_msg = (
                    "No solution found! Press Back to add an empty tube."
                )
            else:
                self.solution_moves  = moves
                self.solution_states = get_solution_states(
                    self.initial_state, moves)
                self.current_step  = 0
                self.current_state = self.solution_states[0]
                self.status_msg    = (
                    "Solved in " + str(len(moves)) +
                    " moves! Use Next or Auto Play."
                )

        # Prev button
        elif (self.btn_prev and
              self.btn_prev.collidepoint(mouse_pos) and
              self.solution_states and
              self.current_step > 0):
            self.current_step -= 1
            self.current_state = self.solution_states[self.current_step]
            self._update_step_status()

        # Next button
        elif self.btn_next and self.btn_next.collidepoint(mouse_pos):
            self._advance_step_with_animation()

        # Auto Play button
        elif self.btn_auto and self.btn_auto.collidepoint(mouse_pos):
            self.auto_playing   = not self.auto_playing
            self.last_auto_time = time.time()

        # Reset button
        elif self.btn_reset and self.btn_reset.collidepoint(mouse_pos):
            self.current_state   = self.initial_state
            self.solution_moves  = None
            self.solution_states = None
            self.current_step    = 0
            self.auto_playing    = False
            self.status_msg      = "Reset. Press Solve to find solution."

    # ── Main loop ─────────────────────────────────────────────────────────────

    def render(self):
        mouse_pos = pygame.mouse.get_pos()
        self.screen.fill(BG_COLOR)
        self.draw_all_tubes(self.current_state)
        self.draw_ui(mouse_pos)
        pygame.display.flip()

    def run(self):
        """Returns True if user pressed Back, False if window closed."""
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)

            if self.go_back:
                return True

            if self.auto_playing:
                now = time.time()
                if now - self.last_auto_time >= self.AUTO_DELAY:
                    self._advance_step_with_animation()
                    self.last_auto_time = time.time()

            self.render()
            self.clock.tick(60)