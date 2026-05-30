"""Dragon — entry point."""
import pygame
import sys
import os

os.makedirs("data", exist_ok=True)
for _f, _d in [("data/users.json", "{}"), ("data/scores.json", "[]")]:
    if not os.path.exists(_f):
        with open(_f, "w") as _fp:
            _fp.write(_d)

import auth
import leaderboard as lb
from constants import *
from game import GameState
from renderer import draw_game
import screens


def load_fonts():
    pygame.font.init()
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")

    def ff(name, size, bold=False):
        path = os.path.join(base, name)
        if os.path.exists(path):
            try:
                f = pygame.font.Font(path, size)
                if bold:
                    f.set_bold(True)
                return f
            except Exception:
                pass
        return pygame.font.SysFont("arial", size, bold=True)

    return {
        "title":   ff("RussoOne.ttf", 44),
        "medium":  ff("Nunito.ttf",   24),
        "small":   ff("Nunito.ttf",   18),
        "tiny":    ff("Nunito.ttf",   14),
        "big":     ff("RussoOne.ttf", 56),
        "big_hud": ff("RussoOne.ttf", 32),
    }


def run_game(screen, clock, fonts, username, level_idx):
    settings  = auth.get_settings(username)
    speed_key = settings.get("speed", "normal")
    theme_key = settings.get("theme", "lava")
    show_grid = settings.get("show_grid", True)

    if theme_key not in THEMES:
        theme_key = "lava"

    state = GameState(level_idx, speed_key, username)
    tick_global = 0

    while True:
        clock.tick(FPS)
        tick_global += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu", state.get_final_score()
                if event.key == pygame.K_p:
                    state.paused = not state.paused
                if not state.paused:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        state.set_direction(0, -1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        state.set_direction(0, 1)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        state.set_direction(-1, 0)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        state.set_direction(1, 0)

        state.update()
        draw_game(screen, state, fonts, theme_key, show_grid, tick_global)
        pygame.display.flip()

        if not state.alive:
            return "dead", state.get_final_score()


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption(TITLE)
    clock  = pygame.time.Clock()
    fonts  = load_fonts()

    username = screens.auth_screen(screen, clock, fonts)

    from ui import set_ui_theme
    _s = auth.get_settings(username)
    _tk = _s.get("theme", "lava")
    if _tk not in THEMES:
        _tk = "lava"
    set_ui_theme(_tk)

    while True:
        action = screens.main_menu(screen, clock, fonts, username)

        if action == "play":
            level_idx = screens.level_select(screen, clock, fonts, username)
            if level_idx is None:
                continue

            while True:
                result, score = run_game(screen, clock, fonts, username, level_idx)
                if result == "menu":
                    break

                lb.add_score(username, score, level_idx + 1)
                go = screens.game_over_screen(
                    screen, clock, fonts, score,
                    level_idx + 1, username, won=False)

                if go == "again":
                    continue
                elif go == "leaderboard":
                    screens.leaderboard_screen(screen, clock, fonts, username)
                    break
                else:
                    break

        elif action == "leaderboard":
            screens.leaderboard_screen(screen, clock, fonts, username)

        elif action == "settings":
            screens.settings_screen(screen, clock, fonts, username)

        elif action == "about":
            screens.about_screen(screen, clock, fonts)


if __name__ == "__main__":
    main()