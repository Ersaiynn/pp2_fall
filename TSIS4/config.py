"""Game constants and local settings."""
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SETTINGS_FILE = BASE_DIR / "settings.json"
ASSETS = BASE_DIR / "assets"
WIDTH, HEIGHT = 900, 600  # original playing field
HUD_HEIGHT = 64
GRID = 30
FPS = 60
FOOD_LIFETIME = 5000
POWER_LIFETIME = 8000
EFFECT_TIME = 5000
FOOD_COLORS = {10: (255, 0, 0), 20: (255, 255, 0), 30: (180, 0, 255)}
POWER_COLORS = {"Boost": (255, 150, 40), "Slow": (65, 195, 255), "Shield": (80, 235, 135)}
DIRECTIONS = [(GRID, 0), (-GRID, 0), (0, -GRID), (0, GRID)]
CELLS = [(x, y) for x in range(0, WIDTH, GRID) for y in range(0, HEIGHT, GRID)]
CELL_SET = set(CELLS)
DEFAULT_SETTINGS = {"snake_color": [0, 80, 255], "grid": False, "sound": True}
COLORS = [[0, 80, 255], [40, 220, 110], [255, 160, 50], [200, 90, 245], [240, 240, 240]]


def load_settings():
    settings = DEFAULT_SETTINGS.copy()
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        color = data.get("snake_color")
        if isinstance(color, list) and len(color) == 3 and all(type(v) is int and 0 <= v <= 255 for v in color):
            settings["snake_color"] = color
        for key in ("grid", "sound"):
            if type(data.get(key)) is bool:
                settings[key] = data[key]
    except (OSError, ValueError, AttributeError):
        pass
    return settings


def save_settings(settings):
    SETTINGS_FILE.write_text(json.dumps(settings, indent=4), encoding="utf-8")
