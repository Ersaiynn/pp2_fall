from datetime import datetime
import pygame


def draw_clock(screen, right_hand, left_hand, font):
    now = datetime.now()
    center = (screen.get_width() // 2, screen.get_height() // 2 - 30)

    pygame.draw.circle(screen, (40, 40, 40), center, 165, 4)

    minute_angle = (now.minute + now.second / 60) * 6
    second_angle = now.second * 6

    minute_image = pygame.transform.rotate(right_hand, -minute_angle)
    screen.blit(minute_image, minute_image.get_rect(center=center))

    second_image = pygame.transform.rotate(left_hand, -second_angle)
    screen.blit(second_image, second_image.get_rect(center=center))

    pygame.draw.circle(screen, (30, 30, 30), center, 7)

    time_text = font.render(now.strftime("%M:%S"), True, (30, 30, 30))
    screen.blit(time_text, time_text.get_rect(center=(center[0], center[1] + 210)))
