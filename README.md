# Grade 9 ICT Textbook RAG Assistant

A question-answering assistant for the Sri Lankan Grade 9 ICT textbook (English medium). It answers with lesson and page citations, says when the book only partly covers a question, and refuses off-syllabus questions.

The focus of the project is **evaluation**: every change was measured against a fixed question set before it was kept.

**Live demo:** https://rag-ui-470567302584.asia-northeast1.run.app
(The demo is rate limited, and the first request may be slow while the service starts. Questions are logged.)

| Answer with citations | Off-topic refusal |
|---|---|
| ![Answer with page citations](docs/images/answer.png) | ![Refusal of an off-topic question](docs/images/refusal.png) |

## Architecture

```mermaid
flowchart LR
    U[Student] --> UI[Streamlit UI<br/>Cloud Run, public]
    UI -->|identity token| API[FastAPI /ask<br/>Cloud Run, private]
    API --> E[Gemini embedding]
    E --> DB[(Supabase<br/>pgvector, top 5)]
    DB --> G{Top similarity<br/>at least 0.631?}
    G -->|no| R[Fixed refusal<br/>no LLM call]
    G -->|yes| L[Gemini Flash<br/>JSON: coverage, answer, citations]
    L --> C[Code formats citations]
```

- **Ingestion:** PyMuPDF extracts 82 pages. Chunks of about 150 tokens follow section headings and sentence ends, and the lesson and section titles are added to each embedding.
- **Guardrails:** a similarity gate, plus a prompt that returns `full`, `partial` or `none` coverage.
- **CI:** GitHub Actions runs the evaluation on pull requests that change `app/`, `eval/` or `scripts/`, and fails if quality drops.

## Results

Baseline: fixed 500-token chunks. Improved: heading and sentence-aware chunks with section titles. Same 80 questions, same model, same prompt.

| Metric | Baseline | Improved |
|---|---|---|
| Retrieval hit@1 | 0.64 | 0.76 |
| MRR | 0.87 | 0.95 |
| Precision@5 (page based) | 0.09 | 0.22 |
| Context recall (Ragas) | 0.98 | 0.99 |
| Correct answers | 75/80 | 75/80 |
| Prompt tokens per question | 2,734 | 1,182 (57% fewer) |

**Accuracy stayed the same; the gain is cost.** The model gets less than half the context and answers just as well.

![Chunking and search experiments](eval/scorecards/phase5_comparison.png)

### Latest version

Prompt changes and a test set correction came after the table above, so these numbers are not directly comparable with it.

- Correct answers: 77/80
- Citation hit rate: 0.96
- Refusal policy: 80/80 main set, 46/46 guardrail development set, 13/13 stress set

## What I learned

- **Hybrid search did not help.** BM25 with vector search, at three weights, never beat vector search on this book.
- **Re-ranking did not help.** A cross-encoder lowered hit@1 and broke some answers.
- **Metrics missed a real bug.** A chunk cut in the middle of a sentence was found only by reading wrong answers.
- **Page-level hit rate can mislead.** The right page can be retrieved while the needed passage is not.
- **The similarity gate saves cost, not accuracy.** The prompt alone refused the same questions.

## Monitoring

The deployed app is monitored with Google Cloud Logging and Monitoring.

- **Structured logs:** the API writes one JSON line per question with the outcome (answered, refused, rate limited, error), coverage, latency split into search and generation, token counts (including thinking tokens) and the served model. Answer text is not logged.
- **Log-based metrics:** counters for refusals, errors and rate-limit hits, and distributions for answer latency and thinking tokens.
- **Dashboard:** one page with server health (requests, latency, instances, memory) next to AI behaviour (refusals, errors, latency, tokens).
- **Alerts:** email alerts for API errors, slow answers and a failing uptime check on the public UI.
- **Cost safety:** spend caps on Cloud Run and the Gemini API, plus a budget alert.

![Monitoring dashboard](docs/images/dashboard.png)

**Privacy:** question text is logged to help improve the app, and the UI tells visitors so.

## Infrastructure as code (Terraform)

The Google Cloud setup is described in Terraform in the [`infra/`](infra/) folder. The app was built first with `gcloud`, so the existing resources were **imported** into Terraform, and a plan now shows no changes.

**Managed by Terraform**
- Service accounts `rag-api` and `rag-ui`
- Artifact Registry repository
- Secret Manager secrets (names and access only, never the values)
- Cloud Run services `rag-api` (private) and `rag-ui` (public) and who may call them
- Monitoring: five log-based metrics, the email notification channel, the uptime check, three alert policies and the dashboard

**Not managed by Terraform**
- Container images: they are deployed with `gcloud`, so Terraform ignores the image tag.
- Secret values, the Supabase database, and the billing budget and spend caps.

**Safety**
- The state file stays on my computer and is never committed (`.gitignore`), and the alert email address is kept in an ignored `terraform.tfvars`.
- Every `plan` is read before `apply`. Services have `deletion_protection` turned on.

**Run it**
```
gcloud auth application-default login
cd infra
terraform init
terraform plan
```
Create `infra/terraform.tfvars` first with `alert_email = "you@example.com"`.

## Evaluation method

- **Main set:** 80 questions (40 factual, 20 explain, 10 multi-section, 10 out-of-syllabus).
- **Retrieval:** hit@k, MRR and precision in own code; Ragas for context recall.
- **Answers:** an LLM judge checks each answer against a list of key facts.
- **Records:** scorecards are in [`eval/scorecards/`](eval/scorecards/).

## Limitations

- The test questions were mostly LLM-generated and reviewed with AI help, with only a partial human check.
- The guardrail sets are small and AI-written, and the prompt was improved using the development set. This is not a full security test.
- One book and 80 questions: a difference of one or two questions is not meaningful.
- No follow-up questions; each question is answered on its own.
- Text inside images is not read, and flowcharts and tables lose their structure.
- Some questions that need two separate passages still fail.

## Run locally

You need Python 3.13, a Gemini API key and a Supabase database with pgvector. The textbook PDF is **not** included, so the `chunks` table must first be built from your own copy using the notebooks in [`Notebook/`](Notebook/).

Copy `.env.example` to `.env` and fill in `GEMINI_API_KEY` and `SUPABASE_DB_URL`, then:

```sh
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```

In a second terminal:

```sh
streamlit run ui/streamlit_app.py
```

Or with Docker:

```sh
docker compose up --build
```

Run the evaluation (this makes paid Gemini calls):

```sh
python -m scripts.evaluate
```

## Tech stack

Python, FastAPI, Streamlit, Gemini, Supabase (Postgres + pgvector), Ragas, Docker, Google Cloud Run, Cloud Logging and Monitoring, GitHub Actions.

## Next

A LangGraph upgrade: follow-up questions, splitting two-part questions, and Corrective RAG.