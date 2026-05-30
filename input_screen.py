# input_screen.py

import pygame
import sys
from collections import Counter
from puzzle import make_puzzle, TUBE_CAPACITY

BG_COLOR      = (245, 245, 240)
TEXT_COLOR    = (40,  40,  40)
TEXT_MUTED    = (130, 130, 125)
TUBE_BG       = (210, 210, 205)
TUBE_BORDER   = (160, 160, 155)
SELECTED_BDR  = (80,  80,  200)
STATUS_OK     = (60,  140,  80)
STATUS_ERR    = (180,  50,  50)
BTN_COLOR     = (70,  130, 180)
BTN_HOVER     = (90,  150, 200)
BTN_TEXT      = (255, 255, 255)
BTN_GREEN     = (70,  160,  90)
BTN_GREEN_H   = (90,  180, 110)
BTN_RED       = (180,  70,  70)
BTN_RED_H     = (200,  90,  90)
ERASER_COLOR  = (220, 220, 215)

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

COLOR_NAMES = [
    "unused",
    "Red", "Blue", "Green", "Yellow",
    "Purple", "Orange", "Cyan", "Brown",
]

WINDOW_W    = 900
WINDOW_H    = 650
TUBE_W      = 60
TUBE_H      = 180
LAYER_H     = TUBE_H // TUBE_CAPACITY
TUBE_RADIUS = 10
TUBE_SPACE  = 85
MIN_TUBES   = 3
MAX_TUBES   = 10


class InputScreen:

    def __init__(self, existing_tubes=None):
        pygame.init()
        pygame.display.set_caption("Water Sort - Build Your Puzzle")

        self.screen     = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        self.clock      = pygame.time.Clock()
        self.font_large = pygame.font.SysFont("Segoe UI", 22)
        self.font_med   = pygame.font.SysFont("Segoe UI", 16)
        self.font_small = pygame.font.SysFont("Segoe UI", 13)
        self.font_tiny  = pygame.font.SysFont("Segoe UI", 11)

        if existing_tubes is not None:
            self.tubes = [list(t) for t in existing_tubes]
        else:
            self.tubes = [[], [], [], [], [], []]

        self.selected_color  = 1
        self.status_msg      = "Select a color then click a tube to fill it"
        self.status_ok       = True
        self.color_rects     = {}
        self.eraser_rect     = None
        self.btn_add_tube    = None
        self.btn_remove_tube = None
        self.btn_clear       = None
        self.btn_race        = None
        self.btn_start       = None

    # ── Layout ────────────────────────────────────────────────────────────────

    def get_tube_start_x(self):
        n       = len(self.tubes)
        total_w = n * TUBE_W + (n - 1) * (TUBE_SPACE - TUBE_W)
        return (WINDOW_W - total_w) // 2

    def get_tube_rect(self, index):
        x = self.get_tube_start_x() + index * TUBE_SPACE
        y = 290
        return pygame.Rect(x, y, TUBE_W, TUBE_H)

    # ── Drawing ───────────────────────────────────────────────────────────────

    def draw_palette(self, mouse_pos):
        label = self.font_med.render("Pick a color:", True, TEXT_COLOR)
        self.screen.blit(label, (40, 88))

        sw  = 46
        gap = 10
        sx  = 40
        y   = 113

        self.color_rects = {}
        for cid in range(1, 9):
            x    = sx + (cid - 1) * (sw + gap)
            rect = pygame.Rect(x, y, sw, sw)
            pygame.draw.rect(self.screen, LAYER_COLORS[cid], rect,
                             border_radius=8)
            bdr = SELECTED_BDR if cid == self.selected_color else (180, 180, 175)
            bw  = 3 if cid == self.selected_color else 1
            pygame.draw.rect(self.screen, bdr, rect, bw, border_radius=8)

            name = self.font_tiny.render(COLOR_NAMES[cid], True, TEXT_MUTED)
            self.screen.blit(name, (
                x + sw // 2 - name.get_width() // 2,
                y + sw + 3
            ))
            self.color_rects[cid] = rect

        # Eraser
        ex               = sx + 8 * (sw + gap)
        self.eraser_rect = pygame.Rect(ex, y, sw, sw)
        pygame.draw.rect(self.screen, ERASER_COLOR,
                         self.eraser_rect, border_radius=8)
        bdr = SELECTED_BDR if self.selected_color == 0 else (180, 180, 175)
        bw  = 3 if self.selected_color == 0 else 1
        pygame.draw.rect(self.screen, bdr, self.eraser_rect,
                         bw, border_radius=8)
        el = self.font_tiny.render("Eraser", True, TEXT_MUTED)
        self.screen.blit(el, (
            ex + sw // 2 - el.get_width() // 2,
            y + sw + 3
        ))

    def draw_tube_controls(self, mouse_pos):
        cy = 205

        count_text = self.font_med.render(
            "Tubes: " + str(len(self.tubes)) +
            "   (min " + str(MIN_TUBES) +
            "  /  max " + str(MAX_TUBES) + ")",
            True, TEXT_MUTED
        )
        self.screen.blit(count_text,
                         (WINDOW_W // 2 - count_text.get_width() // 2,
                          cy - 10))

        # Remove Tube
        self.btn_remove_tube = pygame.Rect(40, cy + 18, 160, 36)
        can_remove = len(self.tubes) > MIN_TUBES
        col = (BTN_RED_H if self.btn_remove_tube.collidepoint(mouse_pos)
               else BTN_RED) if can_remove else (160, 100, 100)
        pygame.draw.rect(self.screen, col,
                         self.btn_remove_tube, border_radius=8)
        lbl = self.font_small.render("- Remove Tube", True, BTN_TEXT)
        self.screen.blit(lbl, (
            self.btn_remove_tube.x + self.btn_remove_tube.w // 2 - lbl.get_width() // 2,
            self.btn_remove_tube.y + self.btn_remove_tube.h // 2 - lbl.get_height() // 2
        ))

        # Add Tube
        self.btn_add_tube = pygame.Rect(215, cy + 18, 140, 36)
        can_add = len(self.tubes) < MAX_TUBES
        col = (BTN_HOVER if self.btn_add_tube.collidepoint(mouse_pos)
               else BTN_COLOR) if can_add else (120, 150, 170)
        pygame.draw.rect(self.screen, col,
                         self.btn_add_tube, border_radius=8)
        lbl = self.font_small.render("+ Add Tube", True, BTN_TEXT)
        self.screen.blit(lbl, (
            self.btn_add_tube.x + self.btn_add_tube.w // 2 - lbl.get_width() // 2,
            self.btn_add_tube.y + self.btn_add_tube.h // 2 - lbl.get_height() // 2
        ))

    def draw_tubes(self, mouse_pos):
        hint = self.font_small.render(
            "Left click = add layer      Right click = remove layer",
            True, TEXT_MUTED
        )
        self.screen.blit(hint,
                         (WINDOW_W // 2 - hint.get_width() // 2, 267))

        for i, tube in enumerate(self.tubes):
            rect = self.get_tube_rect(i)
            pygame.draw.rect(self.screen, TUBE_BG, rect,
                             border_radius=TUBE_RADIUS)

            for layer_idx, cid in enumerate(tube):
                ly  = rect.y + TUBE_H - (layer_idx + 1) * LAYER_H
                col = LAYER_COLORS[cid]
                lr  = pygame.Rect(rect.x + 2, ly, TUBE_W - 4, LAYER_H - 1)
                if layer_idx == len(tube) - 1:
                    pygame.draw.rect(self.screen, col, lr,
                                     border_top_left_radius=6,
                                     border_top_right_radius=6)
                else:
                    pygame.draw.rect(self.screen, col, lr)

            bdr_col = (100, 100, 220) if rect.collidepoint(mouse_pos) else TUBE_BORDER
            bdr_w   = 2 if rect.collidepoint(mouse_pos) else 1
            pygame.draw.rect(self.screen, bdr_col, rect,
                             bdr_w, border_radius=TUBE_RADIUS)

            cl = self.font_tiny.render(
                str(len(tube)) + "/4", True, TEXT_MUTED)
            self.screen.blit(cl, (
                rect.x + TUBE_W // 2 - cl.get_width() // 2,
                rect.y + 4
            ))
            il = self.font_small.render(str(i), True, TEXT_COLOR)
            self.screen.blit(il, (
                rect.x + TUBE_W // 2 - il.get_width() // 2,
                rect.y + TUBE_H + 5
            ))

    def draw_bottom_buttons(self, mouse_pos):
        btn_y = WINDOW_H - 100
        btn_h = 42

        # Clear All
        self.btn_clear = pygame.Rect(40, btn_y, 140, btn_h)
        col = BTN_RED_H if self.btn_clear.collidepoint(mouse_pos) else BTN_RED
        pygame.draw.rect(self.screen, col, self.btn_clear, border_radius=8)
        lbl = self.font_med.render("Clear All", True, BTN_TEXT)
        self.screen.blit(lbl, (
            self.btn_clear.x + self.btn_clear.w // 2 - lbl.get_width() // 2,
            self.btn_clear.y + self.btn_clear.h // 2 - lbl.get_height() // 2
        ))

        # Color count summary in center
        all_colors = [c for t in self.tubes for c in t]
        counts     = Counter(all_colors)
        parts      = [COLOR_NAMES[cid] + ":" + str(n)
                      for cid, n in sorted(counts.items())]
        summary    = "  ".join(parts) if parts else "No colors placed yet"
        ss         = self.font_tiny.render(summary, True, TEXT_MUTED)
        self.screen.blit(ss, (
            WINDOW_W // 2 - ss.get_width() // 2,
            btn_y + btn_h // 2 - ss.get_height() // 2
        ))

        # BFS vs A* Race button
        self.btn_race = pygame.Rect(WINDOW_W - 390, btn_y, 170, btn_h)
        col = (90, 150, 200) if self.btn_race.collidepoint(mouse_pos) else (70, 120, 170)
        pygame.draw.rect(self.screen, col, self.btn_race, border_radius=8)
        lbl = self.font_med.render("BFS vs A* Race", True, BTN_TEXT)
        self.screen.blit(lbl, (
            self.btn_race.x + self.btn_race.w // 2 - lbl.get_width() // 2,
            self.btn_race.y + self.btn_race.h // 2 - lbl.get_height() // 2
        ))

        # Start Solving button
        self.btn_start = pygame.Rect(WINDOW_W - 210, btn_y, 170, btn_h)
        col = BTN_GREEN_H if self.btn_start.collidepoint(mouse_pos) else BTN_GREEN
        pygame.draw.rect(self.screen, col, self.btn_start, border_radius=8)
        lbl = self.font_med.render("Start Solving!", True, BTN_TEXT)
        self.screen.blit(lbl, (
            self.btn_start.x + self.btn_start.w // 2 - lbl.get_width() // 2,
            self.btn_start.y + self.btn_start.h // 2 - lbl.get_height() // 2
        ))

    def draw_status(self):
        if self.status_msg:
            col  = STATUS_OK if self.status_ok else STATUS_ERR
            surf = self.font_med.render(self.status_msg, True, col)
            self.screen.blit(surf, (
                WINDOW_W // 2 - surf.get_width() // 2,
                WINDOW_H - 45
            ))

    def draw(self, mouse_pos):
        self.screen.fill(BG_COLOR)

        title = self.font_large.render("Build Your Puzzle", True, TEXT_COLOR)
        self.screen.blit(title,
                         (WINDOW_W // 2 - title.get_width() // 2, 28))

        sub = self.font_small.render(
            "Every color needs exactly 4 layers total. "
            "Keep at least 1 tube empty as a buffer.",
            True, TEXT_MUTED
        )
        self.screen.blit(sub,
                         (WINDOW_W // 2 - sub.get_width() // 2, 57))

        self.draw_palette(mouse_pos)
        self.draw_tube_controls(mouse_pos)
        self.draw_tubes(mouse_pos)
        self.draw_bottom_buttons(mouse_pos)
        self.draw_status()
        pygame.display.flip()

    # ── Validation ────────────────────────────────────────────────────────────

    def validate(self):
        all_colors   = [c for t in self.tubes for c in t]
        empty_count  = sum(1 for t in self.tubes if len(t) == 0)
        filled_count = sum(1 for t in self.tubes if len(t) > 0)

        if filled_count < 2:
            return False, "Add at least 2 tubes with colors."
        if empty_count < 1:
            return False, "Keep at least 1 tube empty as a buffer."
        if len(all_colors) == 0:
            return False, "Place some colors in the tubes first."

        counts = Counter(all_colors)
        bad    = [COLOR_NAMES[cid] + " has " + str(n) + " (need 4)"
                  for cid, n in counts.items() if n != TUBE_CAPACITY]
        if bad:
            return False, "Fix: " + ",  ".join(bad[:3])

        return True, ""

    # ── Click handling ────────────────────────────────────────────────────────

    def handle_left_click(self, mouse_pos):

        # Color swatches
        for cid, rect in self.color_rects.items():
            if rect.collidepoint(mouse_pos):
                self.selected_color = cid
                self.status_msg     = "Selected: " + COLOR_NAMES[cid]
                self.status_ok      = True
                return None

        # Eraser
        if self.eraser_rect and self.eraser_rect.collidepoint(mouse_pos):
            self.selected_color = 0
            self.status_msg     = "Eraser selected - right click a tube to remove top layer"
            self.status_ok      = True
            return None

        # Remove Tube
        if self.btn_remove_tube and self.btn_remove_tube.collidepoint(mouse_pos):
            if len(self.tubes) > MIN_TUBES:
                self.tubes.pop()
                self.status_msg = "Tube removed. " + str(len(self.tubes)) + " tubes total."
                self.status_ok  = True
            else:
                self.status_msg = "Minimum " + str(MIN_TUBES) + " tubes required."
                self.status_ok  = False
            return None

        # Add Tube
        if self.btn_add_tube and self.btn_add_tube.collidepoint(mouse_pos):
            if len(self.tubes) < MAX_TUBES:
                self.tubes.append([])
                self.status_msg = "Tube added. " + str(len(self.tubes)) + " tubes total."
                self.status_ok  = True
            else:
                self.status_msg = "Maximum " + str(MAX_TUBES) + " tubes allowed."
                self.status_ok  = False
            return None

        # Clear All
        if self.btn_clear and self.btn_clear.collidepoint(mouse_pos):
            for i in range(len(self.tubes)):
                self.tubes[i] = []
            self.status_msg = "All tubes cleared."
            self.status_ok  = True
            return None

        # BFS vs A* Race button
        if self.btn_race and self.btn_race.collidepoint(mouse_pos):
            valid, msg = self.validate()
            if valid:
                self.status_msg = "Launching race..."
                self.status_ok  = True
                self.draw(mouse_pos)
                return "RACE"
            else:
                self.status_msg = msg
                self.status_ok  = False
            return None

        # Start Solving
        if self.btn_start and self.btn_start.collidepoint(mouse_pos):
            valid, msg = self.validate()
            if valid:
                self.status_msg = "Valid! Launching solver..."
                self.status_ok  = True
                self.draw(mouse_pos)
                return "START"
            else:
                self.status_msg = msg
                self.status_ok  = False
            return None

        # Tube clicks — add color layer
        for i, tube in enumerate(self.tubes):
            rect = self.get_tube_rect(i)
            if rect.collidepoint(mouse_pos):
                if self.selected_color == 0:
                    if len(tube) > 0:
                        tube.pop()
                        self.status_msg = "Removed top layer from tube " + str(i)
                        self.status_ok  = True
                    return None
                if len(tube) >= TUBE_CAPACITY:
                    self.status_msg = "Tube " + str(i) + " is full! (max 4 layers)"
                    self.status_ok  = False
                    return None
                tube.append(self.selected_color)
                self.status_msg = (
                    "Added " + COLOR_NAMES[self.selected_color] +
                    " to tube " + str(i) +
                    " (" + str(len(tube)) + "/4)"
                )
                self.status_ok = True
                return None

        return None

    def handle_right_click(self, mouse_pos):
        for i, tube in enumerate(self.tubes):
            rect = self.get_tube_rect(i)
            if rect.collidepoint(mouse_pos):
                if len(tube) > 0:
                    removed         = COLOR_NAMES[tube[-1]]
                    tube.pop()
                    self.status_msg = (
                        "Removed " + removed +
                        " from tube " + str(i) +
                        " (" + str(len(tube)) + "/4)"
                    )
                    self.status_ok  = True
                else:
                    self.status_msg = "Tube " + str(i) + " is already empty."
                    self.status_ok  = False
                return

    # ── Helpers ───────────────────────────────────────────────────────────────

    def get_puzzle_state(self):
        """Return current tubes as immutable puzzle state."""
        return make_puzzle(self.tubes)

    # ── Main loop ─────────────────────────────────────────────────────────────

    def run(self):
        while True:
            mouse_pos = pygame.mouse.get_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        result = self.handle_left_click(event.pos)
                        if result == "START":
                            return make_puzzle(self.tubes)
                        if result == "RACE":
                            return "RACE"
                    elif event.button == 3:
                        self.handle_right_click(event.pos)

            self.draw(mouse_pos)
            self.clock.tick(60)