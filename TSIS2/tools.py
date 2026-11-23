"""Drawing helpers for the Pygame Paint application (only Pygame + stdlib)."""

from collections import deque
import math
import pygame

SHAPE_TOOLS = {
    "line", "rectangle", "circle", "square",
    "right_triangle", "equilateral_triangle", "rhombus",
}


def _rect_from_points(start, end):
    x1, y1 = start
    x2, y2 = end
    return pygame.Rect(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))


def draw_shape(surface, tool, start, end, color, width):
    """Render the selected outlined figure on *surface* in local coordinates."""
    x1, y1 = start
    x2, y2 = end
    rect = _rect_from_points(start, end)

    if tool == "line":
        pygame.draw.line(surface, color, start, end, width)

    elif tool == "rectangle":
        if rect.width and rect.height:
            pygame.draw.rect(surface, color, rect, width)

    elif tool == "square":
        side = min(abs(x2 - x1), abs(y2 - y1))
        if side:
            x = x1 if x2 >= x1 else x1 - side
            y = y1 if y2 >= y1 else y1 - side
            pygame.draw.rect(surface, color, (x, y, side, side), width)

    elif tool == "circle":
        radius = min(rect.width, rect.height) // 2
        if radius:
            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2
            pygame.draw.circle(surface, color, (cx, cy), radius, width)

    elif tool == "right_triangle":
        vertices = [start, (x1, y2), end]
        if rect.width and rect.height:
            pygame.draw.polygon(surface, color, vertices, width)

    elif tool == "equilateral_triangle":
        # Inscribe an equilateral triangle inside the mouse-drag bounding box.
        side = min(abs(x2 - x1), 2 * abs(y2 - y1) / math.sqrt(3))
        height = side * math.sqrt(3) / 2
        if side >= 1:
            sx = 1 if x2 >= x1 else -1
            sy = 1 if y2 >= y1 else -1
            vertices = [
                (round(x1 + sx * side / 2), y1),
                (x1, round(y1 + sy * height)),
                (round(x1 + sx * side), round(y1 + sy * height)),
            ]
            pygame.draw.polygon(surface, color, vertices, width)

    elif tool == "rhombus":
        if rect.width and rect.height:
            midx = (rect.left + rect.right) // 2
            midy = (rect.top + rect.bottom) // 2
            vertices = [
                (midx, rect.top), (rect.right, midy),
                (midx, rect.bottom), (rect.left, midy),
            ]
            pygame.draw.polygon(surface, color, vertices, width)


def flood_fill(surface, point, new_color):
    """Exact-color scanline flood fill using Surface.get_at() / set_at().

    Returns True if some pixels changed. Iterative so large areas do not
    cause a Python recursion error. Work stays limited to the contiguous
    region of the starting pixel's exact RGBA color.
    """
    w, h = surface.get_size()
    sx, sy = point
    if not (0 <= sx < w and 0 <= sy < h):
        return False

    old_color = surface.get_at((sx, sy))
    replacement = pygame.Color(*new_color)
    if old_color == replacement:
        return False

    stack = [(sx, sy)]
    surface.lock()
    try:
        while stack:
            x, y = stack.pop()
            if surface.get_at((x, y)) != old_color:
                continue

            left = x
            while left > 0 and surface.get_at((left - 1, y)) == old_color:
                left -= 1

            right = x
            while right < w - 1 and surface.get_at((right + 1, y)) == old_color:
                right += 1

            for px in range(left, right + 1):
                surface.set_at((px, y), replacement)

            for ny in (y - 1, y + 1):
                if 0 <= ny < h:
                    in_span = False
                    for px in range(left, right + 1):
                        same = surface.get_at((px, ny)) == old_color
                        if same and not in_span:
                            stack.append((px, ny))
                            in_span = True
                        elif not same:
                            in_span = False
    finally:
        surface.unlock()
    return True
