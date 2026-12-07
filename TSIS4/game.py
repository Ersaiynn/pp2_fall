"""Snake gameplay. Coordinates and scoring follow Practice 11."""
import random
from collections import deque
import pygame
from config import (WIDTH, HEIGHT, HUD_HEIGHT, GRID, CELLS, CELL_SET,
                    DIRECTIONS, FOOD_COLORS, POWER_COLORS, FOOD_LIFETIME,
                    POWER_LIFETIME, EFFECT_TIME)


class Game:
    def __init__(self, username, best, settings, sounds):
        self.username = username
        self.best = best
        self.settings = settings
        self.sounds = sounds
        self.snake = [(90, 360), (90, 390), (90, 420)]
        self.direction = (0, -GRID)
        self.next_direction = self.direction
        self.score = 0
        self.level = 1
        self.speed = 5
        self.food = None
        self.food_weight = 10
        self.food_timer = 0
        self.poison = None
        self.power = None
        self.power_kind = None
        self.power_timer = 0
        self.active_power = None
        self.effect_until = 0
        self.obstacles = set()
        self.finished = False
        self.reason = ""
        now = pygame.time.get_ticks()
        self.next_move = now + 200
        self.next_poison = now + random.randint(2500, 4500)
        self.next_power = now + 3000
        self.make_food(now)

    def sound(self, name):
        if self.settings["sound"] and self.sounds.get(name):
            self.sounds[name].play()

    def free_position(self):
        occupied = set(self.snake) | self.obstacles | {self.food, self.poison, self.power}
        free = [cell for cell in CELLS if cell not in occupied]
        return random.choice(free) if free else None

    def make_food(self, now):
        self.food = None
        self.food = self.free_position()
        self.food_weight = random.choice([10, 20, 30])
        self.food_timer = now
        if self.food is None:
            self.end("Arena completed")

    def reachable(self, blocks):
        # Flood fill: find cells reachable from the head without hitting body or walls.
        head = self.snake[0]
        blocked = set(self.snake[1:]) | blocks
        seen = {head}
        queue = deque([head])
        while queue:
            x, y = queue.popleft()
            for dx, dy in DIRECTIONS:
                cell = (x + dx, y + dy)
                if cell in CELL_SET and cell not in blocked and cell not in seen:
                    seen.add(cell)
                    queue.append(cell)
        return seen

    def place_obstacles(self):
        # Regenerate blocks each level; never cover snake or an item.
        self.obstacles.clear()
        if self.level < 3:
            return
        head = self.snake[0]
        protected = set(self.snake) | {self.food, self.poison, self.power}
        # Leave the immediate neighborhood of the head clear.
        protected.update(cell for cell in CELLS if abs(cell[0]-head[0]) + abs(cell[1]-head[1]) <= 2 * GRID)
        candidates = [cell for cell in CELLS if cell not in protected]
        random.shuffle(candidates)
        target = min(5 + (self.level - 3) * 2, 30)
        baseline = self.reachable(set())
        for cell in candidates:
            trial = self.obstacles | {cell}
            # Do not disconnect any previously reachable open cell.
            if self.reachable(trial) == baseline - trial:
                self.obstacles = trial
            if len(self.obstacles) >= target:
                break

    def turn(self, direction):
        # Compare with last actual move to prevent rapid keypress reversal.
        if direction != (-self.direction[0], -self.direction[1]):
            self.next_direction = direction

    def current_speed(self):
        if self.active_power == "Boost":
            return self.speed * 1.5
        if self.active_power == "Slow":
            return max(2, self.speed * 0.5)
        return self.speed

    def end(self, reason):
        if not self.finished:
            self.finished = True
            self.reason = reason
            self.sound("crash")

    def collision(self, cell):
        if cell not in CELL_SET:
            return "Wall collision"
        if cell in self.obstacles:
            return "Obstacle collision"
        # Tail leaves its cell on a non-growing move.
        body = self.snake if cell == self.food else self.snake[:-1]
        if cell in body:
            return "Self collision"
        return None

    def shield_escape(self, head, attempted):
        # Wall shield wraps to the opposite edge when it is safe.
        if attempted not in CELL_SET:
            wrapped = (attempted[0] % WIDTH, attempted[1] % HEIGHT)
            if self.collision(wrapped) is None:
                return wrapped
        # Self collision or blocked wrap: automatically turn to a safe neighbor.
        for dx, dy in DIRECTIONS:
            candidate = (head[0] + dx, head[1] + dy)
            if self.collision(candidate) is None:
                self.direction = self.next_direction = (dx, dy)
                return candidate
        # If surrounded, ignore this one move. The next collision is fatal.
        return None

    def move_snake(self, now):
        self.direction = self.next_direction
        head = self.snake[0]
        new_pos = (head[0] + self.direction[0], head[1] + self.direction[1])
        hit = self.collision(new_pos)
        if hit:
            if self.active_power == "Shield" and hit != "Obstacle collision":
                self.active_power = None
                new_pos = self.shield_escape(head, new_pos)
                if new_pos is None:
                    return
            else:
                self.end(hit)
                return

        self.snake.insert(0, new_pos)
        if new_pos == self.food:
            self.score += self.food_weight
            old_level = self.level
            # Keep the original Practice 11 scoring / level formula.
            self.level = self.score // 40 + 1
            self.speed = 5 + (self.level - 1) * 2
            self.sound("eat")
            self.make_food(now)
            if self.level != old_level:
                self.place_obstacles()
        else:
            self.snake.pop()

        if new_pos == self.poison:
            self.poison = None
            self.next_poison = now + random.randint(3500, 6500)
            self.snake = self.snake[:-2]
            self.sound("crash")
            if len(self.snake) <= 1:
                self.end("Poison: snake too short")
                return

        if new_pos == self.power:
            self.active_power = self.power_kind
            self.effect_until = now + EFFECT_TIME if self.active_power != "Shield" else 0
            self.power = None
            self.next_power = now + 4000
            self.sound("eat")

    def update(self, now):
        if self.finished:
            return
        if self.active_power in ("Boost", "Slow") and now >= self.effect_until:
            self.active_power = None
        if now - self.food_timer >= FOOD_LIFETIME:
            self.make_food(now)
        if self.finished:
            return
        if self.poison is None and now >= self.next_poison:
            self.poison = self.free_position()
        if self.power is not None and now - self.power_timer >= POWER_LIFETIME:
            self.power = None
            self.next_power = now + 2000
        if self.power is None and now >= self.next_power:
            self.power = self.free_position()
            self.power_kind = random.choice(list(POWER_COLORS))
            self.power_timer = now
        if now >= self.next_move:
            self.move_snake(now)
            self.next_move = now + 1000 / self.current_speed()

    def draw(self, screen, font, small, now):
        def text(message, x, y, used_font=small, color=(230, 235, 240)):
            screen.blit(used_font.render(message, True, color), (x, y))

        def block(cell, color, inset=2):
            x, y = cell
            pygame.draw.rect(screen, color, (x + inset, y + HUD_HEIGHT + inset, GRID - inset*2, GRID - inset*2), border_radius=4)

        screen.fill((16, 24, 33))
        if self.settings["grid"]:
            for x in range(0, WIDTH, GRID):
                pygame.draw.line(screen, (36, 46, 56), (x, HUD_HEIGHT), (x, HEIGHT+HUD_HEIGHT))
            for y in range(0, HEIGHT, GRID):
                pygame.draw.line(screen, (36, 46, 56), (0, y+HUD_HEIGHT), (WIDTH, y+HUD_HEIGHT))
        for cell in self.obstacles:
            block(cell, (115, 125, 140))
        if self.food is not None:
            block(self.food, FOOD_COLORS[self.food_weight])
            text(str(self.food_weight), self.food[0]+4, self.food[1]+HUD_HEIGHT+6, small, (20, 20, 20))
        if self.poison is not None:
            block(self.poison, (125, 20, 35))
            text("X", self.poison[0]+9, self.poison[1]+HUD_HEIGHT+6)
        if self.power is not None:
            block(self.power, POWER_COLORS[self.power_kind])
            text("H" if self.power_kind == "Shield" else self.power_kind[0], self.power[0]+9, self.power[1]+HUD_HEIGHT+6, small, (20, 20, 20))
        for segment in self.snake:
            block(segment, self.settings["snake_color"])
        if self.snake:
            x, y = self.snake[0]
            pygame.draw.rect(screen, (240, 250, 255), (x+1, y+HUD_HEIGHT+1, GRID-2, GRID-2), 2, border_radius=4)
        pygame.draw.rect(screen, (27, 38, 52), (0, 0, WIDTH, HUD_HEIGHT))
        text(f"Score: {self.score}     Level: {self.level}     Best: {max(self.best, self.score)}", 14, 7, font)
        text(f"Speed: {self.current_speed():.1f}", 690, 10)
        remaining = max(0, FOOD_LIFETIME - (now - self.food_timer)) / 1000
        effect = self.active_power or "None"
        if self.active_power in ("Boost", "Slow"):
            effect += f" {max(0, self.effect_until-now)/1000:.1f}s"
        elif self.active_power == "Shield":
            effect += " (1 hit)"
        text(f"Food: {remaining:.1f}s    Power: {effect}", 14, 38)
        text("X poison | B boost | S slow | H shield", 490, 38)
