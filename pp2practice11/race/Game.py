import pygame
import sys
import random
from pathlib import Path

pygame.init()

BASE_DIR = Path(__file__).parent

SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
FPS = 60
SPEED = 5
SCORE = 0
COINS = 0
COIN_SCORE = 0
N = 5

BLACK = (0, 0, 0)
RED = (255, 0, 0)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Racer")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Verdana", 60)
font_small = pygame.font.SysFont("Verdana", 20)

background = pygame.image.load(str(BASE_DIR / "AnimatedStreet.png"))


class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.image.load(str(BASE_DIR / "Enemy.png"))
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(40, 360), 0)

    def move(self):
        global SCORE

        self.rect.y += SPEED

        if self.rect.top > SCREEN_HEIGHT:
            SCORE += 1
            self.rect.center = (random.randint(40, 360), 0)


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.image.load(str(BASE_DIR / "Player.png"))
        self.rect = self.image.get_rect()
        self.rect.center = (160, 520)

    def move(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] and self.rect.left >= 5:
            self.rect.x -= 5

        if keys[pygame.K_RIGHT] and self.rect.right <= SCREEN_WIDTH - 5:
            self.rect.x += 5


class Coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        self.rect = self.image.get_rect()

        self.reset()

    def reset(self):
        # Generate random coin weight
        self.weight = random.randint(1, 3)

        # Select color based on weight
        if self.weight == 1:
            color = (205, 127, 50)
        elif self.weight == 2:
            color = (192, 192, 192)
        else:
            color = (255, 215, 0)

        self.image.fill((0, 0, 0, 0))

        pygame.draw.circle(self.image, color, (10, 10), 10)

        # Generate random position
        self.rect.center = (random.randint(40, 360), -20)

    def move(self):
        self.rect.y += 5

        if self.rect.top > SCREEN_HEIGHT:
            self.reset()


P1 = Player()
E1 = Enemy()
C1 = Coin()

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    screen.blit(background, (0, 0))

    # Move objects
    P1.move()
    E1.move()
    C1.move()

    # Collect coins
    if P1.rect.colliderect(C1.rect):
        COINS += 1
        COIN_SCORE += C1.weight

        # Increase enemy speed every N coins
        if COINS % N == 0:
            SPEED += 2

        C1.reset()

    # Draw objects
    screen.blit(P1.image, P1.rect)
    screen.blit(E1.image, E1.rect)
    screen.blit(C1.image, C1.rect)

    # Display counters
    score_text = font_small.render(f"Score: {SCORE}", True, BLACK)
    coin_text = font_small.render(f"Coins: {COINS}", True, BLACK)
    value_text = font_small.render(f"Value: {COIN_SCORE}", True, BLACK)

    screen.blit(score_text, (10, 10))
    screen.blit(coin_text, coin_text.get_rect(topright=(390, 10)))
    screen.blit(value_text, value_text.get_rect(topright=(390, 35)))

    # Check collision with enemy
    if P1.rect.colliderect(E1.rect):
        pygame.mixer.Sound(str(BASE_DIR / "crash.wav")).play()

        screen.fill(RED)

        game_over = font.render("Game Over", True, BLACK)
        screen.blit(game_over, game_over.get_rect(center=(200, 300)))

        pygame.display.flip()
        pygame.time.wait(2000)

        running = False

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()