from src.recommend import (
    genre_similarity,
    recommend_anime,
    recommend_from_likes,
    title_similarity,
)


def test_similarity():
    similarity = title_similarity("Shingeki no Kyojin", "Shingeki! Kyojin Chuugakkou")
    assert similarity == 50.0

def test_unrelated_titles_have_zero_similarity():
    similarity = title_similarity("Naruto","Death Note")
    assert similarity == 0.0

def test_unknown_titles():
    result = recommend_anime("This Title Does Not Exist")
    assert result is None

def test_original_title():
    result = recommend_anime("Naruto")
    for anime_dict in result:
        assert anime_dict["title"] != "Naruto"

def test_punctuation_capitalization():
    similarity = title_similarity("One Piece!","one piece")
    assert similarity == 100.0

def test_similarity_30_below():
    result = recommend_anime("Shingeki no Kyojin")
    for anime_dict in result:
        similarity = title_similarity("Shingeki no Kyojin", anime_dict["title"])
        assert similarity < 30.0

def test_genre_similarity_unrelated():
    genre1 = "Action, Fantasy"
    genre2 = "Hype, Real-World"
    similarity = genre_similarity(genre1, genre2)
    assert similarity == 0

def test_genre_similarity_identical():
    genre1 = "Action, Fantasy"
    genre2 = "Action, Fantasy"
    similarity = genre_similarity(genre1, genre2)
    assert similarity == 1.0

def test_semantic_franchise_filter():
    results = recommend_from_likes(liked_titles=["Naruto", "Death Note"], similarity_method="semantic")
    assert len(results) == 5
    for anime_dict in results:
        assert "naruto" not in anime_dict["title"].lower()
        assert "death note" not in anime_dict["title"].lower()

def test_tfidf_still_works():
    results = recommend_from_likes(liked_titles=["Naruto","Death Note"], similarity_method="tfidf")
    assert len(results) == 5

def test_semantic_code_geass_filter():
    results = recommend_from_likes(liked_titles=["Death Note", "Code Geass: Hangyaku no Lelouch"], similarity_method="semantic")
    assert len(results) == 5
    for anime_dict in results:
        assert "code geass" not in anime_dict["title"].lower()

def test_tv_type_filter():
    results = recommend_from_likes(['Naruto'], type_filter='TV')
    for anime_dict in results:
        assert anime_dict["type"] == "TV"
    assert len(results) == 5

def test_min_rating_filter():
    results = recommend_from_likes(['Naruto'], min_rating=8.0)
    for anime_dict in results:
        assert anime_dict["score"] >= 8.0
    assert len(results) == 5

def test_max_episodes_filter():
    results = recommend_from_likes(["Naruto"], max_episodes=24)
    for anime_dict in results:
        assert anime_dict["episodes"] <= 24
    assert len(results) == 5

def test_genre_filter():
    results = recommend_from_likes(["Naruto"], genre_filter="Action")
    for anime_dict in results:
        assert "Action" in anime_dict["genres"]
    assert len(results) == 5

def test_naruto_franchise_filter():
    results = recommend_from_likes(["Naruto"])
    for anime_dict in results:
        assert "boruto" not in anime_dict["title"].lower()
    assert len(results) == 5

def test_exclude_genres():
    results = recommend_from_likes(["Naruto"], exclude_genres = ["Horror", "Romance"])
    for anime_dict in results:
        assert "horror" not in anime_dict["genres"].lower()
        assert "romance" not in anime_dict["genres"].lower()
    assert len(results) == 5