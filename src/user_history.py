import sqlite3
from contextlib import closing
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "user_history.db"
VALID_STATUSES = {"watched", "liked", "disliked"}


def _validate_user_id(user_id):
    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError("user_id must be a nonempty string")
    return user_id.strip()


def _validate_anime_id(anime_id):
    if type(anime_id) is not int or anime_id <= 0:
        raise ValueError("anime_id must be a positive integer")


def _validate_status(status):
    if not isinstance(status, str) or status not in VALID_STATUSES:
        raise ValueError("status must be watched, liked, or disliked")


def init_db(db_path=DEFAULT_DB_PATH):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS user_anime_history (
                    user_id TEXT NOT NULL,
                    anime_id INTEGER NOT NULL CHECK (anime_id > 0),
                    watched INTEGER NOT NULL DEFAULT 0 CHECK (watched IN (0, 1)),
                    preference TEXT CHECK (preference IN ('liked', 'disliked') OR preference IS NULL),
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (user_id, anime_id)
                )
            """)


def save_anime_status(user_id, anime_id, status, db_path=DEFAULT_DB_PATH):
    user_id = _validate_user_id(user_id)
    _validate_anime_id(anime_id)
    _validate_status(status)
    init_db(db_path)

    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            if status == "watched":
                connection.execute("""
                    INSERT INTO user_anime_history (user_id, anime_id, watched)
                    VALUES (?, ?, 1)
                    ON CONFLICT (user_id, anime_id)
                    DO UPDATE SET watched = 1, updated_at = CURRENT_TIMESTAMP
                """, (user_id, anime_id))
            else:
                connection.execute("""
                    INSERT INTO user_anime_history (user_id, anime_id, preference)
                    VALUES (?, ?, ?)
                    ON CONFLICT (user_id, anime_id)
                    DO UPDATE SET preference = excluded.preference, updated_at = CURRENT_TIMESTAMP
                """, (user_id, anime_id, status))


def get_user_history(user_id, db_path=DEFAULT_DB_PATH):
    user_id = _validate_user_id(user_id)
    init_db(db_path)
    history = {"watched": [], "liked": [], "disliked": []}
    with closing(sqlite3.connect(db_path)) as connection:
        rows = connection.execute("""
            SELECT anime_id, watched, preference
            FROM user_anime_history
            WHERE user_id = ?
            ORDER BY anime_id
        """, (user_id,)).fetchall()

    for anime_id, watched, preference in rows:
        if watched:
            history["watched"].append(anime_id)
        if preference is not None:
            history[preference].append(anime_id)
    return history


def remove_anime_status(user_id, anime_id, status, db_path=DEFAULT_DB_PATH):
    user_id = _validate_user_id(user_id)
    _validate_anime_id(anime_id)
    _validate_status(status)
    init_db(db_path)

    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            if status == "watched":
                connection.execute("""
                    UPDATE user_anime_history
                    SET watched = 0, updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = ? AND anime_id = ?
                """, (user_id, anime_id))
            else:
                connection.execute("""
                    UPDATE user_anime_history
                    SET preference = NULL, updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = ? AND anime_id = ? AND preference = ?
                """, (user_id, anime_id, status))
            connection.execute("""
                DELETE FROM user_anime_history
                WHERE user_id = ? AND anime_id = ?
                  AND watched = 0 AND preference IS NULL
            """, (user_id, anime_id))
