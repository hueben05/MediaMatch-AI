# API and Python usage

All examples assume the app is running from the repository root at `http://127.0.0.1:5001`. The public base URL is [https://mediamatch-ai.onrender.com](https://mediamatch-ai.onrender.com).

## Routes

| Route | Request | Result |
| --- | --- | --- |
| `GET /` | Browser navigation | HTML recommendation form |
| `POST /recommend-page` | Form fields | Combined BGE recommendations or an error message rendered in HTML |
| `POST /recommend` | JSON object | Title-based TF-IDF or cached BGE recommendations |

There is no separate natural-language JSON route, history route, account system, or health-check endpoint in the current Flask app.

## POST /recommend

`Content-Type: application/json`

| JSON field | Type / default | Behavior |
| --- | --- | --- |
| `liked_titles` | Required nonempty list of nonblank strings | English/original titles; case-insensitive exact catalog matches. |
| `similarity_method` | `"tfidf"` by default; or `"semantic"` | Select TF-IDF or cached BGE vectors. |
| `type_filter` | Optional nonblank string | Exact format match, such as `"TV"` or `"Movie"`. |
| `min_rating` | Optional finite number in [0, 10] | Minimum catalog rating; booleans are rejected. |
| `max_episodes` | Optional positive integer | Maximum episode count; booleans are rejected. |
| `genre_filter` | Optional nonblank string | One required genre; case-insensitive genre comparison. |
| `exclude_genres` | Optional list of nonblank strings | Exclude any matching genre; an empty list is accepted. |

Filters can be combined. Optional values can be omitted or set to JSON `null`. Format/genre strings are validated for type and nonblank content, not against a fixed vocabulary; an unsupported value may yield an empty result.

`sentence` and `user_id` are not read by this route. Unknown extra keys are ignored.

Bash/cURL:

```bash
curl -X POST http://127.0.0.1:5001/recommend \
  -H "Content-Type: application/json" \
  -d '{"liked_titles":["Naruto","Death Note"],"similarity_method":"semantic","type_filter":"TV","min_rating":7.0,"max_episodes":24,"genre_filter":"Mystery","exclude_genres":["Comedy","Romance"]}'
```

PowerShell:

```powershell
$body = @{
    liked_titles = @("Naruto", "Death Note")
    similarity_method = "semantic"
    type_filter = "TV"
    min_rating = 7.0
    max_episodes = 24
    genre_filter = "Mystery"
    exclude_genres = @("Comedy", "Romance")
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:5001/recommend" -Method Post -ContentType "application/json" -Body $body
```

### Response

HTTP 200 returns `{"recommendation": [...]}`, with zero to five records. Each record has:

| Key | Meaning |
| --- | --- |
| `title` | English title when available, otherwise original title |
| `similarity` | Rounded internal ranking score; not a probability or a relevance benchmark |
| `score` | Catalog rating; different from the internal similarity score |
| `type` | Catalog format |
| `episodes` | Catalog episode count |
| `genres` | Comma-separated catalog genres |

An empty recommendation list is a valid successful response. Missing catalog values are not consistently normalized by the legacy `recommend_from_likes` path; the combined web path explicitly normalizes rating/episode values.

### Errors

| Status | Trigger | Response |
| --- | --- | --- |
| 400 | Invalid/non-object JSON | `{"error":"Invalid JSON input"}` |
| 400 | Missing `liked_titles` | `{"error":"Title is required"}` |
| 400 | Empty list, wrong type, nonstring/blank member | `{"error":"Invalid title input"}` |
| 400 | Unsupported method | `{"error":"Invalid similarity method"}` |
| 400 | Invalid filter type/value | An appropriate `"error"` message, such as `"Invalid minimum rating"` |
| 404 | Any entered title is absent from the catalog | `{"error":"Anime not found"}` |

## POST /recommend-page

Form fields are `liked_titles`, `sentence`, and the same five filter names. Titles and excluded genres use comma-separated text. The form parses numbers and calls `recommend_combined`, which uses cached BGE vectors for entered titles.

The website does not expose a TF-IDF selector or saved user history. A written request is embedded through the configured local or Cloudflare backend.

Invalid titles and missing inputs are rendered as messages in an HTTP 200 HTML page. Non-numeric rating/episode text also receives an inline message. The form path does not share the JSON route's complete range/type validation, so browser form constraints should not be treated as comprehensive server-side validation.

After a submission, form inputs are cleared by the current template. Recommendation captions in the [screenshot guide](screenshots/README.md) record the actual inputs used.

## Python: stored feedback and combined inputs

This existing backend capability is separate from the current website and JSON API.

```python
from src.recommend import recommend_combined
from src.user_history import save_anime_status, get_user_history

# Use your own local user identifier and database path.
db_path = "data/demo_history.db"
save_anime_status("demo", 1535, "liked", db_path)  # Death Note in this catalog
save_anime_status("demo", 20, "watched", db_path)  # Naruto in this catalog

history = get_user_history("demo", db_path)
results = recommend_combined(
    liked_titles=["Death Note"],
    user_id="demo",
    sentence="A dark mystery anime with a clever main character",
    type_filter="TV",
    max_episodes=24,
    history_db_path=db_path,
)
```

These calls create/update a local SQLite file. Valid statuses are `watched`, `liked`, and `disliked`. Watched status can coexist with a preference; changing liked to disliked replaces the preference. `remove_anime_status` removes the requested status and deletes an otherwise empty record.

Unknown IDs in saved history are skipped during profile construction. Unknown explicitly entered titles return an error string. Empty or unusable combined input raises `ValueError`.

See [architecture.md](architecture.md) for source weights and [deployment.md](deployment.md) for model-backend requirements.

