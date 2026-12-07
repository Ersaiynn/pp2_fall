# TSIS 4 — Snake Game

An extension of Practice 11 using Pygame and PostgreSQL (psycopg2). The original 900×600 arena, 30-pixel grid, 10/20/30-point food, 5-second food lifetime and score-based level/speed progression are retained. A separate 64-pixel HUD keeps gameplay unobstructed.

## Setup (Windows / PowerShell)

1. Install Python and PostgreSQL. Make sure the PostgreSQL service is running.
2. Open pgAdmin, connect to your server, and create a database named `snake_db` (right-click Databases → Create → Database). Or execute `CREATE DATABASE snake_db;` in the Query Tool of the `postgres` database.
3. Open this folder in VS Code and run:

```powershell
python -m pip install -r requirements.txt
$env:PGHOST = "localhost"
$env:PGPORT = "5432"
$env:PGDATABASE = "snake_db"
$env:PGUSER = "postgres"
$env:PGPASSWORD = "YOUR_POSTGRES_PASSWORD"
python main.py
```

Replace `YOUR_POSTGRES_PASSWORD` with your own local PostgreSQL password. Do not commit passwords to GitHub. The app creates the tables automatically using `schema.sql` (the database itself must already exist). The database role must have permission to create tables and read/write rows. If PostgreSQL is unavailable, local gameplay is still possible but results cannot be saved or loaded; the app displays a warning.

## Controls

Type your username in the menu, then press Enter or click Play. Use arrow keys to move. Escape returns from an unfinished game to the menu (abandoned games are not scored).

- Food: red/yellow/purple, 10/20/30 points; respawns after five seconds.
- Dark red X: poison, removes two segments; length ≤ 1 ends the game.
- B: speed boost (+50% for 5 seconds); blue S: slow motion (−50%, minimum speed 2, for 5 seconds); green H: shield, protects once from wall/self-collision. Shield wraps at walls when safe or selects a legal turn; if none exists it skips the collision move. Obstacles remain fatal even with shield.
- Power-up item disappears after 8 seconds. A newly collected effect replaces the previous one.
- From level 3, new walls are placed at each level using flood-fill checks to preserve accessible space around the snake.
- Level = score // 40 + 1; speed = 5 + (level - 1) * 2 (as in Practice 11).
- Grid, sound, and snake color can be changed in Settings. The R/G/B +/- buttons let you pick any valid RGB triple, also accepted in the JSON file.

## Project files

- `main.py`: application, menus, keyboard/mouse events and screen transitions.
- `game.py`: Snake class logic, food, poison, power-ups, movement, collisions and obstacles.
- `db.py`: parameterized SQL, schema initialization, personal best, save and Top 10.
- `config.py`: constants and JSON settings helpers.
- `schema.sql`: players and game_sessions tables.
- `settings.json`: saved settings.
- `assets/`: locally generated sound effects.

## GitHub

From your existing course repository, copy the `TSIS4` folder into it and then run:

```bash
git add TSIS4
git commit -m "Implement TSIS 4 Snake with PostgreSQL leaderboard and advanced gameplay"
git push
```

Confirm that your database connection works by finishing a game and opening the leaderboard before submitting.
