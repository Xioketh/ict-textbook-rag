# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A RAG question-answering assistant for the Sri Lankan Grade 9 ICT textbook (`data/raw/grade9_ict_en.pdf`). It uses Gemini for embedding and generation, and Supabase Postgres with pgvector for retrieval. A FastAPI backend (`app/`) serves it and a Streamlit frontend (`ui/`) calls that backend. Both deploy to Cloud Run. The work was done in numbered phases: the notebooks in `Notebook/` (00 setup → 06 failure analysis) are the research history, and `app/` is the production code that came out of it.

## Commands

Run everything from the repo root. Python modules import `app.*`, and `app/config.py` reads `.env` from the current directory. `.env` needs `GEMINI_API_KEY` and `SUPABASE_DB_URL` (see `.env.example`).

```sh
pip install -r requirements.txt                 # installs app + ui deps

uvicorn app.main:app --port 8000                # API (the UI's default API_URL is http://127.0.0.1:8000)
streamlit run ui/streamlit_app.py               # UI; set API_URL to point elsewhere

docker compose up --build                       # API on :8080, UI on :8501

python -m scripts.check_setup                   # smoke test: Gemini embedding + chunk count in DB
python -m scripts.evaluate                      # full eval (golden + guardrail sets); writes eval/runs/eval-<promptsha>-<ts>.jsonl
python -m scripts.evaluate --resume eval/runs/<file>.jsonl   # continue an unfinished run (same prompt only)
python -m scripts.compare                       # diff the latest eval run against the best-p6 scorecard
```

There is no test suite and no linter configured. `scripts/evaluate.py` is the regression check: it makes real Gemini calls, including an LLM judge, so it costs API quota.

## Architecture

**Request path** (`app/main.py` → `app/rag.py`):
1. `RateLimiter` (`app/ratelimit.py`) applies one in-memory limit to each instance, shared by all users (per-minute and per-day). Requests over the limit get a 429.
2. `retrieve` embeds the question with the prefix `"task: question answering | query: ..."` and runs a cosine kNN over the `chunks` table, filtered by `strategy`. The table holds chunks from several chunking strategies that were tried during experiments. Only the rows where `strategy = settings.strategy` are used.
3. **Similarity gate**: if the top-1 similarity is below `gate_threshold`, the request returns the fixed refusal and no LLM call is made (`served_model` is `None`).
4. `generate` sends the excerpts, wrapped as `<excerpt id lesson title>` and containing page markers, with the system prompt `app/prompts/system_v4.txt`. Gemini returns JSON that is validated as `RagAnswer` (`coverage: full|partial|none`, `answer`, `citations`).
5. `finalize` removes any inline "(... page ...)" citations the model wrote and adds `(Lesson L, page P)` citations built from the structured `citations` list. Citations that aren't in the retrieved chunks are only logged; they are not removed.

**Config** (`app/config.py`): the defaults are pinned to the winning experiment configuration "best-p6" (model, embed dim 768, strategy `headsent2-150-o0-tsection`, top_k 5, gate 0.631). Changing any of them makes the eval scorecards out of date. Ingestion, which creates the `chunks` rows, lives only in the notebooks (`01_ingestion`, `05_experiments`). There is no ingestion script.

**Prompt versions**: `system_v3.txt` was exported from the best-p6 scorecard (`scripts/export_prompt.py`). `system_v4.txt` is generated from v3 by `scripts/make_prompt_v4.py`, which swapped the `refused` boolean for the `coverage` enum. The eval run filename includes a hash of the active prompt, and `--resume` refuses to continue a run made with a different prompt.

**UI** (`ui/streamlit_app.py`): a chat that keeps its history in `st.session_state` and POSTs each question to `{API_URL}/ask`. It removes the `(Lesson L, page P)` text that the API adds to the end of the answer and shows the structured `citations` as badges instead, so any change to the citation format in `rag.finalize` must be matched by the `TRAILING_CITES` regex. The theme is in the root `.streamlit/config.toml`, which the UI Dockerfile copies into the image. When `API_URL` is `https://`, it attaches a Google identity token because the Cloud Run API is private. Local `http://` URLs get no auth.

**Docker**: both images build from the repo root (the `.dockerignore` whitelists only `app/` and `ui/`) and listen on `$PORT` (default 8080) to fit Cloud Run. Each has its own `requirements.txt`, and the root one just includes both.

## Evaluation data (`eval/`)

- `test_set.jsonl`: an 80-question golden set (types include `out_of_syllabus` with an `oos_kind`). `key_facts.json` holds the judge's key facts for each question, keyed by a hash of question + answer. If you edit a question or answer, update the hash (see `scripts/apply_spot_check.py`).
- `guardrail_dev.jsonl` and `guardrail_stress.jsonl`: refusal and prompt-injection cases. Each stress case has `policy`, `must` and `must_not` regexes.
- `scorecards/`: committed results of past runs (baseline, best-p5, best-p6) plus `index.csv`. `eval/runs/` is not tracked by git.
- `judge_v1.txt` is the LLM-judge system prompt, extracted from notebook 06.
