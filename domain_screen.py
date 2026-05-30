# domain_screen.py
# Mode selector screen.
# User picks a domain and scenario, then launches the solver.
# The same BFS/A* solver runs underneath all domains.

import pygame
import sys
from puzzle import make_puzzle, TUBE_CAPACITY
from domains.job_shop  import JobShopDomain
from domains.hospital  import HospitalDomain
from domains.warehouse import WarehouseDomain

BG_COLOR     = (245, 245, 240)
TEXT_COLOR   = (40,  40,  40)
TEXT_MUTED   = (130, 130, 125)
BTN_COLOR    = (70,  130, 180)
BTN_HOVER    = (90,  150, 200)
BTN_TEXT     = (255, 255, 255)
BTN_GREEN    = (70,  160,  90)
BTN_GREEN_H  = (90,  180, 110)
BTN_RED      = (180,  70,  70)
BTN_RED_H    = (200,  90,  90)
SELECTED_CLR = (70,  130, 180)
TUBE_BG      = (210, 210, 205)
TUBE_BORDER  = (160, 160, 155)
SOLVED_COLOR = (60,  179, 113)
STATUS_BG    = (230, 230, 225)

WINDOW_W = 900
WINDOW_H = 650
TUBE_W   = 48
TUBE_H   = 140
LAYER_H  = TUBE_H // TUBE_CAPACITY
TUBE_SPC = 62

DOMAINS = [
    JobShopDomain,
    HospitalDomain,
    WarehouseDomain,
]


class DomainScreen:
    """
    Lets user pick a domain and scenario.
    Returns the puzzle state and domain info
    to the visualizer.
    """

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Constraint Solver — Choose Domain")

        self.screen     = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        self.clock      = pygame.time.Clock()
        self.font_large = pygame.font.SysFont("Segoe UI", 22)
        self.font_med   = pygame.font.SysFont("Segoe UI", 16)
        self.font_small = pygame.font.SysFont("Segoe UI", 13)
        self.font_tiny  = pygame.font.SysFont("Segoe UI", 11)

        self.selected_domain   = 0   # index into DOMAINS
        self.selected_scenario = 0   # index into domain scenarios
        self.go_back           = False
        self.status_msg        = ""

        self.btn_back    = None
        self.btn_launch  = None
        self.domain_btns = []
        self.scen_btns   = []

    # ── Helpers ───────────────────────────────────────────────────────────────

    def current_domain(self):
        return DOMAINS[self.selected_domain]

    def current_scenario(self):
        scenarios = self.current_domain().get_scenarios()
        return scenarios[self.selected_scenario]

    def current_state(self):
        return make_puzzle(self.current_scenario()["tubes"])

    # ── Drawing ───────────────────────────────────────────────────────────────

    def draw_domain_tabs(self, mouse_pos):
        """Draw domain selector tabs at the top."""
        self.domain_btns = []
        tab_w  = 220
        tab_h  = 40
        gap    = 10
        start_x = WINDOW_W // 2 - (len(DOMAINS) * (tab_w + gap) - gap) // 2
        y = 70

        for i, domain in enumerate(DOMAINS):
            rect = pygame.Rect(start_x + i * (tab_w + gap), y, tab_w, tab_h)
            self.domain_btns.append(rect)

            selected = i == self.selected_domain
            col = SELECTED_CLR if selected else (
                BTN_HOVER if rect.collidepoint(mouse_pos) else (170, 170, 165)
            )
            pygame.draw.rect(self.screen, col, rect, border_radius=8)
            lbl = self.font_small.render(domain.name, True, BTN_TEXT)
            self.screen.blit(lbl, (
                rect.x + rect.w // 2 - lbl.get_width() // 2,
                rect.y + rect.h // 2 - lbl.get_height() // 2
            ))

    def draw_scenario_buttons(self, mouse_pos):
        """Draw scenario selector buttons."""
        self.scen_btns = []
        scenarios = self.current_domain().get_scenarios()
        btn_w  = 200
        btn_h  = 36
        gap    = 10
        x      = 30
        y_start = 140

        label = self.font_small.render("Choose scenario:", True, TEXT_MUTED)
        self.screen.blit(label, (x, y_start - 24))

        for i, scen in enumerate(scenarios):
            rect = pygame.Rect(x, y_start + i * (btn_h + gap), btn_w, btn_h)
            self.scen_btns.append(rect)

            selected = i == self.selected_scenario
            col = SELECTED_CLR if selected else (
                BTN_HOVER if rect.collidepoint(mouse_pos) else (170, 170, 165)
            )
            pygame.draw.rect(self.screen, col, rect, border_radius=8)
            lbl = self.font_small.render(scen["name"], True, BTN_TEXT)
            self.screen.blit(lbl, (
                rect.x + 12,
                rect.y + rect.h // 2 - lbl.get_height() // 2
            ))

    def draw_scenario_info(self):
        """Draw description of selected scenario."""
        scen = self.current_scenario()
        dom  = self.current_domain()

        info_x = 250
        info_y = 140

        # Scenario name
        name_s = self.font_med.render(scen["name"], True, TEXT_COLOR)
        self.screen.blit(name_s, (info_x, info_y))

        # Description lines
        desc_lines = scen["description"].split("\n")
        for i, line in enumerate(desc_lines):
            ls = self.font_small.render(line, True, TEXT_MUTED)
            self.screen.blit(ls, (info_x, info_y + 28 + i * 20))

        # Domain context label
        ctx = self.font_small.render(
            dom.container_label + "s = tubes    " +
            dom.item_label + " types = colors    " +
            "Transfer = pour",
            True, (100, 140, 180)
        )
        self.screen.blit(ctx, (info_x, info_y + 100))

    def draw_preview_tubes(self):
        """Draw a small preview of the selected scenario tubes."""
        state   = self.current_state()
        dom     = self.current_domain()
        n       = len(state)
        total_w = n * TUBE_W + (n - 1) * (TUBE_SPC - TUBE_W)
        start_x = WINDOW_W // 2 - total_w // 2 + 80
        y       = 310

        preview_label = self.font_small.render(
            "Preview — " + dom.container_label + "s to sort:",
            True, TEXT_MUTED
        )
        self.screen.blit(preview_label,
                         (WINDOW_W // 2 - preview_label.get_width() // 2 + 80,
                          y - 24))

        for i, tube in enumerate(state):
            tx = start_x + i * TUBE_SPC
            bg = pygame.Rect(tx, y, TUBE_W, TUBE_H)
            pygame.draw.rect(self.screen, TUBE_BG, bg, border_radius=8)

            for idx, item_id in enumerate(tube):
                ly  = y + TUBE_H - (idx + 1) * LAYER_H
                col = dom.ITEM_COLORS.get(item_id, (180, 180, 180))
                lr  = pygame.Rect(tx + 2, ly, TUBE_W - 4, LAYER_H - 1)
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
            bdr_col = SOLVED_COLOR if complete else TUBE_BORDER
            bdr_w   = 2 if complete else 1
            pygame.draw.rect(self.screen, bdr_col, bg,
                             bdr_w, border_radius=8)

            # Item name label at bottom
            if tube:
                item_name = dom.ITEM_NAMES.get(tube[0], "")
                nl = self.font_tiny.render(item_name[:6], True, TEXT_MUTED)
                self.screen.blit(nl, (
                    tx + TUBE_W // 2 - nl.get_width() // 2,
                    y + TUBE_H + 4
                ))

    def draw_legend(self):
        """Draw color legend for current domain."""
        dom   = self.current_domain()
        leg_x = 250
        leg_y = 475

        label = self.font_tiny.render(
            dom.item_label + " types:", True, TEXT_MUTED)
        self.screen.blit(label, (leg_x, leg_y))

        x = leg_x + 80
        for item_id, color in dom.ITEM_COLORS.items():
            if item_id > 6:
                break
            rect = pygame.Rect(x, leg_y, 14, 14)
            pygame.draw.rect(self.screen, color, rect, border_radius=3)
            name = dom.ITEM_NAMES.get(item_id, str(item_id))
            ns   = self.font_tiny.render(name, True, TEXT_MUTED)
            self.screen.blit(ns, (x + 18, leg_y))
            x += ns.get_width() + 32

    def draw_buttons(self, mouse_pos):
        btn_y = WINDOW_H - 80
        btn_h = 42

        # Back button
        self.btn_back = pygame.Rect(30, btn_y, 120, btn_h)
        col = BTN_HOVER if self.btn_back.collidepoint(mouse_pos) else BTN_COLOR
        pygame.draw.rect(self.screen, col, self.btn_back, border_radius=8)
        lbl = self.font_med.render("< Back", True, BTN_TEXT)
        self.screen.blit(lbl, (
            self.btn_back.x + self.btn_back.w // 2 - lbl.get_width() // 2,
            self.btn_back.y + self.btn_back.h // 2 - lbl.get_height() // 2
        ))

        # Launch solver button
        self.btn_launch = pygame.Rect(WINDOW_W - 250, btn_y, 220, btn_h)
        col = (BTN_GREEN_H if self.btn_launch.collidepoint(mouse_pos)
               else BTN_GREEN)
        pygame.draw.rect(self.screen, col, self.btn_launch, border_radius=8)
        dom = self.current_domain()
        lbl = self.font_med.render(
            "Solve " + dom.name + "!", True, BTN_TEXT)
        self.screen.blit(lbl, (
            self.btn_launch.x + self.btn_launch.w // 2 - lbl.get_width() // 2,
            self.btn_launch.y + self.btn_launch.h // 2 - lbl.get_height() // 2
        ))

    def draw_status(self):
        if self.status_msg:
            surf = self.font_small.render(self.status_msg, True, TEXT_MUTED)
            self.screen.blit(surf, (
                WINDOW_W // 2 - surf.get_width() // 2,
                WINDOW_H - 30
            ))

    def draw(self, mouse_pos):
        self.screen.fill(BG_COLOR)

        title = self.font_large.render(
            "Constraint-Based Optimization Engine",
            True, TEXT_COLOR
        )
        self.screen.blit(title,
                         (WINDOW_W // 2 - title.get_width() // 2, 24))

        self.draw_domain_tabs(mouse_pos)
        self.draw_scenario_buttons(mouse_pos)
        self.draw_scenario_info()
        self.draw_preview_tubes()
        self.draw_legend()
        self.draw_buttons(mouse_pos)
        self.draw_status()
        pygame.display.flip()

    # ── Click handling ────────────────────────────────────────────────────────

    def handle_click(self, mouse_pos):
        # Domain tabs
        for i, rect in enumerate(self.domain_btns):
            if rect.collidepoint(mouse_pos):
                self.selected_domain   = i
                self.selected_scenario = 0
                self.status_msg = "Switched to " + DOMAINS[i].name
                return None

        # Scenario buttons
        for i, rect in enumerate(self.scen_btns):
            if rect.collidepoint(mouse_pos):
                self.selected_scenario = i
                scen = self.current_scenario()
                self.status_msg = "Selected: " + scen["name"]
                return None

        # Back
        if self.btn_back and self.btn_back.collidepoint(mouse_pos):
            return "BACK"

        # Launch solver
        if self.btn_launch and self.btn_launch.collidepoint(mouse_pos):
            return "LAUNCH"

        return None

    # ── Main loop ─────────────────────────────────────────────────────────────

    def run(self):
        """
        Returns:
            (puzzle_state, domain) if Launch clicked
            "BACK" if Back clicked
        """
        while True:
            mouse_pos = pygame.mouse.get_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    result = self.handle_click(event.pos)
                    if result == "BACK":
                        return "BACK"
                    if result == "LAUNCH":
                        return (
                            self.current_state(),
                            self.current_domain()
                        )

            self.draw(mouse_pos)
            self.clock.tick(60)