
# MediaMatch AI

MediaMatch AI is a content-based anime recommendation system I am developing to strengthen my skills in machine learning, natural language processing (NLP), data engineering, API development, and recommendation systems.

The long-term goal is to build a personalized anime discovery application that recommends anime based on user preferences, viewing history, filters, and natural-language requests.

## Current Pipeline

Raw CSV → Pandas Cleaning → Cleaned CSV → SQLite/SQL → TF-IDF or BGE Semantic Embeddings → Cosine Similarity + Genre Similarity → Multi-Anime Taste Profile → Recommendation Ranking and Filtering → Flask REST API → Docker → Render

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

### API, Testing, and Deployment
- Built a Flask REST API with JSON input validation and error handling.
- Added support for selecting either TF-IDF or semantic recommendation mode.
- Developed a pytest suite with 20 passing tests covering recommendation logic and API behavior.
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

- Title-based franchise filtering does not reliably identify every related anime.
- Multiple recommendations from the same franchise can appear in the same result set.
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

Stage 4's implementation and evaluation are complete, with 20 automated tests passing locally.

MediaMatch AI now supports traditional TF-IDF recommendations and transformer-based semantic recommendations. Both approaches combine synopsis similarity with genre information and can build personalized taste profiles from multiple liked anime.

The local Flask API supports selecting either recommendation mode. TF-IDF remains the default for backward compatibility.

The next development stage focuses on user-controlled recommendation filters, including anime format, minimum rating, episode length, genres, and exclusions.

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

The `similarity_method` field accepts `"tfidf"` or `"semantic"`.

If omitted, the API defaults to `"tfidf"`.

Invalid recommendation methods return HTTP 400. Unknown anime titles return HTTP 404.

### Run Automated Tests

```bash
python3 -m pytest -q
```

Latest local result: 20 tests passed.

### Live Deployment

MediaMatch AI has an existing deployment on Render:

https://mediamatch-ai.onrender.com

Endpoint:

`POST /recommend`

The deployed version was previously verified using TF-IDF recommendations. Stage 4 semantic functionality has been verified locally and requires deployment of the updated code and embeddings before it can be considered live.

## Future Direction

Planned development stages include:

- User-controlled filters for anime format, rating, episode length, genres, and exclusions.
- Stored viewing history, likes, and dislikes for persistent personalization.
- Natural-language recommendation requests.
- A web interface for browsing, search, filters, and personalized recommendations.
- Additional evaluation and improved recommendation diversity.
- Final testing, documentation, deployment verification, and recruiter-ready project presentation.

MediaMatch AI is being developed incrementally so I can understand, test, and explain each component while building a functional machine learning application.
