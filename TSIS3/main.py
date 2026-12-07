import pygame

from persistence import (
    CAR_COLORS,
    DIFFICULTIES,
    LEADERBOARD_FILE,
    NAME_LIMIT,
    SETTINGS_FILE,
    clean_name,
    load_leaderboard,
    load_settings,
    save_json,
    top_scores,
)
from racer import FPS, HEIGHT, WIDTH, Assets, Race
from ui import ALERT, Interface


class Application:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Racer | TSIS 3")
        self.clock = pygame.time.Clock()
        self.assets = Assets()
        pygame.display.set_icon(self.assets.cars["Original"])
        self.ui = Interface(self.screen, self.assets)
        self.settings = load_settings()
        self.leaderboard = load_leaderboard()
        self.page = "menu"
        self.selected = 0
        self.running = True
        self.name = ""
        self.name_error = False
        self.save_error = ""
        self.race = None
        self.music_channel = None
        self.sync_music()

    def sync_music(self):
        if self.assets.music is None:
            return
        should_play = self.settings["sound"] and self.page != "result"
        if should_play and (self.music_channel is None or not self.music_channel.get_busy()):
            self.music_channel = self.assets.music.play(loops=-1)
        elif not should_play and self.music_channel is not None:
            self.assets.music.stop()
            self.music_channel = None

    def change_page(self, page):
        if self.page == "name":
            pygame.key.stop_text_input()
        if self.page == "result" and self.assets.crash_sound is not None:
            self.assets.crash_sound.stop()
        self.page = page
        self.selected = 0
        if page == "name":
            self.name_error = False
            pygame.key.set_text_input_rect(pygame.Rect(32, 158, 336, 60))
            pygame.key.start_text_input()
        self.sync_music()

    def save(self, path, data):
        try:
            save_json(path, data)
        except OSError as error:
            print(f"Could not save {path.name}: {error}")
            self.save_error = f"Could not save {path.name}"
        else:
            if self.save_error == f"Could not save {path.name}":
                self.save_error = ""

    def start_race(self):
        name = clean_name(self.name)
        if not name:
            self.name_error = True
            return
        self.name = name
        self.race = Race(self.assets, self.settings, self.name)
        self.change_page("race")

    def finish_race(self):
        entry = {
            "name": self.race.name,
            "score": self.race.score,
            "distance": int(self.race.distance),
        }
        self.leaderboard = top_scores(self.leaderboard + [entry])
        self.save(LEADERBOARD_FILE, self.leaderboard)
        self.change_page("result")
        if self.race.result == "Crashed" and self.settings["sound"] and self.assets.crash_sound:
            self.assets.crash_sound.play()

    def activate(self, action):
        if action == "quit":
            self.running = False
        elif action in ("start", "retry"):
            self.start_race()
        elif action in ("sound", "car_color", "difficulty"):
            if action == "sound":
                self.settings["sound"] = not self.settings["sound"]
            else:
                choices = tuple(CAR_COLORS) if action == "car_color" else DIFFICULTIES
                index = choices.index(self.settings[action])
                self.settings[action] = choices[(index + 1) % len(choices)]
            self.save(SETTINGS_FILE, self.settings)
            self.sync_music()
        else:
            self.change_page(action)

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if self.page == "race":
            return
        buttons = self.ui.buttons(self.page, self.settings)

        if event.type == pygame.TEXTINPUT and self.page == "name":
            text = "".join(letter for letter in event.text if letter.isprintable())
            self.name = (self.name + text)[:NAME_LIMIT]
            self.name_error = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.activate("quit" if self.page == "menu" else "menu")
            elif event.key == pygame.K_BACKSPACE and self.page == "name":
                self.name = self.name[:-1]
            elif event.key in (pygame.K_UP, pygame.K_DOWN):
                step = 1 if event.key == pygame.K_DOWN else -1
                self.selected = (self.selected + step) % len(buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.activate(buttons[self.selected].action)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, button in enumerate(buttons):
                if button.rect.collidepoint(event.pos):
                    self.selected = index
                    self.activate(button.action)
                    break

    def draw(self):
        if self.page == "race":
            self.race.draw(self.screen)
            self.ui.hud(self.race)
        elif self.page == "menu":
            self.ui.menu(self.settings["car_color"])
        elif self.page == "name":
            self.ui.name_entry(self.name, self.name_error)
        elif self.page == "settings":
            self.ui.settings(self.settings)
        elif self.page == "leaderboard":
            self.ui.leaderboard(self.leaderboard)
        elif self.page == "result":
            self.ui.result(self.race)

        if self.page != "race":
            self.ui.draw_buttons(self.ui.buttons(self.page, self.settings), self.selected)
            if self.save_error:
                self.ui.text(self.save_error, 12, 200, 574, ALERT, "midtop")
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, 1 / 30)
            for event in pygame.event.get():
                self.handle_event(event)
            if not self.running:
                break

            if self.page == "race":
                keys = pygame.key.get_pressed()
                direction = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(
                    keys[pygame.K_LEFT] or keys[pygame.K_a]
                )
                self.race.update(dt, direction)
                if self.race.result:
                    self.finish_race()
            self.draw()


def main():
    pygame.init()
    try:
        Application().run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
