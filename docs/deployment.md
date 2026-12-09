# Render and Cloudflare Workers AI

**Live website:** [https://mediamatch-ai.onrender.com](https://mediamatch-ai.onrender.com)

Render runs the Flask application. Cloudflare Workers AI embeds written requests when the cloud backend is selected. The existing adapter calls Cloudflare's REST API directly; deploying a separate Worker or configuring Wrangler is not part of this repository's setup.

## Why inference is split

The project's deployment report records memory exhaustion when the local transformer/PyTorch stack was loaded on the small Render instance. Increasing a server timeout did not resolve that memory issue. Moving written-request inference to Cloudflare retained BGE-small-en-v1.5 and the cached synopsis vectors while avoiding local model loading on Render.

This does not remove Sentence Transformers from the dependency list. The package remains installed; its model is imported and loaded lazily only for the local inference path.

## Environment variables

| Variable | Default | Use |
| --- | --- | --- |
| `BGE_BACKEND` | `local` | Accepts `local` or `cloudflare` when embedding a written request. |
| `CLOUDFLARE_ACCOUNT_ID` | None | Required by the cloud backend. |
| `CLOUDFLARE_API_TOKEN` | None | Required by the cloud backend; keep in the hosting environment. |
| `PORT` | `5001` locally/in the Docker fallback | Flask and the Docker command bind to this port; Render supplies it. |

Use actual process/Render environment settings. The code does not automatically read a `.env` file. The current `.gitignore` does not ignore `.env`, so keep credentials out of repository files.

Cloudflare's [REST setup guide](https://developers.cloudflare.com/workers-ai/get-started/rest-api/) explains how to obtain the account ID and a Workers AI token. Its custom-token instructions require Workers AI Read and Edit permissions for the relevant account.

## Render setup matching this repository

1. Connect `hueben05/MediaMatch-AI` as a **Web Service**, using the intended branch and repository root.
2. Select the **Docker** runtime and the root [Dockerfile](../Dockerfile). The image currently uses `python:3.14-slim`.
3. Set `BGE_BACKEND=cloudflare` and add the two Cloudflare values as environment settings.
4. Let the Dockerfile install [requirements.txt](../requirements.txt) and run its existing command:

   ```sh
   gunicorn --bind 0.0.0.0:${PORT:-5001} src.app:app
   ```

5. Open `/` after deployment. Check a title-only request, a written request, combined inputs, filters, and invalid-title feedback.

The Dockerfile already binds to `0.0.0.0` and honors `PORT`. No `render.yaml`, dependency lockfile, or custom Worker deployment is currently checked in. These instructions describe the configuration supported by the code; private Render dashboard settings and deployment logs were not audited during the documentation session.

Render may automatically redeploy when its connected branch changes, depending on that service's dashboard settings.

## Local cloud-backend examples

Set credentials in your current terminal before starting the app. Placeholder values below must be replaced with your own environment values.

Bash:

```bash
export BGE_BACKEND=cloudflare
export CLOUDFLARE_ACCOUNT_ID="your-account-id"
export CLOUDFLARE_API_TOKEN="your-api-token"
python -m src.app
```

PowerShell:

```powershell
$env:BGE_BACKEND = "cloudflare"
$env:CLOUDFLARE_ACCOUNT_ID = "your-account-id"
$env:CLOUDFLARE_API_TOKEN = "your-api-token"
python -m src.app
```

For local inference, set `BGE_BACKEND=local` or leave it unset. Sentence Transformers loads `BAAI/bge-small-en-v1.5` on the first written request and caches the model object in that process. Model files may need to download on first use.

## Docker with cloud inference

After setting the variables in your host environment:

```bash
docker build -t mediamatch-ai .
docker run --rm -p 5001:5001 \
  -e BGE_BACKEND=cloudflare \
  -e CLOUDFLARE_ACCOUNT_ID \
  -e CLOUDFLARE_API_TOKEN \
  mediamatch-ai
```

The environment forwarding flags work with Docker; PowerShell users should enter this as one line or use PowerShell's continuation syntax.

## Request contract implemented by the adapter

[EmbeddingModel.encode](../src/natural_language.py) makes this request:

| Setting | Value |
| --- | --- |
| Method | `POST` |
| URL | `https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/baai/bge-small-en-v1.5` |
| Authorization | `Bearer <CLOUDFLARE_API_TOKEN>` |
| JSON body | `{"text":["the written request"],"pooling":"cls"}` |
| Timeout | 60 seconds |
| Parsed output | `response.json()["result"]["data"]`, converted to NumPy `float32` |
| Shape validation | `(len(sentences), 384)` |

Cloudflare's [model documentation](https://developers.cloudflare.com/workers-ai/models/bge-small-en-v1.5/) confirms 384 output dimensions and distinguishes CLS pooling from the default mean pooling. Preserve the explicit CLS setting for consistency with the existing integration and cached local vectors.

Written requests invoke this adapter. TF-IDF requests and title-only semantic requests use local cached representations and do not need Cloudflare credentials.

## Runtime data and persistence

Keep these files available under the repository root:

- `data/cleaned/anime_with_metadata.csv`
- `data/cleaned/bge_embeddings.npy`
- `data/cleaned/franchise_relationships.json`

They are already committed. The application relies on relative paths, so run from the repository root.

History defaults to `data/user_history.db`. It is a Python-level feature, without website login or history routes. Render's [free-service documentation](https://render.com/docs/free) explains startup delays and loss of local filesystem changes across restarts, redeploys, or spin-down. No durable production history storage is configured in this repository.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Render loading page | Allow the service to wake; inspect Render logs if it persists. This page alone does not identify the cause. |
| Written requests fail but title-only requests work | Backend selection, Cloudflare variables, token permissions, provider limits, and provider availability. |
| Local written requests download/load a model | Expected with the default local backend; use an environment sized for the transformer. |
| HTTP error from Cloudflare | The adapter calls `raise_for_status()`; check provider status and credentials. |
| Invalid embedding dimensions | Expected output is one 384-dimensional vector per sentence. |
| Missing data file | Start from the repository root and restore the committed runtime assets. |
| History disappears after deployment | Default Render local storage is ephemeral; current website routes do not expose history persistence. |

The current written-request path has no retry policy, automatic local/cloud fallback, or provider-specific friendly error page. Missing variables, timeouts, and malformed provider responses can propagate as server errors. These are documented limitations; this session did not change runtime behavior.

## Verification record

On December 8, the public site initially displayed Render's startup page, then loaded successfully. Six browser smoke checks passed, and [fresh screenshots](screenshots/README.md) were captured. This verifies the observed public behavior; it does not expose the service's private environment settings or prove provider equivalence for every request.

Historical local/cloud compatibility results and the scope of the test evidence are recorded in [benchmarks.md](benchmarks.md).

