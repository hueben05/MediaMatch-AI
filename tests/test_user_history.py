import sqlite3

import pytest

from src.user_history import (
    get_user_history,
    init_db,
    remove_anime_status,
    save_anime_status,
)


def test_database_initialization(tmp_path):
    db = tmp_path / "nested" / "history.db"
    init_db(db)
    init_db(db)
    with sqlite3.connect(db) as connection:
        tables = connection.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    assert ("user_anime_history",) in tables


def test_save_watched(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 20, "watched", db)
    assert get_user_history("huey", db) == {"watched": [20], "liked": [], "disliked": []}


def test_watched_and_liked_coexist(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 20, "watched", db)
    save_anime_status("huey", 20, "liked", db)
    assert get_user_history("huey", db) == {"watched": [20], "liked": [20], "disliked": []}


def test_upsert_does_not_duplicate(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 20, "liked", db)
    save_anime_status("huey", 20, "liked", db)
    assert get_user_history("huey", db)["liked"] == [20]


def test_update_preference_preserves_watched(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 20, "watched", db)
    save_anime_status("huey", 20, "liked", db)
    save_anime_status("huey", 20, "disliked", db)
    assert get_user_history("huey", db) == {"watched": [20], "liked": [], "disliked": [20]}


def test_separate_users(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("first", 20, "liked", db)
    save_anime_status("second", 20, "disliked", db)
    assert get_user_history("first", db)["liked"] == [20]
    assert get_user_history("second", db)["disliked"] == [20]
    assert get_user_history("other", db) == {"watched": [], "liked": [], "disliked": []}


def test_remove_preference_keeps_watched(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 20, "watched", db)
    save_anime_status("huey", 20, "liked", db)
    remove_anime_status("huey", 20, "liked", db)
    assert get_user_history("huey", db) == {"watched": [20], "liked": [], "disliked": []}


def test_remove_watched_keeps_preference(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 20, "watched", db)
    save_anime_status("huey", 20, "liked", db)
    remove_anime_status("huey", 20, "watched", db)
    assert get_user_history("huey", db) == {"watched": [], "liked": [20], "disliked": []}


def test_remove_last_status_deletes_record(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 20, "watched", db)
    remove_anime_status("huey", 20, "watched", db)
    with sqlite3.connect(db) as connection:
        count = connection.execute("SELECT COUNT(*) FROM user_anime_history").fetchone()[0]
    assert count == 0


def test_removing_stale_preference_does_not_clear_new_one(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 20, "liked", db)
    save_anime_status("huey", 20, "disliked", db)
    remove_anime_status("huey", 20, "liked", db)
    assert get_user_history("huey", db)["disliked"] == [20]


def test_persistence_across_calls(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 21, "watched", db)
    save_anime_status("huey", 20, "liked", db)
    assert get_user_history("huey", db) == {"watched": [21], "liked": [20], "disliked": []}


@pytest.mark.parametrize("user_id,anime_id,status", [
    ("", 20, "liked"),
    (5, 20, "liked"),
    ("huey", 0, "liked"),
    ("huey", None, "liked"),
    ("huey", True, "liked"),
    ("huey", "20", "liked"),
    ("huey", 20, "favorite"),
    ("huey", 20, None),
])
def test_invalid_input(user_id, anime_id, status, tmp_path):
    with pytest.raises(ValueError):
        save_anime_status(user_id, anime_id, status, tmp_path / "history.db")
