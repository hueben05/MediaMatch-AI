import math
import os

from flask import Flask, render_template, request

from src.recommend import recommend_from_likes, recommend_combined

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/recommend-page", methods=["POST"])
def recommend_page():
    data = request.form.get("liked_titles", "")
    anime_title_list = [title.strip() for title in data.split(",") if title.strip()]
    if not anime_title_list:
        return render_template("index.html", error="Please enter at least one anime.")
    results = recommend_combined(liked_titles=anime_title_list)
    if isinstance(results, str):
        return render_template("index.html", error=results)
    return render_template("index.html", recommendations=results)


@app.route("/recommend", methods = ["POST"])
def recommend():
    data = request.get_json(silent=True)
    if not isinstance(data,dict):
        return {"error": "Invalid JSON input"}, 400

    liked_titles = data.get("liked_titles")
    similarity_method = data.get("similarity_method", "tfidf")

    type_filter = data.get("type_filter")
    min_rating = data.get("min_rating")
    max_episodes = data.get("max_episodes")
    genre_filter = data.get("genre_filter")
    exclude_genres = data.get("exclude_genres")

    if liked_titles is None:
        return {"error": "Title is required"}, 400

    elif not (isinstance(liked_titles, list)) or liked_titles == []:
        return {"error": "Invalid title input"}, 400

    for title in liked_titles:
        if not (isinstance(title, str)) or title.strip() == "":
            return {"error": "Invalid title input"}, 400

    if similarity_method not in ["tfidf", "semantic"]:
        return {"error": "Invalid similarity method"}, 400

    if type_filter is not None:
        if not (isinstance(type_filter, str)) or type_filter.strip() == "":
            return {"error": "Invalid anime type"}, 400

    if min_rating is not None:
        if isinstance(min_rating, bool) or not (isinstance(min_rating, (int, float))) or not math.isfinite(min_rating) or min_rating < 0 or min_rating > 10:
            return {"error": "Invalid minimum rating"}, 400

    if max_episodes is not None:
        if isinstance(max_episodes, bool) or not (isinstance(max_episodes, int)) or max_episodes < 1:
            return {"error": "Invalid maximum episodes"}, 400

    if genre_filter is not None:
        if not (isinstance(genre_filter, str)) or genre_filter.strip() == "":
            return {"error": "Invalid genre filter"}, 400

    if exclude_genres is not None:
        if not (isinstance(exclude_genres, list)):
            return {"error": "Invalid excluded genres"}, 400
        for genre in exclude_genres:
            if not (isinstance(genre, str)) or genre.strip() == "":
                return {"error": "Invalid excluded genres"}, 400

    five_recommended = recommend_from_likes(liked_titles, similarity_method, type_filter = type_filter, min_rating = min_rating, max_episodes = max_episodes, genre_filter = genre_filter, exclude_genres = exclude_genres)
    if isinstance(five_recommended, str):
        return {"error": "Anime not found"}, 404
    return {"recommendation": five_recommended}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", debug=False, port = port)
