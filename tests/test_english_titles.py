from src.recommend import recommend_from_likes


def test_english_and_japanese_titles():
    results = recommend_from_likes(["Attack on Titan"])
    results2 = recommend_from_likes(["Shingeki no Kyojin"])
    assert results == results2