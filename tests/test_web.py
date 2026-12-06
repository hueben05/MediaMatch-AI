from src.app import app


def test_homepage():
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"MediaMatch AI" in response.data


def test_valid_anime():
    client = app.test_client()

    response = client.post("/recommend-page", data={"liked_titles": "Naruto"})

    assert response.status_code == 200
    assert b"Your Recommendations" in response.data
    assert b"anime-card" in response.data


def test_multiple_anime():
    client = app.test_client()

    response = client.post(
        "/recommend-page", data={"liked_titles": "Naruto, Death Note"}
    )

    assert response.status_code == 200
    assert response.data.count(b'class="anime-card"') == 5


def test_invalid_anime():
    client = app.test_client()

    response = client.post("/recommend-page", data={"liked_titles": "Narutoooo"})

    assert response.status_code == 200
    assert b"Narutoooo not found" in response.data
    assert b'class="anime-card"' not in response.data


def test_empty_anime():
    client = app.test_client()

    response = client.post("/recommend-page", data={"liked_titles": " , "})

    assert response.status_code == 200
    assert b"Enter at least one anime or describe what you want." in response.data


def test_sentence_only(monkeypatch):
    captured = {}

    def fake_recommender(**kwargs):
        captured.update(kwargs)
        return [
            {
                "title": "Example Anime",
                "score": 8.0,
                "type": "TV",
                "episodes": 12,
                "genres": "Mystery",
            }
        ]

    monkeypatch.setattr("src.app.recommend_combined", fake_recommender)

    response = app.test_client().post(
        "/recommend-page", data={"liked_titles": "", "sentence": "A dark mystery anime"}
    )

    assert response.status_code == 200
    assert b"Example Anime" in response.data
    assert captured["liked_titles"] is None
    assert captured["sentence"] == "A dark mystery anime"


def test_combined_inputs_and_filters(monkeypatch):
    captured = {}

    def fake_recommender(**kwargs):
        captured.update(kwargs)
        return [
            {
                "title": "Example Anime",
                "score": 8.0,
                "type": "TV",
                "episodes": 12,
                "genres": "Mystery",
            }
        ]

    monkeypatch.setattr("src.app.recommend_combined", fake_recommender)

    response = app.test_client().post(
        "/recommend-page",
        data={
            "liked_titles": "Death Note",
            "sentence": "A dark mystery",
            "type_filter": "TV",
            "min_rating": "7",
            "max_episodes": "24",
            "genre_filter": "Mystery",
            "exclude_genres": "Comedy, Romance",
        },
    )

    assert response.status_code == 200
    assert captured["liked_titles"] == ["Death Note"]
    assert captured["sentence"] == "A dark mystery"
    assert captured["type_filter"] == "TV"
    assert captured["min_rating"] == 7.0
    assert captured["max_episodes"] == 24
    assert captured["genre_filter"] == "Mystery"
    assert captured["exclude_genres"] == ["Comedy", "Romance"]


def test_invalid_rating_input():
    response = app.test_client().post(
        "/recommend-page", data={"liked_titles": "Naruto", "min_rating": "hello"}
    )

    assert response.status_code == 200
    assert b"Please enter valid numbers" in response.data
