
import pytest
from src.recommend import recommend_combined
from src.user_history import save_anime_status


def test_all_input_combinations(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 1535, "liked", db)

    cases = [
        {"liked_titles": ["Naruto"]},
        {"user_id": "huey"},
        {"sentence": "A dark revenge story"},
        {"liked_titles": ["Naruto"], "user_id": "huey"},
        {"liked_titles": ["Naruto"], "sentence": "A dark revenge story"},
        {"user_id": "huey", "sentence": "A dark revenge story"},
        {
            "liked_titles": ["Naruto"],
            "user_id": "huey",
            "sentence": "A dark revenge story"
        }
    ]

    for inputs in cases:
        results = recommend_combined(
            **inputs, history_db_path=db
        )
        assert len(results) == 5


def test_combined_filters(tmp_path):
    db = tmp_path / "history.db"
    save_anime_status("huey", 1535, "liked", db)

    results = recommend_combined(
        liked_titles=["Naruto"],
        user_id="huey",
        sentence="A dark revenge story",
        max_episodes=24,
        history_db_path=db
    )

    assert len(results) == 5
    assert all(anime["episodes"] <= 24 for anime in results)


def test_combined_requires_input():
    with pytest.raises(ValueError):
        recommend_combined()
