import pygame

SCREEN_W = 960
SCREEN_H = 720
FPS = 60
TITLE = "Dragon"

CELL = 28
COLS = 24
ROWS = 20
GRID_X = (SCREEN_W - COLS * CELL) // 2
GRID_Y = 85

BLACK      = (0, 0, 0)
WHITE      = (255, 255, 255)
BG_DARK    = (12, 6, 6)
PANEL_COL  = (30, 14, 10)
BORDER_COL = (180, 60, 10)
ACCENT     = (220, 80, 20)
ACCENT2    = (255, 180, 0)
RED        = (220, 50, 50)
GRAY       = (110, 90, 80)
LIGHT_GRAY = (210, 190, 170)
GOLD       = (255, 200, 50)
SILVER     = (180, 170, 160)
BRONZE     = (180, 110, 50)
EMBER      = (255, 120, 20)
LAVA       = (200, 40, 0)

THEMES = {
    "lava": {
        "bg":    (18, 6, 2),
        "grid":  (35, 14, 6),
        "head":  (255, 100, 10),
        "body":  (200, 50, 5),
        "tail":  (120, 20, 2),
        "food":  (255, 220, 50),
        "bonus": (0, 220, 255),
        "wall":  (80, 35, 10),
        "name":  "Лава",
    },
    "castle": {
        "bg":    (10, 10, 18),
        "grid":  (20, 20, 32),
        "head":  (180, 80, 255),
        "body":  (120, 40, 200),
        "tail":  (60, 15, 120),
        "food":  (255, 80, 80),
        "bonus": (255, 220, 0),
        "wall":  (55, 50, 70),
        "name":  "Замок",
    },
    "volcano": {
        "bg":    (20, 8, 2),
        "grid":  (40, 16, 4),
        "head":  (255, 140, 0),
        "body":  (200, 80, 0),
        "tail":  (140, 40, 0),
        "food":  (0, 230, 180),
        "bonus": (255, 255, 100),
        "wall":  (90, 40, 10),
        "name":  "Вулкан",
    },
    "abyss": {
        "bg":    (4, 4, 14),
        "grid":  (10, 10, 24),
        "head":  (60, 220, 200),
        "body":  (30, 160, 140),
        "tail":  (10, 80, 70),
        "food":  (255, 80, 160),
        "bonus": (255, 220, 0),
        "wall":  (30, 30, 60),
        "name":  "Бездна",
    },
}

SPEEDS = {
    "slow":   14,
    "normal": 9,
    "fast":   5,
    "insane": 3,
}

SPEED_NAMES = {
    "slow":   "Медленно",
    "normal": "Нормально",
    "fast":   "Быстро",
    "insane": "Безумие",
}

LEVELS = [
    {"num": 1, "walls": "none",   "speed_add": 0, "mult": 1.0, "invincible": True,
     "name": "Пещера дракона",    "desc": "Нельзя проиграть, wrap-around", "icon": "🐉"},
    {"num": 2, "walls": "border", "speed_add": 0, "mult": 1.2, "invincible": False,
     "name": "Крепостные стены",  "desc": "Стены по периметру",            "icon": "🏰"},
    {"num": 3, "walls": "cross",  "speed_add": 1, "mult": 1.5, "invincible": False,
     "name": "Огненный крест",    "desc": "Крест из лавовых стен",         "icon": "🔥"},
    {"num": 4, "walls": "maze",   "speed_add": 1, "mult": 2.0, "invincible": False,
     "name": "Лабиринт теней",    "desc": "Лабиринт из стен",              "icon": "🌑"},
    {"num": 5, "walls": "chaos",  "speed_add": 2, "mult": 3.0, "invincible": False,
     "name": "Хаос бездны",       "desc": "Случайные стены, макс скорость","icon": "💀"},
]
