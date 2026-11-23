"""TSIS 2 - Paint Application, using only Pygame and the Python stdlib.

Run: python paint.py
"""

from datetime import datetime
from pathlib import Path

import pygame

from tools import SHAPE_TOOLS, draw_shape, flood_fill


WIDTH, HEIGHT = 1100, 760
TOOLBAR_HEIGHT = 150
CANVAS_SIZE = (WIDTH, HEIGHT - TOOLBAR_HEIGHT)
FPS = 60

BG = (232, 235, 240)
WHITE = (255, 255, 255)
BLACK = (25, 30, 40)
BLUE = (50, 105, 205)

PALETTE = [
    (0, 0, 0), (255, 255, 255), (220, 38, 38), (255, 137, 30),
    (247, 204, 37), (36, 166, 79), (42, 187, 207), (46, 112, 227),
    (132, 69, 194), (240, 85, 149), (137, 84, 48), (125, 130, 140),
]

TOOLS = [
    ("pencil", "Pencil", "P"),
    ("line", "Line", "L"),
    ("rectangle", "Rectangle", "R"),
    ("circle", "Circle", "C"),
    ("square", "Square", "Q"),
    ("right_triangle", "Right tri", "G"),
    ("equilateral_triangle", "Equil tri", "H"),
    ("rhombus", "Rhombus", "D"),
    ("eraser", "Eraser", "E"),
    ("fill", "Fill", "F"),
    ("text", "Text", "T"),
    ("eyedropper", "Pick", "I"),
]

SHORTCUTS = {
    pygame.K_p: "pencil",
    pygame.K_l: "line",
    pygame.K_r: "rectangle",
    pygame.K_c: "circle",
    pygame.K_q: "square",
    pygame.K_g: "right_triangle",
    pygame.K_h: "equilateral_triangle",
    pygame.K_d: "rhombus",
    pygame.K_e: "eraser",
    pygame.K_f: "fill",
    pygame.K_t: "text",
    pygame.K_i: "eyedropper",
}

BUTTONS = []
for index, (tool_key, label, shortcut) in enumerate(TOOLS):
    BUTTONS.append((pygame.Rect(12 + index * 91, 14, 86, 43), tool_key, label, shortcut))

COLOR_BUTTONS = [
    (pygame.Rect(14 + i * 34, 77, 27, 27), col) for i, col in enumerate(PALETTE)
]
SIZE_BUTTONS = [
    (pygame.Rect(545 + i * 88, 75, 80, 32), px, str(i + 1))
    for i, px in enumerate((2, 5, 10))
]
SAVE_RECT = pygame.Rect(WIDTH - 140, 75, 126, 32)


def canvas_pos(mouse_position):
    """Map screen coordinates to a pixel on the canvas, or None."""
    x, y = mouse_position
    if 0 <= x < WIDTH and TOOLBAR_HEIGHT <= y < HEIGHT:
        return (x, y - TOOLBAR_HEIGHT)
    return None


def bounded_canvas_pos(mouse_position):
    """Clamp a drag endpoint within the canvas while the pointer is outside."""
    x, y = mouse_position
    return (
        max(0, min(WIDTH - 1, x)),
        max(0, min(HEIGHT - TOOLBAR_HEIGHT - 1, y - TOOLBAR_HEIGHT)),
    )


def save_canvas(canvas):
    output = Path(__file__).resolve().parent / "saves"
    output.mkdir(parents=True, exist_ok=True)
    name = f"drawing_{datetime.now():%Y%m%d_%H%M%S_%f}.png"
    path = output / name
    pygame.image.save(canvas, str(path))
    return path


def draw_toolbar(screen, font, tiny_font, active_tool, color, brush_size, message):
    pygame.draw.rect(screen, BG, (0, 0, WIDTH, TOOLBAR_HEIGHT))

    for rect, key, label, shortcut in BUTTONS:
        selected = key == active_tool
        pygame.draw.rect(screen, BLUE if selected else WHITE, rect, border_radius=6)
        pygame.draw.rect(screen, BLUE if selected else (185, 194, 205), rect, 2, border_radius=6)
        label_img = tiny_font.render(label, True, WHITE if selected else BLACK)
        screen.blit(label_img, label_img.get_rect(center=(rect.centerx, rect.centery - 6)))
        shortcut_img = tiny_font.render(f"[{shortcut}]", True, (235, 240, 255) if selected else (100, 110, 125))
        screen.blit(shortcut_img, shortcut_img.get_rect(center=(rect.centerx, rect.centery + 10)))

    for rect, swatch in COLOR_BUTTONS:
        pygame.draw.rect(screen, swatch, rect, border_radius=4)
        pygame.draw.rect(screen, BLACK if swatch == color else (173, 183, 195), rect, 3 if swatch == color else 1, border_radius=4)

    label = tiny_font.render("Brush size:", True, BLACK)
    screen.blit(label, (447, 84))
    for rect, px, key in SIZE_BUTTONS:
        chosen = brush_size == px
        pygame.draw.rect(screen, BLUE if chosen else WHITE, rect, border_radius=5)
        content = tiny_font.render(f"{key}: {px}px", True, WHITE if chosen else BLACK)
        screen.blit(content, content.get_rect(center=rect.center))

    pygame.draw.rect(screen, (41, 149, 100), SAVE_RECT, border_radius=6)
    save_text = font.render("Save Ctrl+S", True, WHITE)
    screen.blit(save_text, save_text.get_rect(center=SAVE_RECT.center))

    status = tiny_font.render(message, True, BLACK)
    screen.blit(status, (14, 119))
    pygame.draw.line(screen, (185, 193, 205), (0, TOOLBAR_HEIGHT - 1), (WIDTH, TOOLBAR_HEIGHT - 1), 2)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("TSIS 2 | Paint Application")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 17)
    tiny_font = pygame.font.SysFont("arial", 14)
    text_font = pygame.font.SysFont("arial", 27)

    # The canvas is separate, so the toolbar is NOT included in saved PNGs.
    canvas = pygame.Surface(CANVAS_SIZE)
    canvas.fill(WHITE)

    tool = "pencil"
    color = PALETTE[0]
    brush_size = 5
    dragging = False
    drag_start = None
    drag_end = None
    previous = None

    text_position = None
    typed_text = ""
    message = "Choose a tool and draw below. All shapes are outlined. Ctrl+S saves PNG."
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                # Ctrl+S works even while placing text.
                if event.key == pygame.K_s and (event.mod & pygame.KMOD_CTRL):
                    path = save_canvas(canvas)
                    message = f"Saved: saves/{path.name}"
                    continue

                if text_position is not None:
                    if event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                        if typed_text:
                            canvas.blit(text_font.render(typed_text, True, color), text_position)
                        text_position = None
                        typed_text = ""
                        message = "Text applied. Click again for another text entry."
                    elif event.key == pygame.K_ESCAPE:
                        text_position = None
                        typed_text = ""
                        message = "Text canceled."
                    elif event.key == pygame.K_BACKSPACE:
                        typed_text = typed_text[:-1]
                    elif event.unicode and event.unicode.isprintable() and not (event.mod & (pygame.KMOD_CTRL | pygame.KMOD_ALT)):
                        typed_text += event.unicode
                    continue

                if event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    brush_size = {pygame.K_1: 2, pygame.K_2: 5, pygame.K_3: 10}[event.key]
                    message = f"Brush width: {brush_size} px"
                elif event.key in SHORTCUTS:
                    tool = SHORTCUTS[event.key]
                    message = f"Selected tool: {tool}"

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos
                hit_toolbar = False

                if mouse_pos[1] < TOOLBAR_HEIGHT:
                    for rect, key, _, _ in BUTTONS:
                        if rect.collidepoint(mouse_pos):
                            tool = key
                            text_position = None
                            typed_text = ""
                            message = f"Selected tool: {tool}"
                            hit_toolbar = True
                            break

                    if not hit_toolbar:
                        for rect, swatch in COLOR_BUTTONS:
                            if rect.collidepoint(mouse_pos):
                                color = swatch
                                message = "Color selected."
                                hit_toolbar = True
                                break

                    if not hit_toolbar:
                        for rect, px, _ in SIZE_BUTTONS:
                            if rect.collidepoint(mouse_pos):
                                brush_size = px
                                message = f"Brush width: {brush_size} px"
                                hit_toolbar = True
                                break

                    if not hit_toolbar and SAVE_RECT.collidepoint(mouse_pos):
                        path = save_canvas(canvas)
                        message = f"Saved: saves/{path.name}"
                    continue

                position = canvas_pos(mouse_pos)
                if position is None:
                    continue

                if tool == "fill":
                    flood_fill(canvas, position, color)
                elif tool == "eyedropper":
                    sampled = canvas.get_at(position)
                    color = (sampled.r, sampled.g, sampled.b)
                    message = f"Picked color: RGB {color}"
                elif tool == "text":
                    # Clicking again moves the text cursor (discarding uncommitted text).
                    text_position = position
                    typed_text = ""
                    message = "Type text; Enter = apply, Esc = cancel, Backspace = delete."
                else:
                    dragging = True
                    drag_start = position
                    drag_end = position
                    previous = position
                    if tool in ("pencil", "eraser"):
                        paint_color = WHITE if tool == "eraser" else color
                        thickness = brush_size * 3 if tool == "eraser" else brush_size
                        pygame.draw.circle(canvas, paint_color, position, max(1, thickness // 2))

            elif event.type == pygame.MOUSEMOTION and dragging:
                position = bounded_canvas_pos(event.pos)
                drag_end = position
                if tool in ("pencil", "eraser") and previous is not None:
                    paint_color = WHITE if tool == "eraser" else color
                    thickness = brush_size * 3 if tool == "eraser" else brush_size
                    pygame.draw.line(canvas, paint_color, previous, position, thickness)
                    previous = position

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if dragging:
                    position = bounded_canvas_pos(event.pos)
                    if tool in SHAPE_TOOLS:
                        draw_shape(canvas, tool, drag_start, position, color, brush_size)
                    elif tool in ("pencil", "eraser") and previous is not None:
                        paint_color = WHITE if tool == "eraser" else color
                        thickness = brush_size * 3 if tool == "eraser" else brush_size
                        pygame.draw.line(canvas, paint_color, previous, position, thickness)
                    dragging = False
                    previous = None
                    drag_start = None
                    drag_end = None

        screen.fill(BG)
        screen.blit(canvas, (0, TOOLBAR_HEIGHT))

        # Live preview is drawn on the window, not permanently on the canvas.
        if dragging and tool in SHAPE_TOOLS and drag_start is not None:
            preview = pygame.Surface(CANVAS_SIZE, pygame.SRCALPHA)
            draw_shape(preview, tool, drag_start, drag_end, (*color, 210), brush_size)
            screen.blit(preview, (0, TOOLBAR_HEIGHT))

        # Show text as the user types; it is committed only with Enter.
        if text_position is not None:
            x, y = text_position
            preview_text = text_font.render(typed_text, True, color)
            screen.blit(preview_text, (x, y + TOOLBAR_HEIGHT))
            if (pygame.time.get_ticks() // 500) % 2 == 0:
                caret_x = x + preview_text.get_width()
                pygame.draw.line(screen, color, (caret_x, y + TOOLBAR_HEIGHT),
                                 (caret_x, y + TOOLBAR_HEIGHT + text_font.get_height()), 2)

        draw_toolbar(screen, font, tiny_font, tool, color, brush_size, message)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
