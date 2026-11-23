
import pygame
from player import MusicPlayer

pygame.init()
pygame.mixer.init()

WIDTH = 700
HEIGHT = 350

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Music Player")

font = pygame.font.Font(None, 34)
small_font = pygame.font.Font(None, 26)

player = MusicPlayer()

clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                player.play()
            elif event.key == pygame.K_s:
                player.stop()
            elif event.key == pygame.K_n:
                player.next()
            elif event.key == pygame.K_b:
                player.previous()
            elif event.key == pygame.K_q:
                running = False

    player.update()

    screen.fill((30, 30, 40))

    if player.tracks:
        name = player.tracks[player.index].name
        status = "Playing" if player.playing else "Stopped"
        seconds = player.position()

        minutes = seconds // 60
        remaining_seconds = seconds % 60

        title = font.render(name, True, (255, 255, 255))
        state = small_font.render(status, True, (100, 220, 150))
        progress = small_font.render(
            f"Position: {minutes:02}:{remaining_seconds:02}",
            True, (255, 255, 255)
        )
        number = small_font.render(
            f"Track {player.index + 1} / {len(player.tracks)}",
            True, (255, 255, 255)
        )

        screen.blit(title, (40, 50))
        screen.blit(state, (40, 110))
        screen.blit(progress, (40, 150))
        screen.blit(number, (40, 190))
    else:
        message = font.render("No music files found", True, (255, 255, 255))
        screen.blit(message, (40, 80))

    controls = small_font.render(
        "P: Play   S: Stop   N: Next   B: Back   Q: Quit",
        True, (200, 200, 200)
    )
    screen.blit(controls, (40, 280))

    pygame.display.flip()
    clock.tick(30)

player.stop()
pygame.quit()
