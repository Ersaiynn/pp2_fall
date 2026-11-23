
import pygame
from pathlib import Path


class MusicPlayer:
    def __init__(self):
        music_folder = Path(__file__).parent / "music"

        self.tracks = sorted(
            file for file in music_folder.iterdir()
            if file.suffix.lower() in (".mp3", ".wav")
        )

        self.index = 0
        self.playing = False

    def play(self):
        if not self.tracks:
            return

        pygame.mixer.music.load(str(self.tracks[self.index]))
        pygame.mixer.music.play()
        self.playing = True

    def stop(self):
        pygame.mixer.music.stop()
        self.playing = False

    def next(self):
        if not self.tracks:
            return

        self.index = (self.index + 1) % len(self.tracks)
        self.play()

    def previous(self):
        if not self.tracks:
            return

        self.index = (self.index - 1) % len(self.tracks)
        self.play()

    def position(self):
        if not self.playing:
            return 0

        return max(0, pygame.mixer.music.get_pos()) // 1000

    def update(self):
        if self.playing and not pygame.mixer.music.get_busy():
            self.next()
