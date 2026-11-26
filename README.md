
# MediaMatch AI

MediaMatch AI is a content-based anime recommendation system I am developing to strengthen my skills in machine learning, natural language processing (NLP), data engineering, API development, and recommendation systems.

The long-term goal is to build a personalized anime discovery application that recommends anime based on user preferences, viewing history, filters, and natural-language requests.

## Current Pipeline

Raw CSV → Pandas Cleaning → Cleaned CSV → SQLite/SQL → TF-IDF or BGE Semantic Embeddings → Cosine Similarity + Genre Similarity → Multi-Anime Taste Profile → Ranking → Franchise Deduplication (Relationship Data + Title Heuristics) → Optional User Filters → Flask REST API → Docker → Render

## What I've Built

### Stage 1 — Baseline Recommender
- Cleaned and prepared a dataset of 9,996 anime using Pandas.
- Handled missing values and removed unnecessary columns.
- Stored cleaned anime data in SQLite and practiced SQL queries.
- Implemented TF-IDF vectorization and cosine similarity to compare anime synopses.
- Added basic same-title and franchise filtering.
- Established a manually evaluated baseline of 1.31/5 across five anime and 25 recommendations.

### Stage 2 — Genre Similarity
- Added genre similarity using Jaccard similarity.
- Combined synopsis similarity (70%) with genre similarity (30%).
- Repeated the manual recommendation evaluation, achieving 3.54/5.

### Stage 3 — Multi-Anime Taste Profiles
- Implemented recommendations based on multiple liked anime.
- Averaged TF-IDF vectors to represent a user's combined synopsis preferences.
- Built a weighted genre profile from the user's selected anime.
- Excluded selected anime from recommendation results.
- Returned structured recommendation data, including titles, similarity scores, ratings, formats, and episode counts.

### Stage 4 — Semantic Recommendations
- Compared three pretrained sentence-embedding models: BGE-small-en-v1.5, all-MiniLM-L6-v2, and e5-small-v2.
- Selected BAAI/bge-small-en-v1.5 after qualitative comparisons using anime synopses.
- Generated 384-dimensional semantic embeddings for all 9,996 anime.
- Cached embeddings in a NumPy `.npy` file to avoid regenerating them for each recommendation request.
- Added semantic recommendations as an alternative to TF-IDF.
- Averaged embeddings from multiple liked anime to create a semantic taste profile.
- Used cosine similarity with 70% semantic similarity and 30% genre similarity.
- Improved title-based same-franchise filtering using substring matching and Jaccard similarity.
- Connected semantic mode to the Flask API while preserving TF-IDF as the default.
- Added automated tests and fixed a NumPy serialization issue affecting JSON responses.
- Completed a manual evaluation of 25 semantic recommendations, achieving 3.58/5.

### Stage 5 — User Filters and Relationship-Based Franchise Filtering
- Added five optional recommendation filters: `type_filter`, `min_rating`, `max_episodes`, `genre_filter`, and `exclude_genres`.
- Supports selecting a format (such as TV or Movie), setting a minimum rating or maximum episode count, requiring a genre, and excluding unwanted genres.
- Applies filters together while retaining TF-IDF or semantic scoring and the multi-anime taste profile.
- Added `data/cleaned/franchise_relationships.json`, built from anime relationship URLs in the [anime-offline-database](https://github.com/manami-project/anime-offline-database), and matched the data to anime IDs.
- Uses overlapping related-anime links alongside existing title-based heuristics to reduce recommendations from the same franchise, both relative to liked anime and within the results. This is a heuristic, not a guaranteed franchise identifier.
- Connected all five optional filters to the Flask `/recommend` endpoint and added validation for incorrect types and invalid values.
- Verified a five-filter request both directly and through Flask, plus optional-filter behavior and seven invalid-input cases.
- Added franchise and excluded-genre regression tests; the full pytest suite passed locally (26/26 on November 26, 2026).

### API, Testing, and Deployment
- Built a Flask REST API with JSON input validation and error handling.
- Added support for selecting either TF-IDF or semantic recommendation mode.
- Developed a pytest suite with 26 passing tests covering recommendation logic and API behavior (last local run: November 26, 2026).
- Containerized the application with Docker.
- Deployed an earlier TF-IDF-based API version on Render.
- Tested Gunicorn as the production application server.

## Evaluation Results

The recommendation system was evaluated using five anime: Naruto, Bleach, Death Note, One Piece, and Attack on Titan.

For each anime, five recommendations were generated and manually rated for relevance. The ratings were averaged to evaluate recommendation quality.

| Stage | Average Rating |
|---|---|
| Stage 1 — TF-IDF Baseline | 1.31/5 |
| Stage 2 — TF-IDF + Genres | 3.54/5 |
| Stage 4 — BGE + Genres | 3.58/5 |

Stage 4 exceeded the Stage 2 benchmark by only 0.04 points. This difference is too small to establish a meaningful improvement from transformer embeddings alone.

Additionally, franchise filtering changed between stages, so the difference cannot be attributed exclusively to BGE.

### Known Limitations

- Franchise detection uses relationship-link overlap and title heuristics. It can still miss genuinely related anime or reject unrelated ones; wider accuracy testing is needed.
- The relationship-map builder currently uses a local download path and needs to be made portable for reproducibility.
- Stage 5 filters and relationship-based deduplication have been tested locally but have not been confirmed on the live Render deployment.
- Semantic similarity sometimes identifies broad story themes without producing the most relevant recommendations.
- The evaluation uses a small sample and subjective human ratings.
- Historical benchmark scores require additional verification for strict methodological consistency.

These limitations will guide future improvements.

## Technologies

- Python
- Pandas
- NumPy
- SQLite / SQL
- scikit-learn
- TF-IDF
- Cosine Similarity
- Jaccard Similarity
- Sentence Transformers
- BAAI/bge-small-en-v1.5
- Flask
- REST APIs
- pytest
- Docker
- Gunicorn
- Render
- Git / GitHub

## Current Focus

Stages 1–5 are implemented locally. MediaMatch AI supports TF-IDF and BGE-based semantic recommendations, multi-anime taste profiles, relationship-assisted franchise filtering, and five optional user filters through the Flask API. TF-IDF remains the default.

The latest full local test run passed 26/26 tests on November 26, 2026. The next implementation focus is Stage 6: storing watched, liked, and disliked anime for persistent personalization. Broader franchise accuracy checks, deployment verification, and permanent API filter-validation regression tests are still needed.

## Running MediaMatch

### Install Dependencies

Install the application dependencies:

```bash
pip install -r requirements.txt
```

To regenerate BGE embeddings, install Sentence Transformers separately:

```bash
pip install sentence-transformers
```

The recommendation API uses the saved embeddings and does not need to load the pretrained transformer during normal requests.

### Local Flask Development

Start the application:

```bash
python3 -m src.app
```

The API runs locally on port 5001 unless a different `PORT` environment variable is provided.

### Generate Semantic Embeddings

To regenerate the cached embeddings:

```bash
python3 -m src.generate_embeddings
```

This script loads the cleaned anime dataset, encodes the synopses using BGE-small-en-v1.5, and saves the resulting vectors to:

`data/cleaned/bge_embeddings.npy`

The semantic recommendation mode requires this file to match the cleaned dataset.

### Docker

Build the Docker image:

```bash
docker build -t mediamatch-ai .
```

Run the container:

```bash
docker run -p 5001:5001 mediamatch-ai
```

### Test the API

The recommendation endpoint is:

`POST /recommend`

#### Default TF-IDF Recommendations

```bash
curl -X POST http://127.0.0.1:5001/recommend \
-H "Content-Type: application/json" \
-d '{"liked_titles":["Naruto","Death Note"]}'
```

#### Semantic Recommendations

```bash
curl -X POST http://127.0.0.1:5001/recommend \
-H "Content-Type: application/json" \
-d '{"liked_titles":["Naruto","Death Note"],"similarity_method":"semantic"}'
```

#### Recommendations With Optional Filters

```bash
curl -X POST http://127.0.0.1:5001/recommend \
-H "Content-Type: application/json" \
-d '{"liked_titles":["Naruto"],"type_filter":"TV","min_rating":7.0,"max_episodes":26,"genre_filter":"Action","exclude_genres":["Horror","Romance"]}'
```

All five filters are optional and can be combined. `type_filter` and `genre_filter` are strings, `min_rating` is a number from 0 to 10, `max_episodes` is a positive integer, and `exclude_genres` is a list of nonempty strings. Invalid filter inputs return HTTP 400.

The `similarity_method` field accepts `"tfidf"` or `"semantic"`.

If omitted, the API defaults to `"tfidf"`.

Invalid recommendation methods return HTTP 400. Unknown anime titles return HTTP 404.

### Run Automated Tests

```bash
python3 -m pytest -q
```

Latest local result: 26 tests passed in 16.88 seconds (November 26, 2026).

### Live Deployment

MediaMatch AI has an existing deployment on Render:

https://mediamatch-ai.onrender.com

Endpoint:

`POST /recommend`

The deployed version was previously verified using TF-IDF recommendations. The current Stage 4 semantic and Stage 5 filtering/franchise changes are verified locally; their availability on Render has not yet been confirmed. Deployment should be retested after publishing the updated code and required data files.

## Future Direction

Planned development stages include:

- More robust franchise matching, false-positive checks, and filter edge-case testing.
- Stored viewing history, likes, and dislikes for persistent personalization.
- Natural-language recommendation requests.
- A web interface for browsing, search, filters, and personalized recommendations.
- Additional evaluation and improved recommendation diversity.
- Final testing, documentation, deployment verification, and recruiter-ready project presentation.

MediaMatch AI is being developed incrementally so I can understand, test, and explain each component while building a functional machine learning application.
