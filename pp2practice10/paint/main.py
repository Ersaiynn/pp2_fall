import pygame
import math

pygame.init()

screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Paint")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

canvas = pygame.Surface((800, 600))
canvas.fill(WHITE)

color = BLACK
tool = "pencil"

drawing = False
start_pos = None
previous_pos = None

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Select tool and color
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                tool = "rectangle"
            elif event.key == pygame.K_c:
                tool = "circle"
            elif event.key == pygame.K_e:
                tool = "eraser"
            elif event.key == pygame.K_p:
                tool = "pencil"

            elif event.key == pygame.K_1:
                color = BLACK
            elif event.key == pygame.K_2:
                color = RED
            elif event.key == pygame.K_3:
                color = GREEN
            elif event.key == pygame.K_4:
                color = BLUE

        # Start drawing
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                drawing = True
                start_pos = event.pos
                previous_pos = event.pos

        # Pencil and eraser
        elif event.type == pygame.MOUSEMOTION:
            if drawing:
                if tool == "pencil":
                    pygame.draw.line(
                        canvas, color, previous_pos, event.pos, 5
                    )

                elif tool == "eraser":
                    pygame.draw.line(
                        canvas, WHITE, previous_pos, event.pos, 20
                    )

                previous_pos = event.pos

        # Draw shapes when mouse is released
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and drawing:
                end_pos = event.pos

                if tool == "rectangle":
                    x = min(start_pos[0], end_pos[0])
                    y = min(start_pos[1], end_pos[1])

                    width = abs(end_pos[0] - start_pos[0])
                    height = abs(end_pos[1] - start_pos[1])

                    pygame.draw.rect(
                        canvas, color, (x, y, width, height), 3
                    )

                elif tool == "circle":
                    radius = int(math.dist(start_pos, end_pos))

                    pygame.draw.circle(
                        canvas, color, start_pos, radius, 3
                    )

                drawing = False
                start_pos = None
                previous_pos = None

    screen.blit(canvas, (0, 0))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
