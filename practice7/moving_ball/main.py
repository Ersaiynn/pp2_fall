import pygame
from ball import move_ball, RADIUS

pygame.init()

WIDTH = 600
HEIGHT = 400

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Moving ball")

x = WIDTH // 2
y = HEIGHT // 2

clock = pygame.time.Clock()

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if event.type == pygame.KEYDOWN:
        x,y = move_ball(x, y, event.key, WIDTH, HEIGHT)

    screen.fill((255,255,255))
    pygame.draw.circle(screen, (255, 0, 0), (x, y), RADIUS)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
