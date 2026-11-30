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


def test_saved_likes_affect_recommendations(tmp_path):
    from src.recommend import recommend_from_likes

    test_db = tmp_path / "history.db"
    save_anime_status("huey", 1535, "liked", test_db)

    manual_results = recommend_from_likes(["Naruto", "Death Note"])
    saved_results = recommend_from_likes(
        ["Naruto"], user_id="huey", history_db_path=test_db
    )

    assert saved_results == manual_results


def test_watched_and_disliked_not_recommended(tmp_path):
    from src.recommend import df, recommend_from_likes

    test_db = tmp_path / "history.db"
    first_results = recommend_from_likes(["Naruto"])

    for anime, status in [(first_results[0], "watched"), (first_results[1], "disliked")]:
        anime_title = anime["title"]

        matches = df[
            (df["title"].str.lower() == anime_title.lower()) |
            (df["titleEn"].fillna("").str.lower() == anime_title.lower())
        ]

        anime_id = int(matches.iloc[0]["anime_id"])
        save_anime_status("huey", anime_id, status, test_db)

    new_results = recommend_from_likes(
        ["Naruto"], user_id="huey", history_db_path=test_db
    )

    assert len(new_results) == 5
    assert first_results[0] not in new_results
    assert first_results[1] not in new_results


def test_changing_feedback_changes_results(tmp_path):
    from src.recommend import recommend_from_likes

    test_db = tmp_path / "history.db"

    save_anime_status("huey", 1535, "liked", test_db)
    liked_results = recommend_from_likes(
        ["Naruto"], user_id="huey", history_db_path=test_db
    )

    save_anime_status("huey", 1535, "disliked", test_db)
    disliked_results = recommend_from_likes(
        ["Naruto"], user_id="huey", history_db_path=test_db
    )

    assert get_user_history("huey", test_db)["liked"] == []
    assert get_user_history("huey", test_db)["disliked"] == [1535]
    assert liked_results != disliked_results


def test_missing_saved_anime_is_skipped(tmp_path):
    from src.recommend import recommend_from_likes

    test_db = tmp_path / "history.db"

    save_anime_status("huey", 999999999, "liked", test_db)

    normal_results = recommend_from_likes(["Naruto"])
    saved_results = recommend_from_likes(
        ["Naruto"], user_id="huey", history_db_path=test_db
    )

    assert saved_results == normal_results
