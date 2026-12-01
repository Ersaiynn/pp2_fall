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

snake = [[90, 360], [90, 390], [90, 420]]
direction = [0, -grid_size]

food_pos = []
food_eaten = True

food_weight = 10
food_color = (255, 0, 0)

food_timer = 0
FOOD_LIFETIME = 5000


def move_snake():
    global food_eaten, score, level, speed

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

        # Add score depending on food weight
        score += food_weight

        # Increase level and speed
        level = score // 40 + 1
        speed = 5 + (level - 1) * 2

    # Remove tail if food was not eaten
    if not food_eaten:
        snake.pop()

    # Draw snake
    for segment in snake:
        pygame.draw.rect(
            screen,
            color1,
            pygame.Rect(
                segment[0],
                segment[1],
                grid_size - 1,
                grid_size - 1
            )
        )


def make_food():
    global food_eaten, food_pos
    global food_weight, food_color, food_timer

    # Check if food has expired
    current_time = pygame.time.get_ticks()

    if current_time - food_timer >= FOOD_LIFETIME:
        food_eaten = True

    if food_eaten:

        # Find positions outside the snake
        potential_places = [
            [x, y]
            for x in range(0, size[0], grid_size)
            for y in range(0, size[1], grid_size)
            if [x, y] not in snake
        ]

        if not potential_places:
            pygame.quit()
            raise SystemExit

        # Generate random food position
        food_pos = random.choice(potential_places)

        # Generate random food weight
        food_weight = random.choice([10, 20, 30])

        # Select food color
        if food_weight == 10:
            food_color = (255, 0, 0)
        elif food_weight == 20:
            food_color = (255, 255, 0)
        else:
            food_color = (180, 0, 255)

        # Reset food timer
        food_timer = pygame.time.get_ticks()
        food_eaten = False

    # Draw food
    pygame.draw.rect(
        screen,
        food_color,
        pygame.Rect(food_pos, (grid_size, grid_size))
    )


running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RIGHT and direction != [-grid_size, 0]:
                direction = [grid_size, 0]

            elif event.key == pygame.K_LEFT and direction != [grid_size, 0]:
                direction = [-grid_size, 0]

            elif event.key == pygame.K_UP and direction != [0, grid_size]:
                direction = [0, -grid_size]

            elif event.key == pygame.K_DOWN and direction != [0, -grid_size]:
                direction = [0, grid_size]

    screen.fill((0, 0, 0))

    make_food()
    move_snake()

    # Display score
    score_render = score_font.render(
        f"Score: {score}", True, (255, 255, 255)
    )

    screen.blit(score_render, (10, 10))

    # Display level
    level_render = score_font.render(
        f"Level: {level}", True, (255, 255, 255)
    )

    screen.blit(level_render, (780, 10))

    # Calculate remaining food lifetime
    remaining = max(
        0,
        FOOD_LIFETIME - (pygame.time.get_ticks() - food_timer)
    )

    timer_render = score_font.render(
        f"Food timer: {remaining / 1000:.1f}",
        True,
        (255, 255, 255)
    )

    screen.blit(timer_render, (350, 10))

    pygame.display.flip()
    clock.tick(speed)

pygame.quit()