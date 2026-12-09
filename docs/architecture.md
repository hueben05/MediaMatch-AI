# Architecture

This guide describes the implementation at source commit [0592622](https://github.com/hueben05/MediaMatch-AI/commit/0592622f010939eeaf0b44079b28c858b892a41d), reviewed December 8, 2026.

## Runtime components

| Component | Responsibility |
| --- | --- |
| [app.py](../src/app.py) | Render the web form, parse form inputs, validate JSON API requests, and return HTML/JSON. |
| [recommend.py](../src/recommend.py) | Load the catalog and franchise map, fit TF-IDF at import, build taste profiles, score candidates, and select up to five results. |
| [natural_language.py](../src/natural_language.py) | Embed written requests with local Sentence Transformers or the Cloudflare Workers AI REST API. |
| [user_history.py](../src/user_history.py) | Store per-user watched status and liked/disliked preference in SQLite. |
| [anime_with_metadata.csv](../data/cleaned/anime_with_metadata.csv) | Runtime titles, synopses, IDs, genres, catalog ratings, formats, and episode counts. |
| [bge_embeddings.npy](../data/cleaned/bge_embeddings.npy) | Cached BGE-small-en-v1.5 synopsis vectors; documented catalog size 9,996 with 384 dimensions. |
| [franchise_relationships.json](../data/cleaned/franchise_relationships.json) | Relationship URLs keyed by anime ID for overlap-based franchise heuristics. |

The recommendation runtime reads CSV/NumPy/JSON files directly. SQLite is used for user history; it is not a required catalog database in the deployed request path.

## Entry points and data flow

```mermaid
flowchart TD
    Form["Browser form"] --> Web["POST /recommend-page"]
    Web --> Combined["recommend_combined"]
    Web -->|"Written request supplied"| Embed["Local or Cloudflare BGE adapter"]
    Embed --> Combined
    Cache["Catalog and cached embeddings"] --> Combined
    History["SQLite saved history"] -->|"Python callers only"| Combined
    Combined --> HTML["Filtered HTML cards"]
    Client["JSON client"] --> API["POST /recommend"]
    API --> Likes["recommend_from_likes"]
    Cache --> Likes
    History -->|"Python callers only"| Likes
    Likes --> JSON["JSON recommendation array"]
```

Both recommendation functions perform ranking, seed/history exclusion, franchise checks, and optional filters. The website does not pass a user ID. The JSON route does not forward `sentence` or `user_id`; those fields do not enable combined requests or stored history through that route.

## Title-based JSON API scoring

`recommend_from_likes` defaults to TF-IDF and also accepts `similarity_method="semantic"`.

1. Resolve English or original titles using case-insensitive exact matching.
2. Optionally merge saved liked anime for Python callers with a user ID.
3. Average the liked anime's TF-IDF or cached BGE vectors.
4. Compute cosine similarity against the catalog.
5. Build a genre-frequency profile from liked anime. A candidate's genre score is the fraction of total profile genre weight it covers.
6. Combine `0.70 * synopsis_similarity + 0.30 * genre_score`.
7. Exclude seeds, watched/disliked history, and heuristic franchise matches; apply filters and keep up to five entries.

The semantic branch memory-maps the cached array and checks its shape against `(len(df), 384)`. It does not embed anime titles through Cloudflare.

The older `recommend_anime` helper uses pairwise genre Jaccard similarity. The multi-title/current combined paths use weighted genre coverage. Describing every genre calculation as Jaccard would be inaccurate.

## Combined web/Python scoring

`recommend_combined` accepts entered titles, stored history, a written request, or combinations of these. The web form exposes entered titles and a written request.

Entered-title and history profiles each use mean cached BGE embeddings and the same 70% synopsis / 30% genre scoring. Written requests use cosine similarity between the request vector and cached anime vectors, without an additional request-genre parser.

| Available sources | Final weights |
| --- | --- |
| Entered titles only | 100% title-profile score |
| Saved likes only | 100% saved-profile score |
| Written request only | 100% request cosine similarity |
| Entered titles + saved likes | 70% titles, 30% history |
| Entered titles + written request | 60% titles, 40% request |
| Saved likes + written request | 60% history, 40% request |
| All three | 30% titles, 30% history, 40% request |

A dislike excludes that anime and removes it from the saved-liked profile; it is not used as a negative semantic vector. A watched anime may still be liked in storage but is excluded from results.

## Cloud inference boundary

With `BGE_BACKEND=cloudflare`, only written-request text is sent from Flask to Cloudflare for embedding. Catalog vectors, genre scoring, filtering, and ranking remain in the Flask process. The browser never receives the Cloudflare credential.

The model remains BGE-small-en-v1.5. Cloudflare inference is a deployment change, not a newly trained recommendation model. The adapter explicitly requests `pooling="cls"`, checks for `(number_of_sentences, 384)`, and uses a 60-second HTTP timeout. See [deployment configuration](deployment.md).

## Persistence and operational limits

History defaults to `data/user_history.db`; Python functions can accept a different database path. The module creates its table on demand and uses parameterized SQL with a composite user/anime key.

There are no account or history management routes in Flask. Render's default filesystem is ephemeral, so the presence of SQLite code does not imply durable production user storage. Dependencies are unpinned, TF-IDF is fit at process startup, and combined recommendations load the cached array per call.

The combined path does not repeat the semantic API path's explicit cache shape check. All cached vectors still need the same row order as `anime_with_metadata.csv`; changing data independently can invalidate recommendations.

