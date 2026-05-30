import random
from constants import COLS, ROWS, LEVELS, SPEEDS


def generate_walls(pattern: str) -> set:
    walls = set()
    if pattern == "none":
        pass

    elif pattern == "border":
        for x in range(COLS):
            walls.add((x, 0))
            walls.add((x, ROWS - 1))
        for y in range(ROWS):
            walls.add((0, y))
            walls.add((COLS - 1, y))

    elif pattern == "cross":
        mx, my = COLS // 2, ROWS // 2
        for x in range(COLS):
            if abs(x - mx) > 2:
                walls.add((x, my))
        for y in range(ROWS):
            if abs(y - my) > 2:
                walls.add((mx, y))

    elif pattern == "maze":
        for x in range(1, COLS - 1):
            if x != COLS - 3:
                walls.add((x, ROWS // 4))
        for x in range(1, COLS - 1):
            if x != 2:
                walls.add((x, ROWS * 3 // 4))
        for y in range(ROWS // 4, ROWS * 3 // 4):
            if y != ROWS * 3 // 4 - 1:
                walls.add((COLS // 4, y))
        for y in range(ROWS // 4, ROWS * 3 // 4):
            if y != ROWS // 4 + 1:
                walls.add((COLS * 3 // 4, y))

    elif pattern == "chaos":
        rng = random.Random(1337)
        cx, cy = COLS // 2, ROWS // 2
        for _ in range(70):
            x = rng.randint(1, COLS - 2)
            y = rng.randint(1, ROWS - 2)
            if abs(x - cx) <= 3 and abs(y - cy) <= 2:
                continue
            walls.add((x, y))

    return walls


def _safe_start(walls: set) -> tuple[int, int]:
    cx, cy = COLS // 2, ROWS // 2
    for radius in range(0, 8):
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                x, y = cx + dx, cy + dy
                if 0 <= x < COLS and 0 <= y < ROWS:
                    cells = [(x - i, y) for i in range(5)]
                    if all(c not in walls and 0 <= c[0] < COLS and 0 <= c[1] < ROWS
                           for c in cells):
                        return x, y
    return cx, cy


class GameState:
    def __init__(self, level_idx: int, speed_key: str, username: str):
        self.level_cfg = LEVELS[level_idx]
        self.level_num = level_idx + 1
        self.username = username
        self.score = 0
        self.tick = 0
        self.alive = True
        self.paused = False

        base = SPEEDS[speed_key]
        self.ticks_per_move = max(2, base - self.level_cfg["speed_add"])

        self.walls = generate_walls(self.level_cfg["walls"])

        sx, sy = _safe_start(self.walls)
        self.snake = [(sx - i, sy) for i in range(4)]
        self.direction = (1, 0)
        self.next_dir = (1, 0)

        self.food = None
        self.bonus_food = None
        self.bonus_timer = 0
        self._place_food()

        self.mult = self.level_cfg["mult"]
        self.invincible = self.level_cfg.get("invincible", False)
        self.effects = []

    def _free_cells(self):
        occupied = set(self.snake) | self.walls
        if self.food:
            occupied.add(self.food)
        if self.bonus_food:
            occupied.add(self.bonus_food)
        return [(x, y) for x in range(COLS) for y in range(ROWS)
                if (x, y) not in occupied]

    def _place_food(self):
        free = self._free_cells()
        if free:
            self.food = random.choice(free)

    def _place_bonus(self):
        free = self._free_cells()
        if free and random.random() < 0.3:
            self.bonus_food = random.choice(free)
            self.bonus_timer = 150

    def set_direction(self, dx, dy):
        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.next_dir = (dx, dy)

    def update(self):
        if not self.alive or self.paused:
            return

        self.tick += 1

        if self.bonus_food:
            self.bonus_timer -= 1
            if self.bonus_timer <= 0:
                self.bonus_food = None

        if self.bonus_food is None and self.tick % 90 == 0:
            self._place_bonus()

        self.effects = [(x, y, t, c, ttl - 1)
                        for x, y, t, c, ttl in self.effects if ttl > 1]

        if self.tick % self.ticks_per_move != 0:
            return

        self.direction = self.next_dir
        hx, hy = self.snake[0]
        nx, ny = hx + self.direction[0], hy + self.direction[1]

        if self.level_cfg["walls"] == "none":
            nx %= COLS
            ny %= ROWS
        else:
            if nx < 0 or nx >= COLS or ny < 0 or ny >= ROWS:
                if not self.invincible:
                    self.alive = False
                    return
                nx %= COLS
                ny %= ROWS

        if (nx, ny) in self.walls and not self.invincible:
            self.alive = False
            return

        if (nx, ny) in self.snake[:-1] and not self.invincible:
            self.alive = False
            return

        self.snake.insert(0, (nx, ny))

        ate = False
        if (nx, ny) == self.food:
            pts = int(10 * self.mult)
            self.score += pts
            self.effects.append((nx, ny, f"+{pts}", (255, 200, 80), 40))
            self._place_food()
            self._place_bonus()
            ate = True

        if self.bonus_food and (nx, ny) == self.bonus_food:
            pts = int(30 * self.mult)
            self.score += pts
            self.effects.append((nx, ny, f"+{pts}!", (0, 220, 255), 50))
            self.bonus_food = None
            ate = True

        if not ate:
            self.snake.pop()

        eaten = len(self.snake) - 4
        if eaten > 0 and eaten % 5 == 0:
            self.ticks_per_move = max(2, self.ticks_per_move - 1)

    def get_final_score(self) -> int:
        return self.score
