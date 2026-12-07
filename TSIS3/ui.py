"""Draw the menus and the race HUD."""

import math

import pygame

from racer import CHECKPOINT_DISTANCE, FINISH_DISTANCE, POWER_COLORS


INK = (14, 24, 37)
PANEL = (33, 49, 68)
WHITE = (238, 243, 250)
MUTED = (169, 184, 202)
ACCENT = (100, 240, 212)
ALERT = (255, 154, 141)

BUTTON_ROWS = {
    "menu": [("name", "Play", 288), ("leaderboard", "Leaderboard", 345),
             ("settings", "Settings", 402), ("quit", "Quit", 459)],
    "settings": [("sound", "Sound", 228), ("car_color", "Car color", 293),
                 ("difficulty", "Difficulty", 358), ("menu", "Back", 518)],
    "name": [("start", "Start race", 328), ("menu", "Back", 389)],
    "leaderboard": [("menu", "Back", 518)],
    "result": [("retry", "Retry", 386), ("menu", "Main menu", 447)],
}


class Button:
    def __init__(self, action, label, y):
        self.action = action
        self.label = label
        self.rect = pygame.Rect(32, y, 336, 45)


class Interface:
    def __init__(self, surface, assets):
        self.surface = surface
        self.assets = assets
        self.fonts = {
            size: pygame.font.SysFont("Verdana", size, bold=size >= 26)
            for size in (12, 14, 16, 18, 22, 28, 46)
        }

    def text(self, value, size, x, y, color=WHITE, anchor="topleft", max_width=None):
        font = self.fonts[size]
        if max_width is not None and font.size(value)[0] > max_width:
            while value and font.size(value + "…")[0] > max_width:
                value = value[:-1]
            value += "…"
        image = font.render(value, True, color)
        rect = image.get_rect()
        setattr(rect, anchor, (x, y))
        self.surface.blit(image, rect)

    def buttons(self, page, settings):
        values = {**settings, "sound": "On" if settings["sound"] else "Off"}
        return [
            Button(action, f"{label}   {values[action]}" if action in values else label, y)
            for action, label, y in BUTTON_ROWS.get(page, [])
        ]

    def draw_buttons(self, buttons, selected):
        mouse = pygame.mouse.get_pos()
        for index, button in enumerate(buttons):
            active = index == selected or button.rect.collidepoint(mouse)
            pygame.draw.rect(self.surface, ACCENT if active else PANEL, button.rect)
            self.text(button.label, 16, button.rect.x + 14, button.rect.centery,
                      INK if active else WHITE, "midleft")

    def page_title(self, title):
        self.surface.fill(INK)
        self.text(title, 28, 32, 44)

    def menu(self, color):
        self.surface.fill(INK)
        self.text("Racer", 46, 200, 59, anchor="midtop")
        self.text("TSIS 3", 16, 200, 123, ACCENT, "midtop")
        car = self.assets.cars[color]
        self.surface.blit(car, car.get_rect(center=(200, 207)))

    def name_entry(self, name, error):
        self.page_title("Driver name")
        self.text("Enter your name for the leaderboard.", 14, 32, 125, MUTED)
        pygame.draw.rect(self.surface, PANEL, (32, 158, 336, 60))
        self.text(name or "Your name", 18, 46, 188, WHITE if name else MUTED, "midleft", 306)
        if error:
            self.text("Enter a name to start the race.", 14, 32, 231, ALERT)
        self.text("Steer with the arrow keys or A / D", 14, 32, 274, MUTED)

    def settings(self, settings):
        self.page_title("Settings")
        self.text("Car preview", 16, 44, 153)
        car = self.assets.cars[settings["car_color"]]
        self.surface.blit(car, car.get_rect(center=(287, 157)))
        self.text("Click an option or press Enter to change it.", 12, 32, 423, MUTED)

    def leaderboard(self, entries):
        self.page_title("Leaderboard")
        pygame.draw.rect(self.surface, PANEL, (24, 115, 352, 388))
        self.text("Rank", 12, 36, 132, MUTED)
        self.text("Driver", 12, 82, 132, MUTED)
        self.text("Score", 12, 279, 132, MUTED, "topright")
        self.text("Distance", 12, 363, 132, MUTED, "topright")
        if not entries:
            self.text("No scores yet", 16, 200, 278, MUTED, "center")
        for index, entry in enumerate(entries, start=1):
            y = 137 + 32 * index
            self.text(str(index), 14, 39, y, MUTED)
            self.text(entry["name"], 14, 82, y, max_width=125)
            self.text(str(entry["score"]), 14, 279, y, WHITE, "topright", 66)
            self.text(f'{entry["distance"]} m', 14, 363, y, WHITE, "topright", 78)

    def result(self, race):
        self.page_title("Race finished" if race.result == "Finished" else "Game over")
        self.text(race.name, 16, 32, 118, MUTED, max_width=336)
        lines = [
            f"Score   {race.score}",
            f"Distance   {int(race.distance):,} / {FINISH_DISTANCE:,} m",
            f"Coins   {race.coins}  (value {race.coin_value})",
            f"Power-up points   {race.power_bonus}",
        ]
        for index, line in enumerate(lines):
            self.text(line, 18, 32, 163 + index * 39)

    def hud(self, race):
        pygame.draw.rect(self.surface, INK, (12, 10, 376, 103))
        self.text(f"Score {race.score}", 14, 24, 21)
        self.text(f"Speed {race.speed:.1f}", 14, 375, 21, WHITE, "topright")
        self.text(f"Coins {race.coins}   Value {race.coin_value}", 14, 24, 46)
        self.text(f"{int(race.distance):,} m driven", 12, 24, 72, MUTED)
        remaining = math.ceil(FINISH_DISTANCE - race.distance)
        self.text(f"{remaining:,} m to finish", 12, 375, 72, MUTED, "topright")
        pygame.draw.rect(self.surface, PANEL, (24, 96, 352, 6))
        fill = round(352 * race.distance / FINISH_DISTANCE)
        if fill:
            pygame.draw.rect(self.surface, ACCENT, (24, 96, fill, 6))
        for mark in range(CHECKPOINT_DISTANCE, FINISH_DISTANCE, CHECKPOINT_DISTANCE):
            x = 24 + round(352 * mark / FINISH_DISTANCE)
            pygame.draw.line(self.surface, INK, (x, 96), (x, 101))

        pygame.draw.rect(self.surface, INK, (12, 562, 376, 30))
        power_text = "Power-up: —"
        if race.active_power == "Nitro":
            power_text = f"Nitro  {max(0, race.nitro_until - race.elapsed):.1f}s"
        elif race.active_power == "Shield":
            power_text = "Shield  1 hit"
        color = POWER_COLORS.get(race.active_power, MUTED)
        self.text(power_text, 14, 24, 577, color, "midleft")
        if race.elapsed < race.notice_until:
            self.text(race.notice, 12, 375, 577, WHITE, "midright", 220)
