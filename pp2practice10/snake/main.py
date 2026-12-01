import pygame
import random

pygame.init()

size = (900, 600)

score = 0
level = 1
speed = 5

score_font = pygame.font.Font(None, 30)

grid_size = 30
color1 = (0, 80, 255)

screen = pygame.display.set_mode(size)
pygame.display.set_caption("Snake")

clock = pygame.time.Clock()

# Initial snake position
snake = [[90, 360], [90, 390], [90, 420]]

# Initial movement direction
direction = [0, -grid_size]

food_pos = []
food_eaten = True


def move_snake():
    global food_eaten, food_pos, score, level, speed

    # Calculate new head position
    x = snake[0][0] + direction[0]
    y = snake[0][1] + direction[1]

    # Check wall collision
    if x < 0 or x >= size[0] or y < 0 or y >= size[1]:
        pygame.quit()
        raise SystemExit

    new_pos = [x, y]

    # Add new head
    snake.insert(0, new_pos)

    # Check food collision
    if new_pos == food_pos:
        food_eaten = True
        score += 10

        # Increase level and speed
        level = score // 40 + 1
        speed = 5 + (level - 1) * 2

    # Remove tail if food was not eaten
    if not food_eaten:
        snake.pop()

    # Draw snake
    for segment in snake:
        pygame.draw.rect(
            screen, color1,
            pygame.Rect(
                segment[0], segment[1],
                grid_size - 1, grid_size - 1
            )
        )


def make_food():
    global food_eaten, food_pos

    # Find available positions outside the snake
    if food_eaten:
        potential_places = [
            [x, y]
            for x in range(0, size[0], grid_size)
            for y in range(0, size[1], grid_size)
            if [x, y] not in snake
        ]

        if not potential_places:
            pygame.quit()
            raise SystemExit

        # Generate food at a random position
        food_pos = random.choice(potential_places)
        food_eaten = False

    # Draw food
    pygame.draw.rect(
        screen, (255, 0, 0),
        pygame.Rect(food_pos, (grid_size, grid_size))
    )


running = True

while running:
    # Handle keyboard events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RIGHT and direction != [-grid_size, 0]:
                direction = [grid_size, 0]

            if event.key == pygame.K_LEFT and direction != [grid_size, 0]:
                direction = [-grid_size, 0]

            if event.key == pygame.K_UP and direction != [0, grid_size]:
                direction = [0, -grid_size]

            if event.key == pygame.K_DOWN and direction != [0, -grid_size]:
                direction = [0, grid_size]

    # Clear previous frame
    screen.fill((0, 0, 0))

    make_food()
    move_snake()

    # Display score
    score_render = score_font.render(
        "Score: " + str(score), False, (128, 128, 0)
    )
    screen.blit(score_render, (0, 0))

    # Display level
    level_render = score_font.render(
        "Level: " + str(level), False, (128, 128, 0)
    )
    screen.blit(level_render, (800, 0))

    pygame.display.flip()

    # Control game speed
    clock.tick(speed)

pygame.quit()

