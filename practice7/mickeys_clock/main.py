from pathlib import Path
import pygame
from clock import draw_clock

pygame.init()

screen = pygame.display.set_mode((600, 520))
pygame.display.set_caption("Mickey's Clock")

image_path = Path(__file__).parent / "images" / "mickey_hand.png"
hand = pygame.image.load(str(image_path)).convert_alpha()

right_hand = pygame.transform.smoothscale(hand, (230, 230))
left_hand = pygame.transform.smoothscale(
    pygame.transform.flip(hand, True, False), (300, 300)
)

font = pygame.font.Font(None, 50)
clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_q:
            running = False

    screen.fill((255, 255, 255))
    draw_clock(screen, right_hand, left_hand, font)

    pygame.display.flip()
    clock.tick(30)

pygame.quit()
