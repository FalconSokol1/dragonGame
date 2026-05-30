import pygame
import math
from constants import (PANEL_COL, BORDER_COL, ACCENT, ACCENT2,
                       WHITE, GRAY, LIGHT_GRAY, BLACK, GOLD, EMBER, BG_DARK, THEMES)

_ui_theme: dict = {}

def set_ui_theme(theme_key: str):
    global _ui_theme
    _ui_theme = THEMES.get(theme_key, THEMES["lava"])
    _particles.clear()

def get_ui_theme() -> dict:
    if not _ui_theme:
        return THEMES["lava"]
    return _ui_theme

def _panel_col():
    t = get_ui_theme()
    bg = t["bg"]
    return (min(bg[0]+18, 255), min(bg[1]+8, 255), min(bg[2]+6, 255))

def _border_col():
    return get_ui_theme()["head"]

def _accent_col():
    return get_ui_theme()["food"]

def _accent2_col():
    return get_ui_theme()["bonus"]


def draw_text(surf, text, font, color, x, y, center=False):
    img = font.render(text, True, color)
    r = img.get_rect()
    if center:
        r.center = (x, y)
    else:
        r.topleft = (x, y)
    surf.blit(img, r)
    return r


class Button:
    def __init__(self, x, y, w, h, text, font,
                 color=None, hover_color=None, text_color=WHITE, radius=8):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self._color = color
        self._hover_color = hover_color
        self.text_color = text_color
        self.radius = radius
        self.hovered = False

    def draw(self, surf):
        t = get_ui_theme()
        base_r, base_g, base_b = t["bg"]
        col   = self._color       or (min(base_r+40,255), min(base_g+15,255), min(base_b+10,255))
        hcol  = self._hover_color or (min(base_r+80,255), min(base_g+30,255), min(base_b+20,255))
        c = hcol if self.hovered else col
        pygame.draw.rect(surf, c, self.rect, border_radius=self.radius)
        border = t["bonus"] if self.hovered else t["head"]
        pygame.draw.rect(surf, border, self.rect, 2, border_radius=self.radius)
        draw_text(surf, self.text, self.font, self.text_color,
                  self.rect.centerx, self.rect.centery, center=True)

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.rect.collidepoint(event.pos))


class InputBox:
    def __init__(self, x, y, w, h, font, placeholder="", password=False):
        self.rect = pygame.Rect(x, y, w, h)
        self.font = font
        self.placeholder = placeholder
        self.password = password
        self.text = ""
        self.active = False
        self.cursor_visible = True
        self.cursor_timer = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key not in (pygame.K_RETURN, pygame.K_TAB):
                if len(self.text) < 24:
                    self.text += event.unicode

    def update(self):
        self.cursor_timer += 1
        if self.cursor_timer >= 30:
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0

    def draw(self, surf):
        t = get_ui_theme()
        border_color = t["bonus"] if self.active else t["wall"]
        bg = t["bg"]
        inp_bg = (max(0,bg[0]-5), max(0,bg[1]-2), max(0,bg[2]-2))
        pygame.draw.rect(surf, inp_bg, self.rect, border_radius=6)
        pygame.draw.rect(surf, border_color, self.rect, 2, border_radius=6)

        display = ("*" * len(self.text)) if self.password else self.text
        text_color = WHITE if display else GRAY
        render_str = display if display else self.placeholder
        img = self.font.render(render_str, True, text_color)
        ty = self.rect.y + (self.rect.h - img.get_height()) // 2
        surf.blit(img, (self.rect.x + 10, ty))

        if self.active and self.cursor_visible:
            disp_w = self.font.size(display)[0] if display else 0
            cx = self.rect.x + 10 + disp_w + 2
            pygame.draw.line(surf, t["bonus"],
                             (cx, self.rect.y + 6),
                             (cx, self.rect.y + self.rect.h - 6), 2)


def draw_panel(surf, x, y, w, h, alpha=230, radius=14):
    t = get_ui_theme()
    bg = t["bg"]
    pc = (min(bg[0]+20,255), min(bg[1]+8,255), min(bg[2]+6,255))
    bc = t["head"]
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(s, (*pc, alpha), (0, 0, w, h), border_radius=radius)
    pygame.draw.rect(s, (*bc, 200), (0, 0, w, h), 2, border_radius=radius)
    surf.blit(s, (x, y))


_particles: list = []

def _init_particles(n=60):
    import random
    from constants import SCREEN_W, SCREEN_H
    _particles.clear()
    for _ in range(n):
        _particles.append({
            "x": random.randint(0, SCREEN_W),
            "y": random.randint(0, SCREEN_H),
            "vy": random.uniform(-0.6, -1.8),
            "vx": random.uniform(-0.3, 0.3),
            "life": random.randint(20, 80),
            "max_life": random.randint(40, 100),
            "size": random.randint(2, 5),
        })


def draw_fire_bg(surf, tick):
    import random
    from constants import SCREEN_W, SCREEN_H
    t = get_ui_theme()
    surf.fill(t["bg"])

    if not _particles:
        _init_particles(70)

    h_col = t["head"]
    b_col = t["body"]
    f_col = t["food"]

    for p in _particles:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["life"] -= 1
        if p["life"] <= 0:
            p["x"] = random.randint(0, SCREEN_W)
            p["y"] = SCREEN_H + 5
            p["vy"] = random.uniform(-0.6, -1.8)
            p["vx"] = random.uniform(-0.3, 0.3)
            p["life"] = p["max_life"]

        ratio = p["life"] / p["max_life"]
        if ratio > 0.7:
            cr, cg, cb = min(255,f_col[0]+40), min(255,f_col[1]+40), min(255,f_col[2]+40)
        elif ratio > 0.4:
            cr, cg, cb = h_col
        else:
            cr, cg, cb = b_col
        alpha = max(0, min(255, int(ratio * 180)))
        sz = max(1, int(p["size"]))
        s = pygame.Surface((sz * 2 + 1, sz * 2 + 1), pygame.SRCALPHA)
        pygame.draw.circle(s, (cr, cg, cb, alpha), (sz, sz), sz)
        surf.blit(s, (int(p["x"]) - sz, int(p["y"]) - sz))

    glow = pygame.Surface((SCREEN_W, 80), pygame.SRCALPHA)
    for i in range(80):
        a = int((1 - i / 80) * 55)
        pygame.draw.line(glow, (*t["head"], a), (0, 79 - i), (SCREEN_W, 79 - i))
    surf.blit(glow, (0, SCREEN_H - 80))


def draw_dragon_emblem(surf, cx, cy, size=44, tick=0):
    t = get_ui_theme()
    pulse = int(math.sin(tick * 0.05) * 3)
    r = size + pulse
    head_c = t["head"]
    body_c = t["body"]
    bonus_c = t["bonus"]

    for i in range(4, 0, -1):
        s = pygame.Surface((r * 2 + i * 6, r * 2 + i * 6), pygame.SRCALPHA)
        pygame.draw.circle(s, (*head_c, 18), (r + i * 3, r + i * 3), r + i * 3)
        surf.blit(s, (cx - r - i * 3, cy - r - i * 3))

    pygame.draw.circle(surf, body_c, (cx, cy), r)
    pygame.draw.circle(surf, head_c, (cx, cy), r - 4)
    pygame.draw.circle(surf, t["food"], (cx, cy), r, 3)

    pygame.draw.polygon(surf, bonus_c, [
        (cx - r // 2, cy - r + 4),
        (cx - r // 4, cy - r - size // 2),
        (cx - r * 3 // 4, cy - r // 2),
    ])
    pygame.draw.polygon(surf, bonus_c, [
        (cx + r // 2, cy - r + 4),
        (cx + r // 4, cy - r - size // 2),
        (cx + r * 3 // 4, cy - r // 2),
    ])

    eye_glow = int(abs(math.sin(tick * 0.07)) * 40 + 180)
    food = t["food"]
    pygame.draw.circle(surf, (min(255,food[0]), min(255,eye_glow), food[2]),
                       (cx + r // 3, cy - r // 5), r // 4)
    pygame.draw.circle(surf, BLACK, (cx + r // 3, cy - r // 5), r // 8)

    if tick % 40 < 24:
        flame_len = int(abs(math.sin(tick * 0.15)) * 20 + 10)
        for fi in range(flame_len):
            fa = int(200 * (1 - fi / flame_len))
            fc = (*head_c, fa)
            fs = pygame.Surface((8, 8), pygame.SRCALPHA)
            rad = max(1, 4 - fi // 5)
            pygame.draw.circle(fs, fc, (4, 4), rad)
            surf.blit(fs, (cx + r + fi * 3, cy + r // 4 - 4))
