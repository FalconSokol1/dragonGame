import pygame
import math
from constants import *
from ui import draw_text


def draw_game(screen, state, fonts, theme_key, show_grid, tick_global):
    theme = THEMES[theme_key]

    screen.fill(theme["bg"])

    gx, gy = GRID_X, GRID_Y
    gw, gh = COLS * CELL, ROWS * CELL

    if show_grid:
        for x in range(COLS + 1):
            pygame.draw.line(screen, theme["grid"],
                             (gx + x * CELL, gy), (gx + x * CELL, gy + gh))
        for y in range(ROWS + 1):
            pygame.draw.line(screen, theme["grid"],
                             (gx, gy + y * CELL), (gx + gw, gy + y * CELL))

    for (wx, wy) in state.walls:
        r = pygame.Rect(gx + wx * CELL, gy + wy * CELL, CELL, CELL)
        pygame.draw.rect(screen, theme["wall"], r)
        pygame.draw.line(screen, _lighten(theme["wall"], 40),
                         r.topleft, r.topright, 1)
        pygame.draw.line(screen, _lighten(theme["wall"], 40),
                         r.topleft, r.bottomleft, 1)
        pygame.draw.line(screen, _darken(theme["wall"], 40),
                         r.bottomleft, r.bottomright, 1)
        pygame.draw.line(screen, _darken(theme["wall"], 40),
                         r.topright, r.bottomright, 1)

    if state.food:
        fx, fy = state.food
        pulse = abs(math.sin(tick_global * 0.09)) * 3
        cx2 = gx + fx * CELL + CELL // 2
        cy2 = gy + fy * CELL + CELL // 2
        rad = int(CELL // 2 - 3 + pulse)
        gs = pygame.Surface((CELL + 12, CELL + 12), pygame.SRCALPHA)
        pygame.draw.circle(gs, (*theme["food"], 55), (CELL // 2 + 6, CELL // 2 + 6), rad + 5)
        screen.blit(gs, (gx + fx * CELL - 6, gy + fy * CELL - 6))
        pygame.draw.circle(screen, theme["food"], (cx2, cy2), rad)
        pygame.draw.circle(screen, _lighten(theme["food"], 80), (cx2 - 2, cy2 - 2), rad // 3)

    if state.bonus_food:
        bx2, by2 = state.bonus_food
        bcx = gx + bx2 * CELL + CELL // 2
        bcy = gy + by2 * CELL + CELL // 2
        angle = tick_global * 5
        for i in range(8):
            a = math.radians(angle + i * 45)
            ex = int(bcx + math.cos(a) * (CELL // 2 - 3))
            ey = int(bcy + math.sin(a) * (CELL // 2 - 3))
            pygame.draw.circle(screen, theme["bonus"], (ex, ey), 3)
        pygame.draw.circle(screen, theme["bonus"], (bcx, bcy), 5)
        pygame.draw.circle(screen, WHITE, (bcx, bcy), 2)

    length = len(state.snake)
    for i, (sx, sy) in enumerate(state.snake):
        t = i / max(length - 1, 1)
        color = _lerp_color(theme["head"], theme["tail"], t)
        margin = 1 if i == 0 else 2
        rect = pygame.Rect(gx + sx * CELL + margin, gy + sy * CELL + margin,
                           CELL - margin * 2, CELL - margin * 2)
        pygame.draw.rect(screen, color, rect, border_radius=7 if i == 0 else 4)

        if i == 0:
            _draw_head(screen, gx, gy, sx, sy, state.direction, theme, tick_global)

    for (ex, ey, text, color, ttl) in state.effects:
        alpha = min(255, ttl * 7)
        img = fonts["small"].render(text, True, color)
        img.set_alpha(alpha)
        offset_y = int((40 - ttl) * 1.4)
        screen.blit(img, (gx + ex * CELL, gy + ey * CELL - offset_y))

    _draw_hud(screen, state, fonts, theme)


def _draw_head(screen, gx, gy, sx, sy, direction, theme, tick):
    dx, dy = direction
    cx2 = gx + sx * CELL + CELL // 2
    cy2 = gy + sy * CELL + CELL // 2

    for ex_off, ey_off in _eye_offsets(dx, dy):
        ecx, ecy = cx2 + ex_off, cy2 + ey_off
        pygame.draw.circle(screen, (255, 220, 0), (ecx, ecy), 4)
        pygame.draw.circle(screen, BLACK, (ecx, ecy), 2)

    if tick % 24 < 14:
        tx = cx2 + dx * (CELL // 2)
        ty = cy2 + dy * (CELL // 2)
        tlen = 9
        pygame.draw.line(screen, (220, 30, 30), (tx, ty),
                         (tx + dx * tlen, ty + dy * tlen), 2)
        tip_x = tx + dx * tlen
        tip_y = ty + dy * tlen
        perp = (-dy, dx)
        pygame.draw.line(screen, (220, 30, 30), (tip_x, tip_y),
                         (tip_x + perp[0] * 4 + dx * 3, tip_y + perp[1] * 4 + dy * 3), 2)
        pygame.draw.line(screen, (220, 30, 30), (tip_x, tip_y),
                         (tip_x - perp[0] * 4 + dx * 3, tip_y - perp[1] * 4 + dy * 3), 2)


def _eye_offsets(dx, dy):
    if dx == 1:  return [(6, -5), (6, 5)]
    if dx == -1: return [(-6, -5), (-6, 5)]
    if dy == 1:  return [(-5, 6), (5, 6)]
    if dy == -1: return [(-5, -6), (5, -6)]
    return [(4, -4), (4, 4)]


def _lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _lighten(c, amt):
    return tuple(min(255, v + amt) for v in c)


def _darken(c, amt):
    return tuple(max(0, v - amt) for v in c)


def _draw_hud(screen, state, fonts, theme):
    f_med   = fonts["medium"]
    f_small = fonts["small"]
    f_tiny  = fonts["tiny"]

    bar_bg = tuple(max(0, v - 8) for v in theme["bg"])
    pygame.draw.rect(screen, bar_bg, (0, 0, SCREEN_W, GRID_Y - 2))
    pygame.draw.line(screen, theme["head"], (0, GRID_Y - 2), (SCREEN_W, GRID_Y - 2), 2)

    draw_text(screen, "DRAGON", f_med, theme["bonus"], 16, 10)
    draw_text(screen, f"Ур.{state.level_num}  {state.level_cfg['name']}",
              f_small, theme["head"], 16, 42)

    draw_text(screen, f"{state.score}", fonts["big_hud"], GOLD,
              SCREEN_W // 2, 14, center=True)
    draw_text(screen, "очков", f_tiny, GRAY, SCREEN_W // 2, 52, center=True)

    draw_text(screen, f"x{state.mult:.1f}", f_med, theme["bonus"], SCREEN_W - 70, 14, center=True)
    draw_text(screen, f"Длина: {len(state.snake)}", f_small, LIGHT_GRAY, SCREEN_W - 130, 44)

    hint_y = GRID_Y + ROWS * CELL + 4
    pygame.draw.rect(screen, bar_bg, (0, hint_y, SCREEN_W, SCREEN_H - hint_y))
    draw_text(screen, "WASD / стрелки — движение    P — пауза    ESC — меню",
              f_tiny, GRAY, SCREEN_W // 2, hint_y + 10, center=True)

    if state.paused:
        ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 140))
        screen.blit(ov, (0, 0))
        draw_text(screen, "ПАУЗА", fonts["title"], theme["bonus"],
                  SCREEN_W // 2, SCREEN_H // 2, center=True)
        draw_text(screen, "Нажмите P для продолжения", f_med, WHITE,
                  SCREEN_W // 2, SCREEN_H // 2 + 60, center=True)
