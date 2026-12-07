"""Read and save the settings and the ten best runs."""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile


BASE_DIR = Path(__file__).resolve().parent
SETTINGS_FILE = BASE_DIR / "settings.json"
LEADERBOARD_FILE = BASE_DIR / "leaderboard.json"
CAR_COLORS = {
    "Original": None,
    "Red": (255, 105, 96),
    "Blue": (93, 167, 255),
    "Green": (94, 225, 149),
}
DIFFICULTIES = ("Easy", "Normal", "Hard")
DEFAULT_SETTINGS = {"sound": True, "car_color": "Original", "difficulty": "Normal"}
NAME_LIMIT = 16


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save_json(path, data):
    # Replace the old file only after the complete new file has been written.
    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as file:
            temporary_path = Path(file.name)
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")
        temporary_path.replace(path)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def load_settings():
    settings = DEFAULT_SETTINGS.copy()
    saved = load_json(SETTINGS_FILE, {})
    if not isinstance(saved, dict):
        return settings

    for key, choices in (("car_color", tuple(CAR_COLORS)), ("difficulty", DIFFICULTIES)):
        if saved.get(key) in choices:
            settings[key] = saved[key]
    if isinstance(saved.get("sound"), bool):
        settings["sound"] = saved["sound"]
    return settings


def clean_name(name):
    return "".join(letter for letter in name if letter.isprintable()).strip()[:NAME_LIMIT]


def top_scores(entries):
    return sorted(
        entries, key=lambda entry: (entry["score"], entry["distance"]), reverse=True
    )[:10]


def load_leaderboard():
    saved = load_json(LEADERBOARD_FILE, [])
    if not isinstance(saved, list):
        return []

    entries = []
    for entry in saved:
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str):
            continue
        name = clean_name(entry["name"])
        score = entry.get("score")
        distance = entry.get("distance")
        if name and type(score) is int and score >= 0 and type(distance) is int and distance >= 0:
            entries.append({"name": name, "score": score, "distance": distance})
    return top_scores(entries)
