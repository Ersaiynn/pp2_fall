"""Player, road objects, and the rules for a single race."""

import math
import random

import pygame

from persistence import BASE_DIR, CAR_COLORS


WIDTH, HEIGHT = 400, 600
FPS = 60
ROAD_LEFT, ROAD_RIGHT = 41, 357
LANES = (88, 205, 317)
FINISH_DISTANCE = 1500
CHECKPOINT_DISTANCE = 250
COINS_PER_SPEED_INCREASE = 5
COIN_COLORS = {1: (205, 127, 50), 2: (192, 192, 192), 3: (255, 215, 0)}
SPAWN_INTERVALS = {"Easy": (2.4, 3.3), "Normal": (1.7, 2.5), "Hard": (1.15, 1.75)}
HAZARDS = {"Barrier": (180, 49, 36), "Oil": (49, 43, 74), "Pothole": (88, 57, 38)}
ROAD_EVENTS = {
    "Moving barrier": (155, 78, 17),
    "Speed bump": (114, 80, 14),
    "Boost strip": (13, 100, 108),
}
OBSTACLE_COLORS = HAZARDS | ROAD_EVENTS
POWER_COLORS = {"Nitro": (55, 235, 213), "Shield": (139, 184, 255), "Repair": (163, 239, 133)}


class Assets:
    def __init__(self):
        folder = BASE_DIR / "assets"
        self.road = pygame.image.load(str(folder / "AnimatedStreet.png")).convert()
        self.enemy = pygame.image.load(str(folder / "Enemy.png")).convert_alpha()
        self.label_font = pygame.font.Font(None, 20)
        original = pygame.image.load(str(folder / "Player.png")).convert_alpha()
        self.cars = {"Original": original}
        gray = pygame.transform.grayscale(original)
        for name, color in CAR_COLORS.items():
            if color is not None:
                car = gray.copy()
                car.fill(color, special_flags=pygame.BLEND_RGB_MULT)
                self.cars[name] = car

        self.crash_sound = None
        self.music = None
        if pygame.mixer.get_init():
            self.crash_sound = pygame.mixer.Sound(str(folder / "crash.wav"))
            self.music = pygame.mixer.Sound(str(folder / "background.wav"))
            self.music.set_volume(0.22)


class Player:
    def __init__(self, image):
        self.image = image
        self.rect = self.image.get_rect(center=(160, 508))
        self.x = float(self.rect.centerx)

    def move(self, direction, multiplier, dt):
        self.x += direction * 5 * FPS * multiplier * dt
        half_width = self.rect.width // 2
        self.x = max(ROAD_LEFT + half_width, min(ROAD_RIGHT - half_width, self.x))
        self.rect.centerx = round(self.x)


class RoadObject:
    def __init__(self, image, lane):
        self.image = image
        self.lane = lane
        self.rect = self.image.get_rect(midbottom=(lane, -12))
        self.y = float(self.rect.y)

    def move(self, speed, dt):
        self.y += speed * FPS * dt
        self.rect.y = round(self.y)


class Enemy(RoadObject):
    kind = "Traffic"


class Coin(RoadObject):
    def __init__(self):
        image = pygame.Surface((20, 20), pygame.SRCALPHA)
        super().__init__(image, 0)
        self.reset()

    def reset(self):
        # Practice 11 gives the three weights equal probability.
        self.weight = random.randint(1, 3)
        self.image.fill((0, 0, 0, 0))
        pygame.draw.circle(self.image, (74, 53, 39), (10, 10), 10)
        pygame.draw.circle(self.image, COIN_COLORS[self.weight], (10, 10), 8)
        self.rect.center = (random.randint(ROAD_LEFT + 18, ROAD_RIGHT - 18), -20)
        self.y = float(self.rect.y)


def road_label(font, text, background, foreground=(255, 255, 255)):
    image = pygame.Surface((66, 28))
    image.fill(background)
    label = font.render(text, True, foreground)
    image.blit(label, label.get_rect(center=image.get_rect().center))
    return image


class Obstacle(RoadObject):
    def __init__(self, lane, kind, font):
        labels = {"Moving barrier": "Moving", "Speed bump": "Bump", "Boost strip": "Boost"}
        image = road_label(font, labels.get(kind, kind), OBSTACLE_COLORS[kind])
        super().__init__(image, lane)
        self.kind = kind
        self.age = 0.0

    def move(self, speed, dt):
        super().move(speed, dt)
        if self.kind == "Moving barrier":
            self.age += dt
            self.rect.centerx = self.lane + round(14 * math.sin(self.age * 5))


class PowerUp(RoadObject):
    def __init__(self, lane, kind, font):
        image = road_label(font, kind, POWER_COLORS[kind], (14, 25, 38))
        super().__init__(image, lane)
        self.kind = kind
        self.time_left = 5.0

    def move(self, speed, dt):
        super().move(speed, dt)
        self.time_left -= dt


class Race:
    def __init__(self, assets, settings, name):
        self.assets = assets
        self.name = name
        self.difficulty = settings["difficulty"]
        self.player = Player(assets.cars[settings["car_color"]])
        self.coin = Coin()
        self.road_objects = []
        self.power_up = None
        self.traffic_speed = 5
        self.coins = 0
        self.coin_value = 0
        self.power_bonus = 0
        self.distance = 0.0
        self.road_offset = 0.0
        self.elapsed = 0.0
        self.active_power = None
        self.nitro_until = self.slow_until = self.boost_until = 0.0
        self.notice = ""
        self.notice_until = 0.0
        self.next_traffic = 0.45
        self.next_obstacle = 1.3
        self.next_event = 4.0
        self.next_power = 2.5
        self.result = None

    @property
    def score(self):
        return int(self.distance) + 10 * self.coin_value + self.power_bonus

    @property
    def checkpoint(self):
        return int(self.distance // CHECKPOINT_DISTANCE)

    @property
    def speed(self):
        speed = self.traffic_speed
        if self.active_power == "Nitro":
            speed *= 1.5
        if self.elapsed < self.boost_until:
            speed *= 1.25
        if self.elapsed < self.slow_until:
            speed *= 0.6
        return speed

    def spawn_intervals(self):
        traffic, obstacle = SPAWN_INTERVALS[self.difficulty]
        return max(0.45, traffic - 0.16 * self.checkpoint), max(0.65, obstacle - 0.23 * self.checkpoint)

    def occupied_spawn_lanes(self):
        # Road objects share a vertical speed. Reserving a lane across this
        # band prevents a row of obstacles from blocking all three lanes.
        return {obj.lane for obj in self.road_objects if obj.rect.top < 150}

    def spawn(self, kind):
        occupied = self.occupied_spawn_lanes()
        if len(occupied) >= len(LANES) - 1:
            return False
        if self.power_up is not None and self.power_up.rect.top < 150:
            occupied.add(self.power_up.lane)
        available = [lane for lane in LANES if lane not in occupied]
        if not available:
            return False
        lane = random.choice(available)
        if kind == "Traffic":
            obj = Enemy(self.assets.enemy, lane)
        else:
            obj = Obstacle(lane, kind, self.assets.label_font)
        if obj.rect.colliderect(self.player.rect):
            return False
        self.road_objects.append(obj)
        return True

    def spawn_due_objects(self):
        traffic, obstacle = self.spawn_intervals()
        if self.elapsed >= self.next_traffic:
            self.next_traffic = self.elapsed + (traffic if self.spawn("Traffic") else 0.18)
        if self.elapsed >= self.next_obstacle:
            spawned = self.spawn(random.choice(tuple(HAZARDS)))
            self.next_obstacle = self.elapsed + (obstacle if spawned else 0.18)
        if self.elapsed >= self.next_event:
            spawned = self.spawn(random.choice(tuple(ROAD_EVENTS)))
            self.next_event = self.elapsed + (random.uniform(4, 7) if spawned else 0.25)
        if self.elapsed >= self.next_power and self.power_up is None:
            occupied = self.occupied_spawn_lanes()
            lane = random.choice([lane for lane in LANES if lane not in occupied])
            kind = random.choice(tuple(POWER_COLORS))
            self.power_up = PowerUp(lane, kind, self.assets.label_font)
            self.next_power = self.elapsed + random.uniform(5, 8)

    def show_notice(self, text):
        self.notice = text
        self.notice_until = self.elapsed + 1.8

    def activate_power_up(self, kind):
        self.power_bonus += 25
        if kind == "Nitro":
            self.active_power = "Nitro"
            self.nitro_until = self.elapsed + 4.0
            self.show_notice("Nitro collected")
        elif kind == "Shield":
            self.active_power = "Shield"
            self.show_notice("Shield collected")
        elif kind == "Repair":
            obstacles_ahead = [
                obj for obj in self.road_objects
                if isinstance(obj, Obstacle) and obj.kind != "Boost strip"
                and obj.rect.top <= self.player.rect.centery
            ]
            if obstacles_ahead:
                self.road_objects.remove(max(obstacles_ahead, key=lambda obj: obj.rect.centery))
                self.show_notice("Repair cleared a hazard")
            elif self.elapsed < self.slow_until:
                self.slow_until = self.elapsed
                self.show_notice("Repair cleared slowdown")
            else:
                self.show_notice("Repair collected")

    def collect_coin(self):
        self.coins += 1
        self.coin_value += self.coin.weight
        if self.coins % COINS_PER_SPEED_INCREASE == 0:
            self.traffic_speed += 2
        self.coin.reset()

    def handle_collision(self, obj):
        if obj.kind in ("Oil", "Speed bump"):
            self.slow_until = self.elapsed + 2.0
            self.show_notice(f"{obj.kind} slowdown")
        elif obj.kind == "Boost strip":
            self.boost_until = self.elapsed + 2.0
            self.show_notice("Boost strip")
        elif self.active_power == "Shield":
            self.active_power = None
            self.show_notice("Shield absorbed a crash")
        else:
            self.result = "Crashed"
        self.road_objects.remove(obj)

    def update(self, dt, direction):
        if self.result is not None:
            return
        self.elapsed += dt
        if self.active_power == "Nitro" and self.elapsed >= self.nitro_until:
            self.active_power = None

        speed = self.speed
        self.player.move(direction, speed / self.traffic_speed, dt)
        self.road_offset = (self.road_offset + speed * FPS * dt) % HEIGHT
        previous_checkpoint = self.checkpoint
        self.distance = min(FINISH_DISTANCE, self.distance + speed * 5 * dt)
        if self.checkpoint > previous_checkpoint and self.distance < FINISH_DISTANCE:
            self.show_notice(f"Checkpoint {self.checkpoint} reached")

        # Coins drift at the original 5 pixels per frame at 60 FPS.
        self.coin.move(5, dt)
        if self.coin.rect.colliderect(self.player.rect):
            self.collect_coin()
        elif self.coin.rect.top > HEIGHT:
            self.coin.reset()

        self.spawn_due_objects()
        if self.power_up is not None:
            self.power_up.move(speed, dt)
            if self.power_up.time_left <= 0 or self.power_up.rect.top > HEIGHT:
                self.power_up = None
            elif self.power_up.rect.colliderect(self.player.rect):
                self.activate_power_up(self.power_up.kind)
                self.power_up = None

        for obj in self.road_objects[:]:
            obj.move(speed, dt)
            if obj.rect.top > HEIGHT:
                self.road_objects.remove(obj)
            elif self.player.rect.colliderect(obj.rect):
                self.handle_collision(obj)
                if self.result:
                    return

        if self.distance >= FINISH_DISTANCE:
            self.result = "Finished"

    def draw(self, surface):
        offset = int(self.road_offset)
        surface.blit(self.assets.road, (0, offset - HEIGHT))
        surface.blit(self.assets.road, (0, offset))

        if self.checkpoint < FINISH_DISTANCE // CHECKPOINT_DISTANCE:
            next_mark = (self.checkpoint + 1) * CHECKPOINT_DISTANCE
            # Convert the remaining meters to pixels with the movement ratio.
            y = self.player.rect.centery - round((next_mark - self.distance) * FPS / 5)
            if 0 <= y < HEIGHT:
                pygame.draw.line(surface, (30, 87, 116), (ROAD_LEFT, y), (ROAD_RIGHT, y), 5)

        for obj in self.road_objects:
            surface.blit(obj.image, obj.rect)
        surface.blit(self.coin.image, self.coin.rect)
        if self.power_up is not None:
            surface.blit(self.power_up.image, self.power_up.rect)
        if self.active_power == "Shield":
            pygame.draw.ellipse(surface, POWER_COLORS["Shield"], self.player.rect.inflate(12, 10), 2)
        surface.blit(self.player.image, self.player.rect)
