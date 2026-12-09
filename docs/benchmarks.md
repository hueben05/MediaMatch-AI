# Evaluation results and evidence

Reviewed December 8, 2026. This record separates recommendation relevance, model-backend compatibility, automated behavior, and public website checks.

## Historical manual relevance benchmarks

| Stage | Method | Reported mean relevance | Evidence status |
| --- | --- | --- | --- |
| 1 | TF-IDF synopsis baseline | 1.31 / 5 | Recorded in the prior README and project report |
| 2 | TF-IDF plus genres | 3.54 / 5 | Recorded in the prior README and project report |
| 4 | BGE-small-en-v1.5 plus genres | 3.58 / 5 | Recorded in the prior README and project report |

### Recorded procedure

- Five seed anime: Naruto, Bleach, Death Note, One Piece, and Attack on Titan.
- Five recommendations per seed: 25 recommendations per stage.
- The author rated synopsis relevance from 0 to 5.
- Five recommendation scores were averaged for each seed, then the five seed averages were averaged. With equal group sizes, this equals the mean of all 25 ratings.

### What was verified during this session

The three reported means and the procedure agree between the [README at source commit 0592622](https://github.com/hueben05/MediaMatch-AI/blob/0592622f010939eeaf0b44079b28c858b892a41d/README.md#evaluation-results) and the author's December 8 project paper draft, *MediaMatch AI: A Personalized Anime Recommendation System*. The manuscript was consulted for corroboration; it is not added to this repository by this documentation update.

Arithmetic from those reported means:

| Comparison | Absolute difference on the 0–5 scale |
| --- | --- |
| Stage 2 minus Stage 1 | +2.23 points |
| Stage 4 minus Stage 2 | +0.04 points |
| Stage 4 minus Stage 1 | +2.27 points |

### What cannot be verified from the repository

Itemized ratings, original recommendation lists for each stage, exact evaluation commands, and a complete benchmark-to-commit mapping are absent. The means cannot be independently recomputed from the committed artifacts. Cross-checking two written summaries is not a replacement for raw evidence.

The sample is small and subjective. Franchise filtering changed between stages, which confounds the comparison. The 0.04-point Stage 4 difference does not demonstrate a reliable or statistically significant model improvement. These are relevance ratings, not classification accuracy, precision, or recall.

No new manual relevance benchmark has been established for the current combined-input system. No research experiments, model comparisons, or embedding regeneration were performed during this documentation session.

## Historical local/Cloudflare compatibility

The project paper reports the following previously completed checks, using the local BGE model and the Cloudflare BGE endpoint:

| Written request | Query-vector cosine similarity | Matching top-five recommendations |
| --- | --- | --- |
| dark psychological anime | 1.000000 | 5 / 5 |
| anime about revenge | 0.999999 | 5 / 5 |
| supernatural romantic comedy | 1.000000 | 5 / 5 |

All 15 recommendation positions were reported to match across these three requests. This supports compatibility for those examples, not universal vector identity, identical rankings for all inputs, or an improvement in relevance.

The cloud adapter's model ID, CLS pooling, 384-dimensional output check, and request format were verified against [natural_language.py](../src/natural_language.py). Raw comparison vectors and execution logs are not committed. The numeric compatibility results are author-reported and were not rerun.

## Automated tests

The author confirmed **61 tests passed on December 7, 2026**. The manuscript also records that total. Reviewing the current test definitions gives:

| File | Cases, including parameterization | Scope |
| --- | --- | --- |
| [test_app.py](../tests/test_app.py) | 9 | JSON route requests, errors, and method selection |
| [test_combined.py](../tests/test_combined.py) | 3 | Seven input combinations within one test, an episode filter, and missing input |
| [test_english_titles.py](../tests/test_english_titles.py) | 1 | English/original title equivalence |
| [test_recommend.py](../tests/test_recommend.py) | 17 | Similarity, recommendation modes, franchises, and filters |
| [test_user_history.py](../tests/test_user_history.py) | 23 | SQLite status behavior, validation, and history effects |
| [test_web.py](../tests/test_web.py) | 8 | Form rendering, input parsing, and error display |
| **Total** | **61** | Static source count; not a new execution result |

There are 54 named test functions. The eight invalid-input parameter sets in the history suite expand one function into eight cases, giving 61 total cases. The seven input combinations inside the combined test are iterations within one test, not seven separately collected pytest cases.

To run the existing suite from the root:

```bash
python -m pip install -r requirements.txt
python -m pip install pytest
python -m pytest -q tests
```

Some tests use the actual configured embedding backend; a local model download/cache or cloud credentials may be needed. The full suite was not rerun in the documentation environment because required application/test packages were unavailable and external package/data downloads could not be resolved. The earlier 61-pass run is retained with its original date and attribution.

## Live website verification

The author reported all six live checks passing December 7. On December 8 the public website was independently exercised again while capturing documentation screenshots. Render initially showed a loading page; it subsequently loaded.

| December 8 smoke check | Observed result |
| --- | --- |
| Open homepage | Form and results placeholder displayed |
| Titles only: Naruto, Death Note | Five recommendation cards |
| Request only: A dark mystery anime with a clever main character | Five recommendation cards |
| Same titles plus the written request | Five recommendation cards |
| Combined input plus TV, rating >= 7, episodes <= 24, Mystery, excluded Comedy/Romance | Five cards; displayed metadata met all five constraints |
| Invalid title: Narutoooo | Inline "Narutoooo not found" message, without broken cards |

The filtered results were Shiki, Kemono Jihen, Paranoia Agent, Kakegurui, and Blast of Tempest. Their visible metadata met the requested constraints. See [screenshots and exact inputs](screenshots/README.md).

These smoke checks verify observed behavior. They do not rate recommendation relevance, prove full franchise accuracy, or replace the automated suite. The paper's earlier 25 filter compliance checks are also functional evidence, not an additional relevance benchmark.

## Evidence still missing

- Raw historical relevance ratings and generated recommendation lists.
- Exact environment versions and commands for the original benchmarks.
- Raw local/cloud vectors and saved comparison logs.
- A checked-in automated test report or CI run for the reported December 7 execution.

These gaps are disclosed without inventing artifacts or rerunning experiments ahead of the deadline.

