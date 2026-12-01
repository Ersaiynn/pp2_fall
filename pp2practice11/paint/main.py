import pygame
import math

pygame.init()

screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Paint - Practice 11")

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

        # Select tools and colors
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                tool = "rectangle"

            elif event.key == pygame.K_c:
                tool = "circle"

            elif event.key == pygame.K_e:
                tool = "eraser"

            elif event.key == pygame.K_p:
                tool = "pencil"

            elif event.key == pygame.K_q:
                tool = "square"

            elif event.key == pygame.K_g:
                tool = "right_triangle"

            elif event.key == pygame.K_h:
                tool = "equilateral_triangle"

            elif event.key == pygame.K_d:
                tool = "rhombus"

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

        # Draw pencil and eraser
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

                x1, y1 = start_pos
                x2, y2 = end_pos

                x = min(x1, x2)
                y = min(y1, y2)

                width = abs(x2 - x1)
                height = abs(y2 - y1)

                # Rectangle
                if tool == "rectangle":
                    pygame.draw.rect(
                        canvas, color, (x, y, width, height), 3
                    )

                # Circle
                elif tool == "circle":
                    radius = int(math.dist(start_pos, end_pos))

                    pygame.draw.circle(
                        canvas, color, start_pos, radius, 3
                    )

                # Square
                elif tool == "square":
                    side = min(width, height)

                    pygame.draw.rect(
                        canvas, color, (x, y, side, side), 3
                    )

                # Right triangle
                elif tool == "right_triangle":
                    points = [
                        (x1, y1),
                        (x1, y2),
                        (x2, y2)
                    ]

                    pygame.draw.polygon(canvas, color, points, 3)

                # Equilateral triangle
                elif tool == "equilateral_triangle":
                    side = width
                    triangle_height = int(side * math.sqrt(3) / 2)

                    points = [
                        (x, y + triangle_height),
                        (x + side, y + triangle_height),
                        (x + side // 2, y)
                    ]

                    pygame.draw.polygon(canvas, color, points, 3)

                # Rhombus
                elif tool == "rhombus":
                    points = [
                        (x + width // 2, y),
                        (x + width, y + height // 2),
                        (x + width // 2, y + height),
                        (x, y + height // 2)
                    ]

                    pygame.draw.polygon(canvas, color, points, 3)

                drawing = False
                start_pos = None
                previous_pos = None

    screen.blit(canvas, (0, 0))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()