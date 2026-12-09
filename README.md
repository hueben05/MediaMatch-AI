# MediaMatch AI

**A deployed anime recommendation app built with Python, Flask, and semantic embeddings.**

MediaMatch AI helps users discover anime from titles they already enjoy, a written request, or both. It combines synopsis similarity, genre preferences, and optional filters across a catalog of **9,996 anime**, with an emphasis on matching themes and storytelling while reducing repeat-franchise results.

**[Try the live website](https://mediamatch-ai.onrender.com)** · [Architecture](docs/architecture.md) · [Deployment](docs/deployment.md) · [API guide](docs/api.md) · [Evaluation and evidence](docs/benchmarks.md)

Built by [Huey Bennett](https://github.com/hueben05) as a recommendation-systems research and software development project.

## What the project demonstrates

- **Recommendation engineering:** TF-IDF and cached BGE embeddings, cosine similarity, genre scoring, and multi-anime taste profiles.
- **Natural-language search:** BGE-small-en-v1.5 embeds a user's written request and compares it with cached anime synopsis vectors.
- **Personalization backend:** SQLite stores watched, liked, and disliked anime; Python recommendation functions use saved likes and exclude watched/disliked entries.
- **Full-stack delivery:** a Flask/Jinja web interface, a separate JSON API, input validation, and recommendation cards showing rating, format, episodes, and genres.
- **Deployment under resource constraints:** Render serves Flask/Gunicorn; Cloudflare Workers AI handles written-request embeddings without loading the transformer on Render.
- **Honest evaluation:** historical relevance scores, functional tests, and deployment compatibility checks are documented separately.

## Screenshots

Live website captures from December 8, 2026. The form clears after submission; inputs for each results screenshot are recorded in the [screenshot guide](docs/screenshots/README.md).

| Recommendation form | Filtered recommendations |
| --- | --- |
| [![MediaMatch AI homepage](docs/screenshots/homepage.jpg)](docs/screenshots/homepage.jpg) | [![Five filtered anime recommendations](docs/screenshots/filtered-recommendations.jpg)](docs/screenshots/filtered-recommendations.jpg) |

[Multiple-title results](docs/screenshots/recommendations.jpg) · [Invalid-title feedback](docs/screenshots/invalid-title.jpg)

## Available features

| Entry point | Current behavior |
| --- | --- |
| Website: `GET /`, `POST /recommend-page` | One or more comma-separated anime titles, a written request, or both; combined BGE scoring and all five filters. |
| JSON API: `POST /recommend` | A list of liked titles; TF-IDF by default or `"semantic"` for cached BGE vectors; all five filters. |
| Python functions | Combined title, saved-history, and written-request inputs; seven possible nonempty input combinations. |
| SQLite history functions | Save, read, update, and remove watched/liked/disliked status per user. History is currently available through Python, without website accounts or history endpoints. |

The five filters are anime format, minimum catalog rating, maximum episode count, one required genre, and excluded genres. Results contain **up to five** anime; restrictive filters can return fewer.

English and original catalog titles are supported with case-insensitive exact matching. Relationship-link overlap and title heuristics reduce same-franchise recommendations.

## How it works

The web form uses `recommend_combined`. Title and saved-history profiles compare cached BGE embeddings and add genre scores; a written request is embedded on demand. The JSON API uses `recommend_from_likes`, which supports either TF-IDF or cached BGE vectors.

```mermaid
flowchart TD
    Web["Flask web form"] --> Combined["Combined BGE scoring"]
    Web -->|"Written request only"| Cloud["Cloudflare Workers AI: BGE"]
    Cloud --> Combined
    Data["CSV metadata and cached synopsis vectors"] --> Combined
    History["SQLite history: Python access"] --> Combined
    Combined --> Rank["Rank, exclude franchises, and apply filters"]
    Rank --> Cards["Up to five recommendation cards"]
    API["JSON API"] --> Legacy["TF-IDF or cached BGE plus genres"]
    Data --> Legacy
    Legacy --> JSON["JSON recommendations"]
```

Cloudflare is used only when `BGE_BACKEND=cloudflare` and a written request is present. Local BGE inference is also supported. Liked-title semantic requests use the saved vectors and do not call Cloudflare.

See the [architecture guide](docs/architecture.md) for the actual scoring weights and the distinction between the website, JSON API, and history backend.

## Evaluation and verification

| Evidence | Result | Status |
| --- | --- | --- |
| Stage 1: TF-IDF synopsis baseline | **1.31/5** | Historical manual relevance score |
| Stage 2: TF-IDF plus genres | **3.54/5** | Historical manual relevance score |
| Stage 4: BGE plus genres | **3.58/5** | Historical manual relevance score |
| Automated suite | **61 passed**, December 7, 2026 | Author-reported run; source review confirms 61 parameterized test cases |
| Live website checks | **6/6 passed**, December 8, 2026 | Homepage, multiple titles, written request, combined input, combined filters, and invalid title |
| Local/Cloudflare compatibility | **15/15 matching recommendations** over three requests | Historical report; query-vector cosine similarity 0.999999–1.000000 |

The manual evaluation used five seed anime and five recommendations per seed, rated from 0 to 5. BGE's reported advantage over Stage 2 is **0.04 points**. Filtering changed between stages, so this does **not** establish that BGE is better than TF-IDF.

The historical scores were cross-checked against the existing README and project report. Raw rating sheets and original benchmark logs are not versioned, so the scores were **not independently recomputed**. No research experiments were repeated for the documentation update. See [benchmark provenance and limitations](docs/benchmarks.md).

## Run locally

Run every command from the repository root. Install a Python environment with `venv` and `pip`; the Dockerfile currently targets Python 3.14, and dependency versions are not pinned.

```bash
git clone https://github.com/hueben05/MediaMatch-AI.git
cd MediaMatch-AI
python -m venv .venv
```

Activate the environment:

| Shell | Command |
| --- | --- |
| macOS/Linux | `source .venv/bin/activate` |
| Windows PowerShell | `.\.venv\Scripts\Activate.ps1` |

```bash
python -m pip install -r requirements.txt
python -m pip install pytest
python -m src.app
```

Open **[http://127.0.0.1:5001](http://127.0.0.1:5001)**. If your system uses `python3`, substitute it for `python`.

The repository already includes the runtime CSV, franchise map, and cached BGE embeddings in `data/cleaned/`. No data preparation, SQLite catalog import, or embedding regeneration is needed to start the app.

**Default embedding backend:** `local`. The first written request loads `BAAI/bge-small-en-v1.5` through Sentence Transformers and may download model files. `sentence-transformers` is already in `requirements.txt`. Title-only recommendations use cached data without loading the transformer.

For cloud inference, set `BGE_BACKEND=cloudflare`, `CLOUDFLARE_ACCOUNT_ID`, and `CLOUDFLARE_API_TOKEN` in the process environment before starting Flask. The app does not load a `.env` file automatically. Follow the [deployment guide](docs/deployment.md) for both shell examples and Render configuration.

### JSON API example

Bash/cURL:

```bash
curl -X POST http://127.0.0.1:5001/recommend \
  -H "Content-Type: application/json" \
  -d '{"liked_titles":["Naruto","Death Note"],"similarity_method":"semantic","type_filter":"TV","max_episodes":24}'
```

Successful responses use the key `"recommendation"`. The [API guide](docs/api.md) documents all fields, errors, and a PowerShell example. Written requests and saved history are handled through the web/Python paths described above.

### Automated tests

```bash
python -m pytest -q tests
```

`pytest` is a separate development dependency. Some combined-input tests call the configured embedding backend, so default local execution needs the pretrained model available or downloadable. The documented December 7 result is 61 passing tests; this documentation session verified the source count and live behavior without rerunning the full suite.

### Docker

```bash
docker build -t mediamatch-ai .
docker run --rm -p 5001:5001 mediamatch-ai
```

The image starts Gunicorn and binds to `0.0.0.0:${PORT:-5001}`. Written requests use the local backend unless cloud environment variables are supplied. See [Render and Cloudflare setup](docs/deployment.md).

## Repository guide

| Path | Purpose |
| --- | --- |
| [src/app.py](src/app.py) | Flask routes and request validation |
| [src/recommend.py](src/recommend.py) | TF-IDF, semantic, combined scoring, filters, and franchise heuristics |
| [src/natural_language.py](src/natural_language.py) | Lazy local BGE loading and Cloudflare REST adapter |
| [src/user_history.py](src/user_history.py) | SQLite history persistence and validation |
| [src/templates/](src/templates/) and [src/static/](src/static/) | Web interface and styles |
| [data/cleaned/](data/cleaned/) | Runtime catalog, cached embeddings, and relationship map |
| [data/raw/](data/raw/) | Source data snapshots |
| [tests/](tests/) | Recommendation, API, web, and history tests |
| [docs/](docs/) | Architecture, deployment, API, evaluation, screenshots, and session notes |

The [organization review](docs/repository-organization.md) identifies legacy practice scripts, missing reproducibility artifacts, and cleanup work deferred beyond the deadline.

## Limitations

- **Evaluation:** one author's small, subjective historical sample; no controlled evidence of BGE superiority or a new relevance benchmark for the current combined system.
- **Franchise matching:** heuristics can miss related entries or exclude unrelated titles. Diversity is not guaranteed.
- **Catalog and matching:** the bundled catalog is a static snapshot; title lookup is exact rather than fuzzy.
- **History:** backend support exists, but website login, feedback controls, and history API routes are not implemented. Local SQLite files are not durable on Render's default ephemeral filesystem.
- **Hosting:** free Render services can take time to wake up. Written requests in cloud mode depend on Cloudflare availability and usage limits; provider errors do not currently have a dedicated fallback.
- **Reproducibility:** dependency versions are unpinned, raw benchmark ratings are missing, and the franchise-map builder is not included. Cached embedding rows must stay aligned with the runtime CSV.

Data sources are credited in the [data and organization notes](docs/repository-organization.md#data-provenance). No license file currently grants a project-wide reuse license.

