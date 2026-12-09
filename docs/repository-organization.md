# Repository organization review

Reviewed December 8, 2026, against source commit [0592622](https://github.com/hueben05/MediaMatch-AI/commit/0592622f010939eeaf0b44079b28c858b892a41d).

The runtime already has a recognizable separation between source, tests, raw data, and cleaned assets. This session adds focused documentation and screenshots without moving runtime files or changing imports, models, data, dependencies, or tests.

## Current layout

| Location | Role | Review |
| --- | --- | --- |
| `README.md` | Project entry point | Updated to describe implemented behavior, setup, evidence, and limits. |
| `src/app.py` | Active Flask application | Docker imports `src.app:app`; use this entry point. |
| `src/recommend.py` | Recommendation functions | Contains legacy and current paths with different scoring details; documented explicitly. |
| `src/natural_language.py` | Embedding backend adapter | Local and Cloudflare inference; no separate Worker source required. |
| `src/user_history.py` | SQLite persistence | Backend feature; not exposed through the current website/API routes. |
| `src/templates/`, `src/static/` | UI | Jinja template and CSS. |
| `src/clean_anime.py`, `src/merge_metadata.py` | Offline data preparation | Not needed to start the app from the committed assets. |
| `src/generate_embeddings.py` | Offline embedding generation | Regenerates the cached vectors; not part of normal startup. |
| `src/sql_test.py` | Learning/catalog SQL script | Creates/replaces a local anime table on import; not the production history store. |
| `src/app_independence.py`, `src/flask_practice.py` | Earlier Flask practice apps | Retained as learning history; not the production entry point. |
| `data/raw/` | Source snapshots | Kept separate from runtime assets. |
| `data/cleaned/` | Runtime artifacts | Catalog, embeddings, and franchise map are checked in. |
| `tests/` | Six test modules | 61 cases after parameterization; run `python -m pytest -q tests` to target this directory. |
| `Dockerfile`, `requirements.txt` | Deployment | Docker/Gunicorn setup; package versions are unpinned. |
| `docs/` | Reference material | Architecture, API, deployment, benchmark provenance, screenshots, and session record. |

No test suite, recommendation feature, or deployment setting was added by the organization review.

## Data provenance

The project report identifies these sources:

| Artifact | Credited source |
| --- | --- |
| Original anime ratings/synopsis data | [Anime Ratings and Popularity Dataset, ranaghulamnabi / Kaggle](https://www.kaggle.com/datasets/ranaghulamnabi/anime-ratings-and-popularity-dataset) |
| Genres and English-title metadata | [Anime Dataset, meesvandongen](https://github.com/meesvandongen/anime-dataset) |
| Relationship URLs for franchise heuristics | [anime-offline-database, manami-project](https://github.com/manami-project/anime-offline-database) |
| Cached synopsis vectors | Generated with [BAAI/bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5) by the existing embedding script |

The source snapshots are present, but exact retrieval versions and a complete transformation manifest are not. The franchise-map builder referenced by earlier project notes is not in the current repository. The prior README described a machine-specific download path, so rebuilding that map is not currently a portable documented command.

No data source's license or redistribution permission is inferred from its presence here. The repository has no top-level license file. Licensing and attribution should be reviewed separately before broader redistribution.

## Cleanup deferred beyond the deadline

| Finding | Suggested later work | Reason for deferral |
| --- | --- | --- |
| Earlier practice apps live beside production modules | Move them to an examples/archive location with import checks | Moving source could introduce regressions. |
| Tracked macOS metadata in `data/` and `data/raw/` | Remove the already tracked metadata files in a cleanup commit | The existing ignore rule does not remove tracked files. |
| `.gitignore` covers only `__pycache__/`, `*.db`, and `.DS_Store` | Add environment, virtualenv, and pytest-cache exclusions | Keep this session limited to documentation and images. |
| Requirements are unpinned | Record a tested Python/package environment and lock dependencies | Requires installation/runtime validation. |
| No `render.yaml` or deployment manifest | Capture verified dashboard configuration as code if useful | The private service settings were not inspected. |
| No benchmark rating sheets or execution reports | Preserve original evidence when available | Historical results cannot be reconstructed faithfully from summary means. |
| Cached arrays depend on CSV row order | Record artifact hashes/row-ID alignment and reproducible build steps | Changes to data/artifact handling are outside this session. |
| No project-wide license | Choose a license only after source/data obligations are reviewed | A documentation edit should not choose reuse terms on the author's behalf. |

These are documented follow-ups, not prerequisites for the current demo and not changes made during this session.

