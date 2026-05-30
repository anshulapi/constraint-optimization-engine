# main.py
# Entry point.
# Shows main menu with four modes:
#   1. Build custom Water Sort puzzle
#   2. BFS vs A* Race
#   3. Real world domain solver
#   4. Quit

import pygame
import sys

pygame.init()
screen = pygame.display.set_mode((900, 650))
pygame.display.set_caption("Constraint-Based Optimization Engine")
clock  = pygame.time.Clock()

font_large = pygame.font.SysFont("Segoe UI", 28)
font_med   = pygame.font.SysFont("Segoe UI", 18)
font_small = pygame.font.SysFont("Segoe UI", 14)
font_tiny  = pygame.font.SysFont("Segoe UI", 12)

BG_COLOR    = (245, 245, 240)
TEXT_COLOR  = (40,  40,  40)
TEXT_MUTED  = (130, 130, 125)
BTN_TEXT    = (255, 255, 255)

BUTTONS = [
    {
        "label"  : "Water Sort Puzzle",
        "sub"    : "Build and solve your own puzzle",
        "color"  : (70,  130, 180),
        "hover"  : (90,  150, 200),
        "action" : "PUZZLE",
    },
    {
        "label"  : "BFS vs A* Race",
        "sub"    : "Watch both algorithms race side by side",
        "color"  : (130, 90,  180),
        "hover"  : (150, 110, 200),
        "action" : "RACE",
    },
    {
        "label"  : "Real World Domains",
        "sub"    : "Job Shop / Hospital / Warehouse scheduling",
        "color"  : (70,  160,  90),
        "hover"  : (90,  180, 110),
        "action" : "DOMAIN",
    },
    {
        "label"  : "Quit",
        "sub"    : "",
        "color"  : (160, 80,   80),
        "hover"  : (180, 100, 100),
        "action" : "QUIT",
    },
]


def draw_menu(mouse_pos, btn_rects):
    screen.fill(BG_COLOR)

    # Title
    title = font_large.render(
        "Constraint-Based Optimization Engine", True, TEXT_COLOR)
    screen.blit(title, (450 - title.get_width() // 2, 50))

    sub = font_small.render(
        "One solver — four domains — BFS and A* search",
        True, TEXT_MUTED
    )
    screen.blit(sub, (450 - sub.get_width() // 2, 90))

    # Buttons
    for i, btn in enumerate(BUTTONS):
        rect = btn_rects[i]
        col  = btn["hover"] if rect.collidepoint(mouse_pos) else btn["color"]
        pygame.draw.rect(screen, col, rect, border_radius=12)

        lbl = font_med.render(btn["label"], True, BTN_TEXT)
        screen.blit(lbl, (
            rect.x + rect.w // 2 - lbl.get_width() // 2,
            rect.y + 18
        ))

        if btn["sub"]:
            sub_s = font_tiny.render(btn["sub"], True, (220, 230, 240))
            screen.blit(sub_s, (
                rect.x + rect.w // 2 - sub_s.get_width() // 2,
                rect.y + 46
            ))

    pygame.display.flip()


def make_btn_rects():
    btn_w = 500
    btn_h = 80
    gap   = 18
    total = len(BUTTONS) * (btn_h + gap) - gap
    start_y = 650 // 2 - total // 2 + 30
    rects = []
    for i in range(len(BUTTONS)):
        rects.append(pygame.Rect(
            450 - btn_w // 2,
            start_y + i * (btn_h + gap),
            btn_w, btn_h
        ))
    return rects


if __name__ == "__main__":
    btn_rects      = make_btn_rects()
    existing_tubes = None

    while True:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(btn_rects):
                    if rect.collidepoint(event.pos):
                        action = BUTTONS[i]["action"]

                        if action == "QUIT":
                            pygame.quit()
                            sys.exit()

                        elif action == "PUZZLE":
                            from input_screen import InputScreen
                            from visualizer   import WaterSortVisualizer
                            while True:
                                builder = InputScreen(
                                    existing_tubes=existing_tubes)
                                result  = builder.run()
                                if result is None:
                                    break
                                if result == "RACE":
                                    from race_screen import RaceScreen
                                    state = builder.get_puzzle_state()
                                    RaceScreen(state).run()
                                    existing_tubes = list(state)
                                    continue
                                app       = WaterSortVisualizer(result)
                                went_back = app.run()
                                if went_back:
                                    existing_tubes = list(result)
                                else:
                                    break

                        elif action == "RACE":
                            from input_screen import InputScreen
                            from race_screen  import RaceScreen
                            builder = InputScreen(
                                existing_tubes=existing_tubes)
                            result  = builder.run()
                            if result and result != "RACE":
                                RaceScreen(result).run()

                        elif action == "DOMAIN":
                            from domain_screen import DomainScreen
                            from visualizer    import WaterSortVisualizer
                            while True:
                                ds     = DomainScreen()
                                result = ds.run()
                                if result == "BACK":
                                    break
                                if isinstance(result, tuple):
                                    state, domain = result
                                    app = WaterSortVisualizer(state)
                                    app.run()

        draw_menu(mouse_pos, btn_rects)
        clock.tick(60)