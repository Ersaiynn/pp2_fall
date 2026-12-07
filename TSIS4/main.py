"""Run Snake TSIS 4: python main.py."""
import pygame
import psycopg2
import db
from config import (WIDTH, HEIGHT, HUD_HEIGHT, GRID, FPS, ASSETS,
                    COLORS, load_settings, save_settings)
from game import Game

BG = (16, 24, 33)
WHITE = (230, 235, 240)
ACCENT = (80, 220, 165)
TOTAL_HEIGHT = HEIGHT + HUD_HEIGHT


class Application:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, TOTAL_HEIGHT))
        pygame.display.set_caption("Snake | TSIS 4")
        self.clock = pygame.time.Clock()
        self.title = pygame.font.Font(None, 64)
        self.font = pygame.font.Font(None, 32)
        self.small = pygame.font.Font(None, 23)
        self.settings = load_settings()
        self.sounds = {}
        if pygame.mixer.get_init():
            for name in ("eat", "crash"):
                try:
                    self.sounds[name] = pygame.mixer.Sound(str(ASSETS / (name + ".wav")))
                except (pygame.error, OSError):
                    pass
        self.page = "menu"
        self.name = ""
        self.game = None
        self.rows = []
        self.message = ""
        self.db_ready = False
        self.buttons = []
        self.running = True
        self.connect_db()

    def connect_db(self):
        try:
            db.initialize()
            self.db_ready = True
            self.message = ""
        except (psycopg2.Error, OSError) as error:
            self.db_ready = False
            self.message = "Database unavailable. Check PostgreSQL and PG settings."
            print("Database error:", error)

    def start(self):
        username = self.name.strip()
        if not username:
            self.message = "Enter a username first."
            return
        self.message = ""
        if not self.db_ready:
            self.connect_db()
        best = 0
        if self.db_ready:
            try:
                best = db.personal_best(username)
            except psycopg2.Error as error:
                self.message = "Personal best unavailable: database error."
                print(error)
        self.game = Game(username, best, self.settings, self.sounds)
        self.page = "game"

    def finish(self):
        self.game.best = max(self.game.best, self.game.score)
        self.message = ""
        try:
            if not self.db_ready:
                self.connect_db()
            if self.db_ready:
                db.save_result(self.game.username, self.game.score, self.game.level)
                self.message = "Result saved to PostgreSQL."
            else:
                self.message = "Result NOT saved: database unavailable."
        except psycopg2.Error as error:
            self.message = "Result NOT saved: database error."
            print(error)
        self.page = "over"

    def leaderboard(self):
        self.rows = []
        self.message = ""
        if not self.db_ready:
            self.connect_db()
        if self.db_ready:
            try:
                self.rows = db.top_scores()
            except psycopg2.Error as error:
                self.message = "Could not load leaderboard."
                print(error)
        self.page = "leaderboard"

    def text(self, value, x, y, font=None, color=WHITE, center=False):
        image = (font or self.font).render(str(value), True, color)
        rect = image.get_rect(center=(x, y)) if center else image.get_rect(topleft=(x, y))
        self.screen.blit(image, rect)

    def button(self, label, y, action, x=300, width=300):
        rect = pygame.Rect(x, y, width, 46)
        color = (43, 105, 106) if rect.collidepoint(pygame.mouse.get_pos()) else (43, 57, 76)
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        self.text(label, rect.centerx, rect.centery, center=True)
        self.buttons.append((rect, action))

    def heading(self, title, subtitle=""):
        self.screen.fill(BG)
        self.text(title, WIDTH // 2, 65, self.title, ACCENT, True)
        if subtitle:
            self.text(subtitle, WIDTH // 2, 112, self.small, WHITE, True)

    def draw_menu(self):
        self.heading("SNAKE", "TSIS 4  |  PostgreSQL + Pygame")
        self.text("Username (type using keyboard):", 300, 153, self.small)
        pygame.draw.rect(self.screen, (43, 57, 76), (300, 180, 300, 48), border_radius=5)
        value = self.name + "|"
        while self.font.size(value)[0] > 275:
            value = value[1:]
        self.text(value, 312, 192)
        self.button("Play", 250, "play")
        self.button("Leaderboard", 310, "leaderboard")
        self.button("Settings", 370, "settings")
        self.button("Quit", 430, "quit")
        self.text("Arrow keys to move. Avoid walls, blocks and your body.", 450, 505, self.small, WHITE, True)
        self.text("Database: " + ("connected" if self.db_ready else "offline"), 450, 535, self.small, ACCENT if self.db_ready else (255, 160, 90), True)
        self.text(self.message, 450, 565, self.small, (255, 160, 90), True)

    def draw_settings(self):
        self.heading("SETTINGS", "Changes are saved immediately")
        self.button("Grid: " + ("ON" if self.settings["grid"] else "OFF"), 180, "grid")
        self.button("Sound: " + ("ON" if self.settings["sound"] else "OFF"), 240, "sound")
        self.button("Change snake color (preset)", 300, "color")
        for index, label in enumerate(("R", "G", "B")):
            x = 230 + index * 150
            self.text(f"{label}: {self.settings['snake_color'][index]}", x + 70, 372, self.small, WHITE, True)
            self.button("-", 392, f"rgb:{index}:-1", x, 65)
            self.button("+", 392, f"rgb:{index}:1", x + 75, 65)
        pygame.draw.rect(self.screen, self.settings["snake_color"], (398, 449, 104, 24), border_radius=6)
        self.button("Save & Back", 490, "menu")
        self.text(self.message, 450, 560, self.small, (255, 160, 90), True)

    def draw_over(self):
        game = self.game
        self.heading("GAME OVER", game.reason)
        self.text(f"Player: {game.username}", 450, 185, center=True)
        self.text(f"Final score: {game.score}", 450, 230, center=True)
        self.text(f"Level reached: {game.level}", 450, 275, center=True)
        self.text(f"Personal best: {game.best}", 450, 320, center=True)
        self.button("Retry", 380, "play")
        self.button("Main Menu", 440, "menu")
        self.text(self.message, 450, 520, self.small, WHITE, True)

    def draw_leaderboard(self):
        self.heading("LEADERBOARD", "Top 10 all-time scores")
        for label, x in (("Rank", 45), ("Username", 145), ("Score", 415), ("Level", 530), ("Date", 635)):
            self.text(label, x, 150, self.small, ACCENT)
        for i, row in enumerate(self.rows):
            username, score, level, date = row
            y = 183 + i * 34
            pygame.draw.rect(self.screen, (29, 40, 54), (35, y-3, 830, 30), border_radius=4)
            for value, x in ((i+1, 45), (username[:24], 145), (score, 415), (level, 530), (date.strftime("%Y-%m-%d %H:%M"), 635)):
                self.text(value, x, y+3, self.small)
        if not self.rows:
            self.text(self.message or "No saved games yet.", 450, 300, self.small, WHITE, True)
        self.button("Back", 565, "menu")

    def action(self, action):
        if action == "play":
            self.start()
        elif action == "leaderboard":
            self.leaderboard()
        elif action == "settings":
            self.page = "settings"
            self.message = ""
        elif action == "menu":
            self.page = "menu"
            self.message = ""
        elif action == "quit":
            self.running = False
        elif action in ("grid", "sound", "color") or action.startswith("rgb:"):
            if action == "color":
                color = self.settings["snake_color"]
                index = COLORS.index(color) if color in COLORS else -1
                self.settings["snake_color"] = COLORS[(index+1) % len(COLORS)]
            elif action.startswith("rgb:"):
                _, channel, change = action.split(":")
                color = self.settings["snake_color"].copy()
                index = int(channel)
                color[index] = max(0, min(255, color[index] + int(change)))
                self.settings["snake_color"] = color
            else:
                self.settings[action] = not self.settings[action]
            try:
                save_settings(self.settings)
                self.message = ""
            except OSError as error:
                self.message = "Could not save settings."
                print(error)

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action in self.buttons:
                if rect.collidepoint(event.pos):
                    self.action(action)
                    self.buttons.clear()
                    break
        elif event.type == pygame.KEYDOWN:
            if self.page == "game":
                directions = {pygame.K_RIGHT: (GRID, 0), pygame.K_LEFT: (-GRID, 0), pygame.K_UP: (0, -GRID), pygame.K_DOWN: (0, GRID)}
                if event.key in directions:
                    self.game.turn(directions[event.key])
                elif event.key == pygame.K_ESCAPE:
                    self.page = "menu"
            elif self.page == "menu":
                if event.key == pygame.K_RETURN:
                    self.start()
                elif event.key == pygame.K_BACKSPACE:
                    self.name = self.name[:-1]
                elif event.unicode.isprintable() and len(self.name) < 50:
                    self.name += event.unicode
            elif event.key == pygame.K_ESCAPE:
                self.page = "menu"
                self.message = ""

    def run(self):
        while self.running:
            for event in pygame.event.get():
                self.handle_event(event)
            self.buttons.clear()
            now = pygame.time.get_ticks()
            if self.page == "game":
                self.game.update(now)
                if self.game.finished:
                    self.finish()
            if self.page == "game":
                self.game.draw(self.screen, self.font, self.small, now)
            elif self.page == "menu":
                self.draw_menu()
            elif self.page == "settings":
                self.draw_settings()
            elif self.page == "leaderboard":
                self.draw_leaderboard()
            elif self.page == "over":
                self.draw_over()
            pygame.display.flip()
            self.clock.tick(FPS)


def main():
    pygame.init()
    try:
        Application().run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
