# Render deployment

Status: prepared and locally tested; no live Render service has been deployed yet.

Use `Dockerfile.render` with repository-root build context and branch `codex/workstation-release`. This image serves React at `/` and the original API at `/api`. It listens on Render's `PORT` (default 10000), uses `/api/health`, and precomputes the deterministic food descriptor cache during the build. Canonical model artifacts and prediction behavior are unchanged.

Keep the GitHub repository private. Install/connect Render's GitHub integration with access limited to Food_Drug. Select the Food_DrugAI project and Production environment. The standalone `render.yaml` blueprint is also provided.

The original all-in-memory cache exceeded 512 MB at startup. The optimized image uses a read-only indexed descriptor cache and one numerical-library thread. Startup now uses about 233 MiB under a hard 512 MB limit. All 21,054 descriptor records and the seeded 1,500-record alternatives sample were checked for exact equality. The canonical model artifacts are unchanged.

The blueprint selects the free plan. Ten backend/cache regressions and the live HTTP smoke test passed under 512 MB locally. This is a demo configuration, not a load-tested production capacity guarantee; Render's free service can sleep when inactive.

Set the non-secret class labels and severity weights shown in `render.yaml` to match the demo configuration. Gemini is optional: the owner can add GEMINI_API_KEY directly in Render's secret environment settings. Never copy `.env` into the image or commit it. Without the key, deterministic explanations and predictions remain available.

After deployment, run `python scripts/docker_smoke.py https://YOUR-SERVICE.onrender.com` and check the rendered prediction screen. The local Compose deployment remains unchanged.

Exact API comparison against the original image passed for three compound pairs (including probabilities, heuristic score and SHAP), whole-food output, and alternatives ranking. Observed peak memory was 281 MiB with zero OOM events during these checks.
