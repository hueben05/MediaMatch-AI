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
    assert b"Please enter at least one anime" in response.data
