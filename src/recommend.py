import json
import string

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from src.user_history import get_user_history

df = pd.read_csv("data/cleaned/anime_with_metadata.csv")

with open("data/cleaned/franchise_relationships.json", "r") as file:
    relationship_links = json.load(file)

vectorizer = TfidfVectorizer(stop_words="english")

anime_vectors = vectorizer.fit_transform(df["synopsis"])

from sklearn.metrics.pairwise import cosine_similarity


def clean_title(title):
    for punctuation in string.punctuation:
        title = title.replace(punctuation, " ")
    title = title.lower()
    title = title.split()
    return title

def title_word_pairs(title):
    words = clean_title(title)
    pairs = set()
    for i in range(len(words) - 1):
        pair = f"{words[i]} {words[i + 1]}"
        pairs.add(pair)
    return pairs

def shared_anime_relationships(id1, id2):
    id1_set = set(relationship_links.get(str(id1), []))
    id2_set = set(relationship_links.get(str(id2), []))
    return id1_set.intersection(id2_set)

def title_similarity(title1, title2):
    new_title1 = clean_title(title1)
    new_title2 = clean_title(title2)
    mySet = set(new_title1)
    mySet2 = set(new_title2)
    shared = mySet.intersection(mySet2)
    unique = mySet.union(mySet2)
    similarity = (len(shared) / len(unique)) * 100
    return similarity


def genre_similarity(genres1, genres2):
    if pd.isna(genres1) or pd.isna(genres2):
        return 0
    genres1 = {genre.strip().lower() for genre in genres1.split(",")}
    genres2 = {genre.strip().lower() for genre in genres2.split(",")}
    shared = genres1.intersection(genres2)
    unique = genres1.union(genres2)
    similarity = len(shared) / len(unique)
    return similarity


def recommend_anime(title):
    match_mask = df["title"].str.lower() == title.lower()
    matches = df[match_mask]

    if matches.empty:
        print("Anime not found.")
        return

    anime_index = matches.index[0]

    similarities = cosine_similarity(
        anime_vectors[anime_index], anime_vectors
    ).flatten()

    searched_genres = df.iloc[anime_index]["genres"]
    combined_scores = []

    for index in range(len(df)):
        anime_genres = df.iloc[index]["genres"]
        anime_genre_similarity = genre_similarity(anime_genres, searched_genres)
        combined_similarity = (similarities[index] * 0.70) + (
            anime_genre_similarity * 0.30
        )
        combined_scores.append(combined_similarity)

    sorted_indices = pd.Series(combined_scores).argsort()
    similar_indices = sorted_indices[::-1]

    recommendations = []

    for index in similar_indices:
        eng_title = df.iloc[index]["titleEn"]
        candidate_title = df.iloc[index]["title"]
        if pd.isna(eng_title):
            display_title = candidate_title
        else:
            display_title = eng_title

        # Skip the anime itself
        if candidate_title.lower() == title.lower():
            continue

        # Skip obvious entries from the same franchise
        if title.lower() in candidate_title.lower():
            continue

        if title_similarity(title, candidate_title) >= 30:
            continue

        anime_score = df.iloc[index]["score"]
        anime_type = df.iloc[index]["type"]
        anime_episodes = df.iloc[index]["episodes"]

        recommendation_data = {
            "title": display_title,
            "similarity": float(round(combined_scores[index], 3)),
            "score": anime_score,
            "type": anime_type,
            "episodes": anime_episodes,
        }

        recommendations.append(recommendation_data)

        if len(recommendations) == 5:
            break

    print(f"\nRecommendations for {title}:")

    for anime_dict in recommendations:
        print(
            f"Title: {anime_dict['title']}\n"
            f"Similarity: {anime_dict['similarity']}\n"
            f"Score: {anime_dict['score']}\n"
            f"Type: {anime_dict['type']}\n"
            f"Episodes: {anime_dict['episodes']}\n"
        )
    return recommendations


def recommend_from_likes(liked_titles, similarity_method="tfidf", type_filter = None, min_rating=None, max_episodes = None, genre_filter = None, exclude_genres = None, user_id = None, history_db_path = None):
    history = {"watched": [], "liked": [], "disliked": []}

    if user_id is not None:
        if history_db_path is None:
            history = get_user_history(user_id)
        else:
            history = get_user_history(user_id, history_db_path)

    liked_titles = list(liked_titles)

    for anime_id in history["liked"]:
        matches = df[df["anime_id"] == anime_id]

        if matches.empty:
            continue

        saved_title = matches.iloc[0]["title"]

        if saved_title.lower() not in [title.lower() for title in liked_titles]:
            liked_titles.append(saved_title)

    liked_indices = []

    for title in liked_titles:
        match_mask = df["title"].str.lower() == title.lower()
        match_mask_En = df["titleEn"].str.lower() == title.lower()
        combined_mask = match_mask | match_mask_En

        matches = df[combined_mask]

        if matches.empty:
            return f"{title} not found"

        anime_index = matches.index[0]
        liked_indices.append(anime_index)


    if similarity_method == "tfidf":
        combined_profile_taste = np.asarray(
            anime_vectors[liked_indices].mean(axis=0)
        )
        similarities = cosine_similarity(
            combined_profile_taste, anime_vectors
        ).flatten()

    elif similarity_method == "semantic":
        semantic_vectors = np.load(
            "data/cleaned/bge_embeddings.npy", mmap_mode="r"
        )

        if semantic_vectors.shape != (len(df), 384):
            raise ValueError("BGE embeddings do not match the dataset")

        combined_profile_taste = semantic_vectors[
            liked_indices
        ].mean(axis=0).reshape(1, -1)

        similarities = cosine_similarity(
            combined_profile_taste, semantic_vectors
        ).flatten()

    else:
        raise ValueError("Unknown similarity method")

    genre_counts = {}

    for anime_index in liked_indices:
        genres = df.iloc[anime_index]["genres"]

        if pd.isna(genres):
            continue

        for genre in genres.split(","):
            genre = genre.strip().lower()

            if genre in genre_counts:
                genre_counts[genre] += 1
            else:
                genre_counts[genre] = 1

    total_genre_weight = sum(genre_counts.values())
    combined_scores = []

    for index in range(len(df)):
        candidate_genres = df.iloc[index]["genres"]

        if pd.isna(candidate_genres):
            genre_score = 0
        else:
            candidate_genres = {
                genre.strip().lower() for genre in candidate_genres.split(",")
            }

            genre_match = 0

            for genre in candidate_genres:
                if genre in genre_counts:
                    genre_match += genre_counts[genre]

            genre_score = genre_match / total_genre_weight

        combined_score = similarities[index] * 0.70 + genre_score * 0.30

        combined_scores.append(combined_score)

    sorted_indices = pd.Series(combined_scores).argsort()
    similar_indices = sorted_indices[::-1]

    recommendations = []
    selected_titles = []
    selected_ids = []

    excluded_ids = set(history["watched"] + history["disliked"])

    for index in similar_indices:
        if index in liked_indices:
            continue

        candidate_title = df.iloc[index]["title"]
        candidate_id = df.iloc[index]["anime_id"]

        if candidate_id in excluded_ids:
            continue

        same_franchise = False

        for liked_index in liked_indices:
            liked_id = df.iloc[liked_index]["anime_id"]
            relationship = shared_anime_relationships(liked_id, candidate_id)

            if relationship != set():
                same_franchise = True
                break

        for title in liked_titles:
            if title.lower() in candidate_title.lower() or title_similarity(title, candidate_title) >= 30:
                same_franchise = True
                break
        if same_franchise == True:
            continue

        duplicate_franchise = False
        candidate_pairs = title_word_pairs(candidate_title)

        for selected_title in selected_titles:
            selected_pairs = title_word_pairs(selected_title)
            shared_pairs = candidate_pairs.intersection(selected_pairs)

            if title_similarity(candidate_title, selected_title) >= 30 or len(shared_pairs) >= 1:
                duplicate_franchise = True
                break

        for selected_id in selected_ids:
            shared = shared_anime_relationships(candidate_id, selected_id)
            if shared != set():
                duplicate_franchise = True
                break

        if duplicate_franchise:
            continue

        eng_title = df.iloc[index]["titleEn"]

        if pd.isna(eng_title):
            display_title = candidate_title
        else:
            display_title = eng_title

        anime_score = df.iloc[index]["score"]
        if min_rating is not None and anime_score < min_rating:
            continue

        anime_type = df.iloc[index]["type"]
        if type_filter is not None and anime_type != type_filter:
            continue

        anime_episodes = df.iloc[index]["episodes"]
        if max_episodes is not None and anime_episodes > max_episodes:
            continue

        anime_genres = df.iloc[index]["genres"]
        if genre_filter is not None:
            cleaned_genres = [genre.strip().lower() for genre in str(anime_genres).split(",")]
            if genre_filter.lower() not in cleaned_genres:
                continue

        if exclude_genres is not None:
            cleaned_genres = [genre.strip().lower() for genre in str(anime_genres).split(",")]
            has_excluded_genre = False
            for genre in exclude_genres:
                if genre.strip().lower() in cleaned_genres:
                    has_excluded_genre = True
                    break

            if has_excluded_genre:
                continue

        recommendation_data = {
            "title": display_title,
            "similarity": float(round(combined_scores[index], 3)),
            "score": anime_score,
            "type": anime_type,
            "episodes": anime_episodes,
            "genres": anime_genres
        }

        recommendations.append(recommendation_data)
        selected_titles.append(candidate_title)
        selected_ids.append(candidate_id)

        if len(recommendations) == 5:
            break

    return recommendations


if __name__ == "__main__":
    results = recommend_from_likes(
        ["Naruto", "Death Note", "Shingeki no Kyojin"]
    )

    print("\nRecommendations from user taste profile:")

    for anime in results:
        print(
            f"Title: {anime['title']}\n"
            f"Similarity: {anime['similarity']}\n"
            f"Score: {anime['score']}\n"
            f"Type: {anime['type']}\n"
            f"Episodes: {anime['episodes']}\n"
        )
