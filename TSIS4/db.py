"""PostgreSQL access. Connection settings come from environment variables."""
import os
from contextlib import contextmanager
import psycopg2
from config import BASE_DIR


@contextmanager
def database():
    connection = psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=os.getenv("PGPORT", "5432"),
        dbname=os.getenv("PGDATABASE", "snake_db"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", ""),
        connect_timeout=3,
    )
    try:
        with connection:
            with connection.cursor() as cursor:
                yield cursor
    finally:
        connection.close()


def initialize():
    with database() as cursor:
        cursor.execute((BASE_DIR / "schema.sql").read_text(encoding="utf-8"))


def personal_best(username):
    with database() as cursor:
        cursor.execute("""
            SELECT COALESCE(MAX(g.score), 0)
            FROM game_sessions g JOIN players p ON p.id = g.player_id
            WHERE p.username = %s
        """, (username,))
        return cursor.fetchone()[0]


def save_result(username, score, level):
    with database() as cursor:
        cursor.execute("""
            INSERT INTO players (username) VALUES (%s)
            ON CONFLICT (username) DO UPDATE SET username = EXCLUDED.username
            RETURNING id
        """, (username,))
        player_id = cursor.fetchone()[0]
        cursor.execute("""
            INSERT INTO game_sessions (player_id, score, level_reached)
            VALUES (%s, %s, %s)
        """, (player_id, score, level))


def top_scores():
    with database() as cursor:
        cursor.execute("""
            SELECT p.username, g.score, g.level_reached, g.played_at
            FROM game_sessions g JOIN players p ON p.id = g.player_id
            ORDER BY g.score DESC, g.level_reached DESC, g.played_at ASC, g.id ASC
            LIMIT 10
        """)
        return cursor.fetchall()
